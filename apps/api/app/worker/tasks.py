"""Async processing pipeline.

For a study: parse series -> run (placeholder) inference -> persist findings and
predictions -> mark study analyzed. All AI output is non-validated and flagged
for physician confirmation.
"""
from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.ai.base import InferenceInput
from app.ai.registry import get_engine
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.ai_prediction import AiPrediction
from app.models.dicom_series import DicomSeries
from app.models.enums import StudyStatus
from app.models.finding import Finding
from app.models.study import Study
from app.services import storage
from app.worker.celery_app import celery_app


@celery_app.task(name="process_study", bind=True, max_retries=2)
def process_study(self, study_id: str) -> dict:
    db: Session = SessionLocal()
    try:
        study = db.get(Study, uuid.UUID(study_id))
        if study is None:
            return {"status": "not_found", "study_id": study_id}

        study.status = StudyStatus.PROCESSING
        db.commit()

        instance_keys: list[str] = []
        for series in db.query(DicomSeries).filter_by(study_id=study.id).all():
            instance_keys.extend(
                storage.list_keys(settings.s3_bucket_dicom, series.storage_prefix)
            )

        engine = get_engine()
        result = engine.predict(
            InferenceInput(
                study_id=study_id,
                instance_keys=instance_keys,
                metadata={"modality": study.modality},
            )
        )

        # Replace prior findings/predictions (idempotent re-runs).
        db.query(Finding).filter_by(study_id=study.id).delete()
        db.query(AiPrediction).filter_by(study_id=study.id).delete()

        for vf in result.vessel_findings:
            db.add(
                Finding(
                    study_id=study.id,
                    vessel=vf.vessel,
                    stenosis_percent=vf.stenosis_percent,
                    plaque_type=vf.plaque_type,
                    calcium_score=vf.calcium_score,
                    high_risk_features=vf.high_risk_features,
                    description=vf.description,
                    confidence=vf.confidence,
                )
            )

        db.add(
            AiPrediction(
                study_id=study.id,
                model_name=result.model_name,
                model_version=result.model_version,
                cad_rads=result.cad_rads,
                suggested_urgency=result.suggested_urgency,
                overall_confidence=result.overall_confidence,
                raw_output=result.raw_output,
            )
        )

        study.status = StudyStatus.ANALYZED
        study.urgency = result.suggested_urgency
        db.commit()
        return {"status": "analyzed", "study_id": study_id, "cad_rads": result.cad_rads.value}

    except Exception as exc:  # noqa: BLE001
        db.rollback()
        study = db.get(Study, uuid.UUID(study_id))
        if study is not None:
            study.status = StudyStatus.FAILED
            study.error_message = str(exc)[:1000]
            db.commit()
        raise
    finally:
        db.close()
