---
pagetitle: "Lesson 2 · Logistic regression"
---

# Lesson 2 · Logistic regression

::: {.lesson-meta}
Reading: ISLP, section 4.3; Cox (1958) · Live graph: fit the curve by hand
:::

::: {.art}
![](../assets/art/lesson-2.svg){fig-alt="Miguel's cartoon next to an S-shaped curve that crosses 50 percent"}
:::

**In one sentence.** Logistic regression turns a weighted sum of the features into a probability between 0 and 1,
using an S-shaped curve.

## Try it

Each grey dot is the share of hours with snow at that temperature (bigger dot, more hours). Move the two sliders until
the curve follows the dots and the **loss** is as small as you can make it.

::: {.lab data-lab="curve"}
![Share of snow hours by temperature with the fitted logistic curve](../figures/2-curve.png)
:::


## How it works

A straight line would give probabilities below 0 or above 1. The logistic function bends it:

$$P(\text{snow}) = \frac{1}{1 + e^{-(a + b \cdot \text{temperature})}}$$

- $b$ says how steep the change is. Here it is negative: warmer means less snow.
- The curve crosses 50% at $-a/b$. In our data, at **0.56 °C**.
- The computer chooses the $a$ and $b$ that make the loss smallest. The loss (*log loss*) punishes being **sure and
  wrong** much more than being unsure.

With more features, we only add more terms: $a + b_1 x_1 + b_2 x_2 + \dots$

## In code

```python
from classlab import load, models, split_by_winter

train, test = split_by_winter(load())
model = models.logistic().fit(train[["temp_c"]], train["snow"])   # scikit-learn's LogisticRegression
model.score(test[["temp_c"]], test["snow"])                       # 0.921
```

## When to use it

It is the first model I would try. It is fast, it gives probabilities, and you can **explain each
coefficient**. Its limit is that the border is always a straight line, unless you add new features yourself.

## Check yourself

One hour has $a + b \cdot \text{temperature} = 0$. What is the probability of snow?

<details class="solution"><summary>Solution</summary>

$1 / (1 + e^0) = 1/2$. Zero is exactly the border: positive means snow, negative means rain.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
