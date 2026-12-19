"""How to judge a classifier. The metrics are written out by hand; the tests compare them with scikit-learn."""

import numpy as np
from sklearn.base import clone
from sklearn.model_selection import GroupKFold, StratifiedKFold


def confusion(truth, guess):
    """Counts with snow as the positive class."""
    truth, guess = np.asarray(truth).astype(bool), np.asarray(guess).astype(bool)
    return {
        "tp": int((truth & guess).sum()),  # snow, called snow
        "fp": int((~truth & guess).sum()),  # rain, called snow
        "fn": int((truth & ~guess).sum()),  # snow, missed
        "tn": int((~truth & ~guess).sum()),  # rain, called rain
    }


def metrics(truth, guess):
    c = confusion(truth, guess)
    n = sum(c.values())
    called, actual = c["tp"] + c["fp"], c["tp"] + c["fn"]
    precision = c["tp"] / called if called else float("nan")
    recall = c["tp"] / actual if actual else float("nan")
    f1 = 2 * c["tp"] / (called + actual) if called + actual else float("nan")
    return {"accuracy": (c["tp"] + c["tn"]) / n, "precision": precision, "recall": recall, "f1": f1}


def roc_points(truth, prob, thresholds):
    """(false alarm rate, recall) for each threshold: snow is called when prob >= threshold."""
    truth, prob = np.asarray(truth).astype(bool), np.asarray(prob)
    return [((prob[~truth] >= t).mean(), (prob[truth] >= t).mean()) for t in thresholds]


def auc(truth, prob):
    """The chance that a random snow hour gets a higher probability than a random rain hour (ties count half)."""
    truth, prob = np.asarray(truth).astype(bool), np.asarray(prob)
    snow, rain = prob[truth][:, None], prob[~truth][None, :]
    return float((snow > rain).mean() + 0.5 * (snow == rain).mean())


def _score(model, X, y, folds):
    """Share of all rows classified correctly when each row is predicted by a model that did not train on it."""
    right = 0
    for train, test in folds:
        fitted = clone(model).fit(X.iloc[train], y.iloc[train])
        right += int((fitted.predict(X.iloc[test]) == y.iloc[test]).sum())
    return right / len(y)


def random_folds_score(model, df, features, seed=0):
    """Five random folds: neighbouring hours of the same storm land on both sides."""
    folds = StratifiedKFold(5, shuffle=True, random_state=seed).split(df[features], df["snow"])
    return _score(model, df[features], df["snow"], folds)


def unseen_winters_score(model, df, features):
    """Each winter is predicted by a model trained on the other winters only."""
    folds = GroupKFold(df["winter"].nunique()).split(df[features], df["snow"], df["winter"])
    return _score(model, df[features], df["snow"], folds)
