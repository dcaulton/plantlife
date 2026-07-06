from contextlib import suppress
from logging.config import fileConfig
import os

from alembic import context
from sqlalchemy import create_engine, pool
from sqlmodel import SQLModel

config = context.config

if config.config_file_name is not None:
    with suppress(Exception):
        fileConfig(config.config_file_name)

# Import your models so Alembic can see them

target_metadata = SQLModel.metadata

# Override sqlalchemy.url from environment if set (for docker dev + testcontainers)
database_url = os.getenv("DATABASE_URL")
if database_url:
    config.set_main_option("sqlalchemy.url", database_url)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    url = config.get_main_option("sqlalchemy.url")

    # Force modern psycopg driver (your project uses psycopg[binary], not psycopg2)
    if url and url.startswith("postgresql://") and "+psycopg" not in url:
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)

    connectable = create_engine(
        url,  # type: ignore[arg-type]
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
