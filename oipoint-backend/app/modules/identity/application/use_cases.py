"""Identity use cases. No FastAPI imports here — only domain + repos + security primitives."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.core.errors import APIError
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.modules.identity.domain.entities import RefreshToken, Role, User
from app.modules.identity.domain.repositories import RefreshTokenRepository, UserRepository


@dataclass(slots=True)
class TokenPair:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


def _issue_tokens(user: User, refresh_repo: RefreshTokenRepository) -> TokenPair:
    access, _ = create_access_token(user_id=user.id, role=user.role.value)
    raw, digest, expires = generate_refresh_token()
    refresh_repo.add(
        RefreshToken(
            id=uuid4(),
            user_id=user.id,
            token_hash=digest,
            expires_at=expires,
            revoked_at=None,
        )
    )
    return TokenPair(access_token=access, refresh_token=raw)


def register_user(
    *,
    users: UserRepository,
    refresh_tokens: RefreshTokenRepository,
    email: str,
    name: str,
    password: str,
) -> tuple[User, TokenPair]:
    email = email.strip().lower()
    if users.by_email(email):
        raise APIError("email_taken", "An account with this email already exists", 409)
    if len(password) < 8:
        raise APIError("weak_password", "Password must be at least 8 characters", 400)
    user = User(
        id=uuid4(),
        email=email,
        name=name.strip(),
        password_hash=hash_password(password),
        role=Role.USER,
        reputation_score=0,
        avatar_url=None,
        created_at=datetime.now(UTC),
    )
    user = users.add(user)
    return user, _issue_tokens(user, refresh_tokens)


def login_user(
    *,
    users: UserRepository,
    refresh_tokens: RefreshTokenRepository,
    email: str,
    password: str,
) -> tuple[User, TokenPair]:
    user = users.by_email(email.strip().lower())
    if not user or not verify_password(password, user.password_hash):
        raise APIError("invalid_credentials", "Invalid email or password", 401)
    return user, _issue_tokens(user, refresh_tokens)


def refresh_session(
    *,
    users: UserRepository,
    refresh_tokens: RefreshTokenRepository,
    raw_refresh_token: str,
) -> tuple[User, TokenPair]:
    digest = hash_refresh_token(raw_refresh_token)
    record = refresh_tokens.by_hash(digest)
    if not record:
        raise APIError("invalid_refresh_token", "Refresh token not recognised", 401)
    if record.revoked_at is not None:
        # Token reuse detected — revoke entire family for safety.
        refresh_tokens.revoke_all_for_user(record.user_id)
        raise APIError("refresh_reuse", "Refresh token reuse detected; please log in again", 401)
    if record.expires_at <= datetime.now(UTC):
        raise APIError("expired_refresh_token", "Refresh token expired", 401)
    user = users.by_id(record.user_id)
    if not user:
        raise APIError("user_missing", "User no longer exists", 401)
    refresh_tokens.revoke(record.id)
    return user, _issue_tokens(user, refresh_tokens)


def logout(
    *, refresh_tokens: RefreshTokenRepository, raw_refresh_token: str | None, user_id: UUID
) -> None:
    if raw_refresh_token:
        record = refresh_tokens.by_hash(hash_refresh_token(raw_refresh_token))
        if record and record.user_id == user_id and record.revoked_at is None:
            refresh_tokens.revoke(record.id)
            return
    refresh_tokens.revoke_all_for_user(user_id)
