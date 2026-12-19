"""Every number quoted in the lessons comes from the results, and every link and picture exists."""

from pathlib import Path
import json
import re

import pytest

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "assets" / "data" / "lab.json").read_text(encoding="utf-8"))
LESSONS = sorted((ROOT / "lessons").glob("*.md"))
PAGES = [*LESSONS, ROOT / "index.qmd", ROOT / "data.md", ROOT / "references.md", ROOT / "README.md"]


def pick(family, **want):
    (key, value), = want.items()
    return next(r for r in LAB[family] if r[key] == value)


ROWS = {r["name"]: r for r in LAB["comparison"]["rows"]}
SPLIT = {r["name"]: r for r in LAB["split"]}
RULE = LAB["comparison"]["rows"][0]
HONEST = [r["winters"] for r in LAB["comparison"]["rows"]]
CUT = {r[0]: r[1:] for r in LAB["threshold"]["rows"]}
P = "{:.1%}".format

QUOTED = [
    (1, P(RULE["test"])), (1, P(1 - LAB["counts"]["snow"])), (1, f"{LAB['comparison']['cutoff']} °C"),
    (1, "2,815"), (1, "2,223"), (1, "592"),
    (2, f"{-LAB['logistic']['a'] / LAB['logistic']['b']:.2f} °C"), (2, f"{LAB['logistic']['test']:.3f}"),
    *[(3, P(pick("knn", k=k)[s])) for k in (1, 51, 1001) for s in ("train", "test")],
    (4, P(LAB["bayes"]["test"])),
    (5, P(pick("tree", depth=3)["test"])), (5, P(pick("tree", depth=25)["train"])), (5, P(pick("tree", depth=25)["test"])),
    (5, P(pick("forest", trees=200)["test"])), (5, P(ROWS["Random Forest"]["test"])),
    (6, P(pick("boosting", rounds=10)["test"])),
    *[(7, f"| {t}% | {CUT[t][2]} | {CUT[t][1]} |") for t in (20, 50, 80)], (7, f"{LAB['threshold']['auc']:.3f}"),
    *[(8, P(r[s])) for r in SPLIT.values() for s in ("random", "winters")],
    (8, P(min(HONEST))), (8, P(max(HONEST))), (8, P(RULE["winters"])),
]


@pytest.mark.parametrize("lesson,number", QUOTED)
def test_quoted_numbers(lesson, number):
    assert number in LESSONS[lesson - 1].read_text(encoding="utf-8")


def test_claims_in_words():
    assert pick("forest", trees=200)["test"] < RULE["test"]  # "less than a single cut"
    assert SPLIT["The weather and the date"]["random"] > SPLIT["The weather"]["random"]
    assert SPLIT["The weather and the date"]["winters"] < SPLIT["The weather"]["winters"]
    assert max(HONEST) - RULE["winters"] < 0.01  # "hardly beat it"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_local_links_exist(page):
    text = page.read_text(encoding="utf-8")
    links = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text)
    for link in links:
        if re.match(r"https?:|#|mailto:", link):
            continue
        target = (page.parent / link.split("#")[0]).resolve()
        if target.suffix == ".html":
            target = target.with_suffix(".md")
        assert target.exists(), f"{page.name} -> {link}"


def test_lessons_load_the_graphs():
    names = {"line", "curve", "evidence", "threshold", "split", "compare", "knn", "tree", "forest", "svm", "boosting"}
    used = re.findall(r'data-lab="(\w+)"', "".join(p.read_text(encoding="utf-8") for p in LESSONS))
    assert set(used) == names and len(LESSONS) == 8
    assert all("../assets/lab.js" in p.read_text(encoding="utf-8") for p in LESSONS)
