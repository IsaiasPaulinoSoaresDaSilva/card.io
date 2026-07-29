from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.enums import StudyStatus, UrgencyLevel
from app.models.patient import Patient
from app.models.study import Study
from app.schemas.study import StudyOut

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
def stats(db: Session = Depends(get_db), _=Depends(get_current_user)) -> dict:
    by_status = dict(
        db.query(Study.status, func.count(Study.id)).group_by(Study.status).all()
    )
    return {
        "total_patients": db.query(func.count(Patient.id)).scalar() or 0,
        "total_studies": db.query(func.count(Study.id)).scalar() or 0,
        "by_status": {s.value: by_status.get(s, 0) for s in StudyStatus},
        "urgent_count": db.query(func.count(Study.id))
        .filter(Study.urgency == UrgencyLevel.URGENT)
        .scalar()
        or 0,
    }


@router.get("/urgent", response_model=list[StudyOut])
def urgent_studies(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return (
        db.query(Study)
        .options(selectinload(Study.patient))
        .filter(Study.urgency == UrgencyLevel.URGENT)
        .order_by(Study.created_at.desc())
        .limit(50)
        .all()
    )
