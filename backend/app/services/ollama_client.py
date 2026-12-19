import httpx

from app.core.config import settings


class OllamaError(Exception):
    """Raised when the local Ollama service cannot complete a request."""


class OllamaClient:
    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: int | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.ollama_model
        self.timeout = timeout or settings.ollama_timeout_seconds
        self.transport = transport

    async def list_models(self) -> list[str]:
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                transport=self.transport,
            ) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()

            return [
                model["name"]
                for model in data.get("models", [])
                if isinstance(model, dict) and model.get("name")
            ]

        except (httpx.HTTPError, ValueError, KeyError) as exc:
            raise OllamaError(
                "Could not retrieve models from the Ollama service."
            ) from exc

    async def chat(
        self,
        messages: list[dict[str, str]],
        options: dict | None = None,
        response_format: str | dict | None = None,
    ) -> dict:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "keep_alive": "5m",
            "options": options
            or {
                "temperature": 0,
                "num_predict": 1024,
            },
        }

        if response_format is not None:
            payload["format"] = response_format

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                transport=self.transport,
            ) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()

            content = data.get("message", {}).get("content")

            if not isinstance(content, str) or not content.strip():
                raise OllamaError("Ollama returned an empty or invalid response.")

            return {
                "model": data.get("model", self.model),
                "response": content.strip(),
                "total_duration": data.get("total_duration"),
            }

        except OllamaError:
            raise
        except (httpx.HTTPError, ValueError, AttributeError) as exc:
            raise OllamaError(
                "The Ollama AI request failed. Check that Ollama is running."
            ) from exc
