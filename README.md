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
- Default-Ansicht: `http://localhost:3000/d/market-weather-overview/market-weather-overview?orgId=1&from=now-180d&to=now`

## Dashboard Highlights

- KPI-Karten fuer Bitcoin Last Close, 30D Return, 30D BTC/Temperatur-Korrelation und Latest Combined Volume
- Preis-Chart fuer BTC, ETH und SOL ueber 180 Tage
- Relative Performance mit Startindex `100`
- Separater Volumen-Chart und kombinierter Weather-Chart fuer Temperatur, gefuehlte Temperatur und Niederschlag
