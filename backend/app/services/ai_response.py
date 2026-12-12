import json
import re

from app.services.ollama_client import OllamaError


def parse_ai_json_response(
    response: str,
    required_fields: list[str],
) -> dict:
    """Parse and validate a structured JSON response from Ollama."""

    content = response.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE,
    )
    content = re.sub(r"\s*```$", "", content)

    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise OllamaError(
            "The AI returned an invalid response. Please try again."
        ) from exc

    if not isinstance(data, dict):
        raise OllamaError("The AI returned an unexpected response format.")

    for field in required_fields:
        if field not in data:
            raise OllamaError(
                f"The AI response is missing the required field: {field}."
            )

        if not isinstance(data[field], list):
            raise OllamaError(f"The AI response field '{field}' must be a list.")

        if not all(isinstance(item, str) for item in data[field]):
            raise OllamaError(
                f"The AI response field '{field}' contains invalid items."
            )

    return data
