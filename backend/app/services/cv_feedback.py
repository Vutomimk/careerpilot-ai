import html
import re
import unicodedata

SECTION_HEADINGS = {
    "profile": {
        "professional profile",
        "professional summary",
        "profile",
        "summary",
        "career objective",
        "professional objective",
    },
    "education": {
        "education",
        "academic qualifications",
        "qualifications",
        "educational background",
    },
    "skills": {
        "technical skills",
        "skills",
        "key skills",
        "core competencies",
        "competencies",
    },
    "projects": {
        "projects",
        "key projects",
        "personal projects",
        "professional projects",
    },
    "experience": {
        "professional experience",
        "work experience",
        "employment history",
        "career history",
        "experience",
    },
}

SECTION_CREATION_PATTERNS = {
    "profile": re.compile(
        r"\b(?:add|create|include|insert|write|provide)\s+"
        r"(?:a|an|the)?\s*(?:new\s+)?"
        r"(?:professional\s+)?(?:profile|summary|career objective)"
        r"(?:\s+section)?\b",
        re.IGNORECASE,
    ),
    "education": re.compile(
        r"\b(?:add|create|include|insert)\s+"
        r"(?:an?|the)?\s*(?:new\s+)?"
        r"(?:education|academic qualifications|qualifications)"
        r"\s+section\b",
        re.IGNORECASE,
    ),
    "skills": re.compile(
        r"\b(?:add|create|include|insert)\s+"
        r"(?:a|the)?\s*(?:new\s+)?"
        r"(?:technical\s+)?skills\s+section\b",
        re.IGNORECASE,
    ),
    "projects": re.compile(
        r"\b(?:add|create|include|insert)\s+"
        r"(?:a|the)?\s*(?:new\s+)?projects?\s+section\b",
        re.IGNORECASE,
    ),
    "experience": re.compile(
        r"\b(?:add|create|include|insert)\s+"
        r"(?:a|the)?\s*(?:new\s+)?"
        r"(?:professional\s+|work\s+)?experience\s+section\b",
        re.IGNORECASE,
    ),
}

GENERIC_ADVICE_PATTERNS = (
    re.compile(
        r"\b(?:linkedin|social media|online presence)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:add|include|provide|write)\b.{0,100}"
        r"\bcompany descriptions?\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:more detailed|more detail|additional details)\b"
        r".{0,100}\b(?:education|qualifications)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:add|write|replace|create)\b.{0,100}"
        r"\b(?:professional profile|professional summary|summary)\b"
        r".{0,100}\b(?:rather than|instead of|generic)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:for example|such as|e\.g\.)\b.{0,100}\b\d+\s*%",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:add|adding|include|provide|consider adding|suggest adding)\b"
        r".{0,160}\b(?:specific\s+)?metrics?\b"
        r".{0,180}\b(?:such as|for example|e\.g\.|number of|percentage of)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bpercentage of (?:time|work|tasks|effort)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:add|adding|include|specify|provide|list|consider adding)\b"
        r".{0,120}\b(?:specific\s+)?"
        r"(?:technology|software|framework|library)?\s*versions?\b",
        re.IGNORECASE,
    ),
)

MOJIBAKE_PATTERNS = (
    re.compile(r"\u00c3.|\u00c2.|\u00e2\u20ac[\u2122\u0153\u017e]|\u00f0\u0178"),
    re.compile(r"\ufffd"),
    re.compile(r"\?{4,}"),
)


def _normalise_heading(line: str) -> str:
    line = line.strip().lower()
    line = re.sub(r"^[#*\-\u2022\s\d.]+", "", line)
    return line.rstrip(":").strip()


def _existing_sections(cv_text: str) -> set[str]:
    headings = {
        heading: section
        for section, aliases in SECTION_HEADINGS.items()
        for heading in aliases
    }

    found = set()

    for line in cv_text.splitlines():
        normalised = _normalise_heading(line)
        if normalised in headings:
            found.add(headings[normalised])

    return found


