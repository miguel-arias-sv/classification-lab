---
pagetitle: "Lesson 3 · K-nearest neighbours"
---

# Lesson 3 · K-nearest neighbours

::: {.lesson-meta}
Reading: ISLP, section 2.2.3; Cover and Hart (1967) · Live graph: how many neighbours to ask
:::

::: {.art}
![](../assets/art/lesson-3.svg){fig-alt="Miguel's cartoon next to a point surrounded by its five nearest neighbours"}
:::

**In one sentence.** To classify a new hour, find the *k* most similar hours of the past and let them vote.

## Try it

Start with one neighbour and move to the right. Watch the border, and watch **the two scores**.

::: {.lab data-lab="knn"}
![Decision maps of nearest neighbours with 1, 25 and 1001 neighbours](../figures/3-knn.png)
:::


## How it works

There is no formula to fit. The model only keeps the data, and the choice of *k* does everything:

| Neighbours | Winters it studied | New winters | What happens |
|---|---|---|---|
| 1 | 94.2% | 88.2% | It copies the past, with its accidents. This is **overfitting** |
| 51 | 92.0% | 92.4% | A smooth border that also works on new winters |
| 1001 | 90.3% | 89.9% | Too many opinions, too simple. This is **underfitting** |

This is the most important picture of machine learning. As a model gets more complicated (here, as *k* gets smaller), the
score on the data it studied keeps going up. The score on **new** data goes up first, and then down.

::: {.callout-tip title="Put the features on the same scale"}
"Near" mixes degrees and percentages. Without scaling, 10 points of humidity would weigh more than 5 degrees of
temperature. That is why the code uses `StandardScaler` first.
:::

## In code

```python
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

model = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=51))
```

## When to use it

Good with few features and when similar cases really do have similar answers. It gets slow with a lot of data, and with
many features everything ends up being far from everything.

## Check yourself

Why is the score with *k* = 1 not exactly 100% on the winters it studied?

<details class="solution"><summary>Solution</summary>

The nearest neighbour of an hour in the training data is that same hour, so it should be perfect. But temperature
and humidity are rounded, and some hours have **the same two values and different answers**. No model can separate those.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
