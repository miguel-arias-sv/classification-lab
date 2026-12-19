---
pagetitle: "The data: Canadian open data"
---

# The data: Canadian open data

Everything in this lab uses **open data from Canada**: the hourly weather observations of Windsor Airport, Ontario, published by
[Environment and Climate Change Canada](https://climate.weather.gc.ca) (ECCC).

| | |
|---|---|
| Source | *Climate - Hourly Observations*, [api.weather.gc.ca](https://api.weather.gc.ca/collections/climate-hourly) |
| Station | Windsor A, Ontario (climate identifier 6139530) |
| Period | Eight winters, 2018-19 to 2025-26 |
| Rows | 2,815 hours: 43.2% snow, 56.8% rain |
| File | [rain_or_snow_windsor.csv](https://github.com/miguel-arias-sv/classification-lab/blob/main/src/classlab/data/rain_or_snow_windsor.csv) |

## Columns

| Column | Meaning |
|---|---|
| `time` | Hour of the observation, local standard time |
| `winter` | The winter it belongs to, such as 2024-25 |
| `temp_c` | Air temperature, °C |
| `humidity_pct` | Relative humidity, % |
| `pressure_kpa` | Air pressure at the station, kPa |
| `wind_kmh` | Wind speed, km/h |
| `visibility_km` | Visibility, km |
| `weather` | What the official record says, such as "Snow" |
| `snow` | 1 for snow, 0 for rain. This is what we predict |

## What we changed

We kept the hours between −3 and 6 °C in which the record says clearly *rain* or *snow*. We left out hours with both at the
same time, freezing rain, and hours with a missing value. The script `tools/fetch_data.py` repeats every step from the official source.

## Limits

- **This makes the problem easier than real life.** Without freezing rain and mixed hours, everything below −1 °C is snow.
  A real road-weather system has to deal with them.
- It is one airport. The best cut for Windsor may not be the best for Calgary or St. John's.
- Visibility is partly a consequence of the snow, not only a clue about it.

## Terms

The data is **not** covered by the licenses of this repository. Based on Environment and Climate Change Canada data, used under
its [terms](https://climate.weather.gc.ca/prods_servs/attachment1_e.html): you can share it again if you don't charge for it, you
name the source, and whoever receives it accepts the same terms. It comes "as is". This project is not affiliated with or
endorsed by the Government of Canada.
