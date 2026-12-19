from io import BytesIO

from app.core.config import settings
from docx import Document
from fastapi.testclient import TestClient


def create_docx() -> bytes:
    document = Document()
    document.add_paragraph("Test Candidate")
    document.add_paragraph("Email: candidate@example.com")
    document.add_paragraph("Skills: Python, SQL, FastAPI")
    document.add_paragraph("Education: Diploma in Computer Systems Engineering")
    document.add_paragraph("Experience: Junior Software Developer")
    document.add_paragraph(
        "Developed web applications and databases using Python and SQL."
    )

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
            "full_name": "CareerPilot Test User",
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


def create_job(
    client: TestClient,
    headers: dict[str, str],
) -> dict:
    response = client.post(
        "/api/v1/jobs",
        headers=headers,
        json={
            "title": "Python Developer",
            "company": "Example Technology",
            "location": "Johannesburg",
            "employment_type": "Full-time",
            "description": (
                "Develop and maintain backend applications, APIs and database systems."
            ),
            "required_skills": ["Python", "SQL", "Docker"],
            "qualification_requirements": ("Diploma in Computer Systems Engineering"),
            "experience_requirements": ("Junior Software Developer"),
            "salary_min": 20000,
            "salary_max": 35000,
            "currency": "zar",
        },
    )

    assert response.status_code == 201
    return response.json()