def _is_corrupted(text: str) -> bool:
    if any(pattern.search(text) for pattern in MOJIBAKE_PATTERNS):
        return True

    # Detect common UTF-8 decoding damage, including corrupted
    # multilingual text made up mostly of Latin extended characters.
    suspicious_codes = (
        0x00E7,
        0x00E4,
        0x00E3,
        0x00E8,
        0x00E5,
        0x00A7,
        0x00AD,
    )
    suspicious_count = sum(text.count(chr(code)) for code in suspicious_codes)

    if suspicious_count >= 4 and suspicious_count / max(len(text), 1) > 0.05:
        return True

    letters = [
        character
        for character in text
        if unicodedata.category(character).startswith("L")
    ]

    if not letters:
        return False

    non_latin = [
        character
        for character in letters
        if "LATIN" not in unicodedata.name(character, "")
    ]

    return len(non_latin) >= 3 and len(non_latin) / len(letters) > 0.2


def _clean_item(item: str) -> str:
    item = html.unescape(item).strip()

    # Remove bold-wrapped bullet prefixes and encoding placeholders.
    item = re.sub(
        r"^\s*\*\*\s*[\u2022\u25aa\u25cf?]\s*\*\*\s*",
        "",
        item,
    )

    # Remove ordinary bullet prefixes. Asterisk is deliberately excluded
    # because it is also used for Markdown bold and italic formatting.
    item = re.sub(
        r"^\s*[\u2022\u25aa\u25cf]\s*",
        "",
        item,
    )

    # Remove Markdown bold and italic markers.
    item = re.sub(r"\*\*(.*?)\*\*", r"\1", item)
    item = re.sub(
        r"(?<!\w)\*(?!\s)([^*]+?)\*(?!\w)",
        r"\1",
        item,
    )

    return item.strip()


def _is_generic_advice(item: str) -> bool:
    if any(pattern.search(item) for pattern in GENERIC_ADVICE_PATTERNS):
        return True

    profile_replacement = (
        r"(?=.*\b(?:add|adding|replace|create)\b)"
        r"(?=.*\b(?:summary|professional profile)\b)"
        r"(?=.*\b(?:rather than|instead of|generic)\b)"
    )
    return bool(re.search(profile_replacement, item, re.IGNORECASE | re.DOTALL))


def _recommends_existing_project_link(item: str, cv_text: str) -> bool:
    """Reject requests for links when the CV already contains project URLs."""
    has_existing_link = bool(
        re.search(
            r"https?://|www\.|github\.com|gitlab\.com",
            cv_text,
            re.IGNORECASE,
        )
    )

    recommends_link = bool(
        re.search(
            r"\b(?:add|adding|include|provide|insert|attach|share)\b"
            r".{0,160}\b(?:link|url)\b",
            item,
            re.IGNORECASE | re.DOTALL,
        )
    )

    return has_existing_link and recommends_link


def _recommends_relisting_project_technologies(item: str, cv_text: str) -> bool:
    """Reject technology advice when a named project already documents its stack."""
    advice = re.search(
        r"\b(?:clarify|specify|list|add|include|mention|provide)\b"
        r".{0,120}\b(?:technologies|technology|tech stack|frameworks|"
        r"programming languages|tools)\b",
        item,
        re.IGNORECASE | re.DOTALL,
    )
    if not advice:
        return False

    project_match = re.search(
        r"\b(?:in|for|within)\s+(?:the\s+)?"
        r"(?P<name>[A-Za-z][A-Za-z0-9&'?(). -]{2,80}?)"
        r"(?:\s+project)?[.!?]?$",
        item.strip(),
        re.IGNORECASE,
    )
    if not project_match:
        return False

    project_name = project_match.group("name").strip(" .,-")
    if not 2 <= len(project_name.split()) <= 8:
        return False

    technology_pattern = (
        r"\b(?:python|java|javascript|typescript|c#|c\+\+|php|ruby|go|"
        r"react|angular|vue|\.net|asp\.net|django|flask|fastapi|"
        r"spring|laravel|node\.?js|sql|mysql|postgres(?:ql)?|mongodb|"
        r"sqlite|rest\s+api|graphql|jwt|oauth|authentication|"
        r"authori[sz]ation|docker|kubernetes|aws|azure|google cloud|"
        r"html|css|tailwind|bootstrap|git|github|jenkins|pytest|jest)\b"
    )

    for match in re.finditer(re.escape(project_name), cv_text, re.IGNORECASE):
        nearby = cv_text[match.start() : match.start() + 700]
        technologies = re.findall(technology_pattern, nearby, re.IGNORECASE)
        if len(set(term.lower() for term in technologies)) >= 2:
            return True

    return False


