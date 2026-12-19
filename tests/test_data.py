"""The dataset is what the data page says it is, and no test winter leaks into training."""

from classlab import FEATURES, load, split_by_winter


def test_shape_and_labels():
    df = load()
    assert len(df) == 2815
    assert df["winter"].nunique() == 8
    assert round(df["snow"].mean(), 3) == 0.432
    assert df["time"].is_unique
    assert not df[[*FEATURES, "snow"]].isna().any().any()


def test_ranges():
    df = load()
    assert df["temp_c"].between(-3, 6).all()
    assert df["humidity_pct"].between(1, 100).all()
    assert df["pressure_kpa"].between(94, 106).all()
    assert (df["wind_kmh"] >= 0).all() and (df["visibility_km"] >= 0).all()


def test_label_follows_the_official_record():
    df = load()
    says_snow, says_rain = df["weather"].str.contains("Snow"), df["weather"].str.contains("Rain|Drizzle")
    assert (says_snow == (df["snow"] == 1)).all()
    assert not (says_snow & says_rain).any()
    assert not df["weather"].str.contains("Freezing Rain|Freezing Drizzle").any()


def test_split_shares_no_winter():
    train, test = split_by_winter(load())
    assert (len(train), len(test)) == (2223, 592)
    assert not set(train["winter"]) & set(test["winter"])
    assert train["time"].max() < test["time"].min()
