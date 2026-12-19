from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.job import Job, JobMatch
from app.models.user import User
from app.schemas.job import JobCreate, JobRead, JobUpdate

router = APIRouter(prefix="/api/v1/jobs", tags=["Jobs"])


@router.post(
    "",
    response_model=JobRead,
    status_code=status.HTTP_201_CREATED,
)
def create_job(
    data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job_data = data.model_dump()
    job_data["currency"] = job_data["currency"].upper()
    job_data["required_skills"] = list(
        dict.fromkeys(
            skill.strip() for skill in job_data["required_skills"] if skill.strip()
        )
    )

    job = Job(user_id=current_user.id, **job_data)
    db.add(job)
    db.commit()
    db.refresh(job)

    return job


@router.get("", response_model=list[JobRead])
def list_my_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Job)
        .filter(Job.user_id == current_user.id)
        .order_by(Job.created_at.desc())
        .all()
    )


@router.get("/{job_id}", response_model=JobRead)
def get_my_job(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.user_id == current_user.id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    return job


@router.patch("/{job_id}", response_model=JobRead)
def update_my_job(
    job_id: UUID,
    data: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.user_id == current_user.id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    updates = data.model_dump(exclude_unset=True)

    non_nullable_fields = {
        "title",
        "company",
        "description",
        "required_skills",
        "currency",
    }

    if any(
        field in non_nullable_fields and value is None
        for field, value in updates.items()
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Required job fields cannot be set to null.",
        )

    minimum = updates.get("salary_min", job.salary_min)
    maximum = updates.get("salary_max", job.salary_max)

    if minimum is not None and maximum is not None and maximum < minimum:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Maximum salary cannot be below minimum salary.",
        )

    if "required_skills" in updates:
        updates["required_skills"] = list(
            dict.fromkeys(
                skill.strip() for skill in updates["required_skills"] if skill.strip()
            )
        )

    if "currency" in updates:
        updates["currency"] = updates["currency"].upper()

    for field, value in updates.items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)

    return job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_job(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.user_id == current_user.id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    db.query(JobMatch).filter(
        JobMatch.job_id == job.id,
        JobMatch.user_id == current_user.id,
    ).delete(synchronize_session=False)

    db.delete(job)
    db.commit()