def _repeats_existing_profile_summary(item: str, cv_text: str) -> bool:
    """Reject advice to add a summary when a profile already exists."""
    has_profile = "profile" in _existing_sections(cv_text)
    asks_for_summary = bool(
        re.search(
            r"\b(?:add|adding|include|including|provide|providing|write|writing)\b"
            r".{0,180}\b(?:summary|professional profile|profile section)\b",
            item,
            re.IGNORECASE | re.DOTALL,
        )
    )
    return has_profile and asks_for_summary


def _has_categorised_skills(cv_text: str) -> bool:
    """Check whether the CV already has multiple labelled skill groups."""
    category_pattern = re.compile(
        r"^\s*(?:languages?|frontend|front-end|backend|back-end|"
        r"data|databases?|security|testing(?:\s*(?:&|and)\s*api tools?)?|"
        r"cloud(?:\s*(?:&|and)\s*devops?)?|tools|frameworks?)\s*:",
        re.IGNORECASE | re.MULTILINE,
    )
    return len(category_pattern.findall(cv_text)) >= 2


def _recommends_regrouping_existing_skills(item: str, cv_text: str) -> bool:
    asks_to_group = bool(
        re.search(
            r"\b(?:group|grouping|organise|organize|categorise|categorize|"
            r"reorganise|reorganize)\b.{0,120}\b(?:skills|similar skills)\b"
            r"|\b(?:skills|similar skills)\b.{0,120}\b"
            r"(?:group|grouping|organise|organize|categorise|categorize)\b",
            item,
            re.IGNORECASE | re.DOTALL,
        )
    )
    return (
        "skills" in _existing_sections(cv_text)
        and _has_categorised_skills(cv_text)
        and asks_to_group
    )


def _recommends_describing_existing_pgce(item: str, cv_text: str) -> bool:
    """Reject course-context advice when qualification details are documented."""
    asks_for_context = bool(
        re.search(
            r"\b(?:add|adding|include|including|provide|providing|write|writing)\b"
            r".{0,180}\b(?:brief\s+)?(?:description|details|context)\b"
            r".{0,180}\b(?:qualification|degree|diploma|certificate|course|programme|program)\b"
            r"|\b(?:qualification|degree|diploma|certificate|course|programme|program)\b"
            r".{0,180}\b(?:brief\s+)?(?:description|details|context)\b",
            item,
            re.IGNORECASE | re.DOTALL,
        )
    )
    if not asks_for_context:
        return False

    qualification = re.compile(
        r"\b(?:pgce|degree|diploma|certificate|qualification|bachelor(?:'s)?|"
        r"master(?:'s)?|doctorate|national diploma|higher certificate|postgraduate)\b",
        re.IGNORECASE,
    )
    institution = re.compile(
        r"\b(?:university|college|institute|polytechnic|technikon|unisa)\b",
        re.IGNORECASE,
    )
    course_detail = re.compile(
        r"\b(?:speciali[sz]ation|major|minor|concentration|subject area|"
        r"study area|focus area|stream)\b|&|\([^)]{2,}\)",
        re.IGNORECASE,
    )

    lines = cv_text.splitlines()
    for index, line in enumerate(lines):
        if not qualification.search(line):
            continue
        context = "\n".join(lines[max(0, index - 1) : index + 4])
        if institution.search(context) and course_detail.search(context):
            return True

    return False


