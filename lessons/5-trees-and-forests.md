---
pagetitle: "Lesson 5 · Trees and Random Forest"
---

# Lesson 5 · Trees and Random Forest

::: {.lesson-meta}
Reading: ISLP, sections 8.1 and 8.2; Breiman (2001) · Live graphs: one tree, many trees
:::

::: {.art}
![](../assets/art/lesson-5.svg){fig-alt="Miguel's cartoon next to a decision tree with snowflakes and raindrops as leaves"}
:::

**In one sentence.** A decision tree asks yes-or-no questions one after another; a Random Forest trains many different
trees and lets them vote.

## Try it: one tree

Each question cuts the map with a straight line, vertical or horizontal. Add questions and see when it stops helping.

::: {.lab data-lab="tree"}
![Decision maps of a tree with 1, 3 and 25 questions in a row](../figures/5-tree.png)
:::


With **one** question, the tree finds by itself the rule of Lesson 1: *is it 0.65 °C or less?* With three it gets
92.4% on new winters. With 25 it gets 95.3% on the winters it studied and only 87.5% on new ones.

## Try it: many trees

::: {.lab data-lab="forest"}
![Decision maps of a Random Forest with 1 and 200 trees](../figures/5-forest.png)
:::


## How it works

Deep trees are unstable: change a few hours and you get another tree. A Random Forest uses that as an advantage.

1. Give each tree a random sample of the hours, with repetition.
2. At each question, let it look at only some of the features.
3. Average the answers. The mistakes are different, so part of them cancel out.

::: {.callout-note title="It is not magic"}
With only these two features, 200 trees get 89.2% on the new winters, **less than a single cut**. The trees have
little to disagree about. With all five features the forest goes up to 91.7%.
:::

## In code

```python
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(n_estimators=200, random_state=0)
```

## When to use it

A small tree is the easiest model to explain to anyone. A forest is a strong option for tables with many
features, with little tuning. What you lose is the explanation.

## Check yourself

Why do trees not need `StandardScaler`?

<details class="solution"><summary>Solution</summary>

They only ask whether a value is above or below a cut. If you change the units, the cut moves with them and the
groups stay the same.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
