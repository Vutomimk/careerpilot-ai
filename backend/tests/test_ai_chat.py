from io import BytesIO

from app.core.config import settings
from app.services.ollama_client import OllamaClient
from docx import Document


def make_cv():
    document = Document()
    document.add_paragraph("Test Candidate")
    document.add_paragraph("Email: candidate@example.com")
    document.add_paragraph("Phone: +27 82 123 4567")
    document.add_paragraph("Skills: Python, SQL, FastAPI")
    document.add_paragraph("Experience: Junior Software Developer")
    document.add_paragraph("Developed web applications and REST APIs.")

    output = BytesIO()
    document.save(output)
    return output.getvalue()


def register_and_login(client, email):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "CareerPilotTest123!",
            "full_name": "Chat Test User",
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


def upload_cv(client, headers, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "cv_storage_path", str(tmp_path))

    response = client.post(
        "/api/v1/cvs",
        headers=headers,
        files={
            "file": (
                "chat-test-cv.docx",
                make_cv(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_chat_conversation_creation_and_history(client, tmp_path, monkeypatch):
    headers = register_and_login(client, "chat-owner@example.com")
    cv_id = upload_cv(client, headers, tmp_path, monkeypatch)

    created = client.post(
        "/api/v1/ai/chat/conversations",
        headers=headers,
        json={"cv_id": cv_id},
    )

    assert created.status_code == 201
    conversation_id = created.json()["id"]
    assert created.json()["cv_id"] == cv_id
    assert created.json()["title"]

    listed = client.get(
        "/api/v1/ai/chat/conversations",
        headers=headers,
    )
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    detail = client.get(
        f"/api/v1/ai/chat/conversations/{conversation_id}",
        headers=headers,
    )
    assert detail.status_code == 200
    assert detail.json()["messages"] == []


def test_chat_saves_messages_and_uses_anonymised_cv(client, tmp_path, monkeypatch):
    headers = register_and_login(client, "chat-message@example.com")
    cv_id = upload_cv(client, headers, tmp_path, monkeypatch)

    created = client.post(
        "/api/v1/ai/chat/conversations",
        headers=headers,
        json={"cv_id": cv_id},
    )
    conversation_id = created.json()["id"]

    captured = {}

    async def fake_chat(self, messages, options=None):
        captured["messages"] = messages
        return {
            "model": "test-model",
            "response": "Your Python and FastAPI experience is relevant.",
        }

    monkeypatch.setattr(OllamaClient, "chat", fake_chat)

    response = client.post(
        f"/api/v1/ai/chat/conversations/{conversation_id}/messages",
        headers=headers,
        json={"content": "How can I improve my developer CV?"},
    )

    assert response.status_code == 200
    assert response.json()["assistant_message"]["content"].startswith("Your Python")
    assert response.json()["user_message"]["content"] == (
        "How can I improve my developer CV?"
    )

    system_message = captured["messages"][0]["content"]
    assert "Python" in system_message
    assert "candidate@example.com" not in system_message
    assert "+27 82 123 4567" not in system_message

    history = client.get(
        f"/api/v1/ai/chat/conversations/{conversation_id}",
        headers=headers,
    )
    assert history.status_code == 200
    assert len(history.json()["messages"]) == 2
    assert history.json()["messages"][0]["role"] == "user"
    assert history.json()["messages"][1]["role"] == "assistant"


def test_chat_conversation_is_private_to_its_owner(client, tmp_path, monkeypatch):
    owner_headers = register_and_login(client, "private-chat-owner@example.com")
    cv_id = upload_cv(client, owner_headers, tmp_path, monkeypatch)

    created = client.post(
        "/api/v1/ai/chat/conversations",
        headers=owner_headers,
        json={"cv_id": cv_id},
    )
    conversation_id = created.json()["id"]

    other_headers = register_and_login(client, "different-chat-user@example.com")

    detail = client.get(
        f"/api/v1/ai/chat/conversations/{conversation_id}",
        headers=other_headers,
    )
    assert detail.status_code == 404

    message = client.post(
        f"/api/v1/ai/chat/conversations/{conversation_id}/messages",
        headers=other_headers,
        json={"content": "Show me this user's CV"},
    )
    assert message.status_code == 404

    other_list = client.get(
        "/api/v1/ai/chat/conversations",
        headers=other_headers,
    )
    assert other_list.status_code == 200
    assert other_list.json() == []


def test_chat_endpoints_require_authentication(client):
    response = client.get("/api/v1/ai/chat/conversations")
    assert response.status_code == 401

    response = client.post(
        "/api/v1/ai/chat/conversations",
        json={"cv_id": "00000000-0000-0000-0000-000000000000"},
    )
    assert response.status_code == 401


def test_ai_chat_system_prompt_has_reliability_rules():
    from app.services.ai_prompts import build_ai_chat_system_prompt

    prompt = build_ai_chat_system_prompt("Python and SQL experience")
    assert "Never invent or guess the user's location" in prompt
    assert "Previous assistant messages are not verified evidence" in prompt
    assert "R25,000 gross per month is R300,000 gross per year" in prompt
    assert "Do not invent salary averages" in prompt
    assert "Do not claim to browse" in prompt
    assert "Python and SQL experience" in prompt


def test_chat_acknowledgement_does_not_call_ollama(client, tmp_path, monkeypatch):
    headers = register_and_login(client, "chat-ack@example.com")
    cv_id = upload_cv(client, headers, tmp_path, monkeypatch)

    created = client.post(
        "/api/v1/ai/chat/conversations",
        headers=headers,
        json={"cv_id": cv_id},
    )
    conversation_id = created.json()["id"]

    async def unexpected_chat(self, messages, options=None):
        raise AssertionError("Ollama should not be called for an acknowledgement")

    monkeypatch.setattr(OllamaClient, "chat", unexpected_chat)

    response = client.post(
        f"/api/v1/ai/chat/conversations/{conversation_id}/messages",
        headers=headers,
        json={"content": "ok"},
    )

    assert response.status_code == 200
    assert response.json()["assistant_message"]["content"] == (
        "Understood. What would you like to explore next?"
    )

    history = client.get(
        f"/api/v1/ai/chat/conversations/{conversation_id}",
        headers=headers,
    )
    assert len(history.json()["messages"]) == 2
    assert history.json()["messages"][0]["content"] == "ok"
