import pytest
from app.services.ai_response import parse_ai_json_response
from app.services.ollama_client import OllamaError


def test_parse_valid_ai_json():
    response = (
        '{"strengths":["Good experience"],'
        '"weaknesses":["Needs more detail"],'
        '"improvement_suggestions":["Add measurable achievements"]}'
    )

    result = parse_ai_json_response(
        response,
        ["strengths", "weaknesses", "improvement_suggestions"],
    )

    assert result["strengths"] == ["Good experience"]


def test_parse_markdown_wrapped_json():
    response = (
        "```json\n"
        '{"technical_questions":["Explain REST APIs"],'
        '"general_questions":["Tell us about yourself"],'
        '"preparation_tips":["Research the company"]}'
        "\n```"
    )

    result = parse_ai_json_response(
        response,
        ["technical_questions", "general_questions", "preparation_tips"],
    )

    assert result["technical_questions"] == ["Explain REST APIs"]


def test_reject_invalid_json():
    with pytest.raises(OllamaError):
        parse_ai_json_response(
            "This is not JSON",
            ["strengths"],
        )


def test_reject_missing_required_field():
    with pytest.raises(OllamaError):
        parse_ai_json_response(
            '{"strengths":["Good communication"]}',
            ["strengths", "weaknesses"],
        )


def test_reject_non_list_field():
    with pytest.raises(OllamaError):
        parse_ai_json_response(
            '{"strengths":"Good communication"}',
            ["strengths"],
        )


def test_reject_non_string_list_items():
    with pytest.raises(OllamaError):
        parse_ai_json_response(
            '{"strengths":["Good communication", 123]}',
            ["strengths"],
        )
