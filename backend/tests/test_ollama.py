import asyncio

import httpx
import pytest
from app.services.ai_prompts import (
    build_cv_improvement_prompt,
    build_cv_job_analysis_prompt,
    build_interview_prep_prompt,
)
from app.services.ollama_client import OllamaClient, OllamaError


def test_ollama_chat_success():
    def handler(request):
        assert request.url.path == "/api/chat"
        return httpx.Response(
            200,
            json={
                "model": "llama3.2:3b",
                "message": {"content": "CareerPilot AI is connected."},
                "total_duration": 1000000,
            },
        )

    client = OllamaClient(transport=httpx.MockTransport(handler))

    result = asyncio.run(client.chat([{"role": "user", "content": "Test"}]))

    assert result["model"] == "llama3.2:3b"
    assert result["response"] == "CareerPilot AI is connected."


def test_ollama_chat_handles_server_error():
    def handler(request):
        return httpx.Response(500, json={"error": "Model unavailable"})

    client = OllamaClient(transport=httpx.MockTransport(handler))

    with pytest.raises(OllamaError):
        asyncio.run(client.chat([{"role": "user", "content": "Test"}]))


def test_ollama_chat_handles_empty_response():
    def handler(request):
        return httpx.Response(
            200,
            json={
                "model": "llama3.2:3b",
                "message": {"content": ""},
            },
        )

    client = OllamaClient(transport=httpx.MockTransport(handler))

    with pytest.raises(OllamaError):
        asyncio.run(client.chat([{"role": "user", "content": "Test"}]))


def test_ollama_list_models():
    def handler(request):
        assert request.url.path == "/api/tags"
        return httpx.Response(
            200,
            json={
                "models": [
                    {"name": "llama3.2:3b"},
                    {"name": "llama3.1:8b"},
                ]
            },
        )

    client = OllamaClient(transport=httpx.MockTransport(handler))

    models = asyncio.run(client.list_models())

    assert "llama3.2:3b" in models
    assert "llama3.1:8b" in models


def test_ollama_list_models_handles_connection_error():
    def handler(request):
        raise httpx.ConnectError("Connection refused")

    client = OllamaClient(transport=httpx.MockTransport(handler))

    with pytest.raises(OllamaError):
        asyncio.run(client.list_models())


def test_cv_job_prompt_contains_both_documents():
    messages = build_cv_job_analysis_prompt(
        "Python developer with SQL experience",
        "Looking for a Python developer",
    )

    assert len(messages) == 2
    assert "Python developer" in messages[1]["content"]
    assert "Looking for a Python developer" in messages[1]["content"]


def test_cv_improvement_prompt_prevents_invented_experience():
    messages = build_cv_improvement_prompt("My CV content")

    assert "Never invent" in messages[0]["content"]


def test_interview_prompt_contains_job_description():
    messages = build_interview_prep_prompt("Software developer role")

    assert "Software developer role" in messages[1]["content"]


def test_ai_status_endpoint(client, monkeypatch):
    async def mock_list_models(self):
        return ["llama3.2:3b"]

    monkeypatch.setattr(
        OllamaClient,
        "list_models",
        mock_list_models,
    )

    response = client.get("/api/v1/ai/status")

    assert response.status_code == 200
    assert response.json()["available"] is True
    assert response.json()["configured_model_available"] is True


def test_ai_test_requires_authentication(client):
    response = client.post("/api/v1/ai/test")

    assert response.status_code == 401
