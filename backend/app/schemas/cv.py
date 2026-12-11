from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CVDocumentSummary(BaseModel):
    id: UUID
    original_filename: str
    file_type: str
    file_size: int
    analysis: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CVDocumentDetail(CVDocumentSummary):
    extracted_text: str
