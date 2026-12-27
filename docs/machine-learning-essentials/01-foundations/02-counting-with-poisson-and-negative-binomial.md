---
title: "Counting things: Poisson and negative binomial"
course: machine-learning-essentials
topic: foundations
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 3.md
  - KB/ashesi/notes/Machine Learning Essentials/Notes from Prosit 1.md
  - School/Machine Learning Essentials/lectures/lec1_probability&sampling.pptx
  - github.com/ASU-MICS-2028/mle-group-2-prosit-1 README (Table 1)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-1 README
  - github.com/ASU-MICS-2028/mle-group-1-prosit-1 notebooks/prosit1.ipynb (section 3)
---

# Counting things: Poisson and negative binomial

## What you'll learn

How to describe numbers that come from counting, like malaria cases at a clinic. You'll meet the Poisson distribution, see why real counts usually don't fit it, and learn when to use the negative binomial instead.

## Before you start

Nothing from earlier lessons. You should know what an average is. It helps to have met the variance: the average squared distance from the mean, which tells you how spread out the numbers are.

## Six clinics, one question

A district health office gets this week's malaria counts from six clinics. These numbers are made up for this lesson:

| Clinic | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Cases | 3 | 9 | 2 | 25 | 6 | 15 |

The office wants to know what a normal week looks like, so it can spot a bad one. Is 25 cases a warning sign, or just a busy clinic? To answer that, you need a model of how counts behave. The obvious first choice turns out to be wrong, and seeing why is the point of this lesson.

## Counts are a different kind of number

Counts aren't like height or temperature:

- They're whole numbers. A clinic can have 3 cases or 4, never 3.6.
- They can't go below zero.
- They're often lopsided. Most clinics report a few cases and a few report a lot.

The bell curve (the normal distribution) ignores all of this, so it fits counts badly, especially small ones. We need a distribution made for counting.

## Yes or no, then how many

Start with one patient and one rapid malaria test. It comes back positive or negative. If the chance of a positive is \(p\), that one test follows a **Bernoulli** distribution.

Now test 25 patients and count the positives. If every test is independent and has the same chance \(p\), the count follows a **binomial** distribution:

$$P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}$$

Its mean is \(np\) and its variance is \(np(1-p)\). With \(n = 25\) and \(p = 0.2\), you'd expect about 5 positives.

The binomial needs a fixed number of tries, here 25 tests. A district's malaria cases for the month have no fixed number of tries. For counts like that, we use the Poisson.

## The Poisson distribution

The **Poisson** distribution counts how many times something happens in a fixed window, like an hour or a month. It assumes events happen one at a time, independently, at a steady average rate called \(\lambda\) (lambda):

$$P(X = k) = \frac{\lambda^k e^{-\lambda}}{k!}$$

Say a clinic sees 4 patients an hour on average, so \(\lambda = 4\).

- The chance of an empty hour is \(e^{-4} \approx 0.018\), about 2%.
- The chance of exactly 4 patients is \(\frac{4^4 e^{-4}}{4!} = \frac{256 \times 0.0183}{24} \approx 0.195\), about 20%.

Two things to remember:

1. The Poisson's mean and variance are the same number, \(\lambda\). This is the assumption real data breaks most often.
2. When \(\lambda\) is small, most counts sit near zero with a long tail to the right. As \(\lambda\) grows, the shape gets closer to a bell curve.

## Real counts are more spread out

Back to the six clinics. The mean is \(60 / 6 = 10\). The sample variance adds up the squared distances from 10 and divides by one less than the number of clinics:

$$s^2 = \frac{49 + 1 + 64 + 225 + 16 + 25}{5} = \frac{380}{5} = 76$$

If the counts were Poisson, the variance would be close to the mean, 10. It's 76.

That makes sense once you think about the clinics. Clinic D might serve a town ten times the size of Clinic C's village. Clinics by the river see more mosquitoes than clinics up the hill. Cases also come in clusters, because neighbours share the same mosquitoes. One steady rate can't produce a 2 and a 25 in the same week.

Divide the variance by the mean and you get the **variance-to-mean ratio**. Here it's 7.6. A ratio near 1 means a Poisson might be fine. A ratio far above 1 means the counts are **over-dispersed**: more spread out than the Poisson allows. Most real count data is like this.

## What goes wrong if you use the Poisson anyway

The Poisson still gives you an answer. It's just too sure of itself. Because it forces the variance to equal the mean, its range of likely values comes out far too narrow.

For the six clinics, a Poisson says 95% of weeks should fall between 4 and 17 cases. Three of the six clinics are already outside that range.

If those numbers decide which districts get a limited batch of bed nets, a model that's too sure can send nets to the wrong places and hide how little you really know.

## The negative binomial

The **negative binomial** distribution fixes this with one extra number. In the version most software uses (often called NB2), the mean is \(\mu\) and the variance is

$$\text{Var}(X) = \mu + \alpha \mu^2$$

The extra number, \(\alpha\) (alpha), is called the dispersion. It controls how spread out the counts are:

- \(\alpha = 0\) gives you the Poisson back.
- A bigger \(\alpha\) means more spread.

