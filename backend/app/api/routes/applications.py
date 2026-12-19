from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.application import Application
from app.models.job import Job
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationStatus,
    ApplicationSummary,
    ApplicationUpdate,
)

router = APIRouter(
    prefix="/api/v1/applications",
    tags=["Applications"],
)


def get_owned_application(
    application_id: UUID,
    user_id: UUID,
    db: Session,
) -> Application:
    application = (
        db.query(Application)
        .filter(
            Application.id == application_id,
            Application.user_id == user_id,
        )
        .first()
    )

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found.",
        )

    return application


@router.post(
    "",
    response_model=ApplicationRead,
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(Job)
        .filter(
            Job.id == data.job_id,
            Job.user_id == current_user.id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    existing = (
        db.query(Application)
        .filter(
            Application.user_id == current_user.id,
            Application.job_id == data.job_id,
        )
        .first()
    )

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An application for this job already exists.",
        )

    application = Application(
        user_id=current_user.id,
        **data.model_dump(),
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    return application


@router.get("/summary", response_model=ApplicationSummary)
def get_application_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    applications = (
        db.query(Application).filter(Application.user_id == current_user.id).all()
    )

    counts: dict[str, int] = {
        "Saved": 0,
        "Applied": 0,
        "Interview": 0,
        "Assessment": 0,
        "Offer": 0,
        "Rejected": 0,
        "Withdrawn": 0,
    }

    for application in applications:
        counts[application.status] = counts.get(application.status, 0) + 1

    return ApplicationSummary(
        total=len(applications),
        by_status=counts,
    )


@router.get("", response_model=list[ApplicationRead])
def list_applications(
    application_status: Annotated[
        ApplicationStatus | None,
        Query(alias="status"),
    ] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Application).filter(Application.user_id == current_user.id)

    if application_status is not None:
        query = query.filter(Application.status == application_status)

    return query.order_by(Application.updated_at.desc()).all()


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(
    application_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_owned_application(application_id, current_user.id, db)


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: UUID,
    data: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = get_owned_application(
        application_id,
        current_user.id,
        db,
    )

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Provide at least one field to update.",
        )

    if "status" in updates and updates["status"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Application status cannot be null.",
        )

    for field, value in updates.items():
        setattr(application, field, value)

    db.commit()
    db.refresh(application)

    return application


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_application(
    application_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = get_owned_application(
        application_id,
        current_user.id,
        db,
    )

    db.delete(application)
    db.commit()
