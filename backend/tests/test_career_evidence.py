from app.services.career_evidence import build_career_evidence


def test_extracts_completed_technical_achievement():
    evidence = build_career_evidence(
        "Skills: Python, React, SQL\n"
        "Experience: Developed a web application using Python and React."
    )

    assert any(
        "Developed a web application" in item
        for item in evidence["completed_achievements"]
    )


def test_identifies_learning_in_progress():
    evidence = build_career_evidence(
        "Skills: Python\nCurrently learning Docker containerisation."
    )

    assert any(
        "Currently learning Docker" in item for item in evidence["skills_in_progress"]
    )
    assert "Containerisation with Docker" not in evidence["not_evidenced_in_cv"]


def test_does_not_treat_skills_list_as_completed_achievement():
    evidence = build_career_evidence(
        "Skills: Built applications, Python, React and SQL."
    )

    assert evidence["completed_achievements"] == []


def test_returns_all_four_evidence_categories():
    evidence = build_career_evidence(
        "Skills: Python, React\nExperience: Developed a web application."
    )

    assert set(evidence) == {
        "demonstrated_skills",
        "completed_achievements",
        "responsibilities",
        "contributions",
        "skills_in_progress",
        "not_evidenced_in_cv",
    }
    assert isinstance(evidence["demonstrated_skills"], list)
    assert isinstance(evidence["not_evidenced_in_cv"], list)


def test_learning_content_is_not_misclassified_as_training():
    evidence = build_career_evidence(
        "Designed interactive digital learning content; "
        "tested, debugged and optimised applications."
    )

    assert evidence["skills_in_progress"] == []


def test_explicit_training_is_classified_as_in_progress():
    evidence = build_career_evidence("Currently learning Docker containerisation.")

    assert len(evidence["skills_in_progress"]) == 1
    assert "Docker" in evidence["skills_in_progress"][0]


def test_team_contribution_is_separate_from_completed_achievement():
    evidence = build_career_evidence(
        "Contributed in a team to the Viva Innovation Learning Platform."
    )

    assert evidence["contributions"]
    assert evidence["completed_achievements"] == []
    assert evidence["skills_in_progress"] == []


def test_responsibilities_are_not_automatically_completed_achievements():
    evidence = build_career_evidence(
        "Responsible for maintaining educational applications and "
        "supporting database operations."
    )

    assert evidence["responsibilities"]
    assert evidence["completed_achievements"] == []


def test_bullet_prefixes_are_removed_from_extracted_evidence():
    evidence = build_career_evidence(
        "Experience:\n? Developed a web application using Python and React."
    )

    assert evidence["completed_achievements"]
    assert evidence["completed_achievements"][0].startswith("Developed")
