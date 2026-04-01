from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class City:
    name: str
    latitude: float
    longitude: float


@dataclass(frozen=True)
class Settings:
    postgres_host: str = os.getenv("POSTGRES_HOST", "localhost")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    postgres_db: str = os.getenv("POSTGRES_DB", "analytics")
    postgres_user: str = os.getenv("POSTGRES_USER", "analytics")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "analytics")
    coin_ids: tuple[str, ...] = tuple(
        item.strip() for item in os.getenv("COIN_IDS", "bitcoin,ethereum,solana").split(",") if item.strip()
    )
    vs_currency: str = os.getenv("VS_CURRENCY", "usd")
    history_days: int = int(os.getenv("HISTORY_DAYS", "180"))
    coingecko_demo_api_key: str = os.getenv("COINGECKO_DEMO_API_KEY", "")
    city_config_raw: str = os.getenv(
        "CITY_CONFIG",
        "Berlin:52.52:13.41;Paris:48.8566:2.3522;London:51.5072:-0.1276",
    )

    @property
    def cities(self) -> tuple[City, ...]:
        cities = []
        for raw_city in self.city_config_raw.split(";"):
            name, lat, lon = raw_city.split(":")
            cities.append(City(name=name, latitude=float(lat), longitude=float(lon)))
        return tuple(cities)


def get_settings() -> Settings:
    return Settings()
