from __future__ import annotations

import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import (
    CadRads,
    CoronaryVessel,
    PlaqueType,
    StudyStatus,
    UrgencyLevel,
)


class PatientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    mrn: str
    full_name: str
    birth_date: date | None
    sex: str | None


class SeriesOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    series_instance_uid: str
    series_number: int | None
    description: str | None
    modality: str | None
    instance_count: int
    thumbnail_key: str | None


class FindingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    vessel: CoronaryVessel
    stenosis_percent: int | None
    plaque_type: PlaqueType
    calcium_score: float | None
    high_risk_features: bool
    description: str | None
    confidence: float | None
    physician_edited: bool


class FindingUpdate(BaseModel):
    stenosis_percent: int | None = None
    plaque_type: PlaqueType | None = None
    calcium_score: float | None = None
    high_risk_features: bool | None = None
    description: str | None = None


class PredictionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    model_name: str
    model_version: str
    cad_rads: CadRads | None
    suggested_urgency: UrgencyLevel
    overall_confidence: float | None
    raw_output: dict


class StudyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    study_instance_uid: str
    description: str | None
    modality: str | None
    status: StudyStatus
    urgency: UrgencyLevel
    created_at: datetime
    patient: PatientOut


class StudyDetail(StudyOut):
    series: list[SeriesOut] = []
    findings: list[FindingOut] = []
    predictions: list[PredictionOut] = []
