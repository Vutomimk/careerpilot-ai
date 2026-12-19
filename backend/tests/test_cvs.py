from io import BytesIO
from uuid import UUID

from app.core.config import settings
from app.services.cv_analysis import analyse_cv
from docx import Document
from fastapi.testclient import TestClient


def create_docx() -> bytes:
    document = Document()
    document.add_paragraph("Vutomi Mkhombo")
    document.add_paragraph("Email: vutomi@example.com")
    document.add_paragraph("Phone: +27 82 123 4567")
    document.add_paragraph("Skills: Python, SQL, FastAPI")
    document.add_paragraph("Education: Diploma in Computer Systems Engineering")
    document.add_paragraph("Experience: Junior Software Developer")
    document.add_paragraph("Developed web applications and databases.")

    output = BytesIO()
    document.save(output)
    return output.getvalue()


def register_and_login(
    client: TestClient,
    email: str,
) -> dict[str, str]:
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "CareerPilotTest123!",
            "full_name": "Test User",
        },
    )
    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        data={
            "username": email,
            "password": "CareerPilotTest123!",
        },
    )
    assert login.status_code == 200

    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_upload_docx_and_analyse_cv(
    client: TestClient,
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(settings, "cv_storage_path", str(tmp_path))
    headers = register_and_login(client, "cv-owner@example.com")

    response = client.post(
        "/api/v1/cvs",
        headers=headers,
        files={
            "file": (
                "my-cv.docx",
                create_docx(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 201

    result = response.json()
    assert result["original_filename"] == "my-cv.docx"
    assert result["file_type"] == "docx"
    assert result["file_size"] > 0
    assert result["analysis"]["contact"]["email"] == "vutomi@example.com"
    assert result["analysis"]["skills"] == ["python", "sql", "fastapi"]
    assert "Diploma in Computer Systems Engineering" in result["analysis"]["education"]
    assert "Junior Software Developer" in result["analysis"]["experience"]
    assert result["analysis"]["word_count"] > 0
    assert result["extracted_text"]
    assert len(list(tmp_path.iterdir())) == 1


def test_list_and_retrieve_only_own_cvs(
    client: TestClient,
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(settings, "cv_storage_path", str(tmp_path))
    owner_headers = register_and_login(client, "owner@example.com")

    upload = client.post(
        "/api/v1/cvs",
        headers=owner_headers,
        files={
            "file": (
                "owner-cv.docx",
                create_docx(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert upload.status_code == 201

    cv_id = upload.json()["id"]

    own_list = client.get("/api/v1/cvs", headers=owner_headers)
    assert own_list.status_code == 200
    assert len(own_list.json()) == 1
    assert own_list.json()[0]["id"] == cv_id
    assert "extracted_text" not in own_list.json()[0]

    own_detail = client.get(
        f"/api/v1/cvs/{cv_id}",
        headers=owner_headers,
    )
    assert own_detail.status_code == 200
    assert own_detail.json()["id"] == cv_id
    assert own_detail.json()["extracted_text"]

    other_headers = register_and_login(client, "other-user@example.com")

    other_list = client.get("/api/v1/cvs", headers=other_headers)
    assert other_list.status_code == 200
    assert other_list.json() == []

    other_detail = client.get(
        f"/api/v1/cvs/{cv_id}",
        headers=other_headers,
    )
    assert other_detail.status_code == 404


def test_upload_requires_authentication(client: TestClient):
    response = client.post(
        "/api/v1/cvs",
        files={"file": ("my-cv.docx", create_docx())},
    )

    assert response.status_code == 401


def test_reject_unsupported_file_extension(client: TestClient):
    headers = register_and_login(client, "unsupported@example.com")

    response = client.post(
        "/api/v1/cvs",
        headers=headers,
        files={"file": ("my-cv.txt", b"Some CV text", "text/plain")},
    )

    assert response.status_code == 415


def test_reject_invalid_pdf_content(client: TestClient):
    headers = register_and_login(client, "invalid-pdf@example.com")

    response = client.post(
        "/api/v1/cvs",
        headers=headers,
        files={"file": ("fake.pdf", b"This is not a PDF", "application/pdf")},
    )

    assert response.status_code == 422


def test_reject_oversized_file(client: TestClient):
    headers = register_and_login(client, "oversized@example.com")
    oversized_content = b"%PDF-" + (b"A" * (5 * 1024 * 1024))

    response = client.post(
        "/api/v1/cvs",
        headers=headers,
        files={"file": ("large.pdf", oversized_content, "application/pdf")},
    )

    assert response.status_code == 413


def test_reject_unknown_cv_id(client: TestClient):
    headers = register_and_login(client, "unknown-cv@example.com")
    unknown_id = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")

    response = client.get(
        f"/api/v1/cvs/{unknown_id}",
        headers=headers,
    )

    assert response.status_code == 404


def test_analysis_prefers_valid_south_african_contact_number():
    text = """
    SUMMARY
    Phone: 086292810.6

    CONTACT
    Mobile: 082 860 5743
    Email: vutomi@example.com

    EDUCATION
    Diploma in Computer Systems Engineering

    EXPERIENCE
    Software Developer
    """

    result = analyse_cv(text)

    assert result["contact"]["phone"] == "082 860 5743"
    assert result["contact"]["email"] == "vutomi@example.com"


def test_analysis_rejects_malformed_phone_number():
    result = analyse_cv("Contact\nPhone: 086292810.6")

    assert result["contact"]["phone"] is None


def test_analysis_detects_technical_skills_with_normal_separators():
    text = (
        "Technical Skills\n"
        "python, javascript, typescript, c#, c++, php, sql, html, css, "
        "react, node.js, excel, git, mysql, asp.net core, tailwind css"
    )

    result = analyse_cv(text)

    for skill in [
        "python",
        "javascript",
        "typescript",
        "c#",
        "c++",
        "php",
        "sql",
        "html",
        "css",
        "react",
        "node.js",
        "excel",
        "git",
        "mysql",
        "asp.net core",
        "tailwind css",
    ]:
        assert skill in result["skills"]


def test_analysis_keeps_education_and_experience_sections():
    text = """
    EDUCATION
    National Diploma in Computer Systems Engineering

    EXPERIENCE
    Software Developer at Example Company

    PROJECTS
    Inventory Management System
    """

    result = analyse_cv(text)

    assert "Computer Systems Engineering" in result["education"]
    assert "Software Developer" in result["experience"]
    assert "Inventory Management System" not in result["experience"]


def test_analysis_uses_dedicated_technical_skills_section():
    text = """
    FULL-STACK SOFTWARE DEVELOPER
    Experienced with React and TypeScript.

    TECHNICAL SKILLS
    Languages
    C#, TypeScript, JavaScript, PHP, SQL,
    HTML, CSS, Python, C/C++

    Frontend
    React, Tailwind CSS, Vite, Axios,
    React Router, Recharts, Lucide React,
    SheetJS, hooks, state management,
    responsive design

    Backend
    ASP.NET Core Web API, REST API
    design, dependency injection,
    middleware, error handling

    Data
    SQL Server, Azure SQL, MySQL,
    Firebase, Entity Framework Core,
    LINQ, migrations, entity relationships

    Security
    ASP.NET Core Identity, JWT,
    role-based access control, CORS

    Testing & API Tools
    xUnit, SQLite integration testing,
    functional testing, Postman,
    Swagger/OpenAPI, browser developer tools

    Cloud & DevOps
    Azure Static Web Apps, App Service,
    cPanel, Git, GitHub, GitHub Actions
    (CI/CD), application monitoring

    Tools
    VS Code, Visual Studio, .NET CLI,
    Node.js, npm, PowerShell

    WORK EXPERIENCE
    Developed educational software.
    """

    result = analyse_cv(text)
    skills = result["skills"]

    assert "python" in skills
    assert "c#" in skills
    assert "c/c++" in skills
    assert "lucide react" in skills
    assert "sheetjs" in skills
    assert "asp.net core web api" in skills
    assert "asp.net core identity" in skills
    assert "jwt" in skills
    assert "github actions" in skills
    assert "powershell" in skills

    assert len(skills) == len(set(skills))
    assert "educational software" not in skills
