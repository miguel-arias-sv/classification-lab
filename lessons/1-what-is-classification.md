---
pagetitle: "Lesson 1 · What classification is"
---

# Lesson 1 · What classification is

::: {.lesson-meta}
Reading: ISLP, sections 2.2.3 and 4.1 · Live graph: draw the line yourself
:::

::: {.art}
![](../assets/art/lesson-1.svg){fig-alt="Miguel's cartoon next to a graph where a line separates snowflakes from raindrops"}
:::

**In one sentence.** Classification means learning a rule from examples whose answer you already know, and then
using it to put a name on new ones: rain or snow, spam or not spam, paid or not paid.

## The question of this lab

It is just above 0 °C at Windsor Airport, in Ontario. Something is falling. Is it rain or snow?

A plough driver cares about the answer, and it is harder than it looks: around 0.5 °C it is close to a coin toss.
We have **2,815 real hours** from eight winters (2018-19 to 2025-26), each one labelled *rain* or *snow*.
They are Canadian open data, from Environment and Climate Change Canada.

Every dot below is one hour. **Drag the line** to say where snow ends.

::: {.lab data-lab="line"}
![Rain and snow hours by temperature and humidity, with a cut at 0.65 degrees](../figures/1-line.png)
:::


## The words you need

- **Features**: what we measure. Here, temperature, humidity, pressure, wind and visibility.
- **Label**: the answer we want. Here, rain or snow.
- **Training data**: the hours the model studies. We use the first six winters (2,223 hours).
- **Test data**: hours it has never seen. We keep the last two winters (592 hours) for this.
- **Decision boundary**: the border where the model changes its mind. You just drew one.
- **Accuracy**: the share of hours it gets right.

## Why the line is the important part

With a single cut, *"say snow below 0.65 °C"*, the rule is right in 91.4% of the hours of the two test winters. Every
algorithm in the next lessons is another way of drawing this border: a smooth curve, small islands, boxes, a wide road.
Keep this number in mind. A complicated model has to **beat the simple line** to be worth it.

::: {.callout-tip title="A baseline before anything else"}
Always answering "rain" is already right in 56.8% of all the hours, because rain is a bit more common. So 60% accuracy
would be almost nothing here. Ask what a lazy rule gets before you celebrate.
:::

## Check yourself

Someone says their model has 95% accuracy at detecting a disease that 5% of people have. Is it good?

<details class="solution"><summary>Solution</summary>

You can't know yet. Saying "healthy" to everyone also gets 95%. You need to see how many sick people it finds
([Lesson 7](7-judging-a-classifier.md)).

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
