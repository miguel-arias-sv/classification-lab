"""Build notebooks/classification-lab.ipynb from the cells below.

    python tools/build_notebook.py

The notebook installs classlab from GitHub when it is missing, so it runs in Colab as it is.
"""

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
REPO = "miguel-arias-sv/classification-lab"
SITE = "https://miguel-arias-sv.github.io/classification-lab"

CELLS = [
    ("md", f"""# Rain or snow? Classification algorithms you can move

The notebook of [classification-lab]({SITE}). Run the setup cell, then any section. Move the sliders, or change the numbers in the
code and run the cell again.

**The data is Canadian open data**: 2,815 hours of rain or snow at Windsor Airport, Ontario. Based on Environment and Climate
Change Canada data ([source, terms and limits]({SITE}/data.html))."""),
    ("code", f"""# Setup: installs the classlab package (a few seconds in Colab), then loads it.
try:
    import classlab
except ImportError:
    %pip install -q "git+https://github.com/{REPO}"
    import classlab

import matplotlib.pyplot as plt
import pandas as pd
from ipywidgets import FloatSlider, SelectionSlider, interact
from classlab import FEATURES, TWO_FEATURES, load, models, plots, split_by_winter
from classlab.evaluate import confusion, metrics, random_folds_score, unseen_winters_score

df = load()
train, test = split_by_winter(df)
print(len(train), "hours to learn from,", len(test), "hours from two new winters to test")
df.head()"""),
    ("md", f"## 1 · What classification is\nWhere would you put the line? [Lesson]({SITE}/lessons/1-what-is-classification.html)"),
    ("code", """@interact(cut=FloatSlider(value=2, min=-3, max=6, step=0.1, description="Snow below", continuous_update=False))
def show(cut):
    right = ((train["temp_c"] < cut) == train["snow"]).mean()
    plots.plot_hours(train, cut); plt.show()
    print(f"{right:.1%} of the training hours are right")"""),
    ("md", f"## 2 · Logistic regression\nThe S-shaped curve. [Lesson]({SITE}/lessons/2-logistic-regression.html)"),
    ("code", """curve = models.logistic().fit(train[["temp_c"]], train["snow"])
plots.plot_curve(curve, train); plt.show()
print(f"New winters: {curve.score(test[['temp_c']], test['snow']):.1%}")"""),
    ("md", f"""## 3, 5 and 6 · How complicated should a model be?
One helper for every algorithm: it trains on the first six winters, draws the map and prints the two scores.
Lessons: [neighbours]({SITE}/lessons/3-nearest-neighbours.html), [trees]({SITE}/lessons/5-trees-and-forests.html),
[SVM and boosting]({SITE}/lessons/6-margins-and-boosting.html)."""),
    ("code", """def explore(model, title):
    model.fit(train[TWO_FEATURES], train["snow"])
    plots.plot_map(model, train, title); plt.show()
    print(f"Winters it studied: {model.score(train[TWO_FEATURES], train['snow']):.1%}")
    print(f"New winters:        {model.score(test[TWO_FEATURES], test['snow']):.1%}")

def options(values, value, name):
    return SelectionSlider(options=values, value=value, description=name, continuous_update=False)

@interact(k=options([1, 3, 5, 9, 15, 25, 51, 101, 301, 1001], 25, "k"))
def neighbours(k):
    explore(models.knn(k), f"{k} nearest neighbours")"""),
    ("code", """@interact(depth=options([1, 2, 3, 4, 5, 8, 15, 25], 3, "questions"))
def one_tree(depth):
    explore(models.tree(depth), f"One tree, {depth} questions in a row")"""),
    ("code", """@interact(trees=options([1, 3, 10, 30, 100], 30, "trees"))
def many_trees(trees):
    explore(models.forest(trees), f"Random Forest, {trees} trees")"""),
    ("code", """@interact(gamma=options([0.01, 0.05, 0.2, 0.5, 2, 10, 50, 200], 0.5, "gamma"))
def road(gamma):
    explore(models.svm(gamma), f"Support vector machine, gamma = {gamma}")"""),
    ("code", """@interact(rounds=options([1, 3, 10, 25, 50, 100, 200, 400], 25, "small trees"))
def corrections(rounds):
    explore(models.boosting(rounds), f"Gradient boosting, {rounds} small trees")"""),
    ("md", f"## 4 · Naive Bayes\nOne bell curve per class and per measurement. [Lesson]({SITE}/lessons/4-naive-bayes.html)"),
    ("code", """bayes = models.naive_bayes().fit(train[TWO_FEATURES], train["snow"])
plots.plot_bells(bayes, train); plt.show()
hour = pd.DataFrame({"temp_c": [0.5], "humidity_pct": [80]})
print(f"Chance of snow at 0.5 °C and 80% humidity: {bayes.predict_proba(hour)[0, 1]:.0%}")"""),
    ("md", f"## 7 · Judging a classifier\nThe model gives a chance of snow. You decide how much is enough. [Lesson]({SITE}/lessons/7-judging-a-classifier.html)"),
    ("code", """judge = models.logistic().fit(train[FEATURES], train["snow"])
chance = judge.predict_proba(test[FEATURES])[:, 1]
plots.plot_roc(test["snow"], chance); plt.show()

@interact(threshold=FloatSlider(value=0.5, min=0.05, max=0.95, step=0.05, continuous_update=False))
def decide(threshold):
    print(confusion(test["snow"], chance >= threshold))
    print({k: f"{v:.1%}" for k, v in metrics(test["snow"], chance >= threshold).items()})"""),
    ("md", f"## 8 · How you split matters\nA model that knows only the date. [Lesson]({SITE}/lessons/8-how-you-split-matters.html)"),
    ("code", """forest = models.forest(50)
for name, cols in {"Only the date": ["days"], "The weather": FEATURES}.items():
    print(f"{name:14}  random hours {random_folds_score(forest, df, cols):.1%}   unseen winters {unseen_winters_score(forest, df, cols):.1%}")"""),
    ("md", """## Your turn
1. Try `["pressure_kpa", "wind_kmh"]` as the only features. How far do you get without the temperature?
2. Train on one winter instead of six. Which algorithm suffers the most?
3. Choose *k* without looking at the test winters: leave out one training winter at a time with `unseen_winters_score(models.knn(k), train, TWO_FEATURES)`."""),
]


def main():
    nb = nbf.v4.new_notebook()
    nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}
    for i, (kind, source) in enumerate(CELLS):
        cell = (nbf.v4.new_markdown_cell if kind == "md" else nbf.v4.new_code_cell)(source)
        cell["id"] = f"cell-{i:02d}"
        nb.cells.append(cell)
    out = ROOT / "notebooks" / "classification-lab.ipynb"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        nbf.write(nb, f)
    print(out.name, len(nb.cells), "cells")


if __name__ == "__main__":
    main()
