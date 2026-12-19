from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class JobDiscoverySearch(BaseModel):
    query: str = Field(min_length=2, max_length=120)
    location: str | None = Field(default="South Africa", max_length=120)
    page: int = Field(default=1, ge=1, le=20)


class DiscoveredJob(BaseModel):
    external_id: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=2, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    location: str | None = Field(default=None, max_length=200)
    employment_type: str | None = Field(default=None, max_length=80)
    description: str = Field(min_length=1)
    source_name: str = Field(min_length=1, max_length=100)
    source_url: HttpUrl | None = None
    apply_url: HttpUrl | None = None
    published_at: datetime | None = None
    is_demo: bool = False


class JobDiscoverySearchRead(BaseModel):
    provider: str
    results: list[DiscoveredJob]
    page: int
    has_more: bool = False
