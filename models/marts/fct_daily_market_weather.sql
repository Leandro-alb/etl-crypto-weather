with crypto as (
  select
    snapshot_date,
    max(case when coin_id = 'bitcoin' then current_price end) as bitcoin_price_usd,
    max(case when coin_id = 'ethereum' then current_price end) as ethereum_price_usd,
    max(case when coin_id = 'solana' then current_price end) as solana_price_usd,
    sum(total_volume) as combined_volume_usd
  from {{ ref('stg_crypto_market') }}
  group by 1
),
weather as (
  select
    snapshot_date,
    avg(temperature_2m) as avg_temperature_c,
    avg(apparent_temperature) as avg_apparent_temperature_c,
    avg(relative_humidity_2m) as avg_relative_humidity_pct,
    avg(wind_speed_10m) as avg_wind_speed_kmh,
    sum(precipitation) as total_precipitation_mm
  from {{ ref('stg_weather') }}
  group by 1
)
select
  coalesce(c.snapshot_date, w.snapshot_date) as snapshot_date,
  c.bitcoin_price_usd,
  c.ethereum_price_usd,
  c.solana_price_usd,
  c.combined_volume_usd,
  w.avg_temperature_c,
  w.avg_apparent_temperature_c,
  w.avg_relative_humidity_pct,
  w.avg_wind_speed_kmh,
  w.total_precipitation_mm
from crypto c
full outer join weather w
  on c.snapshot_date = w.snapshot_date
order by 1