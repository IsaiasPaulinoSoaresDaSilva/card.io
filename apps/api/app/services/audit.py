"""Audit logging service. Records security-relevant actions append-only."""
from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.enums import AuditAction


def record(
    db: Session,
    *,
    action: AuditAction,
    resource_type: str,
    actor_id: uuid.UUID | None = None,
    resource_id: str | None = None,
    ip_address: str | None = None,
    detail: dict | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_id=actor_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            detail=detail or {},
        )
    )
    db.commit()
