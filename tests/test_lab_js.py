"""The arithmetic in assets/lab.js gives the same answers as scikit-learn (skipped when Node is not installed)."""

from pathlib import Path
import json
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import log_loss

from classlab import TWO_FEATURES, load, models, split_by_winter

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="Node is not installed")
LAB = json.loads((ROOT / "assets" / "data" / "lab.json").read_text(encoding="utf-8"))
TRAIN, _ = split_by_winter(load())
CELLS = [[-2.0, 60], [0.5, 80], [0.6, 95], [1.4, 70], [5.0, 99]]


@pytest.fixture(scope="module")
def js():
    code = """
      const m = require('./assets/lab.js'), L = require('./assets/data/lab.json'), P = L.train_points;
      const cells = %s;
      console.log(JSON.stringify({
        loss: [m.logLoss(P, L.logistic.a, L.logistic.b), m.logLoss(P, 0.5, -1)],
        bayes: cells.map(([t, h]) => m.bayes(L.bayes, t, h).snow),
        cut: m.count(P, (t, h) => m.lineSaysSnow(t, h, 0.65, 0)),
        lean: m.accuracy(m.count(P, (t, h) => m.lineSaysSnow(t, h, 1, 0.3))),
        decoded: Array.from(m.decode('0Uz')),
      }));
    """ % json.dumps(CELLS)
    out = subprocess.run([NODE, "-e", code], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def test_log_loss(js):
    for ours, (a, b) in zip(js["loss"], ((LAB["logistic"]["a"], LAB["logistic"]["b"]), (0.5, -1))):
        p = 1 / (1 + np.exp(-(a + b * TRAIN["temp_c"])))
        assert ours == pytest.approx(log_loss(TRAIN["snow"], p), rel=1e-3)


def test_naive_bayes(js):
    m = models.naive_bayes().fit(TRAIN[TWO_FEATURES], TRAIN["snow"])
    expected = m.predict_proba(pd.DataFrame(CELLS, columns=TWO_FEATURES))[:, 1]
    assert np.allclose(js["bayes"], expected, atol=2e-3)


def test_lines(js):
    guess = TRAIN["temp_c"] < 0.65
    c = js["cut"]
    assert (c["tp"], c["fp"]) == ((guess & (TRAIN["snow"] == 1)).sum(), (guess & (TRAIN["snow"] == 0)).sum())
    lean = TRAIN["temp_c"] < 1 + 0.3 * (90 - TRAIN["humidity_pct"]) / 10
    assert js["lean"] == pytest.approx((lean == TRAIN["snow"]).mean(), abs=2e-3)


def test_decode(js):
    assert js["decoded"] == pytest.approx([0, 30 / 61, 1], abs=1e-6)
