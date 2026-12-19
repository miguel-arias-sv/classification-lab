---
pagetitle: "Lesson 8 · How you split the data matters"
---

# Lesson 8 · How you split the data matters

::: {.lesson-meta}
Reading: ISLP, section 5.1; Roberts and others (2017) · Live graphs: the date trick, and all the models
:::

::: {.art}
![](../assets/art/lesson-8.svg){fig-alt="Miguel's cartoon with a winter hat next to two calendars, one to learn and one to test"}
:::

**In one sentence.** If the test looks too much like the training, the score tells you how well the model
remembers, not how well it understands.

## Try it: the date trick

The same Random Forest, with three different sets of features. First test it on random hours. Then test it on
winters it has never seen.

::: {.lab data-lab="split"}
![Random Forest accuracy with a random split and with unseen winters, for three sets of features](../figures/8-split.png)
:::


## What happened

The first model knows **only the date**. No temperature, nothing about the weather. With a random split it is right in
89.7% of the hours. It looks like a great discovery. On new winters it falls to 56.8%, the same as always
saying "rain".

Storms last for hours. If it was snowing at 3 pm and at 5 pm, it was probably snowing at 4 pm. A random split
puts 3 and 5 in training and 4 in the test, so the model only has to fill in the gap. This is called **data
leakage**.

The last two bars are more dangerous, because nothing looks wrong. Adding the date to the weather *improves* the random
score, from 93.1% to 93.9%, but not the honest one, which goes from 91.7% to 91.3%. With the wrong test, you would
believe the date helps.

::: {.callout-tip title="The question to ask"}
*How will I use this model?* To predict next winter, test on winters it has not seen. For new patients, leave
out whole patients. For new stores, whole stores. The test should look like the future you want to predict.
:::

## All the models together

::: {.lab data-lab="compare"}
![Accuracy of eight models tested on random hours and on unseen winters](../figures/8-compare.png)
:::


With the honest test, everything is between 90.4% and 92.0%, and the one-line rule from Lesson 1 gets 91.3%. Those
differences are too small to name a winner: with another group of winters the order would probably change. The
fancy models were not a waste, though. Now we **know** that temperature does almost all the work, and that a rule you can
explain in one line is enough.

## One more confession

While you moved the sliders in Lessons 3, 5 and 6, you saw the score on the new winters and looked for the best one. In
a real project **that is cheating**: after choosing with the test, it is not new anymore. Choose the settings inside
the training winters (for example, leaving one winter out each time) and use the test once, at the end.

## Check yourself

You predict the yield of a crop with data from 30 years and 10 provinces, and you split the rows at random. What
can go wrong?

<details class="solution"><summary>Solution</summary>

The same year appears on both sides: if it was a dry year, the model already knows it from the neighbouring
provinces. To predict a new year, leave out whole years.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
