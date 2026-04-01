# ETL Pipeline: Crypto + Weather APIs

Dieses Projekt extrahiert Markt- und Wetterdaten aus öffentlichen APIs, lädt sie nach PostgreSQL, transformiert sie mit dbt und visualisiert Ergebnisse in Grafana.

## Stack

- Prefect
- PostgreSQL
- dbt-core / dbt-postgres
- Grafana
- requests

## Setup

```bash
cp .env.example .env
docker compose up -d
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python src/etl_flow.py
export DBT_PROFILES_DIR=$(pwd)/profiles
dbt run
dbt test
```

## Historischer Backfill

Für echte Zeitreihen im Dashboard kannst du mehrere Monate historischer Daten nachladen:

```bash
source .venv/bin/activate
python src/backfill_history.py --days 180
```

Das lädt echte historische Binance-Tageskurse fuer BTC/ETH/SOL und Open-Meteo-Wetterdaten und aktualisiert danach automatisch die dbt-Marts.

## Grafana

- URL: `http://localhost:3000`
- User: `admin`
- Passwort: `admin`
