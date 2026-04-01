select
  run_ts::date as snapshot_date,
  run_ts,
  coin_id,
  symbol,
  name,
  current_price,
  market_cap,
  total_volume,
  price_change_percentage_24h
from raw.crypto_market_snapshots