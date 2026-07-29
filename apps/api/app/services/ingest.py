"""DICOM ingestion: accept raw files, group into patients/studies/series, store."""
from __future__ import annotations

import io
import uuid
import zipfile

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.dicom_series import DicomSeries
from app.models.enums import StudyStatus
from app.models.patient import Patient
from app.models.study import Study
from app.services import dicom, storage


def _extract_files(raw: bytes, filename: str) -> list[bytes]:
    """Return a list of candidate DICOM byte blobs from an upload (file or zip)."""
    if filename.lower().endswith(".zip"):
        out: list[bytes] = []
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            for name in zf.namelist():
                if name.endswith("/"):
                    continue
                out.append(zf.read(name))
        return out
    return [raw]


def _get_or_create_patient(db: Session, meta: dicom.DicomMeta) -> Patient:
    mrn = meta.patient_id or f"UNKNOWN-{uuid.uuid4().hex[:8]}"
    patient = db.query(Patient).filter(Patient.mrn == mrn).first()
    if patient is None:
        patient = Patient(
            mrn=mrn,
            full_name=meta.patient_name or "Unknown",
            sex=meta.patient_sex,
        )
        db.add(patient)
        db.flush()
    return patient


def ingest_upload(
    db: Session, *, raw: bytes, filename: str, uploaded_by_id: uuid.UUID | None
) -> Study:
    """Ingest an upload and return the resulting Study (status=QUEUED)."""
    blobs = _extract_files(raw, filename)

    study: Study | None = None
    series_cache: dict[str, DicomSeries] = {}
    first_thumb_done: set[str] = set()

    for blob in blobs:
        if not dicom.is_dicom(blob):
            continue
        meta = dicom.parse_metadata(blob)
        if not meta.study_instance_uid or not meta.series_instance_uid:
            continue

        if study is None:
            patient = _get_or_create_patient(db, meta)
            study = db.query(Study).filter(
                Study.study_instance_uid == meta.study_instance_uid
            ).first()
            if study is None:
                study = Study(
                    patient_id=patient.id,
                    study_instance_uid=meta.study_instance_uid,
                    description=meta.study_description,
                    modality=meta.modality,
                    status=StudyStatus.UPLOADED,
                    uploaded_by_id=uploaded_by_id,
                )
                db.add(study)
                db.flush()

        series = series_cache.get(meta.series_instance_uid)
        if series is None:
            series = db.query(DicomSeries).filter(
                DicomSeries.series_instance_uid == meta.series_instance_uid
            ).first()
            if series is None:
                series = DicomSeries(
                    study_id=study.id,
                    series_instance_uid=meta.series_instance_uid,
                    series_number=meta.series_number,
                    description=meta.series_description,
                    modality=meta.modality,
                    storage_prefix=f"{study.id}/{meta.series_instance_uid}/",
                )
                db.add(series)
                db.flush()
            series_cache[meta.series_instance_uid] = series

        key = f"{series.storage_prefix}{meta.sop_instance_uid}.dcm"
        storage.put_object(settings.s3_bucket_dicom, key, blob, "application/dicom")
        series.instance_count += 1

        if meta.series_instance_uid not in first_thumb_done:
            thumb = dicom.render_thumbnail(blob)
            if thumb is not None:
                thumb_key = f"{series.storage_prefix}thumbnail.png"
                storage.put_object(
                    settings.s3_bucket_thumbnails, thumb_key, thumb, "image/png"
                )
                series.thumbnail_key = thumb_key
                first_thumb_done.add(meta.series_instance_uid)

    if study is None:
        raise ValueError("No valid DICOM instances found in upload")

    study.status = StudyStatus.QUEUED
    db.commit()
    db.refresh(study)
    return study
