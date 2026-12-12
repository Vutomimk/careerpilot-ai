import re
from typing import Any

WEIGHTS = {
    "skills": 60,
    "qualification": 25,
    "experience": 15,
}

STOP_WORDS = {
    "and",
    "the",
    "for",
    "with",
    "from",
    "that",
    "this",
    "have",
    "has",
    "you",
    "your",
    "our",
    "are",
    "will",
    "must",
    "should",
    "required",
    "requirements",
    "years",
    "year",
    "experience",
    "qualification",
    "qualifications",
    "degree",
    "diploma",
    "certificate",
    "minimum",
}


def _normalise(value: str) -> str:
    return re.sub(r"\s+", " ", value.lower()).strip()


def _meaningful_words(value: str) -> set[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.]*", value.lower())
    return {
        word.strip(".")
        for word in words
        if len(word.strip(".")) >= 3 and word.strip(".") not in STOP_WORDS
    }


def _text_evidence_score(requirement: str, cv_section: str) -> dict[str, Any]:
    required_words = _meaningful_words(requirement)
    cv_words = _meaningful_words(cv_section)

    if not required_words:
        return {
            "score": None,
            "matched_terms": [],
            "missing_terms": [],
        }

    matched = sorted(required_words.intersection(cv_words))
    missing = sorted(required_words.difference(cv_words))
    score = round((len(matched) / len(required_words)) * 100)

    return {
        "score": score,
        "matched_terms": matched,
        "missing_terms": missing,
    }


def calculate_job_match(
    job: Any,
    cv_analysis: dict[str, Any],
) -> dict[str, Any]:
    cv_skills = {
        _normalise(skill)
        for skill in cv_analysis.get("skills", [])
        if isinstance(skill, str)
    }

    required_skills = list(
        dict.fromkeys(
            _normalise(skill)
            for skill in job.required_skills
            if isinstance(skill, str) and skill.strip()
        )
    )

    matched_skills = [skill for skill in required_skills if skill in cv_skills]
    missing_skills = [skill for skill in required_skills if skill not in cv_skills]

    skills_score = (
        round((len(matched_skills) / len(required_skills)) * 100)
        if required_skills
        else None
    )

    qualification_result = (
        _text_evidence_score(
            job.qualification_requirements,
            cv_analysis.get("education", ""),
        )
        if job.qualification_requirements
        else {"score": None, "matched_terms": [], "missing_terms": []}
    )

    experience_result = (
        _text_evidence_score(
            job.experience_requirements,
            cv_analysis.get("experience", ""),
        )
        if job.experience_requirements
        else {"score": None, "matched_terms": [], "missing_terms": []}
    )

    components = {
        "skills": skills_score,
        "qualification": qualification_result["score"],
        "experience": experience_result["score"],
    }

    available_weight = sum(
        WEIGHTS[name] for name, score in components.items() if score is not None
    )

    if available_weight == 0:
        overall_score = 0
    else:
        overall_score = round(
            sum(
                score * WEIGHTS[name]
                for name, score in components.items()
                if score is not None
            )
            / available_weight
        )

    explanation = [
        f"Overall match: {overall_score}%.",
        (
            f"Skills: {len(matched_skills)} of "
            f"{len(required_skills)} required skills matched."
            if required_skills
            else "No required skills were supplied for comparison."
        ),
    ]

    if qualification_result["score"] is not None:
        explanation.append(
            "Qualification comparison uses keyword evidence in the CV "
            "education section; it does not verify certificates or "
            "equivalent qualifications."
        )

    if experience_result["score"] is not None:
        explanation.append(
            "Experience comparison uses keyword evidence in the CV "
            "experience section; it does not independently verify "
            "employment dates or years of experience."
        )

    return {
        "match_score": overall_score,
        "skills_score": skills_score if skills_score is not None else 0,
        "qualification_score": qualification_result["score"],
        "experience_score": experience_result["score"],
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "analysis": {
            "components": components,
            "weights": WEIGHTS,
            "qualification_evidence": qualification_result,
            "experience_evidence": experience_result,
            "explanation": explanation,
        },
    }
