from __future__ import annotations

import json
from datetime import date

import pandas as pd
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.dialects.postgresql import JSONB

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


def write_dataframe(df: pd.DataFrame, table_name: str, schema: str = "raw") -> int:
    load_df = df.copy()
    if "payload" in load_df.columns:
        load_df["payload"] = load_df["payload"].apply(json.dumps)
    with get_engine().begin() as conn:
        load_df.to_sql(
            table_name,
            conn,
            schema=schema,
            if_exists="append",
            index=False,
            dtype={"payload": JSONB},
        )
    return len(load_df)


def delete_date_range(
    table_name: str,
    key_column: str,
    key_values: list[str],
    start_date: date,
    end_date: date,
    schema: str = "raw",
) -> None:
    if not key_values:
        return
    stmt = text(
        f"""
        DELETE FROM {schema}.{table_name}
        WHERE {key_column} IN :keys
          AND run_ts::date BETWEEN :start_date AND :end_date
        """
    ).bindparams(bindparam("keys", expanding=True))
    with get_engine().begin() as conn:
        conn.execute(
            stmt,
            {
                "keys": key_values,
                "start_date": start_date,
                "end_date": end_date,
            },
        )
