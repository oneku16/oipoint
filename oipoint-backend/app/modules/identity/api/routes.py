"""Auth and user-self routes."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.core.deps import CurrentUserDep, DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.identity.api.schemas import (
    AuthSuccessOut,
    LoginIn,
    LogoutIn,
    RefreshIn,
    RegisterIn,
    TokenPairOut,
    UserOut,
)
from app.modules.identity.application.use_cases import (
    TokenPair,
    login_user,
    logout,
    refresh_session,
    register_user,
)
from app.modules.identity.domain.entities import User
from app.modules.identity.infra.repository import SqlRefreshTokenRepository, SqlUserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


def _success(user: User, tokens: TokenPair) -> dict:
    return envelope(
        AuthSuccessOut(
            user=UserOut(
                id=user.id,
                email=user.email,
                name=user.name,
                role=user.role.value,
                reputation_score=user.reputation_score,
                avatar_url=user.avatar_url,
                created_at=user.created_at,
            ),
            tokens=TokenPairOut(
                access_token=tokens.access_token,
                refresh_token=tokens.refresh_token,
            ),
        ).model_dump()
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, db: DBSession) -> dict:
    users = SqlUserRepository(db)
    refresh_tokens = SqlRefreshTokenRepository(db)
    user, tokens = register_user(
        users=users,
        refresh_tokens=refresh_tokens,
        email=payload.email,
        name=payload.name,
        password=payload.password,
    )
    db.commit()
    return _success(user, tokens)


@router.post("/login")
def login(payload: LoginIn, db: DBSession) -> dict:
    users = SqlUserRepository(db)
    refresh_tokens = SqlRefreshTokenRepository(db)
    user, tokens = login_user(
        users=users,
        refresh_tokens=refresh_tokens,
        email=payload.email,
        password=payload.password,
    )
    db.commit()
    return _success(user, tokens)


@router.post("/refresh")
def refresh(payload: RefreshIn, db: DBSession) -> dict:
    users = SqlUserRepository(db)
    refresh_tokens = SqlRefreshTokenRepository(db)
    user, tokens = refresh_session(
        users=users,
        refresh_tokens=refresh_tokens,
        raw_refresh_token=payload.refresh_token,
    )
    db.commit()
    return _success(user, tokens)


@router.post("/logout")
def logout_route(
    payload: LogoutIn, db: DBSession, current: CurrentUserDep
) -> dict:
    refresh_tokens = SqlRefreshTokenRepository(db)
    logout(
        refresh_tokens=refresh_tokens,
        raw_refresh_token=payload.refresh_token,
        user_id=current.id,
    )
    db.commit()
    return envelope({"ok": True})


@router.get("/me")
def me(db: DBSession, current: CurrentUserDep) -> dict:
    user = SqlUserRepository(db).by_id(current.id)
    if not user:
        raise APIError("user_missing", "User not found", 404)
    return envelope(
        UserOut(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role.value,
            reputation_score=user.reputation_score,
            avatar_url=user.avatar_url,
            created_at=user.created_at,
        ).model_dump()
    )