def upload_cv(
    client: TestClient,
    headers: dict[str, str],
    storage_path,
    monkeypatch,
) -> dict:
    storage_path.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(
        settings,
        "cv_storage_path",
        str(storage_path),
    )

    response = client.post(
        "/api/v1/cvs",
        headers=headers,
        files={
            "file": (
                "candidate-cv.docx",
                create_docx(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 201
    return response.json()


def test_job_crud(client: TestClient):
    headers = register_and_login(
        client,
        "job-crud@example.com",
    )

    created = create_job(client, headers)

    assert created["title"] == "Python Developer"
    assert created["company"] == "Example Technology"
    assert created["required_skills"] == [
        "Python",
        "SQL",
        "Docker",
    ]
    assert created["currency"] == "ZAR"

    job_id = created["id"]

    listing = client.get(
        "/api/v1/jobs",
        headers=headers,
    )
    assert listing.status_code == 200
    assert len(listing.json()) == 1
    assert listing.json()[0]["id"] == job_id

    detail = client.get(
        f"/api/v1/jobs/{job_id}",
        headers=headers,
    )
    assert detail.status_code == 200
    assert detail.json()["id"] == job_id

    updated = client.patch(
        f"/api/v1/jobs/{job_id}",
        headers=headers,
        json={
            "title": "Senior Python Developer",
            "salary_max": 40000,
        },
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Senior Python Developer"
    assert updated.json()["salary_max"] == 40000

    deleted = client.delete(
        f"/api/v1/jobs/{job_id}",
        headers=headers,
    )
    assert deleted.status_code == 204

    missing = client.get(
        f"/api/v1/jobs/{job_id}",
        headers=headers,
    )
    assert missing.status_code == 404


def test_job_salary_validation(client: TestClient):
    headers = register_and_login(
        client,
        "job-salary@example.com",
    )

    invalid_create = client.post(
        "/api/v1/jobs",
        headers=headers,
        json={
            "title": "Python Developer",
            "company": "Example Company",
            "description": (
                "Develop and maintain backend applications and database systems."
            ),
            "required_skills": ["Python"],
            "salary_min": 40000,
            "salary_max": 20000,
        },
    )
    assert invalid_create.status_code == 422

    job = create_job(client, headers)

    invalid_update = client.patch(
        f"/api/v1/jobs/{job['id']}",
        headers=headers,
        json={"salary_min": 40000},
    )
    assert invalid_update.status_code == 422


def test_job_ownership_and_authentication(client: TestClient):
    owner_headers = register_and_login(
        client,
        "job-owner@example.com",
    )
    other_headers = register_and_login(
        client,
        "job-other@example.com",
    )

    job = create_job(client, owner_headers)
    job_id = job["id"]

    assert client.get("/api/v1/jobs").status_code == 401

    other_list = client.get(
        "/api/v1/jobs",
        headers=other_headers,
    )
    assert other_list.status_code == 200
    assert other_list.json() == []

    other_detail = client.get(
        f"/api/v1/jobs/{job_id}",
        headers=other_headers,
    )
    assert other_detail.status_code == 404

    other_update = client.patch(
        f"/api/v1/jobs/{job_id}",
        headers=other_headers,
        json={"title": "Unauthorised change"},
    )
    assert other_update.status_code == 404

    other_delete = client.delete(
        f"/api/v1/jobs/{job_id}",
        headers=other_headers,
    )
    assert other_delete.status_code == 404


def test_create_and_repeat_job_match(
    client: TestClient,
    tmp_path,
    monkeypatch,
):
    headers = register_and_login(
        client,
        "matching-user@example.com",
    )

    job = create_job(client, headers)

    cv = upload_cv(
        client,
        headers,
        tmp_path / "matching-user",
        monkeypatch,
    )

    response = client.post(
        "/api/v1/matches",
        headers=headers,
        json={
            "job_id": job["id"],
            "cv_document_id": cv["id"],
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["job_id"] == job["id"]
    assert result["cv_document_id"] == cv["id"]
    assert result["skills_score"] == 67
    assert result["matched_skills"] == ["python", "sql"]
    assert result["missing_skills"] == ["docker"]
    assert result["qualification_score"] == 100
    assert result["experience_score"] == 100
    assert result["match_score"] == 80

    explanation = " ".join(result["analysis"]["explanation"])
    assert "does not verify certificates" in explanation
    assert "does not independently verify" in explanation

    repeated = client.post(
        "/api/v1/matches",
        headers=headers,
        json={
            "job_id": job["id"],
            "cv_document_id": cv["id"],
        },
    )

    assert repeated.status_code == 200
    assert repeated.json()["id"] == result["id"]

    listing = client.get(
        "/api/v1/matches",
        headers=headers,
    )
    assert listing.status_code == 200
    assert len(listing.json()) == 1

    detail = client.get(
        f"/api/v1/matches/{result['id']}",
        headers=headers,
    )
    assert detail.status_code == 200
    assert detail.json()["id"] == result["id"]


def test_match_rejects_other_users_job_and_cv(
    client: TestClient,
    tmp_path,
    monkeypatch,
):
    owner_headers = register_and_login(
        client,
        "match-owner@example.com",
    )
    other_headers = register_and_login(
        client,
        "match-other@example.com",
    )

    owner_job = create_job(client, owner_headers)
    owner_cv = upload_cv(
        client,
        owner_headers,
        tmp_path / "owner",
        monkeypatch,
    )

    other_job = create_job(client, other_headers)
    other_cv = upload_cv(
        client,
        other_headers,
        tmp_path / "other",
        monkeypatch,
    )

    # Another user's job must not be usable with the owner's CV.
    foreign_job_match = client.post(
        "/api/v1/matches",
        headers=owner_headers,
        json={
            "job_id": other_job["id"],
            "cv_document_id": owner_cv["id"],
        },
    )
    assert foreign_job_match.status_code == 404

    # Another user's CV must not be usable with the owner's job.
    foreign_cv_match = client.post(
        "/api/v1/matches",
        headers=owner_headers,
        json={
            "job_id": owner_job["id"],
            "cv_document_id": other_cv["id"],
        },
    )
    assert foreign_cv_match.status_code == 404


def test_match_records_are_private(
    client: TestClient,
    tmp_path,
    monkeypatch,
):
    owner_headers = register_and_login(
        client,
        "private-match-owner@example.com",
    )
    other_headers = register_and_login(
        client,
        "private-match-other@example.com",
    )

    job = create_job(client, owner_headers)
    cv = upload_cv(
        client,
        owner_headers,
        tmp_path / "private-owner",
        monkeypatch,
    )

    created = client.post(
        "/api/v1/matches",
        headers=owner_headers,
        json={
            "job_id": job["id"],
            "cv_document_id": cv["id"],
        },
    )
    assert created.status_code == 200

    match_id = created.json()["id"]

    other_list = client.get(
        "/api/v1/matches",
        headers=other_headers,
    )
    assert other_list.status_code == 200
    assert other_list.json() == []

    other_detail = client.get(
        f"/api/v1/matches/{match_id}",
        headers=other_headers,
    )
    assert other_detail.status_code == 404


def test_match_requires_authentication(client: TestClient):
    response = client.get("/api/v1/matches")
    assert response.status_code == 401


def test_recalculate_saved_matches_updates_existing_records(
    client: TestClient,
    tmp_path,
    monkeypatch,
):
    headers = register_and_login(
        client,
        "recalculate-owner@example.com",
    )
    job = create_job(client, headers)
    cv = upload_cv(
        client,
        headers,
        tmp_path / "recalculate-owner",
        monkeypatch,
    )

    created = client.post(
        "/api/v1/matches",
        headers=headers,
        json={
            "job_id": job["id"],
            "cv_document_id": cv["id"],
        },
    )
    assert created.status_code == 200
    original = created.json()

    def updated_calculation(_job, _analysis):
        return {
            "match_score": 91,
            "skills_score": 90,
            "qualification_score": 100,
            "experience_score": 80,
            "matched_skills": ["python", "sql", "docker"],
            "missing_skills": [],
            "analysis": {
                "explanation": ["Recalculated using the current matching rules."]
            },
        }

    monkeypatch.setattr(
        "app.api.routes.matches.calculate_job_match",
        updated_calculation,
    )

    response = client.post(
        "/api/v1/matches/recalculate",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == {
        "total": 1,
        "updated": 1,
        "skipped": 0,
    }

    listing = client.get("/api/v1/matches", headers=headers)
    assert listing.status_code == 200
    assert len(listing.json()) == 1

    recalculated = listing.json()[0]
    assert recalculated["id"] == original["id"]
    assert recalculated["created_at"] == original["created_at"]
    assert recalculated["match_score"] == 91
    assert recalculated["skills_score"] == 90
    assert recalculated["matched_skills"] == ["python", "sql", "docker"]
    assert recalculated["analysis"]["explanation"] == [
        "Recalculated using the current matching rules."
    ]


def test_recalculate_saved_matches_only_updates_current_user(
    client: TestClient,
    tmp_path,
    monkeypatch,
):
    owner_headers = register_and_login(
        client,
        "recalculate-private-owner@example.com",
    )
    other_headers = register_and_login(
        client,
        "recalculate-private-other@example.com",
    )

    owner_job = create_job(client, owner_headers)
    owner_cv = upload_cv(
        client,
        owner_headers,
        tmp_path / "recalculate-private-owner",
        monkeypatch,
    )
    other_job = create_job(client, other_headers)
    other_cv = upload_cv(
        client,
        other_headers,
        tmp_path / "recalculate-private-other",
        monkeypatch,
    )

    owner_match = client.post(
        "/api/v1/matches",
        headers=owner_headers,
        json={
            "job_id": owner_job["id"],
            "cv_document_id": owner_cv["id"],
        },
    )
    other_match = client.post(
        "/api/v1/matches",
        headers=other_headers,
        json={
            "job_id": other_job["id"],
            "cv_document_id": other_cv["id"],
        },
    )
    assert owner_match.status_code == 200
    assert other_match.status_code == 200

    other_original_score = other_match.json()["match_score"]

    def updated_calculation(_job, _analysis):
        return {
            "match_score": 88,
            "skills_score": 80,
            "qualification_score": 100,
            "experience_score": 80,
            "matched_skills": ["python"],
            "missing_skills": [],
            "analysis": {"explanation": ["Owner-only recalculation."]},
        }

    monkeypatch.setattr(
        "app.api.routes.matches.calculate_job_match",
        updated_calculation,
    )

    response = client.post(
        "/api/v1/matches/recalculate",
        headers=owner_headers,
    )
    assert response.status_code == 200
    assert response.json()["updated"] == 1

    other_listing = client.get(
        "/api/v1/matches",
        headers=other_headers,
    )
    assert other_listing.status_code == 200
    assert other_listing.json()[0]["match_score"] == other_original_score


def test_recalculate_saved_matches_requires_authentication(
    client: TestClient,
):
    response = client.post("/api/v1/matches/recalculate")
    assert response.status_code == 401


def test_recalculate_saved_matches_handles_empty_list(
    client: TestClient,
):
    headers = register_and_login(
        client,
        "recalculate-empty@example.com",
    )
    response = client.post(
        "/api/v1/matches/recalculate",
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json() == {
        "total": 0,
        "updated": 0,
        "skipped": 0,
    }
