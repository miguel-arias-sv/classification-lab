---
pagetitle: "Lesson 6 · Support vector machines and boosting"
---

# Lesson 6 · Support vector machines and boosting

::: {.lesson-meta}
Reading: ISLP, chapter 9 and section 8.2.3; Cortes and Vapnik (1995); Friedman (2001) · Live graphs: both
:::

::: {.art}
![](../assets/art/lesson-6.svg){fig-alt="Miguel's cartoon with a winter hat next to a wide road between the snow side and the rain side"}
:::

**In one sentence.** A support vector machine looks for the widest road between the two groups; boosting adds
small models, each one working on the mistakes of the ones before.

## Try it: the widest road

`gamma` says how local each hour's influence is. Small gamma, stiff border. Large gamma, private islands.

::: {.lab data-lab="svm"}
![Decision maps of a support vector machine with gamma 0.01, 0.5 and 200](../figures/6-svm.png)
:::


Many lines can separate two groups. The SVM takes the one that leaves the **most space** on both sides, so only the
hours close to the border matter (the *support vectors*). When no straight road exists, a *kernel* lets the
road bend. And since some snow hours fall on the rain side, the model pays a price, `C`, for each one.

## Try it: one correction at a time

::: {.lab data-lab="boosting"}
![Decision maps of gradient boosting with 1, 25 and 400 small trees](../figures/6-boosting.png)
:::


Boosting begins with a poor guess. Then it adds a tiny tree that points at the errors, then another one for the
errors that are left, always in small steps. A forest trains its trees **side by side** and averages them. Boosting
trains them **in a row**.

With one tiny tree the model says "rain" for everything. With ten it already reaches 91.4% on new winters, and the
next 390 change almost nothing.

## In code

```python
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.svm import SVC

road = make_pipeline(StandardScaler(), SVC(gamma=0.5))
steps = GradientBoostingClassifier(n_estimators=50, max_depth=2)
```

## When to use them

SVMs are good for small and medium data with clear borders, but they don't give probabilities directly. Boosting is
often very hard to beat in tables with many features. It also has more knobs, and it can overfit if you let it run.

## Check yourself

You remove an hour that is very far from the border, on its correct side. Does the SVM change? Does logistic regression?

<details class="solution"><summary>Solution</summary>

The SVM doesn't: that hour was not a support vector. Logistic regression changes a little, because every hour counts in
its loss, even the easy ones.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
