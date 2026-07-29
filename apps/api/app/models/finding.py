from __future__ import annotations

import uuid

from sqlalchemy import Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import CoronaryVessel, PlaqueType


class Finding(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A per-vessel finding. May originate from AI or be edited by a physician."""
    __tablename__ = "findings"

    study_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("studies.id", ondelete="CASCADE"), index=True
    )
    vessel: Mapped[CoronaryVessel] = mapped_column(
        Enum(CoronaryVessel, name="coronary_vessel"), nullable=False
    )
    stenosis_percent: Mapped[int | None] = mapped_column(Integer, nullable=True)
    plaque_type: Mapped[PlaqueType] = mapped_column(
        Enum(PlaqueType, name="plaque_type"), default=PlaqueType.NONE, nullable=False
    )
    calcium_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    high_risk_features: Mapped[bool] = mapped_column(default=False, nullable=False)
    # Non-definitive, physician-confirmation-required description.
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    # True if a physician has reviewed/edited this finding.
    physician_edited: Mapped[bool] = mapped_column(default=False, nullable=False)

    study: Mapped["Study"] = relationship(back_populates="findings")  # noqa: F821
