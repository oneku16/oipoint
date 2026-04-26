"""Alembic env: pulls DB URL and metadata from the live application config."""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import get_settings
from app.core.db import Base

# Import every module's ORM models so `Base.metadata` knows about all tables.
from app.modules.identity.infra import models as _identity  # noqa: F401
from app.modules.forum.infra import models as _forum  # noqa: F401
from app.modules.guide.infra import models as _guide  # noqa: F401
from app.modules.guides.infra import models as _guides  # noqa: F401
from app.modules.catalog.infra import models as _catalog  # noqa: F401
from app.modules.reputation.infra import models as _reputation  # noqa: F401
from app.modules.moderation.infra import models as _moderation  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", get_settings().database_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
