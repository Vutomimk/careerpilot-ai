from types import SimpleNamespace

from app.services.job_matching import calculate_job_match


def make_job(qualification="", experience=""):
    return SimpleNamespace(
        required_skills=[],
        qualification_requirements=qualification,
        experience_requirements=experience,
    )


def test_unrelated_qualifications_do_not_receive_full_score():
    job = make_job(
        qualification="Bachelor of Accounting",
    )
    cv = {
        "skills": [],
        "education": "National Diploma in Computer Systems Engineering",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] < 100


def test_related_experience_titles_receive_partial_credit():
    job = make_job(
        experience="Junior Software Developer",
    )
    cv = {
        "skills": [],
        "education": "",
        "experience": "Junior Web Developer",
    }

    result = calculate_job_match(job, cv)

    assert 0 < result["experience_score"] < 100


def test_missing_qualification_and_experience_are_not_compared():
    job = make_job(
        qualification="Bachelor of Science",
        experience="Five years of software development",
    )
    cv = {
        "skills": [],
        "education": "",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] == 0
    assert result["experience_score"] == 0
