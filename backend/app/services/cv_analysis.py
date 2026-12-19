import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader

SKILL_KEYWORDS = [
    "python",
    "fastapi",
    "javascript",
    "typescript",
    "c#",
    "c++",
    "c/c++",
    "php",
    "sql",
    "html",
    "css",
    "react",
    "lucide react",
    "react router",
    "tailwind css",
    "vite",
    "axios",
    "recharts",
    "sheetjs",
    "hooks",
    "state management",
    "responsive design",
    "node.js",
    "npm",
    "asp.net core identity",
    "asp.net core web api",
    "asp.net core",
    "asp.net",
    ".net",
    ".net cli",
    "rest api",
    "api design",
    "dependency injection",
    "middleware",
    "error handling",
    "entity framework core",
    "entity framework",
    "linq",
    "sql server",
    "azure sql",
    "mysql",
    "firebase",
    "database migrations",
    "migrations",
    "entity relationships",
    "sqlite",
    "sqlite integration testing",
    "jwt",
    "role-based access control",
    "cors",
    "xunit",
    "functional testing",
    "testing",
    "postman",
    "swagger",
    "openapi",
    "browser developer tools",
    "azure static web apps",
    "azure app service",
    "app service",
    "cpanel",
    "azure",
    "git",
    "github",
    "github actions",
    "ci/cd",
    "application monitoring",
    "vs code",
    "visual studio",
    "powershell",
    "excel",
    "power bi",
    "tableau",
    "debugging",
    "problem solving",
    "communication",
    "leadership",
    "teamwork",
    "project management",
    "data analysis",
    "machine learning",
    "artificial intelligence",
    "robotics",
    "electronics",
    "embedded systems",
    "network administration",
]

SECTION_ALIASES = {
    "contact": [
        "contact",
        "contact details",
        "personal details",
        "personal information",
    ],
    "education": [
        "education",
        "academic qualifications",
        "qualifications",
        "academic background",
    ],
    "experience": [
        "work experience",
        "professional experience",
        "employment history",
        "career history",
        "experience",
    ],
    "skills": [
        "technical skills",
        "skills",
        "key skills",
        "competencies",
    ],
    "other": [
        "projects",
        "certifications",
        "certificates",
        "references",
        "professional summary",
        "profile",
        "career objective",
        "objective",
    ],
}


def extract_pdf_text(file_path: str | Path) -> str:
    reader = PdfReader(str(file_path))

    if reader.is_encrypted:
        raise ValueError("Password-protected PDF files are not supported.")

    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def extract_docx_text(file_path: str | Path) -> str:
    document = Document(str(file_path))

    paragraphs = [
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    table_text = []

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                table_text.append(" | ".join(cells))

    return "\n".join(paragraphs + table_text).strip()


def extract_cv_text(file_path: str | Path, file_type: str) -> str:
    if file_type.lower() == "pdf":
        text = extract_pdf_text(file_path)
    elif file_type.lower() == "docx":
        text = extract_docx_text(file_path)
    else:
        raise ValueError("Unsupported CV file type.")

    if not text.strip():
        raise ValueError(
            "No readable text was found. The CV may be scanned or image-based."
        )

    return text


def extract_section(text: str, aliases: list[str]) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    all_headings = {
        alias.lower() for names in SECTION_ALIASES.values() for alias in names
    }
    selected_headings = {alias.lower() for alias in aliases}

    result = []
    collecting = False

    for line in lines:
        normalized = line.lower().strip()
        matched_heading = next(
            (
                heading
                for heading in all_headings
                if normalized == heading or normalized.startswith(f"{heading}:")
            ),
            None,
        )

        if matched_heading:
            if matched_heading in selected_headings:
                collecting = True
                if ":" in line:
                    remainder = line.split(":", 1)[1].strip()
                    if remainder:
                        result.append(remainder)
                continue

            if collecting:
                break
        elif collecting:
            result.append(line)

    return "\n".join(result)


def find_email(text: str) -> str | None:
    match = re.search(
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        text,
        re.IGNORECASE,
    )
    return match.group(0) if match else None


def find_south_african_phone(text: str) -> str | None:
    # Accept local 10-digit numbers or international +27 numbers.
    # Only whitespace, brackets and hyphens may separate digits.
    pattern = re.compile(r"(?<!\d)(?:\+27|0)(?:[ \t()-]*\d){9}(?!\d)")

    for match in pattern.finditer(text):
        candidate = match.group(0).strip()
        digits = re.sub(r"\D", "", candidate)

        if candidate.startswith("+27"):
            valid = len(digits) == 11 and digits.startswith("27")
        else:
            valid = len(digits) == 10 and digits.startswith("0")

        if valid:
            return candidate

    return None


def extract_skills(text: str) -> list[str]:
    """Extract distinct skills, preferring specific keywords over overlaps."""
    skills_section = extract_section(text, SECTION_ALIASES["skills"])
    source_text = skills_section if skills_section else text

    # Preserve hyphens when PDF line wrapping splits a hyphenated term.
    source_text = re.sub(
        r"-[ \t]*\r?\n[ \t]*",
        "-",
        source_text,
    )

    keywords = [skill for skill in SKILL_KEYWORDS if skill != "testing"]

    if "rest api design" not in keywords:
        keywords.append("rest api design")

    matches = []

    for skill in keywords:
        pattern = rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9])"
        match = re.search(pattern, source_text, re.IGNORECASE)

        if match:
            matches.append((match.start(), match.end(), skill))

    # Prefer the longest matching term when keywords overlap.
    matches.sort(key=lambda item: (item[0], -(item[1] - item[0])))

    accepted = []
    occupied_until = -1

    for match_start, match_end, skill in matches:
        if match_start < occupied_until:
            continue

        accepted.append((match_start, skill))
        occupied_until = match_end

    accepted.sort(key=lambda item: item[0])

    return list(dict.fromkeys(skill for _, skill in accepted))


def analyse_cv(text: str) -> dict:
    contact_text = extract_section(text, SECTION_ALIASES["contact"])

    # Prefer details in a dedicated contact section. Fall back to the
    # complete document when the CV has no recognisable contact heading.
    preferred_text = contact_text if contact_text else text

    email = find_email(preferred_text) or find_email(text)
    phone = find_south_african_phone(preferred_text) or find_south_african_phone(text)

    return {
        "contact": {
            "email": email,
            "phone": phone,
        },
        "skills": extract_skills(text),
        "education": extract_section(
            text,
            SECTION_ALIASES["education"],
        ),
        "experience": extract_section(
            text,
            SECTION_ALIASES["experience"],
        ),
        "word_count": len(text.split()),
    }
