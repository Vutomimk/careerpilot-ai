import re

from app.services.cv_analysis import extract_skills

ACHIEVEMENT_VERBS = re.compile(
    r"\b(built|developed|implemented|deployed|created|designed|"
    r"integrated|configured|automated|migrated|delivered|tested)\b",
    re.IGNORECASE,
)

TECHNICAL_OUTCOMES = re.compile(
    r"\b(application|system|api|website|platform|database|"
    r"dashboard|software|solution|project|service|workflow|"
    r"feature|integration|report|portal)\b",
    re.IGNORECASE,
)

# Only explicit learning, study or training language qualifies.
PROGRESS_TERMS = re.compile(
    r"\b(currently learning|currently studying|actively studying|"
    r"studying towards|studying toward|in progress|"
    r"working towards|working toward|pursuing|"
    r"training in|undergoing training|enrolled in)\b",
    re.IGNORECASE,
)

RESPONSIBILITY_TERMS = re.compile(
    r"\b(responsible for|duties include|maintain|maintaining|"
    r"support|supporting|assist|assisting|manage|managing|"
    r"design|designing|test|testing|debug|debugging|"
    r"optimise|optimising|optimize|optimizing|"
    r"configure|configuring|facilitate|facilitating)\b",
    re.IGNORECASE,
)

CONTRIBUTION_TERMS = re.compile(
    r"\b(contributed|collaborated|worked with|participated|"
    r"team contribution|team project|part of a team)\b",
    re.IGNORECASE,
)

BULLET_PREFIX = re.compile(r"^[\s\u2022\u25cf\u25aa\u25e6\u2013\u2014\-?]+")

CAPABILITY_GAPS = [
    (
        "Containerisation with Docker",
        r"\b(docker|containeri[sz]ation|containers)\b",
    ),
    (
        "Automated integration or end-to-end testing",
        r"\b(integration tests?|end.to.end tests?|e2e tests?|playwright|cypress)\b",
    ),
    (
        "CI/CD pipeline implementation",
        r"\b(ci/cd|continuous integration|continuous deployment|"
        r"github actions|azure pipelines)\b",
    ),
    (
        "Application logging and monitoring",
        r"\b(structured logging|application monitoring|opentelemetry|"
        r"application insights|prometheus|grafana)\b",
    ),
    (
        "Security testing",
        r"\b(security testing|penetration testing|owasp|"
        r"dependency scanning|sast|dast)\b",
    ),
    (
        "Architecture and system design documentation",
        r"\b(system design|software architecture|architecture documentation|"
        r"architecture decision records|adr\b)",
    ),
]


def _normalise_lines(cv_text: str) -> list[str]:
    """Remove common CV bullet markers and ignore empty lines."""
    normalised = []

    for raw_line in cv_text.splitlines():
        line = BULLET_PREFIX.sub("", raw_line).strip()
        if line:
            normalised.append(line)

    return normalised


def build_career_evidence(cv_text: str) -> dict[str, list[str]]:
    """Extract conservative evidence signals from CV text."""
    lines = _normalise_lines(cv_text)
    lower_text = cv_text.lower()
    demonstrated_skills = extract_skills(cv_text)

    completed = []
    responsibilities = []
    contributions = []
    in_progress = []

    for line in lines:
        if len(line) < 12:
            continue

        lower_line = line.lower()

        if lower_line.startswith(("skills:", "technical skills:", "key skills:")):
            continue

        if PROGRESS_TERMS.search(line):
            in_progress.append(line[:260])
            continue

        if CONTRIBUTION_TERMS.search(line):
            contributions.append(line[:260])
            continue

        if ACHIEVEMENT_VERBS.search(line) and TECHNICAL_OUTCOMES.search(line):
            completed.append(line[:260])
            continue

        if RESPONSIBILITY_TERMS.search(line):
            responsibilities.append(line[:260])

    gaps = [
        label
        for label, pattern in CAPABILITY_GAPS
        if not re.search(pattern, lower_text, re.IGNORECASE)
    ]

    return {
        "demonstrated_skills": list(dict.fromkeys(demonstrated_skills))[:30],
        "completed_achievements": list(dict.fromkeys(completed))[:12],
        "responsibilities": list(dict.fromkeys(responsibilities))[:12],
        "contributions": list(dict.fromkeys(contributions))[:12],
        "skills_in_progress": list(dict.fromkeys(in_progress))[:12],
        "not_evidenced_in_cv": gaps,
    }
