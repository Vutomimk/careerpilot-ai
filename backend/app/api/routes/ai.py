from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.models.user import User
from app.services.ollama_client import OllamaClient, OllamaError

router = APIRouter(prefix="/api/v1/ai", tags=["Local AI"])


@router.get("/status")
async def ai_status():
    client = OllamaClient()

    try:
        models = await client.list_models()
        return {
            "available": True,
            "configured_model": client.model,
            "configured_model_available": client.model in models,
            "models": models,
        }
    except OllamaError:
        return {
            "available": False,
            "configured_model": client.model,
            "configured_model_available": False,
            "models": [],
            "message": "Ollama is currently unavailable.",
        }


@router.post("/test")
async def test_ai_connection(
    current_user: User = Depends(get_current_user),
):
    client = OllamaClient()

    try:
        result = await client.chat(
            [
                {
                    "role": "user",
                    "content": "Say only: CareerPilot AI is connected.",
                }
            ],
            options={
                "temperature": 0,
                "num_predict": 30,
            },
        )

        return {
            "success": True,
            "model": result["model"],
            "response": result["response"],
        }

    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
