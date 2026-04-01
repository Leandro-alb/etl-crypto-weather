from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

import pandas as pd
import requests

try:
    from .config import City, get_settings
except ImportError:
    from config import City, get_settings


COIN_METADATA = {
    "bitcoin": {"symbol": "btc", "name": "Bitcoin", "market_symbol": "BTCUSDT"},
    "ethereum": {"symbol": "eth", "name": "Ethereum", "market_symbol": "ETHUSDT"},
    "solana": {"symbol": "sol", "name": "Solana", "market_symbol": "SOLUSDT"},
}


def get_history_window(days: int) -> tuple[date, date]:
    end_date = datetime.now(timezone.utc).date() - timedelta(days=1)
    start_date = end_date - timedelta(days=days - 1)
    return start_date, end_date


def _coingecko_headers() -> dict[str, str]:
    api_key = get_settings().coingecko_demo_api_key
    return {"x-cg-demo-api-key": api_key} if api_key else {}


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
        headers=_coingecko_headers(),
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


def fetch_crypto_market_history(days: int) -> pd.DataFrame:
    start_date, end_date = get_history_window(days)
    start_ms = int(datetime.combine(start_date, time.min, tzinfo=timezone.utc).timestamp() * 1000)
    end_ms = int(datetime.combine(end_date + timedelta(days=1), time.min, tzinfo=timezone.utc).timestamp() * 1000) - 1

    rows = []
    for coin_id in get_settings().coin_ids:
        coin_meta = COIN_METADATA.get(coin_id)
        if coin_meta is None:
            raise ValueError(f"Kein historisches Binance-Mapping fuer Coin `{coin_id}` vorhanden.")

        next_start_ms = start_ms
        klines: list[list[str]] = []
        while next_start_ms <= end_ms:
            response = requests.get(
                "https://api.binance.com/api/v3/klines",
                params={
                    "symbol": coin_meta["market_symbol"],
                    "interval": "1d",
                    "startTime": next_start_ms,
                    "endTime": end_ms,
                    "limit": 1000,
                },
                timeout=30,
            )
            response.raise_for_status()
            batch = response.json()
            if not batch:
                break
            klines.extend(batch)
            next_start_ms = int(batch[-1][6]) + 1
            if len(batch) < 1000:
                break

        for kline in klines:
            open_ts = pd.to_datetime(int(kline[0]), unit="ms", utc=True)
            close_ts = pd.to_datetime(int(kline[6]), unit="ms", utc=True)
            open_price = float(kline[1])
            close_price = float(kline[4])
            rows.append(
                {
                    "run_ts": open_ts.normalize() + pd.Timedelta(hours=12),
                    "coin_id": coin_id,
                    "symbol": coin_meta["symbol"],
                    "name": coin_meta["name"],
                    "current_price": close_price,
                    "market_cap": float("nan"),
                    "total_volume": float(kline[7]),
                    "price_change_percentage_24h": ((close_price / open_price) - 1) * 100 if open_price else None,
                    "last_updated": close_ts,
                    "payload": {
                        "source": "binance_klines",
                        "symbol": coin_meta["market_symbol"],
                        "snapshot_date": str(open_ts.date()),
                        "open_price": open_price,
                        "high_price": float(kline[2]),
                        "low_price": float(kline[3]),
                        "close_price": close_price,
                        "base_volume": float(kline[5]),
                        "quote_volume": float(kline[7]),
                        "trade_count": int(kline[8]),
                    },
                }
            )

    return pd.DataFrame(rows).sort_values(["coin_id", "run_ts"]).reset_index(drop=True)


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


def _mode_or_none(series: pd.Series) -> int | None:
    mode = series.dropna().mode()
    if mode.empty:
        return None
    return int(mode.iloc[0])


def fetch_weather_history(days: int) -> pd.DataFrame:
    start_date, end_date = get_history_window(days)
    rows = []

    for city in get_settings().cities:
        response = requests.get(
            "https://archive-api.open-meteo.com/v1/archive",
            params={
                "latitude": city.latitude,
                "longitude": city.longitude,
                "start_date": str(start_date),
                "end_date": str(end_date),
                "hourly": ",".join(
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
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        hourly = pd.DataFrame(payload["hourly"])
        hourly["time"] = pd.to_datetime(hourly["time"], utc=True)
        hourly["snapshot_date"] = hourly["time"].dt.date

        daily = (
            hourly.groupby("snapshot_date", as_index=False)
            .agg(
                temperature_2m=("temperature_2m", "mean"),
                apparent_temperature=("apparent_temperature", "mean"),
                relative_humidity_2m=("relative_humidity_2m", "mean"),
                wind_speed_10m=("wind_speed_10m", "mean"),
                precipitation=("precipitation", "sum"),
                weather_code=("weather_code", _mode_or_none),
            )
            .sort_values("snapshot_date")
        )
        daily["run_ts"] = pd.to_datetime(daily["snapshot_date"], utc=True) + pd.Timedelta(hours=12)
        daily["city"] = city.name
        daily["latitude"] = city.latitude
        daily["longitude"] = city.longitude
        daily["payload"] = daily["snapshot_date"].apply(
            lambda value: {
                "source": "open_meteo_archive",
                "city": city.name,
                "snapshot_date": str(value),
            }
        )
        rows.append(
            daily[
                [
                    "run_ts",
                    "city",
                    "latitude",
                    "longitude",
                    "temperature_2m",
                    "apparent_temperature",
                    "relative_humidity_2m",
                    "wind_speed_10m",
                    "precipitation",
                    "weather_code",
                    "payload",
                ]
            ]
        )

    return pd.concat(rows, ignore_index=True)
