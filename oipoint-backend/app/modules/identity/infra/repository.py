"""SQLAlchemy implementations of the identity repository protocols."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.modules.identity.domain.entities import RefreshToken, Role, User
from app.modules.identity.infra.models import RefreshTokenModel, UserModel


def _to_user(m: UserModel) -> User:
    return User(
        id=m.id,
        email=m.email,
        name=m.name,
        password_hash=m.password_hash,
        role=Role(m.role),
        reputation_score=m.reputation_score,
        avatar_url=m.avatar_url,
        created_at=m.created_at,
    )


class SqlUserRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    def by_id(self, user_id: UUID) -> User | None:
        m = self.s.get(UserModel, user_id)
        return _to_user(m) if m else None

    def by_email(self, email: str) -> User | None:
        m = self.s.scalar(select(UserModel).where(UserModel.email == email.lower()))
        return _to_user(m) if m else None

    def add(self, user: User) -> User:
        m = UserModel(
            id=user.id,
            email=user.email,
            name=user.name,
            password_hash=user.password_hash,
            role=user.role.value,
            reputation_score=user.reputation_score,
            avatar_url=user.avatar_url,
        )
        self.s.add(m)
        self.s.flush()
        return _to_user(m)

    def set_avatar_url(self, user_id: UUID, url: str | None) -> None:
        self.s.execute(update(UserModel).where(UserModel.id == user_id).values(avatar_url=url))

    def update_reputation(self, user_id: UUID, score: int) -> None:
        self.s.execute(
            update(UserModel).where(UserModel.id == user_id).values(reputation_score=score)
        )


class SqlRefreshTokenRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    def add(self, token: RefreshToken) -> None:
        self.s.add(
            RefreshTokenModel(
                id=token.id,
                user_id=token.user_id,
                token_hash=token.token_hash,
                expires_at=token.expires_at,
                revoked_at=token.revoked_at,
            )
        )

    def by_hash(self, token_hash: str) -> RefreshToken | None:
        m = self.s.scalar(
            select(RefreshTokenModel).where(RefreshTokenModel.token_hash == token_hash)
        )
        if not m:
            return None
        return RefreshToken(
            id=m.id,
            user_id=m.user_id,
            token_hash=m.token_hash,
            expires_at=m.expires_at,
            revoked_at=m.revoked_at,
        )

    def revoke(self, token_id: UUID) -> None:
        self.s.execute(
            update(RefreshTokenModel)
            .where(RefreshTokenModel.id == token_id)
            .values(revoked_at=datetime.now(UTC))
        )

    def revoke_all_for_user(self, user_id: UUID) -> None:
        self.s.execute(
            update(RefreshTokenModel)
            .where(
                RefreshTokenModel.user_id == user_id,
                RefreshTokenModel.revoked_at.is_(None),
            )
            .values(revoked_at=datetime.now(UTC))
        )
