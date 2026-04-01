from __future__ import annotations

import json

import pandas as pd
from prefect import flow, task
from sqlalchemy.dialects.postgresql import JSONB

try:
    from .api_clients import fetch_crypto_market, fetch_weather
    from .database import get_engine, healthcheck
except ImportError:
    from api_clients import fetch_crypto_market, fetch_weather
    from database import get_engine, healthcheck


@task
def extract_crypto() -> pd.DataFrame:
    return fetch_crypto_market()


@task
def extract_weather_data() -> pd.DataFrame:
    return fetch_weather()


@task
def load_dataframe(df: pd.DataFrame, table_name: str) -> int:
    load_df = df.copy()
    if "payload" in load_df.columns:
        load_df["payload"] = load_df["payload"].apply(json.dumps)
    with get_engine().begin() as conn:
        load_df.to_sql(
            table_name,
            conn,
            schema="raw",
            if_exists="append",
            index=False,
            dtype={"payload": JSONB},
        )
    return len(load_df)


@task
def validate_database() -> None:
    healthcheck()


@flow(name="crypto-weather-etl")
def etl_pipeline() -> None:
    validate_database()
    crypto_df = extract_crypto()
    weather_df = extract_weather_data()
    crypto_rows = load_dataframe(crypto_df, "crypto_market_snapshots")
    weather_rows = load_dataframe(weather_df, "weather_snapshots")
    print(f"Geladene Crypto-Zeilen: {crypto_rows}")
    print(f"Geladene Weather-Zeilen: {weather_rows}")


if __name__ == "__main__":
    etl_pipeline()
