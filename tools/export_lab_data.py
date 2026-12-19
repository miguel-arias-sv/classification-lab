"""Train every model shown on the website and save what the live graphs need in assets/data/lab.json.

The browser never trains anything. It draws these saved results, so the graphs open at once on any phone and
show exactly what scikit-learn produced.

    python tools/export_lab_data.py
"""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json

import numpy as np
import pandas as pd

from classlab import models
from classlab.data import FEATURES, TEST_WINTERS, TWO_FEATURES, load, split_by_winter
from classlab.evaluate import auc, confusion, random_folds_score, unseen_winters_score

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "data" / "lab.json"

# The picture: temperature from -3 to 6 °C, humidity from 45 to 100 %
GRID = {"t0": -3.0, "t1": 6.0, "nt": 73, "h0": 45.0, "h1": 100.0, "nh": 45}
CODE = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"  # probability 0..1 in 62 steps

KS = [1, 3, 5, 9, 15, 25, 51, 101, 301, 1001]
DEPTHS = [1, 2, 3, 4, 5, 6, 8, 10, 15, 25]
TREES = [1, 3, 10, 30, 100, 200]
GAMMAS = [0.01, 0.05, 0.2, 0.5, 2, 10, 50, 200]
ROUNDS = [1, 3, 10, 25, 50, 100, 200, 400]
RULE = "One-line rule (temperature only)"
SPLIT_SETS = {"Only the date": ["days"], "The weather": FEATURES, "The weather and the date": [*FEATURES, "days"]}


def grid_frame():
    t = np.linspace(GRID["t0"], GRID["t1"], GRID["nt"])
    h = np.linspace(GRID["h0"], GRID["h1"], GRID["nh"])
    tt, hh = np.meshgrid(t, h)  # rows = humidity, from low to high
    return pd.DataFrame({"temp_c": tt.ravel(), "humidity_pct": hh.ravel()})


def encode(p):
    return "".join(CODE[i] for i in np.clip(np.rint(np.asarray(p) * 61), 0, 61).astype(int))


def picture(model, train, test, grid, **label):
    model.fit(train[TWO_FEATURES], train["snow"])
    p = model.predict_proba(grid)[:, 1] if hasattr(model, "predict_proba") else model.predict(grid)
    return {
        **label,
        "grid": encode(p),
        "train": round(float(model.score(train[TWO_FEATURES], train["snow"])), 4),
        "test": round(float(model.score(test[TWO_FEATURES], test["snow"])), 4),
    }


def points(df):
    return [[round(float(t), 1), int(h), int(s)] for t, h, s in zip(df["temp_c"], df["humidity_pct"], df["snow"])]


def logistic_curve(train, test):
    """One feature, temperature: P(snow) = 1 / (1 + exp(-(a + b * temp)))."""
    m = models.logistic().fit(train[["temp_c"]], train["snow"])
    scale, lr = m.named_steps["standardscaler"], m.named_steps["logisticregression"]
    b = float(lr.coef_[0, 0] / scale.scale_[0])
    a = float(lr.intercept_[0] - b * scale.mean_[0])
    bins = (train["temp_c"] * 2).round() / 2
    shares = train.groupby(bins)["snow"].agg(["mean", "size"]).reset_index()
    return {
        "a": round(a, 5), "b": round(b, 5),
        "bins": [[float(t), round(float(p), 4), int(n)] for t, p, n in shares.itertuples(index=False)],
        "train": round(float(m.score(train[["temp_c"]], train["snow"])), 4),
        "test": round(float(m.score(test[["temp_c"]], test["snow"])), 4),
    }


def bayes(train, test):
    m = models.naive_bayes().fit(train[TWO_FEATURES], train["snow"])
    return {
        "prior": [round(float(v), 5) for v in m.class_prior_],
        "mean": np.round(m.theta_, 5).tolist(),  # [rain, snow] x [temperature, humidity]
        "var": np.round(m.var_, 5).tolist(),
        "train": round(float(m.score(train[TWO_FEATURES], train["snow"])), 4),
        "test": round(float(m.score(test[TWO_FEATURES], test["snow"])), 4),
    }


