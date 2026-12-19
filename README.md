<p align="center"><img src="assets/art/hero.svg" width="820" alt="Miguel's cartoon under a red umbrella in front of a bridge: rain on the left, snow on the right"></p>

# classification-lab

**Classification algorithms you can move.** It is just above 0 °C in Windsor, Ontario, and something is falling: is it rain or snow?
Eight short lessons answer the same question with seven algorithms. Move a slider and see each model change its mind.

🍁 **Built with Canadian open data**: 2,815 real hours of weather from Windsor Airport, by Environment and Climate Change Canada.

## Start here

| I want to... | Go to | Needs |
|---|---|---|
| Read the lessons and move the graphs | [the website](https://miguel-arias-sv.github.io/classification-lab/) | a browser |
| Run and change the code | [the notebook in Colab](https://colab.research.google.com/github/miguel-arias-sv/classification-lab/blob/main/notebooks/classification-lab.ipynb) | a Google account (or any Jupyter) |
| Read a lesson as plain text | [lessons/](lessons/) | nothing |
| Know where the data comes from | [data.md](data.md) | nothing |

## The lessons

| | Lesson | What you move |
|---|---|---|
| 1 | [What classification is](lessons/1-what-is-classification.md) | the border between rain and snow |
| 2 | [Logistic regression](lessons/2-logistic-regression.md) | the S-shaped curve |
| 3 | [K-nearest neighbours](lessons/3-nearest-neighbours.md) | how many neighbours vote |
| 4 | [Naive Bayes](lessons/4-naive-bayes.md) | the evidence |
| 5 | [Trees and Random Forest](lessons/5-trees-and-forests.md) | the number of questions and trees |
| 6 | [Support vector machines and boosting](lessons/6-margins-and-boosting.md) | the shape of the road, the number of corrections |
| 7 | [Judging a classifier](lessons/7-judging-a-classifier.md) | the threshold |
| 8 | [How you split the data matters](lessons/8-how-you-split-matters.md) | the way of testing |

## What I found

- **A rule of one line gets 91%** ("snow if it is 0.65 °C or less"). The advanced models hardly beat it.
- **A model that knows only the date gets 90% with a random split, and 57% on winters it has never seen**: the same as always saying
  "rain". The way you test can matter more than the algorithm you choose.

<p align="center"><img src="figures/8-split.png" width="640" alt="Random Forest accuracy with a random split and with unseen winters, for three sets of features"></p>

## What is inside

```
lessons/       8 lessons in Markdown
src/classlab/  the data, the models and the metrics: one small package behind every number
assets/        the live graphs (plain JavaScript, no libraries), the saved results and the illustrations
notebooks/     the Colab notebook (built by tools/build_notebook.py)
tests/         the models are trained again and compared with what the website shows
tools/         scripts to rebuild the data, the results, the figures and the illustrations
```

The models are trained beforehand, so the pages are light and open at once, also on a phone.

## Build it yourself

```bash
pip install -e ".[dev]"
pytest                            # data, metrics, saved results, numbers in the text
python tools/export_lab_data.py   # train the models again and save what the website draws
python tools/make_figures.py      # static figures
quarto render                     # the website, into _site/
```

## Credits and license

Based on Environment and Climate Change Canada data; the data keeps [its own terms](data.md#terms). Main reading: James, Witten, Hastie,
Tibshirani and Taylor (2023), *An Introduction to Statistical Learning: with Applications in Python*. All the [references](references.md).
Drafted with the help of Claude (Anthropic) and checked by the test suite. The cartoon is me, Miguel.

Text and figures: CC BY 4.0. Code: MIT. The cartoon of Miguel: all rights reserved. See [LICENSE](LICENSE). To cite: [CITATION.cff](CITATION.cff).
