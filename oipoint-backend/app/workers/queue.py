"""Thin enqueue facade.

Routes call `enqueue("task_name", *args)` instead of importing Celery directly,
so the celery app stays loosely coupled and tests can swap it for a no-op.

Behaviour:
- When `CELERY_EAGER=true`, the task is imported and executed synchronously
  inside the request handler (used by tests and `seed.py`). Failures are
  re-raised so issues surface in tests.
- Otherwise, the task is dispatched via the Celery broker. Broker errors are
  logged but never raised — business writes already committed and shouldn't
  fail because the queue is offline.
"""

from __future__ import annotations

import logging
from typing import Any

from app.core.config import get_settings

log = logging.getLogger(__name__)


def enqueue(task_name: str, *args: Any) -> None:
    if get_settings().celery_eager:
        _run_eager(task_name, args)
        return

    try:
        from app.workers.celery_app import celery_app
    except Exception as exc:  # pragma: no cover - import failures
        log.warning("Celery import failed (%s); skipping task %s", exc, task_name)
        return

    try:
        celery_app.send_task(f"app.workers.tasks.{task_name}", args=list(args))
    except Exception as exc:  # pragma: no cover - broker errors
        log.warning("enqueue(%s) failed: %s", task_name, exc)


def _run_eager(task_name: str, args: tuple[Any, ...]) -> None:
    from app.workers import tasks as task_module

    func = getattr(task_module, task_name, None)
    if func is None:
        log.warning("Eager mode: task %s not found", task_name)
        return
    # Celery wraps the function in a Task instance; .run() executes it
    # synchronously without touching the broker.
    func.run(*args) if hasattr(func, "run") else func(*args)
