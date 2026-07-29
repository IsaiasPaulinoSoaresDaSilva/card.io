from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.enums import AuditAction, StudyStatus, UserRole
from app.models.finding import Finding
from app.models.study import Study
from app.schemas.study import FindingOut, FindingUpdate, StudyDetail, StudyOut
from app.services import audit, storage
from app.services.ingest import ingest_upload
from app.worker.tasks import process_study

router = APIRouter(prefix="/studies", tags=["studies"])

_UPLOAD_ROLES = (UserRole.ADMIN, UserRole.TECHNICIAN, UserRole.RADIOLOGIST)
_EDIT_ROLES = (UserRole.ADMIN, UserRole.CARDIOLOGIST, UserRole.RADIOLOGIST)


@router.post("/upload", response_model=StudyOut, status_code=201)
async def upload(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(*_UPLOAD_ROLES)),
) -> Study:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Empty upload")
    try:
        study = ingest_upload(
            db, raw=raw, filename=file.filename or "upload", uploaded_by_id=current_user.id
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    audit.record(
        db,
        action=AuditAction.UPLOAD,
        resource_type="study",
        actor_id=current_user.id,
        resource_id=str(study.id),
        ip_address=request.client.host if request.client else None,
    )
    process_study.delay(str(study.id))
    return study


@router.get("", response_model=list[StudyOut])
def list_studies(
    status: StudyStatus | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
) -> list[Study]:
    query = db.query(Study).options(selectinload(Study.patient))
    if status is not None:
        query = query.filter(Study.status == status)
    return query.order_by(Study.created_at.desc()).limit(200).all()


@router.get("/{study_id}", response_model=StudyDetail)
def get_study(
    study_id: uuid.UUID,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
) -> Study:
    study = db.query(Study).options(
        selectinload(Study.patient),
        selectinload(Study.series),
        selectinload(Study.findings),
        selectinload(Study.predictions),
    ).filter(Study.id == study_id).first()
    if study is None:
        raise HTTPException(status_code=404, detail="Study not found")
    return study


@router.post("/{study_id}/reprocess", response_model=StudyOut)
def reprocess(
    study_id: uuid.UUID,
    db: Session = Depends(get_db),
    _=Depends(require_roles(*_EDIT_ROLES)),
) -> Study:
    study = db.get(Study, study_id)
    if study is None:
        raise HTTPException(status_code=404, detail="Study not found")
    study.status = StudyStatus.QUEUED
    db.commit()
    process_study.delay(str(study.id))
    db.refresh(study)
    return study


@router.patch("/findings/{finding_id}", response_model=FindingOut)
def update_finding(
    finding_id: uuid.UUID,
    body: FindingUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_roles(*_EDIT_ROLES)),
) -> Finding:
    finding = db.get(Finding, finding_id)
    if finding is None:
        raise HTTPException(status_code=404, detail="Finding not found")
    for field_name, value in body.model_dump(exclude_unset=True).items():
        setattr(finding, field_name, value)
    finding.physician_edited = True
    db.commit()
    db.refresh(finding)
    return finding


@router.get("/series/{series_id}/instances")
def list_series_instances(
    series_id: uuid.UUID,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
) -> dict:
    """Presigned URLs for the viewer to stream instances directly from storage."""
    from app.core.config import settings
    from app.models.dicom_series import DicomSeries

    series = db.get(DicomSeries, series_id)
    if series is None:
        raise HTTPException(status_code=404, detail="Series not found")
    keys = storage.list_keys(settings.s3_bucket_dicom, series.storage_prefix)
    return {
        "series_id": str(series.id),
        "instances": [
            {"key": k, "url": storage.presigned_url(settings.s3_bucket_dicom, k)}
            for k in sorted(keys)
        ],
    }
