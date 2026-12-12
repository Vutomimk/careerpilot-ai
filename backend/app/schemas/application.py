from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ApplicationStatus = Literal[
    "Saved",
    "Applied",
    "Interview",
    "Assessment",
    "Offer",
    "Rejected",
    "Withdrawn",
]


class ApplicationCreate(BaseModel):
    job_id: UUID
    status: ApplicationStatus = "Saved"
    applied_at: datetime | None = None
    source: str | None = Field(default=None, max_length=100)
    job_url: str | None = Field(default=None, max_length=2048)
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    status: ApplicationStatus | None = None
    applied_at: datetime | None = None
    source: str | None = Field(default=None, max_length=100)
    job_url: str | None = Field(default=None, max_length=2048)
    notes: str | None = None


class ApplicationRead(BaseModel):
    id: UUID
    user_id: UUID
    job_id: UUID
    status: ApplicationStatus
    applied_at: datetime | None
    source: str | None
    job_url: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApplicationSummary(BaseModel):
    total: int
    by_status: dict[str, int]
