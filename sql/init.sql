CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS mart;

CREATE TABLE IF NOT EXISTS raw.crypto_market_snapshots (
  run_ts TIMESTAMP NOT NULL,
  coin_id TEXT NOT NULL,
  symbol TEXT,
  name TEXT,
  current_price NUMERIC,
  market_cap NUMERIC,
  total_volume NUMERIC,
  price_change_percentage_24h NUMERIC,
  last_updated TIMESTAMP,
  payload JSONB
);

CREATE TABLE IF NOT EXISTS raw.weather_snapshots (
  run_ts TIMESTAMP NOT NULL,
  city TEXT NOT NULL,
  latitude NUMERIC,
  longitude NUMERIC,
  temperature_2m NUMERIC,
  apparent_temperature NUMERIC,
  relative_humidity_2m NUMERIC,
  wind_speed_10m NUMERIC,
  precipitation NUMERIC,
  weather_code INTEGER,
  payload JSONB
);