select
  run_ts::date as snapshot_date,
  run_ts,
  city,
  latitude,
  longitude,
  temperature_2m,
  apparent_temperature,
  relative_humidity_2m,
  wind_speed_10m,
  precipitation,
  weather_code
from raw.weather_snapshots