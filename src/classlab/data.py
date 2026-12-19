"""The dataset: hours of rain or snow near freezing at Windsor Airport, Ontario.

Based on Environment and Climate Change Canada data (see data/README.md in the repository).
"""

from pathlib import Path

import pandas as pd

FEATURES = ["temp_c", "humidity_pct", "pressure_kpa", "wind_kmh", "visibility_km"]
TWO_FEATURES = FEATURES[:2]  # the pair used in every picture
LABELS = {0: "rain", 1: "snow"}
TEST_WINTERS = ("2024-25", "2025-26")


def load():
    """One row per hour. `snow` is 1 for snow and 0 for rain."""
    df = pd.read_csv(Path(__file__).parent / "data" / "rain_or_snow_windsor.csv", parse_dates=["time"])
    df["days"] = (df["time"] - df["time"].min()).dt.total_seconds() / 86400
    return df


def split_by_winter(df, test=TEST_WINTERS):
    """Train on the early winters, test on the last two. No hour of a test winter is ever seen in training."""
    is_test = df["winter"].isin(test)
    return df[~is_test].reset_index(drop=True), df[is_test].reset_index(drop=True)
