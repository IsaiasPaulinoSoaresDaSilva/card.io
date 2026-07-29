"""Idempotent startup bootstrap: ensure storage buckets and a seed admin user."""
from __future__ import annotations

import logging

import app.models  # noqa: F401  (register all models on metadata)
from app.core.config import settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.enums import UserRole
from app.models.user import User
from app.services import storage

logger = logging.getLogger("cardio.bootstrap")


def run_bootstrap() -> None:
    # Prototype convenience: create tables directly. Alembic migrations
    # (apps/api/alembic) supersede this for staged/production environments.
    Base.metadata.create_all(bind=engine)

    try:
        storage.ensure_buckets()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Bucket bootstrap skipped: %s", exc)

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == settings.seed_admin_email).first()
        if existing is None:
            db.add(
                User(
                    email=settings.seed_admin_email,
                    hashed_password=hash_password(settings.seed_admin_password),
                    full_name="System Administrator",
                    role=UserRole.ADMIN,
                )
            )
            db.commit()
            logger.info("Seed admin created: %s", settings.seed_admin_email)
    finally:
        db.close()
