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


def test_career_paths_object_items_are_normalised():
    response = (
        '{"career_paths":['
        '{"role":"Junior Software Developer",'
        '"fit":"Good fit",'
        '"evidence":"Python and API projects"}]}'
    )

    result = parse_ai_json_response(
        response,
        ["career_paths"],
        object_fields={"career_paths"},
    )

    assert result["career_paths"] == [
        "Role: Junior Software Developer | Fit: Good fit | "
        "Evidence: Python and API projects"
    ]


def test_career_paths_accept_mixed_strings_and_objects():
    response = (
        '{"career_paths":["Junior Developer",'
        '{"role":"Python Developer","evidence":"Python projects"}]}'
    )

    result = parse_ai_json_response(
        response,
        ["career_paths"],
        object_fields={"career_paths"},
    )

    assert result["career_paths"][0] == "Junior Developer"
    assert "Python Developer" in result["career_paths"][1]


def test_other_ai_fields_still_reject_object_items():
    response = '{"strengths":[{"name":"Python"}]}'

    with pytest.raises(OllamaError):
        parse_ai_json_response(response, ["strengths"])


def test_career_coach_skills_objects_are_normalised():
    response = (
        '{"skills_to_develop":['
        '{"skill":"Docker","priority":"High",'
        '"reason":"Useful for deployment"}]}'
    )

    result = parse_ai_json_response(
        response,
        ["skills_to_develop"],
        object_fields={"skills_to_develop"},
    )

    item = result["skills_to_develop"][0]
    assert "Docker" in item
    assert "High" in item
    assert "Useful for deployment" in item
