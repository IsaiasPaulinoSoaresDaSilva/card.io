from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class DicomSeries(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "dicom_series"

    study_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("studies.id", ondelete="CASCADE"), index=True
    )
    series_instance_uid: Mapped[str] = mapped_column(
        String(128), unique=True, index=True, nullable=False
    )
    series_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    modality: Mapped[str | None] = mapped_column(String(16), nullable=True)
    instance_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # Object storage prefix where instances are stored
    storage_prefix: Mapped[str] = mapped_column(String(512), nullable=False)
    thumbnail_key: Mapped[str | None] = mapped_column(String(512), nullable=True)

    study: Mapped["Study"] = relationship(back_populates="series")  # noqa: F821
