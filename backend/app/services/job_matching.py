import re
from typing import Any

WEIGHTS = {
    "skills": 60,
    "qualification": 25,
    "experience": 15,
}

SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "postgres": "postgresql",
    "nodejs": "node.js",
    "c sharp": "c#",
    "c-sharp": "c#",
    "mssql": "sql server",
    "ms sql": "sql server",
}

QUALIFICATION_DOMAINS = {
    "information_technology": (
        r"\binformation technology\b",
        r"\binformation systems\b",
        r"\bcomputer science\b",
        r"\bcomputer systems?\b",
        r"\bsoftware engineering\b",
        r"\bsoftware development\b",
        r"\bcomputer programming\b",
        r"\bICT\b",
        r"\bIT qualification\b",
        r"\bdatabase",
        r"\bnetwork engineering\b",
    ),
    "electrical_engineering": (
        r"\belectrical engineering\b",
        r"\belectronic engineering\b",
        r"\belectronics engineering\b",
    ),
    "accounting": (
        r"\baccounting\b",
        r"\baccountancy\b",
        r"\bauditing\b",
    ),
    "finance": (
        r"\bfinance\b",
        r"\bfinancial management\b",
        r"\binvestment management\b",
    ),
    "business": (
        r"\bbusiness management\b",
        r"\bbusiness administration\b",
        r"\bmanagement studies\b",
    ),
    "human_resources": (
        r"\bhuman resources\b",
        r"\bHR management\b",
    ),
    "marketing": (
        r"\bmarketing\b",
        r"\badvertising\b",
        r"\bpublic relations\b",
    ),
    "education": (
        r"\beducation\b",
        r"\bteaching\b",
        r"\bpedagogy\b",
    ),
}

QUALIFICATION_LEVELS = {
    "doctorate": (
        5,
        (r"\bdoctorate\b", r"\bdoctoral\b", r"\bPhD\b", r"\bdoctor\s+of\b"),
    ),
    "masters": (
        4,
        (r"\bmaster'?s\b", r"\bmaster\s+of\b", r"\bMSc\b", r"\bMBA\b"),
    ),
    "bachelor": (
        3,
        (
            r"\bbachelor'?s\b",
            r"\bbachelor\s+of\b",
            r"\bBSc\b",
            r"\bBCom\b",
            r"\bBEng\b",
            r"\bBTech\b",
            r"\bhonours\b",
        ),
    ),
    "diploma": (
        2,
        (
            r"\bdiploma\b",
            r"\bNDip\b",
            r"\bnational diploma\b",
        ),
    ),
    "certificate": (
        1,
        (
            r"\bcertificate\b",
            r"\bhigher certificate\b",
        ),
    ),
}

EXPERIENCE_CONCEPTS = {
    "software_development": (
        r"\bsoftware development\b",
        r"\bsoftware developer\b",
        r"\bapplication development\b",
        r"\bapplication developer\b",
        r"\bprogramming\b",
        r"\bprogrammer\b",
        r"\bcoding\b",
    ),
    "web_development": (
        r"\bweb development\b",
        r"\bweb developer\b",
        r"\bfrontend\b",
        r"\bfront-end\b",
        r"\bbackend\b",
        r"\bback-end\b",
        r"\bfull.stack\b",
    ),
    "database": (
        r"\bdatabase administration\b",
        r"\bdatabase administrator\b",
        r"\bdatabase development\b",
        r"\bdatabase management\b",
        r"\bSQL queries\b",
        r"\bSQL development\b",
    ),
    "software_testing": (
        r"\bsoftware testing\b",
        r"\bquality assurance\b",
        r"\bQA tester\b",
        r"\btest automation\b",
        r"\bsoftware tester\b",
    ),
    "technical_support": (
        r"\btechnical support\b",
        r"\bIT support\b",
        r"\bhelpdesk\b",
        r"\bservice desk\b",
        r"\btroubleshooting\b",
    ),
    "networking": (
        r"\bnetwork administration\b",
        r"\bnetwork engineer\b",
        r"\bnetwork support\b",
        r"\bcomputer networks?\b",
    ),
    "data_analysis": (
        r"\bdata analysis\b",
        r"\bdata analyst\b",
        r"\bdata analytics\b",
        r"\bbusiness intelligence\b",
    ),
    "project_management": (
        r"\bproject management\b",
        r"\bproject manager\b",
        r"\bproject coordination\b",
    ),
}

RELATED_EXPERIENCE = {
    "software_development": {
        "web_development": 0.5,
    },
    "web_development": {
        "software_development": 0.5,
    },
}


