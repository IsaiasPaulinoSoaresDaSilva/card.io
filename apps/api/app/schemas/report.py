from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import ReportStatus


class ReportGenerateRequest(BaseModel):
    study_id: uuid.UUID


class ReportUpdate(BaseModel):
    physician_notes: str | None = None
    ai_summary: str | None = None
    status: ReportStatus | None = None
    content: dict | None = None


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    study_id: uuid.UUID
    status: ReportStatus
    ai_summary: str | None
    physician_notes: str | None
    content: dict
    pdf_key: str | None
    created_at: datetime
    updated_at: datetime
