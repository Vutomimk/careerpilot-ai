import json

from app.api.deps import get_db
from app.models.cv_document import CVDocument
from app.models.user import User
from app.services.ollama_client import OllamaClient
from sqlalchemy import select


def create_user_and_cv(client, email):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "CareerPilotTest123!",
            "full_name": "Test User",
        },
    )

    login = client.post(
        "/api/v1/auth/login",
        data={
            "username": email,
            "password": "CareerPilotTest123!",
        },
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    db_generator = client.app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        user = db.scalar(select(User).where(User.email == email))
        cv = CVDocument(
            user_id=user.id,
            original_filename="career-cv.docx",
            stored_filename=f"{user.id}-career-cv.docx",
            file_type="docx",
            file_size=100,
            extracted_text=(
                "Email: private@example.com\n"
                "Phone: +27 82 123 4567\n"
                "Portfolio: https://example.com\n"
                "Skills: Python, React, SQL\n"
                "Experience: Developed web applications."
            ),
            analysis={},
        )
        db.add(cv)
        db.commit()
        cv_id = str(cv.id)
    finally:
        db_generator.close()

    return headers, cv_id


def test_career_coach_requires_authentication(client):
    response = client.post(
        "/api/v1/ai/career-coach",
        json={"cv_id": "00000000-0000-0000-0000-000000000001"},
    )

    assert response.status_code == 401


def test_career_coach_rejects_another_users_cv(client):
    _, cv_id = create_user_and_cv(client, "cv-owner@example.com")
    other_headers, _ = create_user_and_cv(client, "other-user@example.com")

    response = client.post(
        "/api/v1/ai/career-coach",
        headers=other_headers,
        json={"cv_id": cv_id},
    )

    assert response.status_code == 404


def test_career_coach_returns_analysis_and_redacts_contact_details(
    client,
    monkeypatch,
):
    headers, cv_id = create_user_and_cv(client, "coach-user@example.com")
    captured_messages = []

    coaching = {
        "career_summary": ["A developing software professional."],
        "career_paths": [
            "Junior Full-Stack Developer: relevant application development experience."
        ],
        "strengths": ["Python", "React", "SQL"],
        "skills_to_develop": ["Docker: build deployment skills; priority Medium."],
        "development_plan": [
            "Next 3 months: build and deploy a containerised project."
        ],
        "recommended_roles": ["Junior Software Developer"],
        "next_steps": ["Complete a practical deployment project."],
    }

    async def fake_chat(self, messages, **kwargs):
        captured_messages.extend(messages)
        return {
            "response": json.dumps(coaching),
            "model": "llama3.2:3b",
        }

    monkeypatch.setattr(OllamaClient, "chat", fake_chat)

    response = client.post(
        "/api/v1/ai/career-coach",
        headers=headers,
        json={"cv_id": cv_id},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["success"] is True
    assert result["cv_id"] == cv_id
    assert result["coaching"]["career_summary"] == coaching["career_summary"]

    prompt_text = "\n".join(message["content"] for message in captured_messages)
    assert "private@example.com" not in prompt_text
    assert "+27 82 123 4567" not in prompt_text
    assert "https://example.com" not in prompt_text
    assert "[email removed]" in prompt_text
    assert "[phone number removed]" in prompt_text
    assert "[URL removed]" in prompt_text
    assert "Developed web applications" in prompt_text


def test_career_coach_prompt_sets_realistic_evidence_rules():
    from app.services.ai_prompts import build_career_coach_prompt

    messages = build_career_coach_prompt("Sample CV evidence")
    prompt = "\n".join(message["content"] for message in messages)

    assert "Distinguish software development experience" in prompt
    assert "senior or lead roles only" in prompt
    assert "South African" in prompt
    assert "Do not recommend a degree" in prompt
    assert "30, 90 and 180-day milestones" in prompt
    assert "Sample CV evidence" in prompt


def test_career_coach_prompt_separates_current_roles_from_future_paths():
    from app.services.ai_prompts import build_career_coach_prompt

    messages = build_career_coach_prompt("Sample CV evidence")
    prompt = "\n".join(message["content"] for message in messages)

    assert "recommended_roles list must contain only roles supported" in prompt
    assert "Do not invent personal interests" in prompt
    assert "specific and verifiable" in prompt
    assert "same response says there is insufficient evidence" in prompt
    assert "Avoid generic advice" in prompt