One way to picture it: each clinic has its own Poisson rate, and the rates differ from clinic to clinic. If those rates follow a gamma distribution (a common shape for positive numbers), mixing all the clinics together gives you exactly a negative binomial.

You can get a rough \(\alpha\) from the mean and variance. This shortcut is called the method of moments:

$$\alpha \approx \frac{s^2 - \bar{x}}{\bar{x}^2} = \frac{76 - 10}{10^2} = 0.66$$

In real work you'd let a library fit \(\alpha\) properly, and use this rough version to check its answer.

```python
import numpy as np
from scipy import stats

cases = np.array([3, 9, 2, 25, 6, 15])
mean, var = cases.mean(), cases.var(ddof=1)
print(var / mean)                     # 7.6: over-dispersed

alpha = (var - mean) / mean**2        # rough dispersion, 0.66
n = 1 / alpha                         # scipy's parameters for NB2
p = n / (n + mean)

lo, hi = stats.poisson.interval(0.95, mean)
print(int(lo), int(hi))                     # 4 17: too narrow
lo, hi = stats.nbinom.interval(0.95, n, p)
print(int(lo), int(hi))                     # 0 33: much wider
```

The Poisson says 95% of weeks fall between 4 and 17 cases. The negative binomial says 0 to 33. Clinics A, C and D (3, 2 and 25) are outside the Poisson range. All six are inside the negative binomial one. With six made-up clinics and a rough \(\alpha\), don't read too much into the exact numbers. The gap between the two ranges is what matters.

So, back to the question: is 25 cases a warning sign? The Poisson says yes. The negative binomial says it's a busy week for a busy clinic.

## Choosing between them

```mermaid
flowchart TD
    A[You have count data] --> B{Variance about equal to the mean?}
    B -- yes --> C[Poisson is fine]
    B -- no, much bigger --> D[Fit a negative binomial]
    D --> E[Compare the fits]
    C --> E
```

Don't stop at the ratio. Fit both models and compare them in two ways:

- Their AIC, a score for how well a model fits that also charges it for extra parameters. Lower is better.
- How many of your real observations land inside each model's 95% range. A good model should cover about 95% of them.

## In the course

Our first problem: health planners have a limited batch of insecticide-treated nets for Ghana and must decide which districts get them, using clinic case counts and a national household survey. Part of the job was to describe the district case counts honestly before ranking anyone.

- Group 2 fitted both models to the 50 districts' case counts. The Poisson's 95% range contained 1 district out of 50. The negative binomial (\(\alpha = 0.342\)) contained 47, and the AIC fell from about 3.4 million for the Poisson to 1,298 for the negative binomial. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-1)
- Group 3 found a variance-to-mean ratio of about 77,000. A Poisson implied a standard deviation of 442 cases against an observed 122,882, about 278 times too narrow, and the over-dispersion was still there after allowing for district population. They used the negative binomial as their working model. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-1)
- Group 1 built one notebook that runs from cleaning to the allocation, with a section that fits a Poisson and a negative binomial to the district counts. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-1)
- Group 4's work on this problem isn't public.

## Revision

**Key points**

- Counts are whole numbers, never negative and often lopsided, so the bell curve fits them badly.
- The Poisson counts events in a fixed window at a steady rate. Its mean equals its variance.
- Real counts are usually over-dispersed: the variance is much bigger than the mean. Check the variance-to-mean ratio.
- A Poisson fitted to over-dispersed data gives ranges that are far too narrow.
- The negative binomial adds a dispersion number: variance \(= \mu + \alpha\mu^2\).

**Definitions**

- **Bernoulli**: one yes/no trial with chance \(p\) of yes.
- **Binomial**: the number of yeses in \(n\) independent yes/no trials.
- **Poisson**: the number of events in a fixed window when they happen independently at average rate \(\lambda\).
- **Over-dispersion**: more spread in the data than the model allows.
- **Negative binomial**: a count distribution with a mean and a separate dispersion number.

**Practice questions**

1. A pharmacy counts antimalarial prescriptions each day. Over a month the mean is 8 and the variance is 30. Estimate \(\alpha\) by the method of moments. What does it tell you?

    ??? note "Answer"
        \(\alpha \approx (30 - 8) / 8^2 = 22 / 64 \approx 0.34\). It's well above 0, so the counts are more spread out than a Poisson allows (the variance is nearly four times the mean). A negative binomial will describe them better.

2. What value of \(\alpha\) turns a negative binomial into a Poisson, and why?

    ??? note "Answer"
        \(\alpha = 0\). The variance is \(\mu + \alpha\mu^2\), so with \(\alpha = 0\) the variance equals the mean, which is exactly the Poisson's assumption.

3. A Poisson model's 95% range for district case counts contains 1 of 50 districts. What does that tell you?

    ??? note "Answer"
        The model is far too sure of itself. A good 95% range should contain about 47 or 48 of 50 districts. The data is much more spread out than the Poisson allows, so you can't trust its ranges for decisions.

## Further reading

- [Seeing Theory: probability distributions](https://seeing-theory.brown.edu/probability-distributions/index.html), an interactive visual introduction from Brown University
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; section 4.6 covers Poisson regression
- [Negative binomial regression in statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.discrete.discrete_model.NegativeBinomial.html), for fitting it properly in Python
