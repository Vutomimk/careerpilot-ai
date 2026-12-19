from datetime import UTC, datetime
from typing import Protocol

from app.core.config import settings
from app.schemas.job_discovery import (
    DiscoveredJob,
    JobDiscoverySearch,
    JobDiscoverySearchRead,
)

DEMO_PROVIDER_NAME = "CareerPilot Sample Catalogue"
DEMO_LISTING_NOTE = (
    "SAMPLE VACANCY - This fictional listing is for demonstration only. "
    "It is not a live job advert."
)

_DEMO_JOBS = [
    {
        "external_id": "demo-python-developer",
        "title": "Junior Python Developer",
        "company": "CareerPilot Demo Technologies",
        "location": "Johannesburg, Gauteng",
        "employment_type": "Permanent",
        "description": "Sample role developing Python applications and REST APIs. "
        "Work with FastAPI, SQL databases, Git and automated testing.",
        "required_skills": ["Python", "FastAPI", "SQL", "Git", "REST APIs"],
        "qualification_requirements": "Diploma or degree in IT or related field.",
        "experience_requirements": "Entry-level; portfolio projects are welcome.",
    },
    {
        "external_id": "demo-frontend-developer",
        "title": "Graduate Frontend Developer",
        "company": "CareerPilot Demo Digital",
        "location": "Cape Town, Western Cape",
        "employment_type": "Graduate Programme",
        "description": "Sample role building responsive web interfaces with "
        "React, TypeScript, HTML, CSS and modern frontend tooling.",
        "required_skills": ["React", "TypeScript", "JavaScript", "HTML", "CSS"],
        "qualification_requirements": "IT diploma or degree, or equivalent skills.",
        "experience_requirements": "Graduate or junior-level experience.",
    },
    {
        "external_id": "demo-dotnet-developer",
        "title": "Junior .NET Software Developer",
        "company": "CareerPilot Demo Systems",
        "location": "Pretoria, Gauteng",
        "employment_type": "Permanent",
        "description": "Sample role maintaining .NET services, building APIs, "
        "working with Entity Framework and writing automated tests.",
        "required_skills": ["C#", ".NET", "SQL Server", "REST APIs", "Git"],
        "qualification_requirements": "Diploma or degree in Computer Science or IT.",
        "experience_requirements": "Junior developer; practical projects preferred.",
    },
    {
        "external_id": "demo-data-analyst",
        "title": "Junior Data Analyst",
        "company": "CareerPilot Demo Analytics",
        "location": "Durban, KwaZulu-Natal",
        "employment_type": "Contract",
        "description": "Sample role preparing datasets, analysing trends and "
        "creating reports using SQL, Excel and Python.",
        "required_skills": ["SQL", "Excel", "Python", "Data Analysis"],
        "qualification_requirements": "Qualification in IT, statistics or business.",
        "experience_requirements": "Entry-level analytical experience.",
    },
    {
        "external_id": "demo-it-support",
        "title": "IT Support Technician",
        "company": "CareerPilot Demo Networks",
        "location": "Polokwane, Limpopo",
        "employment_type": "Permanent",
        "description": "Sample role assisting users with hardware, software, "
        "network connectivity, troubleshooting and technical documentation.",
        "required_skills": ["IT Support", "Networking", "Windows", "Troubleshooting"],
        "qualification_requirements": "IT or Computer Systems diploma or certificate.",
        "experience_requirements": "Junior-level support experience.",
    },
    {
        "external_id": "demo-fullstack-developer",
        "title": "Graduate Full Stack Developer",
        "company": "CareerPilot Demo Software",
        "location": "Johannesburg, Gauteng",
        "employment_type": "Graduate Programme",
        "description": "Sample role contributing to frontend and backend "
        "features using React, Python, APIs, databases and Git.",
        "required_skills": ["React", "Python", "REST APIs", "SQL", "Git"],
        "qualification_requirements": (
            "Diploma or degree in Software Development or IT."
        ),
        "experience_requirements": "Graduate; demonstrable projects preferred.",
    },
    {
        "external_id": "demo-business-analyst",
        "title": "Junior Business Analyst",
        "company": "CareerPilot Demo Consulting",
        "location": "Sandton, Gauteng",
        "employment_type": "Permanent",
        "description": "Sample role documenting requirements, mapping processes, "
        "supporting testing and communicating with technical teams.",
        "required_skills": ["Business Analysis", "Requirements", "SQL", "Testing"],
        "qualification_requirements": "Business, IT or related qualification.",
        "experience_requirements": "Junior-level; analytical skills required.",
    },
    {
        "external_id": "demo-qa-tester",
        "title": "Junior Software Tester",
        "company": "CareerPilot Demo Quality",
        "location": "Remote, South Africa",
        "employment_type": "Remote",
        "description": "Sample role preparing test cases, reporting defects, "
        "checking APIs and supporting software quality processes.",
        "required_skills": ["Software Testing", "API Testing", "Postman", "SQL", "Git"],
        "qualification_requirements": (
            "IT qualification or relevant practical training."
        ),
        "experience_requirements": "Entry-level testing knowledge.",
    },
]

_DEMO_PUBLISHED_AT = datetime(2026, 12, 1, tzinfo=UTC)


class JobSource(Protocol):
    name: str

    def search(self, request: JobDiscoverySearch) -> JobDiscoverySearchRead: ...


class DemoJobSource:
    name = DEMO_PROVIDER_NAME
    page_size = 10

    def search(self, request: JobDiscoverySearch) -> JobDiscoverySearchRead:
        terms = request.query.casefold().split()
        location = (request.location or "").casefold().strip()

        matches = []

        for item in _DEMO_JOBS:
            searchable = " ".join(
                [
                    item["title"],
                    item["company"],
                    item["location"],
                    item["description"],
                    " ".join(item["required_skills"]),
                ]
            ).casefold()

            if not all(term in searchable for term in terms):
                continue

            if location and location != "south africa":
                if location not in item["location"].casefold():
                    continue

            matches.append(item)

        start = (request.page - 1) * self.page_size
        page_items = matches[start : start + self.page_size]

        results = [
            DiscoveredJob(
                external_id=item["external_id"],
                title=item["title"],
                company=item["company"],
                location=item["location"],
                employment_type=item["employment_type"],
                description=f"{item['description']} {DEMO_LISTING_NOTE}",
                source_name=self.name,
                source_url=None,
                apply_url=None,
                published_at=_DEMO_PUBLISHED_AT,
                is_demo=True,
            )
            for item in page_items
        ]

        return JobDiscoverySearchRead(
            provider=self.name,
            results=results,
            page=request.page,
            has_more=start + self.page_size < len(matches),
        )


def get_demo_job(external_id: str) -> dict | None:
    return next(
        (item for item in _DEMO_JOBS if item["external_id"] == external_id),
        None,
    )


def get_job_source() -> JobSource | None:
    """Select demo discovery or a future approved licensed provider."""
    provider = settings.job_source_provider.lower().strip()

    if provider == "demo":
        return DemoJobSource()

    # External adapters will only be enabled after licensing is confirmed.
    return None