def _recommends_adding_existing_graduation_date(
    item: str,
    cv_text: str,
) -> bool:
    """Reject requests for a qualification date already stated in the CV."""
    asks_for_date = bool(
        re.search(
            r"\b(?:expected\s+)?(?:graduation|completion)\s+date\b",
            item,
            re.IGNORECASE,
        )
    )
    if not asks_for_date:
        return False

    qualification = re.compile(
        r"\b(?:pgce|degree|diploma|certificate|qualification|bachelor(?:'s)?|"
        r"master(?:'s)?|doctorate|national diploma|higher certificate|postgraduate)\b",
        re.IGNORECASE,
    )
    date_pattern = re.compile(r"\b20\d{2}(?:\s*[-???]\s*20\d{2})?\b")

    for match in qualification.finditer(cv_text):
        nearby = cv_text[max(0, match.start() - 240) : match.end() + 240]
        if date_pattern.search(nearby):
            return True

    return False


def _recommends_unnecessary_soft_skills_section(
    item: str,
    cv_text: str,
) -> bool:
    """Reject generic soft-skills section advice when experience demonstrates them."""
    asks_for_section = bool(
        re.search(
            r"\b(?:add|adding|include|including|create|creating)\b"
            r".{0,120}\b(?:section|heading)\b.{0,60}"
            r"\b(?:soft\s+skills|interpersonal\s+skills)\b"
            r"|\b(?:soft\s+skills|interpersonal\s+skills)\b"
            r".{0,60}\b(?:section|heading)\b",
            item,
            re.IGNORECASE | re.DOTALL,
        )
    )

    teaching_evidence = bool(
        re.search(
            r"\b(?:tutor(?:ed|ing)?|teach(?:es|ing)?|"
            r"facilitat(?:e|ed|ing)|mentor(?:ed|ing)?)\b",
            cv_text,
            re.IGNORECASE,
        )
    )

    leadership_evidence = bool(
        re.search(
            r"\b(?:supervis(?:e|ed|ing)|led|managed)\b"
            r".{0,60}\b(?:team|people|staff|project|projects)\b"
            r"|\b(?:team\s+leader|leadership)\b",
            cv_text,
            re.IGNORECASE,
        )
    )

    return asks_for_section and teaching_evidence and leadership_evidence


def sanitize_cv_feedback(
    analysis: dict,
    cv_text: str,
) -> dict:
    """Remove unsupported, repetitive and corrupted AI feedback."""
    existing = _existing_sections(cv_text)
    cleaned = dict(analysis)

    for field in ("strengths", "weaknesses", "improvement_suggestions"):
        items = cleaned.get(field, [])

        if not isinstance(items, list):
            continue

        valid_items = []

        for item in items:
            if not isinstance(item, str):
                continue

            item = _clean_item(item)

            if not item or _is_corrupted(item):
                continue

            recommends_existing_section = any(
                section in existing and pattern.search(item)
                for section, pattern in SECTION_CREATION_PATTERNS.items()
            )

            if recommends_existing_section:
                continue

            if _is_generic_advice(item):
                continue

            if _repeats_existing_profile_summary(item, cv_text):
                continue

            if _recommends_regrouping_existing_skills(item, cv_text):
                continue

            if _recommends_describing_existing_pgce(item, cv_text):
                continue

            if _recommends_adding_existing_graduation_date(item, cv_text):
                continue

            if _recommends_unnecessary_soft_skills_section(item, cv_text):
                continue

            if _recommends_existing_project_link(item, cv_text):
                continue

            if _recommends_relisting_project_technologies(item, cv_text):
                continue

            valid_items.append(item)

        cleaned[field] = valid_items

    return cleaned
