from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.application import Application
from app.models.job import Job
from app.models.user import User
from app.schemas.job import JobRead
from app.schemas.job_discovery import (
    JobDiscoverySearch,
    JobDiscoverySearchRead,
)
from app.services.job_discovery import (
    DEMO_LISTING_NOTE,
    DEMO_PROVIDER_NAME,
    get_demo_job,
    get_job_source,
)

router = APIRouter(
    prefix="/api/v1/job-discovery",
    tags=["Job Discovery"],
)


@router.post("/search", response_model=JobDiscoverySearchRead)
def search_discovered_jobs(
    request: JobDiscoverySearch,
    current_user: User = Depends(get_current_user),
):
    _ = current_user
    provider = get_job_source()

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Job discovery is disabled or no approved vacancy provider "
                "is configured."
            ),
        )

    return provider.search(request)


@router.post(
    "/{external_id}/save", response_model=JobRead, status_code=status.HTTP_201_CREATED
)
def save_demo_job(
    external_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if get_job_source() is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Demo job discovery is not enabled.",
        )

    item = get_demo_job(external_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sample vacancy not found.",
        )

    existing = (
        db.query(Job)
        .filter(
            Job.user_id == current_user.id,
            Job.title == item["title"],
            Job.company == item["company"],
        )
        .first()
    )

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This sample vacancy is already in your jobs.",
        )

    job = Job(
        user_id=current_user.id,
        title=item["title"],
        company=item["company"],
        location=item["location"],
        employment_type=item["employment_type"],
        description=f"{item['description']} {DEMO_LISTING_NOTE}",
        required_skills=item["required_skills"],
        qualification_requirements=item["qualification_requirements"],
        experience_requirements=item["experience_requirements"],
        currency="ZAR",
    )

    db.add(job)
    db.flush()

    application = Application(
        user_id=current_user.id,
        job_id=job.id,
        status="Saved",
        source=DEMO_PROVIDER_NAME,
        job_url=None,
        notes=DEMO_LISTING_NOTE,
    )

    db.add(application)
    db.commit()
    db.refresh(job)

    return job
