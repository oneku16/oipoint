"""Celery application bound to the FastAPI settings."""

from __future__ import annotations

from celery import Celery

from app.core.config import get_settings

_settings = get_settings()

celery_app = Celery(
    "oipoint",
    broker=_settings.broker_url,
    backend=_settings.result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_always_eager=_settings.celery_eager,
    task_eager_propagates=_settings.celery_eager,
    timezone="UTC",
    enable_utc=True,
)
