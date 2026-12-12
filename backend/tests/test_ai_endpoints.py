from io import BytesIO
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from app.services.ollama_client import OllamaError
from docx import Document


def register_and_login(client, email):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "AI Test User",
            "password": "StrongPassword123!",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": email,
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def create_cv(client, headers):
    document = Document()
    document.add_paragraph("AI Test User")
    document.add_paragraph("Skills: Python, FastAPI, SQL")
    document.add_paragraph("Experience: Junior Software Developer")

    output = BytesIO()
    document.save(output)

    response = client.post(
        "/api/v1/cvs",
        headers=headers,
        files={
            "file": (
                "test_cv.docx",
                output.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]

def create_job(client, headers):
    response = client.post(
        "/api/v1/jobs",
        headers=headers,
        json={
            "title": "Junior Software Developer",
            "company": "Test Company",
            "description": "Python, FastAPI, SQL and REST API development.",
            "required_skills": ["Python", "FastAPI", "SQL"],
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_cv_improvements_success(client):
    headers = register_and_login(client, "cv-ai@example.com")
    cv_id = create_cv(client, headers)

    ai_result = {
        "model": "llama3.2:3b",
        "response": (
            '{"strengths":["Relevant experience"],'
            '"weaknesses":["Limited detail"],'
            '"improvement_suggestions":["Add measurable achievements"]}'
        ),
    }

    with patch(
        "app.api.routes.ai.OllamaClient.chat",
        new_callable=AsyncMock,
        return_value=ai_result,
    ):
        response = client.post(
            "/api/v1/ai/cv-improvements",
            headers=headers,
            json={"cv_id": cv_id},
        )

    assert response.status_code == 200
    assert response.json()["analysis"]["strengths"] == ["Relevant experience"]
    assert response.json()["model"] == "llama3.2:3b"


def test_cv_improvements_requires_authentication(client):
    response = client.post(
        "/api/v1/ai/cv-improvements",
        json={"cv_id": str(uuid4())},
    )
    assert response.status_code == 401


def test_cv_improvements_rejects_unknown_cv(client):
    headers = register_and_login(client, "missing-cv@example.com")

    response = client.post(
        "/api/v1/ai/cv-improvements",
        headers=headers,
        json={"cv_id": str(uuid4())},
    )
    assert response.status_code == 404


def test_cv_improvements_rejects_another_users_cv(client):
    owner_headers = register_and_login(client, "cv-owner@example.com")
    other_headers = register_and_login(client, "cv-other@example.com")

    cv_id = create_cv(client, owner_headers)

    response = client.post(
        "/api/v1/ai/cv-improvements",
        headers=other_headers,
        json={"cv_id": cv_id},
    )

    assert response.status_code == 404


def test_cv_improvements_handles_ollama_error(client):
    headers = register_and_login(client, "cv-error@example.com")
    cv_id = create_cv(client, headers)

    with patch(
        "app.api.routes.ai.OllamaClient.chat",
        new_callable=AsyncMock,
        side_effect=OllamaError("Ollama unavailable."),
    ):
        response = client.post(
            "/api/v1/ai/cv-improvements",
            headers=headers,
            json={"cv_id": cv_id},
        )

    assert response.status_code == 503


def test_interview_prep_success(client):
    headers = register_and_login(client, "interview-ai@example.com")
    job_id = create_job(client, headers)

    ai_result = {
        "model": "llama3.2:3b",
        "response": (
            '{"technical_questions":["Explain REST APIs"],'
            '"general_questions":["Tell us about yourself"],'
            '"preparation_tips":["Research the company"]}'
        ),
    }

    with patch(
        "app.api.routes.ai.OllamaClient.chat",
        new_callable=AsyncMock,
        return_value=ai_result,
    ):
        response = client.post(
            "/api/v1/ai/interview-prep",
            headers=headers,
            json={"job_id": job_id},
        )

    assert response.status_code == 200
    assert (
        response.json()["preparation"]["technical_questions"][0]
        == "Explain REST APIs"
    )
    assert response.json()["model"] == "llama3.2:3b"


def test_interview_prep_requires_authentication(client):
    response = client.post(
        "/api/v1/ai/interview-prep",
        json={"job_id": str(uuid4())},
    )
    assert response.status_code == 401


def test_interview_prep_rejects_unknown_job(client):
    headers = register_and_login(client, "missing-job@example.com")

    response = client.post(
        "/api/v1/ai/interview-prep",
        headers=headers,
        json={"job_id": str(uuid4())},
    )
    assert response.status_code == 404


def test_interview_prep_rejects_another_users_job(client):
    owner_headers = register_and_login(client, "job-owner@example.com")
    other_headers = register_and_login(client, "job-other@example.com")

    job_id = create_job(client, owner_headers)

    response = client.post(
        "/api/v1/ai/interview-prep",
        headers=other_headers,
        json={"job_id": job_id},
    )

    assert response.status_code == 404


def test_interview_prep_handles_ollama_error(client):
    headers = register_and_login(client, "interview-error@example.com")
    job_id = create_job(client, headers)

    with patch(
        "app.api.routes.ai.OllamaClient.chat",
        new_callable=AsyncMock,
        side_effect=OllamaError("Ollama unavailable."),
    ):
        response = client.post(
            "/api/v1/ai/interview-prep",
            headers=headers,
            json={"job_id": job_id},
        )

    assert response.status_code == 503
