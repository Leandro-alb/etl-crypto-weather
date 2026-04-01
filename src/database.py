from __future__ import annotations

from sqlalchemy import create_engine, text

try:
    from .config import get_settings
except ImportError:
    from config import get_settings


def get_engine():
    settings = get_settings()
    return create_engine(
        (
            f"postgresql+psycopg://{settings.postgres_user}:{settings.postgres_password}"
            f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
        ),
        future=True,
    )


def healthcheck() -> None:
    with get_engine().begin() as conn:
        conn.execute(text("SELECT 1"))