"""Tiny helper to wrap successful payloads in the `{ data, error }` envelope."""

from __future__ import annotations

from typing import Any


def envelope(data: Any) -> dict[str, Any]:
    return {"data": data, "error": None}
