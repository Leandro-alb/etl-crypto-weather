from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import requests

try:
    from .config import City, get_settings
except ImportError:
    from config import City, get_settings


def fetch_crypto_market() -> pd.DataFrame:
    settings = get_settings()
    response = requests.get(
        "https://api.coingecko.com/api/v3/coins/markets",
        params={
            "vs_currency": settings.vs_currency,
            "ids": ",".join(settings.coin_ids),
            "order": "market_cap_desc",
            "per_page": len(settings.coin_ids),
            "page": 1,
            "sparkline": "false",
            "price_change_percentage": "24h",
        },
        timeout=30,
    )
    response.raise_for_status()
    run_ts = datetime.now(timezone.utc)
    rows = []
    for payload in response.json():
        rows.append(
            {
                "run_ts": run_ts,
                "coin_id": payload["id"],
                "symbol": payload.get("symbol"),
                "name": payload.get("name"),
                "current_price": payload.get("current_price"),
                "market_cap": payload.get("market_cap"),
                "total_volume": payload.get("total_volume"),
                "price_change_percentage_24h": payload.get("price_change_percentage_24h"),
                "last_updated": pd.to_datetime(payload.get("last_updated"), utc=True),
                "payload": payload,
            }
        )
    return pd.DataFrame(rows)


def fetch_weather_for_city(city: City) -> dict:
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": city.latitude,
            "longitude": city.longitude,
            "current": ",".join(
                [
                    "temperature_2m",
                    "apparent_temperature",
                    "relative_humidity_2m",
                    "wind_speed_10m",
                    "precipitation",
                    "weather_code",
                ]
            ),
            "timezone": "UTC",
        },
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    current = payload["current"]
    return {
        "city": city.name,
        "latitude": city.latitude,
        "longitude": city.longitude,
        "temperature_2m": current.get("temperature_2m"),
        "apparent_temperature": current.get("apparent_temperature"),
        "relative_humidity_2m": current.get("relative_humidity_2m"),
        "wind_speed_10m": current.get("wind_speed_10m"),
        "precipitation": current.get("precipitation"),
        "weather_code": current.get("weather_code"),
        "payload": payload,
    }


def fetch_weather() -> pd.DataFrame:
    run_ts = datetime.now(timezone.utc)
    rows = []
    for city in get_settings().cities:
        row = fetch_weather_for_city(city)
        row["run_ts"] = run_ts
        rows.append(row)
    return pd.DataFrame(rows)
