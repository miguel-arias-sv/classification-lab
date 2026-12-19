"""The metrics are written by hand in classlab.evaluate; scikit-learn must agree."""

import numpy as np
import pytest
from sklearn import metrics as sk

from classlab.evaluate import auc, confusion, metrics, roc_points


@pytest.mark.parametrize("seed", range(5))
def test_metrics_match_scikit_learn(seed):
    rng = np.random.default_rng(seed)
    truth = rng.random(400) < 0.3
    prob = np.round(np.clip(0.35 * truth + rng.random(400) * 0.7, 0, 1), 2)  # rounded, so there are ties
    guess = prob >= 0.5
    (tn, fp), (fn, tp) = sk.confusion_matrix(truth, guess)
    assert confusion(truth, guess) == {"tp": tp, "fp": fp, "fn": fn, "tn": tn}
    m = metrics(truth, guess)
    assert m["accuracy"] == pytest.approx(sk.accuracy_score(truth, guess))
    assert m["precision"] == pytest.approx(sk.precision_score(truth, guess))
    assert m["recall"] == pytest.approx(sk.recall_score(truth, guess))
    assert m["f1"] == pytest.approx(sk.f1_score(truth, guess))
    assert auc(truth, prob) == pytest.approx(sk.roc_auc_score(truth, prob))
    fpr, tpr, cuts = sk.roc_curve(truth, prob, drop_intermediate=False)
    ours = roc_points(truth, prob, cuts[1:])
    assert np.allclose(ours, np.column_stack([fpr, tpr])[1:])


def test_a_model_that_never_says_snow():
    m = metrics([1, 0, 0, 0], [0, 0, 0, 0])
    assert m["accuracy"] == 0.75 and m["recall"] == 0 and np.isnan(m["precision"])
