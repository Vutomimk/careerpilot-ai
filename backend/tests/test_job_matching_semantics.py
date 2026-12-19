from types import SimpleNamespace

from app.services.job_matching import calculate_job_match


def make_job(qualification="", experience=""):
    return SimpleNamespace(
        required_skills=[],
        qualification_requirements=qualification,
        experience_requirements=experience,
    )


def test_related_it_diploma_gets_partial_credit_for_bachelor_requirement():
    job = make_job(
        qualification="Bachelor's degree in Information Technology",
    )
    cv = {
        "skills": [],
        "education": "National Diploma in Computer Systems Engineering",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] == 60


def test_related_it_qualification_gets_full_credit_without_level_requirement():
    job = make_job(
        qualification="Relevant qualification in Information Technology",
    )
    cv = {
        "skills": [],
        "education": "National Diploma in Computer Systems Engineering",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] == 100


def test_unrelated_accounting_qualification_gets_no_credit():
    job = make_job(
        qualification="Bachelor's degree in Accounting",
    )
    cv = {
        "skills": [],
        "education": "National Diploma in Computer Systems Engineering",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] == 0


def test_generic_shared_words_do_not_create_experience_credit():
    job = make_job(
        experience="Experience managing software projects and systems",
    )
    cv = {
        "skills": [],
        "education": "",
        "experience": "Worked on various projects and supported business systems",
    }

    result = calculate_job_match(job, cv)

    assert result["experience_score"] == 0


def test_related_web_development_role_gets_partial_software_development_credit():
    job = make_job(
        experience="Junior Software Developer",
    )
    cv = {
        "skills": [],
        "education": "",
        "experience": "Junior Web Developer",
    }

    result = calculate_job_match(job, cv)

    assert result["experience_score"] == 50


def test_missing_specific_experience_gets_zero_credit():
    job = make_job(
        experience="Five years of software development",
    )
    cv = {
        "skills": [],
        "education": "",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["experience_score"] == 0


def test_javascript_does_not_count_as_java():
    job = make_job()
    job.required_skills = ["Java"]

    cv = {
        "skills": ["JavaScript"],
        "education": "",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["matched_skills"] == []
    assert result["missing_skills"] == ["java"]
    assert result["skills_score"] == 0


def test_full_bachelor_of_science_name_gets_full_credit():
    job = make_job(
        qualification="Bachelor's degree in Information Technology",
    )
    cv = {
        "skills": [],
        "education": "Bachelor of Science in Information Technology",
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] == 100


def test_unrelated_bachelor_does_not_inflate_relevant_diploma_score():
    job = make_job(
        qualification="Bachelor's degree in Information Technology",
    )
    cv = {
        "skills": [],
        "education": (
            "Bachelor of Commerce in Accounting\n"
            "National Diploma in Computer Systems Engineering"
        ),
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] == 60


def test_unrelated_masters_does_not_inflate_relevant_diploma_score():
    job = make_job(
        qualification="Bachelor's degree in Information Technology",
    )
    cv = {
        "skills": [],
        "education": (
            "Master of Business Administration\n"
            "National Diploma in Computer Systems Engineering"
        ),
        "experience": "",
    }

    result = calculate_job_match(job, cv)

    assert result["qualification_score"] == 60


def test_unrelated_degree_order_does_not_change_qualification_score():
    job = make_job(
        qualification="Bachelor's degree in Information Technology",
    )
    education_entries = [
        "Bachelor of Commerce in Accounting\n"
        "National Diploma in Computer Systems Engineering",
        "National Diploma in Computer Systems Engineering\n"
        "Bachelor of Commerce in Accounting",
    ]

    scores = [
        calculate_job_match(
            job,
            {"skills": [], "education": education, "experience": ""},
        )["qualification_score"]
        for education in education_entries
    ]

    assert scores == [60, 60]