def thresholds(train, test):
    m = models.logistic().fit(train[FEATURES], train["snow"])
    p = m.predict_proba(test[FEATURES])[:, 1]
    rows = []
    for t in range(1, 100):
        c = confusion(test["snow"], p >= t / 100)
        rows.append([t, c["tp"], c["fp"], c["fn"], c["tn"]])
    return {"rows": rows, "auc": round(auc(test["snow"], p), 4)}


def compare_one(name):
    """One model, scored three ways. The one-line rule only sees temperature and learns a single cut."""
    make, cols = (models.one_rule, ["temp_c"]) if name == RULE else (models.MODELS[name], FEATURES)
    df = load()
    train, test = split_by_winter(df)
    fitted = make().fit(train[cols], train["snow"])
    return {
        "name": name,
        "random": round(random_folds_score(make(), df, cols), 4),
        "winters": round(unseen_winters_score(make(), df, cols), 4),
        "test": round(float(fitted.score(test[cols], test["snow"])), 4),
    }


def split_one(item):
    """The same Random Forest, given only the date, or the weather, or both."""
    name, cols = item
    df = load()
    return {
        "name": name,
        "random": round(random_folds_score(models.forest(), df, cols), 4),
        "winters": round(unseen_winters_score(models.forest(), df, cols), 4),
    }


def picture_one(item):
    family, param, value = item
    train, test = split_by_winter(load())
    return picture(getattr(models, family)(value), train, test, grid_frame(), **{param: value})


def build():
    df = load()
    train, test = split_by_winter(df)
    jobs = [("knn", "k", v) for v in KS] + [("tree", "depth", v) for v in DEPTHS]
    jobs += [("forest", "trees", v) for v in TREES] + [("svm", "gamma", v) for v in GAMMAS]
    jobs += [("boosting", "rounds", v) for v in ROUNDS]
    with ProcessPoolExecutor(6) as pool:
        compared = pool.map(compare_one, [RULE, *models.MODELS])
        split = pool.map(split_one, SPLIT_SETS.items())
        pictures = {}
        for (family, _, _), pic in zip(jobs, pool.map(picture_one, jobs)):
            pictures.setdefault(family, []).append(pic)
        compared, split = list(compared), list(split)
    rule = models.one_rule().fit(train[["temp_c"]], train["snow"])
    return {
        "about": "Based on Environment and Climate Change Canada data. Windsor A, Ontario, 2018-2026.",
        "counts": {
            "hours": len(df), "train": len(train), "test": len(test), "winters": int(df["winter"].nunique()),
            "snow": round(float(df["snow"].mean()), 4), "test_snow": round(float(test["snow"].mean()), 4),
            "test_winters": list(TEST_WINTERS),
        },
        "grid": GRID,
        "train_points": points(train),
        "test_points": points(test),
        "logistic": logistic_curve(train, test),
        "logistic_two": picture(models.logistic(), train, test, grid_frame()),
        "bayes": bayes(train, test),
        **pictures,
        "threshold": thresholds(train, test),
        "comparison": {"cutoff": round(float(rule.tree_.threshold[0]), 2), "rows": compared},
        "split": split,
    }


if __name__ == "__main__":
    lab = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(lab, separators=(",", ":"), ensure_ascii=False), encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1024:.0f} KB")
    for key in ("knn", "tree", "forest", "svm", "boosting"):
        print(key, [(next(iter(r.values())), r["train"], r["test"]) for r in lab[key]])
    print("logistic", {k: v for k, v in lab["logistic"].items() if k != "bins"}, lab["logistic_two"]["test"])
    print("bayes", lab["bayes"])
    print("threshold auc", lab["threshold"]["auc"], lab["threshold"]["rows"][49])
    print(json.dumps(lab["comparison"], indent=1, ensure_ascii=False))
    print(json.dumps(lab["split"], indent=1))
