---
pagetitle: "Lesson 7 · Judging a classifier"
---

# Lesson 7 · Judging a classifier

::: {.lesson-meta}
Reading: ISLP, section 4.4.2; Fawcett (2006) · Live graph: choose the threshold
:::

::: {.art}
![](../assets/art/lesson-7.svg){fig-alt="Miguel's cartoon next to four boxes with right and wrong answers"}
:::

**In one sentence.** There are two ways of being wrong, they don't cost the same, and accuracy hides which one you
are making.

## Try it

The model is logistic regression with the five features. It gives a chance of snow, and **you** decide how much is
enough to say "snow".

::: {.lab data-lab="threshold"}
![ROC curve with the thresholds 20, 50 and 80 percent marked](../figures/7-threshold.png)
:::


## The four boxes

That table is the **confusion matrix**. Everything else comes from it:

- **Recall**: of the hours with snow, how many did we catch?
- **Precision**: when we said snow, how often was it true?
- **Accuracy**: how many answers were right, of both kinds.

| Say snow from | Snow missed | False alarms | Good for |
|---|---|---|---|
| 20% | 5 | 56 | Someone who salts the roads: missing snow is dangerous |
| 50% | 24 | 24 | Both mistakes cost the same |
| 80% | 65 | 5 | Someone who pays a lot for every false alarm |

The model is the same in the three rows. Only the decision changes. Choosing it belongs to the person who lives with the
consequences, not to the algorithm.

## One number for all the thresholds

The **ROC curve** shows every threshold at once. The area under it (AUC) is the chance that a random snow hour
receives a higher probability than a random rain hour. Here it is 0.982. Guessing gives 0.5.

::: {.callout-important title="When one class is rare"}
Suppose only 1 in 100 emails is fraud. A model that never says "fraud" has 99% accuracy and is useless. With uneven
classes, look at precision and recall, and say how common each class is.
:::

## In code

```python
from classlab import FEATURES, metrics, models

model = models.logistic().fit(train[FEATURES], train["snow"])
chance = model.predict_proba(test[FEATURES])[:, 1]
metrics(test["snow"], chance >= 0.2)
```

## Check yourself

Can you get 100% recall with any model?

<details class="solution"><summary>Solution</summary>

Yes: say "snow" always. That is why recall alone proves nothing. Show it together with precision.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
