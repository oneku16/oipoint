"""FastAPI dependencies: DB session, auth, role guard."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.errors import APIError
from app.core.security import decode_access_token


def db_dep() -> Iterator[Session]:
    yield from get_db()


DBSession = Annotated[Session, Depends(db_dep)]


class CurrentUser:
    __slots__ = ("id", "role")

    def __init__(self, id: UUID, role: str) -> None:
        self.id = id
        self.role = role


def _extract_bearer(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise APIError("unauthorized", "Missing or invalid Authorization header", 401)
    return authorization.split(" ", 1)[1].strip()


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> CurrentUser:
    token = _extract_bearer(authorization)
    try:
        payload = decode_access_token(token)
    except ValueError as exc:
        raise APIError("unauthorized", f"Invalid token: {exc}", 401) from exc
    return CurrentUser(id=UUID(payload["sub"]), role=payload["role"])


def get_optional_user(
    authorization: Annotated[str | None, Header()] = None,
) -> CurrentUser | None:
    if not authorization:
        return None
    try:
        return get_current_user(authorization)
    except APIError:
        return None


def require_admin(
    user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    if user.role not in {"admin", "moderator"}:
        raise APIError("forbidden", "Admin role required", 403)
    return user


def require_strict_admin(
    user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    if user.role != "admin":
        raise APIError("forbidden", "Admin role required", 403)
    return user


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]
OptionalUserDep = Annotated[CurrentUser | None, Depends(get_optional_user)]
AdminUserDep = Annotated[CurrentUser, Depends(require_admin)]
StrictAdminDep = Annotated[CurrentUser, Depends(require_strict_admin)]
