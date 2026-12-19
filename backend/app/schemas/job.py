from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    company: str = Field(min_length=2, max_length=200)
    location: str | None = Field(default=None, max_length=200)
    employment_type: str | None = Field(default=None, max_length=50)
    description: str = Field(min_length=30)
    required_skills: list[str] = Field(default_factory=list, max_length=50)
    qualification_requirements: str | None = None
    experience_requirements: str | None = None
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    currency: str = Field(default="ZAR", min_length=3, max_length=3)

    @model_validator(mode="after")
    def validate_salary_range(self):
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValueError("Maximum salary cannot be below minimum salary.")
        return self


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    company: str | None = Field(default=None, min_length=2, max_length=200)
    location: str | None = Field(default=None, max_length=200)
    employment_type: str | None = Field(default=None, max_length=50)
    description: str | None = Field(default=None, min_length=30)
    required_skills: list[str] | None = Field(default=None, max_length=50)
    qualification_requirements: str | None = None
    experience_requirements: str | None = None
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)

    @model_validator(mode="after")
    def validate_salary_range(self):
        minimum = self.salary_min
        maximum = self.salary_max

        if minimum is not None and maximum is not None and maximum < minimum:
            raise ValueError("Maximum salary cannot be below minimum salary.")

        return self


class JobRead(BaseModel):
    id: UUID
    title: str
    company: str
    location: str | None
    employment_type: str | None
    description: str
    required_skills: list[str]
    qualification_requirements: str | None
    experience_requirements: str | None
    salary_min: int | None
    salary_max: int | None
    currency: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobMatchCreate(BaseModel):
    job_id: UUID
    cv_document_id: UUID


class JobMatchRead(BaseModel):
    id: UUID
    job_id: UUID
    cv_document_id: UUID
    match_score: int
    skills_score: int
    qualification_score: int | None
    experience_score: int | None
    matched_skills: list[str]
    missing_skills: list[str]
    analysis: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobMatchRecalculateRead(BaseModel):
    total: int
    updated: int
    skipped: int
