from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Annotation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Physician/AI annotation on a series. Geometry stored as Cornerstone-compatible JSON.

    Captured corrections feed the future human-in-the-loop training pipeline.
    """
    __tablename__ = "annotations"

    series_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("dicom_series.id", ondelete="CASCADE"), index=True
    )
    author_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    # e.g. "length", "angle", "roi", "vessel-label", "segmentation-edit"
    kind: Mapped[str] = mapped_column(String(64), nullable=False)
    label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # Instance/frame this annotation belongs to.
    sop_instance_uid: Mapped[str | None] = mapped_column(String(128), nullable=True)
    data: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    source_ai: Mapped[bool] = mapped_column(default=False, nullable=False)
