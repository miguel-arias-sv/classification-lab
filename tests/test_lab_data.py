"""assets/data/lab.json is what the website draws. Train the models again and compare."""

from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from classlab import FEATURES, TWO_FEATURES, load, models, split_by_winter
from classlab.evaluate import auc, confusion, random_folds_score, unseen_winters_score

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "assets" / "data" / "lab.json").read_text(encoding="utf-8"))
CODE = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
TRAIN, TEST = split_by_winter(load())
# Scores are exact on one machine; other systems and scikit-learn versions may flip a few borderline hours.
NEAR = 0.006

PICTURES = [(f, p, i) for f, p in (("knn", "k"), ("tree", "depth"), ("forest", "trees"), ("svm", "gamma"), ("boosting", "rounds"))
            for i in range(len(LAB[f]))]


@pytest.mark.parametrize("family,param,i", PICTURES)
def test_scores_and_map(family, param, i):
    row = LAB[family][i]
    m = getattr(models, family)(row[param]).fit(TRAIN[TWO_FEATURES], TRAIN["snow"])
    assert row["train"] == pytest.approx(m.score(TRAIN[TWO_FEATURES], TRAIN["snow"]), abs=NEAR)
    assert row["test"] == pytest.approx(m.score(TEST[TWO_FEATURES], TEST["snow"]), abs=2 * NEAR)
    g = LAB["grid"]
    assert len(row["grid"]) == g["nt"] * g["nh"]
    rng = np.random.default_rng(i)
    a, b = rng.integers(0, g["nt"], 150), rng.integers(0, g["nh"], 150)
    cells = pd.DataFrame({"temp_c": np.linspace(g["t0"], g["t1"], g["nt"])[a], "humidity_pct": np.linspace(g["h0"], g["h1"], g["nh"])[b]})
    says = m.predict(cells)
    drawn = np.array([CODE.index(row["grid"][q * g["nt"] + p]) / 61 > 0.5 for p, q in zip(a, b)])
    assert (drawn == says).mean() > 0.95


def test_logistic_curve():
    m = models.logistic().fit(TRAIN[["temp_c"]], TRAIN["snow"])
    t = np.linspace(-3, 6, 50)
    ours = 1 / (1 + np.exp(-(LAB["logistic"]["a"] + LAB["logistic"]["b"] * t)))
    assert np.allclose(ours, m.predict_proba(pd.DataFrame({"temp_c": t}))[:, 1], atol=1e-3)


def test_threshold_table():
    prob = models.logistic().fit(TRAIN[FEATURES], TRAIN["snow"]).predict_proba(TEST[FEATURES])[:, 1]
    assert LAB["threshold"]["auc"] == pytest.approx(auc(TEST["snow"], prob), abs=1e-3)
    for pct, tp, fp, fn, tn in LAB["threshold"]["rows"]:
        c = confusion(TEST["snow"], prob >= pct / 100)
        assert max(abs(c["tp"] - tp), abs(c["fp"] - fp), abs(c["fn"] - fn), abs(c["tn"] - tn)) <= 1
        assert tp + fp + fn + tn == len(TEST)


@pytest.mark.parametrize("row", [r for r in LAB["comparison"]["rows"] if not r["name"].startswith("One-line")], ids=lambda r: r["name"])
def test_comparison(row):
    df, m = load(), models.make_model(row["name"])
    assert row["random"] == pytest.approx(random_folds_score(m, df, FEATURES), abs=NEAR)
    assert row["winters"] == pytest.approx(unseen_winters_score(m, df, FEATURES), abs=NEAR)


def test_one_line_rule():
    row, df = LAB["comparison"]["rows"][0], load()
    cut = LAB["comparison"]["cutoff"]
    assert row["test"] == pytest.approx(((TEST["temp_c"] <= cut) == TEST["snow"]).mean(), abs=1e-4)
    assert row["winters"] == pytest.approx(unseen_winters_score(models.one_rule(), df, ["temp_c"]), abs=NEAR)


def test_the_date_alone_fools_a_random_split():
    df = load()
    always_rain = 1 - df["snow"].mean()
    assert random_folds_score(models.forest(50), df, ["days"]) > 0.87
    assert unseen_winters_score(models.forest(50), df, ["days"]) < always_rain + 0.05
