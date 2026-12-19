"""Static pictures for the lessons (figures/*.png). Run after export_lab_data.py."""

from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402  (a matplotlib dependency)

from classlab import models, plots  # noqa: E402
from classlab.data import FEATURES, TWO_FEATURES, load, split_by_winter  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"


def lab():
    return json.loads((ROOT / "assets" / "data" / "lab.json").read_text(encoding="utf-8"))


def maps(family, values, titles):
    train, _ = split_by_winter(load())
    fitted = [getattr(models, family)(v).fit(train[TWO_FEATURES], train["snow"]) for v in values]
    return plots.plot_maps(fitted, train, titles)


def line():
    return plots.plot_hours(split_by_winter(load())[0], cut=lab()["comparison"]["cutoff"])


def curve():
    train, _ = split_by_winter(load())
    return plots.plot_curve(models.logistic().fit(train[["temp_c"]], train["snow"]), train)


def evidence():
    train, _ = split_by_winter(load())
    return plots.plot_bells(models.naive_bayes().fit(train[TWO_FEATURES], train["snow"]), train)


def threshold():
    train, test = split_by_winter(load())
    judge = models.logistic().fit(train[FEATURES], train["snow"])
    return plots.plot_roc(test["snow"], judge.predict_proba(test[FEATURES])[:, 1])


def split():
    return plots.plot_split(lab()["split"], 1 - lab()["counts"]["snow"])


def compare():
    return plots.plot_compare(lab()["comparison"]["rows"])


FIGURES = {
    "1-line": (line,),
    "2-curve": (curve,),
    "3-knn": (maps, "knn", (1, 25, 1001), ["k = 1", "k = 25", "k = 1001"]),
    "4-evidence": (evidence,),
    "5-tree": (maps, "tree", (1, 3, 25), ["1 question", "3 questions", "25 questions"]),
    "5-forest": (maps, "forest", (1, 200), ["1 tree", "200 trees"]),
    "6-svm": (maps, "svm", (0.01, 0.5, 200), ["gamma = 0.01", "gamma = 0.5", "gamma = 200"]),
    "6-boosting": (maps, "boosting", (1, 25, 400), ["1 small tree", "25 small trees", "400 small trees"]),
    "7-threshold": (threshold,),
    "8-split": (split,),
    "8-compare": (compare,),
}


def draw(name):
    make, *args = FIGURES[name]
    fig, buffer = make(*args), BytesIO()
    fig.savefig(buffer, dpi=130)
    plt.close(fig)
    # 128 colours are enough for these pictures and make the files much smaller.
    Image.open(buffer).convert("RGB").quantize(128, dither=Image.Dither.NONE).save(OUT / f"{name}.png", optimize=True)
    return (OUT / f"{name}.png").stat().st_size


def main():
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(6) as pool:
        sizes = list(pool.map(draw, FIGURES))
    print(f"{len(sizes)} figures, {sum(sizes) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
