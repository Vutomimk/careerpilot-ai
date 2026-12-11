import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader

SKILL_KEYWORDS = [
    "python",
    "java",
    "javascript",
    "typescript",
    "c#",
    "c++",
    "php",
    "sql",
    "html",
    "css",
    "react",
    "angular",
    "vue",
    "fastapi",
    "django",
    "flask",
    "node.js",
    "excel",
    "power bi",
    "tableau",
    "project management",
    "communication",
    "leadership",
    "problem solving",
    "teamwork",
    "data analysis",
    "machine learning",
    "artificial intelligence",
    "git",
    "docker",
    "postgresql",
    "mysql",
]

SECTION_ALIASES = {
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


def analyse_cv(text: str) -> dict:
    email_match = re.search(
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        text,
        re.IGNORECASE,
    )
    phone_match = re.search(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        text,
    )

    lower_text = text.lower()

    skills = [
        skill
        for skill in SKILL_KEYWORDS
        if re.search(
            rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9])",
            lower_text,
        )
    ]

    return {
        "contact": {
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0).strip() if phone_match else None,
        },
        "skills": skills,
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
