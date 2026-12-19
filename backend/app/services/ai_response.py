import json

from app.services.ollama_client import OllamaError


def _format_object_item(item: dict) -> str:
    """Convert a simple structured AI item into readable text."""

    labels = {
        "title": "Role",
        "role": "Role",
        "path": "Role",
        "name": "Role",
        "fit": "Fit",
        "suitability": "Fit",
        "evidence": "Evidence",
        "reason": "Evidence",
        "match_reason": "Evidence",
        "description": "Details",
        "details": "Details",
        "skills": "Skills",
        "action": "Action",
        "next_step": "Next step",
    }

    parts = []
    for key, value in item.items():
        if value is None:
            continue
        if isinstance(value, list) and all(isinstance(v, str) for v in value):
            value = ", ".join(value)
        elif not isinstance(value, (str, int, float)):
            continue

        label = labels.get(key.lower(), key.replace("_", " ").title())
        parts.append(f"{label}: {value}")

    if not parts:
        raise OllamaError("The AI returned an invalid structured list item.")

    return " | ".join(parts)


def parse_ai_json_response(
    response: str,
    required_fields: list[str],
    object_fields: set[str] | None = None,
) -> dict:
    """Extract and validate a JSON object from an AI response."""

    content = response.strip()
    decoder = json.JSONDecoder()
    data = None

    for position, character in enumerate(content):
        if character != "{":
            continue
        try:
            candidate, _ = decoder.raw_decode(content, position)
        except json.JSONDecodeError:
            continue
        if isinstance(candidate, dict):
            data = candidate
            break

    if data is None:
        try:
            candidate = json.loads(content)
        except json.JSONDecodeError as exc:
            raise OllamaError(
                "The AI returned an invalid response. Please try again."
            ) from exc

        if not isinstance(candidate, dict):
            raise OllamaError("The AI returned an unexpected response format.")
        data = candidate

    object_fields = object_fields or set()

    for field in required_fields:
        if field not in data:
            raise OllamaError(
                f"The AI response is missing the required field: {field}."
            )

        if not isinstance(data[field], list):
            raise OllamaError(f"The AI response field '{field}' must be a list.")

        normalised = []
        for item in data[field]:
            if isinstance(item, str):
                normalised.append(item)
            elif field in object_fields and isinstance(item, dict):
                normalised.append(_format_object_item(item))
            else:
                raise OllamaError(
                    f"The AI response field '{field}' contains invalid items."
                )

        data[field] = normalised

    return data
