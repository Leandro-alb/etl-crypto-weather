from __future__ import annotations

import argparse
import os
import subprocess

try:
    from .api_clients import fetch_crypto_market_history, fetch_weather_history, get_history_window
    from .config import PROJECT_ROOT, get_settings
    from .database import delete_date_range, healthcheck, write_dataframe
except ImportError:
    from api_clients import fetch_crypto_market_history, fetch_weather_history, get_history_window
    from config import PROJECT_ROOT, get_settings
    from database import delete_date_range, healthcheck, write_dataframe


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Backfill historical crypto and weather data.")
    parser.add_argument("--days", type=int, default=get_settings().history_days, help="Number of full past days to backfill.")
    parser.add_argument(
        "--skip-dbt",
        action="store_true",
        help="Load raw history only and skip dbt run/test refresh.",
    )
    return parser.parse_args()


def run_dbt() -> None:
    env = os.environ.copy()
    env["DBT_PROFILES_DIR"] = str(PROJECT_ROOT / "profiles")
    dbt_bin = PROJECT_ROOT / ".venv" / "bin" / "dbt"
    dbt_cmd = [str(dbt_bin)] if dbt_bin.exists() else ["dbt"]
    subprocess.run(dbt_cmd + ["run"], cwd=PROJECT_ROOT, env=env, check=True)
    subprocess.run(dbt_cmd + ["test"], cwd=PROJECT_ROOT, env=env, check=True)


def main() -> None:
    args = parse_args()
    if args.days < 2:
        raise ValueError("--days muss mindestens 2 sein.")

    settings = get_settings()
    start_date, end_date = get_history_window(args.days)

    healthcheck()
    crypto_df = fetch_crypto_market_history(args.days)
    weather_df = fetch_weather_history(args.days)

    delete_date_range(
        table_name="crypto_market_snapshots",
        key_column="coin_id",
        key_values=list(settings.coin_ids),
        start_date=start_date,
        end_date=end_date,
    )
    delete_date_range(
        table_name="weather_snapshots",
        key_column="city",
        key_values=[city.name for city in settings.cities],
        start_date=start_date,
        end_date=end_date,
    )

    crypto_rows = write_dataframe(crypto_df, "crypto_market_snapshots")
    weather_rows = write_dataframe(weather_df, "weather_snapshots")

    print(
        f"Historischer Backfill geladen: {crypto_rows} Crypto-Zeilen, "
        f"{weather_rows} Weather-Zeilen fuer {start_date} bis {end_date}."
    )

    if not args.skip_dbt:
        run_dbt()
        print("dbt run und dbt test erfolgreich abgeschlossen.")


if __name__ == "__main__":
    main()
