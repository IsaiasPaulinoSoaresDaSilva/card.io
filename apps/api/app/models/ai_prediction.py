from __future__ import annotations

import uuid

from sqlalchemy import Enum, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import CadRads, UrgencyLevel


class AiPrediction(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Study-level AI output. Versioned for traceability and future retraining.

    NOTE: produced by a non-validated placeholder engine. Not for diagnosis.
    """
    __tablename__ = "ai_predictions"

    study_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("studies.id", ondelete="CASCADE"), index=True
    )
    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    model_version: Mapped[str] = mapped_column(String(64), nullable=False)
    cad_rads: Mapped[CadRads | None] = mapped_column(
        Enum(CadRads, name="cad_rads"), nullable=True
    )
    suggested_urgency: Mapped[UrgencyLevel] = mapped_column(
        Enum(UrgencyLevel, name="urgency_level", create_type=False),
        default=UrgencyLevel.ROUTINE,
        nullable=False,
    )
    overall_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Full structured output (per-vessel scores, heatmap refs, raw engine payload).
    raw_output: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    study: Mapped["Study"] = relationship(back_populates="predictions")  # noqa: F821
