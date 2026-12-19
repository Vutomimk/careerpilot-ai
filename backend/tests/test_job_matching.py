from types import SimpleNamespace

from app.services.job_matching import calculate_job_match


def make_job(skills):
    return SimpleNamespace(
        required_skills=skills,
        qualification_requirements="",
        experience_requirements="",
    )


def test_skill_aliases_are_recognised():
    job = make_job(["JavaScript", "TypeScript", "PostgreSQL", "Node.js"])
    cv = {"skills": ["JS", "TS", "Postgres", "NodeJS"]}

    result = calculate_job_match(job, cv)

    assert result["skills_score"] == 100
    assert result["matched_skills"] == [
        "javascript",
        "typescript",
        "postgresql",
        "node.js",
    ]
    assert result["missing_skills"] == []


def test_alias_duplicates_are_counted_once():
    job = make_job(["JavaScript", "JS", "TypeScript"])
    cv = {"skills": ["JS"]}

    result = calculate_job_match(job, cv)

    assert result["skills_score"] == 50
    assert result["matched_skills"] == ["javascript"]
    assert result["missing_skills"] == ["typescript"]


def test_unrelated_technologies_are_not_equivalent():
    job = make_job(["Java", "JavaScript", "Java"])
    cv = {"skills": ["JavaScript", "C#"]}

    result = calculate_job_match(job, cv)

    assert result["matched_skills"] == ["javascript"]
    assert result["missing_skills"] == ["java"]
    assert result["skills_score"] == 50
