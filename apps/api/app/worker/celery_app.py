"""Celery application instance shared by the API (enqueue) and worker (execute)."""
from __future__ import annotations

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "cardio",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.worker.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)
