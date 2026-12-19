---
pagetitle: "Lesson 4 · Naive Bayes"
---

# Lesson 4 · Naive Bayes

::: {.lesson-meta}
Reading: ISLP, section 4.4.4 · Live graph: multiply the evidence
:::

::: {.art}
![](../assets/art/lesson-4.svg){fig-alt="Miguel's cartoon next to two bell curves, one for snow and one for rain"}
:::

**In one sentence.** Naive Bayes asks how common each measurement is when it rains and when it snows, and
multiplies the evidence.

## Try it

Move the temperature and the humidity. The table on the side shows each step of the multiplication.

::: {.lab data-lab="evidence"}
![Bell curves of temperature and humidity for rain and for snow](../figures/4-evidence.png)
:::


## How it works

Bayes' rule turns the question around. Instead of *"what is the chance of snow at 0.5 °C?"*, it starts with
*"when it snows, how common is 0.5 °C?"*:

$$P(\text{snow} \mid x) \;\propto\; P(\text{snow}) \times P(x_1 \mid \text{snow}) \times P(x_2 \mid \text{snow})$$

1. Start with how common snow is in general.
2. Multiply by how common this temperature is in snow hours.
3. Multiply by how common this humidity is in snow hours.
4. Do the same for rain, and compare.

It is called **naive** because it treats each piece of evidence as independent of the others. Weather doesn't
work like that, and still the model is right in 91.2% of the test hours with two features.

## In code

```python
from sklearn.naive_bayes import GaussianNB

model = GaussianNB().fit(train[["temp_c", "humidity_pct"]], train["snow"])
```

## When to use it

It is famous for **text**. There the evidence is words: how common is "refund" in complaints, and how common is it
in compliments? With thousands of words and few examples it learns very quickly. Be careful with its probabilities:
because it counts related evidence twice, it tends to be too sure.

## Check yourself

If we add the temperature in Fahrenheit as a third feature, we add no information. Would Naive Bayes change its answer?

<details class="solution"><summary>Solution</summary>

It can. It would count the temperature twice, as if two independent witnesses said the same thing, and it
would become more extreme. A tree would not care.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