def _normalise(value: str) -> str:
    normalised = re.sub(r"\s+", " ", value.lower()).strip()
    return SKILL_ALIASES.get(normalised, normalised)


def _find_domains(value: str) -> set[str]:
    text = value.lower()
    return {
        domain
        for domain, patterns in QUALIFICATION_DOMAINS.items()
        if any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)
    }


def _find_qualification_level(value: str) -> tuple[str | None, int | None]:
    for name, (level, patterns) in QUALIFICATION_LEVELS.items():
        if any(re.search(pattern, value, re.IGNORECASE) for pattern in patterns):
            return name, level
    return None, None


def _qualification_evidence(requirement: str, cv_section: str) -> dict[str, Any]:
    required_domains = _find_domains(requirement)
    required_name, required_level = _find_qualification_level(requirement)

    if not required_domains:
        return {
            "score": 0,
            "matched_terms": [],
            "missing_terms": ["recognised subject area"],
        }

    entries = [
        entry.strip() for entry in re.split(r"[\n;|]+", cv_section) if entry.strip()
    ]

    candidates = []

    for entry in entries:
        matched_domains = required_domains.intersection(_find_domains(entry))

        if not matched_domains:
            continue

        cv_name, cv_level = _find_qualification_level(entry)
        matched_terms = [
            f"subject area: {domain}" for domain in sorted(matched_domains)
        ]
        missing_terms = []

        if required_level is None:
            score = 100
        elif cv_level is None:
            score = 70
            missing_terms.append(f"qualification level: {required_name}")
        elif cv_level >= required_level:
            score = 100
            matched_terms.append(f"qualification level: {cv_name}")
        else:
            score = 60
            matched_terms.append(f"related qualification level: {cv_name}")
            missing_terms.append(f"higher level required: {required_name}")

        candidates.append(
            {
                "score": score,
                "matched_terms": matched_terms,
                "missing_terms": missing_terms,
            }
        )

    if not candidates:
        return {
            "score": 0,
            "matched_terms": [],
            "missing_terms": [
                f"subject area: {domain}" for domain in sorted(required_domains)
            ],
        }

    return max(candidates, key=lambda candidate: candidate["score"])


def _find_experience_concepts(value: str) -> set[str]:
    return {
        concept
        for concept, patterns in EXPERIENCE_CONCEPTS.items()
        if any(re.search(pattern, value, re.IGNORECASE) for pattern in patterns)
    }


def _experience_evidence(requirement: str, cv_section: str) -> dict[str, Any]:
    required = _find_experience_concepts(requirement)
    available = _find_experience_concepts(cv_section)

    if not required:
        return {
            "score": 0,
            "matched_terms": [],
            "missing_terms": ["specific relevant experience not recognised"],
        }

    points = 0.0
    matched_terms = []
    missing_terms = []

    for concept in sorted(required):
        if concept in available:
            points += 1
            matched_terms.append(concept.replace("_", " "))
            continue

        related_score = max(
            (
                RELATED_EXPERIENCE.get(concept, {}).get(cv_concept, 0)
                for cv_concept in available
            ),
            default=0,
        )

        if related_score:
            points += related_score
            matched_terms.append(f"{concept.replace('_', ' ')} (related evidence)")
        else:
            missing_terms.append(concept.replace("_", " "))

    return {
        "score": round(points / len(required) * 100),
        "matched_terms": matched_terms,
        "missing_terms": missing_terms,
    }


def calculate_job_match(
    job: Any,
    cv_analysis: dict[str, Any],
) -> dict[str, Any]:
    cv_skills = {
        _normalise(skill)
        for skill in cv_analysis.get("skills", [])
        if isinstance(skill, str) and skill.strip()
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
        round(len(matched_skills) / len(required_skills) * 100)
        if required_skills
        else None
    )

    qualification_result = (
        _qualification_evidence(
            job.qualification_requirements,
            cv_analysis.get("education", ""),
        )
        if job.qualification_requirements
        else {"score": None, "matched_terms": [], "missing_terms": []}
    )

    experience_result = (
        _experience_evidence(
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

    overall_score = (
        round(
            sum(
                score * WEIGHTS[name]
                for name, score in components.items()
                if score is not None
            )
            / available_weight
        )
        if available_weight
        else 0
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
            "Qualification comparison uses recognised subject areas "
            "and qualification-level evidence in the CV education section. "
            "It does not verify certificates, accreditation or formal equivalence."
        )

    if experience_result["score"] is not None:
        explanation.append(
            "Experience comparison uses recognised role and work-domain "
            "evidence in the CV experience section. It does not independently verify "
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
