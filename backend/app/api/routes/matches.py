from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.cv_document import CVDocument
from app.models.job import Job, JobMatch
from app.models.user import User
from app.schemas.job import JobMatchCreate, JobMatchRead
from app.services.job_matching import calculate_job_match

router = APIRouter(prefix="/api/v1/matches", tags=["Job Matches"])


@router.post(
    "",
    response_model=JobMatchRead,
    status_code=status.HTTP_200_OK,
)
def create_or_update_match(
    data: JobMatchCreate,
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

    cv = (
        db.query(CVDocument)
        .filter(
            CVDocument.id == data.cv_document_id,
            CVDocument.user_id == current_user.id,
        )
        .first()
    )

    if cv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found.",
        )

    result = calculate_job_match(job, cv.analysis)

    match = (
        db.query(JobMatch)
        .filter(
            JobMatch.user_id == current_user.id,
            JobMatch.job_id == job.id,
            JobMatch.cv_document_id == cv.id,
        )
        .first()
    )

    if match is None:
        match = JobMatch(
            user_id=current_user.id,
            job_id=job.id,
            cv_document_id=cv.id,
            **result,
        )
        db.add(match)
    else:
        for field, value in result.items():
            setattr(match, field, value)

    db.commit()
    db.refresh(match)

    return match


@router.get("", response_model=list[JobMatchRead])
def list_my_matches(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .all()
    )


@router.get("/{match_id}", response_model=JobMatchRead)
def get_my_match(
    match_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    match = (
        db.query(JobMatch)
        .filter(
            JobMatch.id == match_id,
            JobMatch.user_id == current_user.id,
        )
        .first()
    )

    if match is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found.",
        )

    return match
