"""Rebuild src/classlab/data/rain_or_snow_windsor.csv from the official source.

Source: "Climate - Hourly Observations", Environment and Climate Change Canada, https://api.weather.gc.ca
Station: Windsor A, Ontario (climate identifier 6139530).

    python tools/fetch_data.py            # download (about 30 seconds), then build
    python tools/fetch_data.py raw.json   # build from a file downloaded earlier
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
import urllib.parse
import urllib.request

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "classlab" / "data" / "rain_or_snow_windsor.csv"
API = "https://api.weather.gc.ca/collections/climate-hourly/items?"
STATION = "6139530"
FIRST, LAST = "2018-11-01", "2026-06-30"  # eight complete winters
COLUMNS = {
    "TEMP": "temp_c",
    "RELATIVE_HUMIDITY": "humidity_pct",
    "STATION_PRESSURE": "pressure_kpa",
    "WIND_SPEED": "wind_kmh",
    "VISIBILITY": "visibility_km",
}


def download_year(year):
    query = urllib.parse.urlencode(
        {
            "f": "json",
            "limit": 10000,
            "CLIMATE_IDENTIFIER": STATION,
            "LOCAL_YEAR": year,
            "skipGeometry": "true",
            "properties": ",".join(["LOCAL_DATE", *COLUMNS, "WEATHER_ENG_DESC"]),
        }
    )
    with urllib.request.urlopen(API + query, timeout=120) as reply:
        return [f["properties"] for f in json.load(reply)["features"]]


def build(rows):
    df = pd.DataFrame(rows)
    df["time"] = pd.to_datetime(df["LOCAL_DATE"])
    df = df[df["time"].between(FIRST, LAST + " 23:59")]
    text = df["WEATHER_ENG_DESC"].fillna("")
    has_rain, has_snow = text.str.contains("Rain"), text.str.contains("Snow")
    # Keep hours that are clearly one or the other: no "Rain,Snow" and no freezing rain.
    rain = has_rain & ~has_snow & ~text.str.contains("Freezing")
    snow = has_snow & ~has_rain
    df = df[rain | snow].dropna(subset=list(COLUMNS)).rename(columns=COLUMNS)
    df["snow"] = df["WEATHER_ENG_DESC"].str.contains("Snow").astype(int)
    # Far from freezing the answer is obvious, so keep the hours where the question is interesting.
    df = df[df["temp_c"].between(-3, 6)].sort_values("time").drop_duplicates("time")
    start = (df["time"] - pd.DateOffset(months=6)).dt.year  # a winter runs from July to June
    df["winter"] = start.astype(str) + "-" + ((start + 1) % 100).astype(str).str.zfill(2)
    df["weather"] = df["WEATHER_ENG_DESC"]
    df["time"] = df["time"].dt.strftime("%Y-%m-%d %H:%M")
    return df[["time", "winter", *COLUMNS.values(), "weather", "snow"]]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        rows = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    else:
        with ThreadPoolExecutor(4) as pool:
            rows = [r for year in pool.map(download_year, range(2018, 2027)) for r in year]
    table = build(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False, lineterminator="\n")
    print(f"{len(table)} hours, {table['snow'].mean():.1%} snow, {table['winter'].nunique()} winters -> {OUT.name}")
