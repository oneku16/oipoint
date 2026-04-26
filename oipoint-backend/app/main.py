"""FastAPI application factory. Wires routers, middleware, and error handlers."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.core.responses import envelope


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, openapi_url=f"{settings.api_prefix}/openapi.json")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)

    @app.get("/health", tags=["meta"])
    def health() -> dict:
        return envelope({"status": "ok", "env": settings.app_env})

    _mount_module_routers(app, settings.api_prefix)
    return app


def _mount_module_routers(app: FastAPI, prefix: str) -> None:
    """Each module's router is mounted here. Imports are local so a module
    failing to import doesn't crash the whole app at module-load time."""

    from app.modules.catalog.api.routes import router as catalog_router
    from app.modules.analytics.api.routes import router as analytics_router
    from app.modules.forum.api.routes import router as forum_router
    from app.modules.guide.api.routes import router as guide_router
    from app.modules.guides.api.routes import router as guides_router
    from app.modules.identity.api.routes import router as identity_router
    from app.modules.identity.api.users_routes import router as users_router
    from app.modules.media.api.routes import router as media_router
    from app.modules.moderation.api.routes import router as moderation_router
    from app.modules.reputation.api.routes import router as reputation_router
    from app.modules.search.api.routes import router as search_router

    for r in (
        identity_router,
        users_router,
        forum_router,
        guide_router,
        guides_router,
        media_router,
        catalog_router,
        reputation_router,
        search_router,
        analytics_router,
        moderation_router,
    ):
        app.include_router(r, prefix=prefix)


app = create_app()
