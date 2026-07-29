from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user, require_roles
from app.core.config import settings
from app.db.session import get_db
from app.models.enums import AuditAction, ReportStatus, UserRole
from app.models.report import Report
from app.models.study import Study
from app.schemas.report import ReportGenerateRequest, ReportOut, ReportUpdate
from app.services import audit, storage
from app.services.report_builder import (
    build_ai_summary,
    build_content,
    render_pdf,
)

router = APIRouter(prefix="/reports", tags=["reports"])

_EDIT_ROLES = (UserRole.ADMIN, UserRole.CARDIOLOGIST, UserRole.RADIOLOGIST)


@router.post("/generate", response_model=ReportOut, status_code=201)
def generate(
    body: ReportGenerateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(*_EDIT_ROLES)),
) -> Report:
    study = db.query(Study).options(
        selectinload(Study.patient),
        selectinload(Study.findings),
        selectinload(Study.predictions),
    ).filter(Study.id == body.study_id).first()
    if study is None:
        raise HTTPException(status_code=404, detail="Study not found")

    prediction = study.predictions[-1] if study.predictions else None
    content = build_content(study, study.findings, prediction)
    report = Report(
        study_id=study.id,
        author_id=current_user.id,
        status=ReportStatus.DRAFT,
        ai_summary=build_ai_summary(content),
        content=content,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/{report_id}", response_model=ReportOut)
def get_report(
    report_id: uuid.UUID,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
) -> Report:
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.patch("/{report_id}", response_model=ReportOut)
def update_report(
    report_id: uuid.UUID,
    body: ReportUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_roles(*_EDIT_ROLES)),
) -> Report:
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    for field_name, value in body.model_dump(exclude_unset=True).items():
        setattr(report, field_name, value)
    db.commit()
    db.refresh(report)
    return report


@router.get("/{report_id}/pdf")
def export_pdf(
    report_id: uuid.UUID,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> Response:
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")

    pdf = render_pdf(report.content, report.physician_notes)
    key = f"reports/{report.id}.pdf"
    storage.put_object(settings.s3_bucket_thumbnails, key, pdf, "application/pdf")
    report.pdf_key = key
    db.commit()

    audit.record(
        db,
        action=AuditAction.EXPORT,
        resource_type="report",
        actor_id=current_user.id,
        resource_id=str(report.id),
        ip_address=request.client.host if request.client else None,
    )
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="report-{report.id}.pdf"'},
    )
