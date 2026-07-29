from __future__ import annotations

import uuid

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import ReportStatus


class Report(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Structured pre-diagnostic report. AI-assisted; requires physician validation."""
    __tablename__ = "reports"

    study_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("studies.id", ondelete="CASCADE"), index=True
    )
    author_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[ReportStatus] = mapped_column(
        Enum(ReportStatus, name="report_status"),
        default=ReportStatus.DRAFT,
        nullable=False,
    )
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    physician_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Full structured content: vessel table, cad_rads, key images, confidences.
    content: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    # Object storage key for the rendered PDF, if exported.
    pdf_key: Mapped[str | None] = mapped_column(String(512), nullable=True)

    study: Mapped["Study"] = relationship(back_populates="reports")  # noqa: F821
