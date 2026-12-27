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

How to describe data that comes from counting: cases at a clinic, nets in a household, outages in a day. You'll meet the Poisson distribution, see why real counts usually break it, and learn when to reach for the negative binomial instead.

## Before you start

Nothing from earlier lessons. You should be comfortable with an average, and it helps to have seen a variance (the average squared distance from the mean).

## Counts are their own kind of data

A lot of real data is a count of something: malaria cases reported by a clinic this month, children in a household, customers at a chop bar between 12 and 1. Counts have a few habits that make them different from measurements like height or temperature:

- They are whole numbers. You can have 3 cases or 4, never 3.6.
- They can't go below zero.
- They are often lopsided. Most clinics report a handful of cases, and a few report hundreds.

Because of this, the normal distribution (the bell curve) is a poor fit for counts, especially small ones. We need distributions built for counting.

## Yes or no, then how many

Start with the simplest count. A patient with a fever gets a rapid malaria test, and it comes back positive or negative. If the chance of a positive is \(p\), that single test follows a **Bernoulli** distribution.

Now test 25 patients and count the positives. If each result is independent and has the same chance \(p\), the count follows a **binomial** distribution:

$$P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}$$

with mean \(np\) and variance \(np(1-p)\). With \(n = 25\) and \(p = 0.2\) you'd expect about 5 positives.

The binomial needs a fixed number of tries. Many counts don't have one: there's no fixed number of "chances" for a malaria case to happen in a district this month. For those, we use the Poisson.

## The Poisson distribution

The **Poisson** distribution counts how many times something happens in a fixed window (an hour, a month, a district) when events happen independently and at a steady average rate \(\lambda\) (lambda):

$$P(X = k) = \frac{\lambda^k e^{-\lambda}}{k!}$$

Say a clinic sees on average 4 patients an hour, so \(\lambda = 4\).

- The chance of an empty hour is \(e^{-4} \approx 0.018\), about 2%.
- The chance of exactly 4 patients is \(\frac{4^4 e^{-4}}{4!} = \frac{256 \times 0.0183}{24} \approx 0.195\), about 20%.

Two things to remember about the Poisson:

1. Its mean and variance are the same number, \(\lambda\). This is its defining assumption, and the one real data breaks most often.
2. Its shape depends on \(\lambda\). When \(\lambda\) is small, most of the probability sits near zero with a long tail to the right (right-skewed). As \(\lambda\) grows, it starts to look like a bell curve.

## Real counts are usually over-dispersed

Here are made-up weekly malaria case counts from six clinics in one district:

| Clinic | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Cases | 3 | 9 | 2 | 25 | 6 | 15 |

The mean is \(60 / 6 = 10\). The sample variance is the sum of squared distances from 10, divided by \(n - 1\):

$$s^2 = \frac{49 + 1 + 64 + 225 + 16 + 25}{5} = \frac{380}{5} = 76$$

If these counts were Poisson, the variance would be close to the mean, 10. It's 76. The table shows why: Clinic D might serve a town ten times the size of Clinic C's village, and the clinics by the river see more mosquitoes than the ones up the hill. One steady rate can't give you a 2 and a 25 in the same week. Malaria cases also bunch together, because neighbouring households share the same mosquitoes and breeding sites.

Dividing the variance by the mean gives a quick number for this, the **variance-to-mean ratio**. Here it's 7.6. Near 1, a Poisson might do. Far above 1, the counts are **over-dispersed**, which is what you'll find in most real count data.

## Why it matters: false confidence

Fit a Poisson to over-dispersed data and it still gives you an answer, just an over-confident one. Because it forces the variance to equal the mean, its range of likely values comes out far too narrow. For the six clinics above, a Poisson says 95% of weeks fall between 4 and 17 cases, and three of the six clinics are already outside that range.

When the numbers feed a decision, like which districts get a limited batch of nets, that false confidence can send resources to the wrong places and hide how unsure you are.

## The negative binomial

The **negative binomial** distribution fixes this by adding one extra parameter. In the version most software uses (often called NB2), the mean is \(\mu\) and the variance is

$$\text{Var}(X) = \mu + \alpha \mu^2$$

The dispersion parameter \(\alpha\) (alpha) controls the extra spread:

- \(\alpha = 0\) gives you back the Poisson.
- The bigger \(\alpha\), the more spread out the counts.

A helpful way to picture it: each clinic has its own Poisson rate, and those rates vary from clinic to clinic. If the rates follow a gamma distribution (a flexible shape for positive numbers), mixing all those Poissons gives you exactly a negative binomial.

You can get a rough \(\alpha\) straight from the mean and variance (this is called the method of moments):

$$\alpha \approx \frac{s^2 - \bar{x}}{\bar{x}^2} = \frac{76 - 10}{10^2} = 0.66$$

In practice you'd let a library fit it by maximum likelihood, but the rough version is a good sanity check.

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

The Poisson says 95% of weeks fall between 4 and 17 cases. The negative binomial says 0 to 33. Clinics A, C and D (3, 2 and 25) sit outside the Poisson range; all six sit inside the negative binomial one. With only six made-up clinics and a rough \(\alpha\), treat the exact numbers loosely. The gap between the two ranges is the point.

## Choosing between them

```mermaid
flowchart TD
    A[You have count data] --> B{Variance about equal to the mean?}
    B -- yes --> C[Poisson is fine]
    B -- no, much bigger --> D[Fit a negative binomial]
    D --> E[Compare fits: log-likelihood, AIC, and how many observations land inside each model's range]
    C --> E
```

Don't stop at the ratio. Fit both, compare their log-likelihoods or AIC (lower AIC is better), and check how many of your real observations fall inside each model's 95% range. A good model should cover roughly 95% of them.

## In the course

Our first problem: health planners have a limited consignment of insecticide-treated nets for Ghana and must decide which districts get them, using clinic case counts and a national household survey. Part of the job was to describe the district case counts honestly before ranking anyone.

- Group 2 fitted both models to the 50 districts' case counts. The Poisson's 95% range contained 1 district out of 50. The negative binomial (\(\alpha = 0.342\)) contained 47, and the AIC fell from about 3.4 million for the Poisson to 1,298 for the negative binomial. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-1)
- Group 3 found a variance-to-mean ratio of about 77,000. A Poisson implied a standard deviation of 442 cases against an observed 122,882, about 278 times too narrow, and the over-dispersion was still there after allowing for district population. They used the negative binomial as their working model. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-1)
- Group 1 built one notebook that runs from cleaning to the allocation, with a section that fits a Poisson and a negative binomial to the district counts. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-1)
- Group 4's work on this problem isn't public.

## Revision

**Key points**

- Counts are whole numbers, never negative and often right-skewed, so the bell curve fits them badly.
- Poisson: events in a fixed window at a steady rate; mean equals variance.
- Real counts are usually over-dispersed (variance much bigger than the mean). Check the variance-to-mean ratio.
- A Poisson fitted to over-dispersed data gives ranges that are far too narrow.
- The negative binomial adds a dispersion parameter: variance \(= \mu + \alpha\mu^2\).

**Definitions**

- **Bernoulli**: one yes/no trial with chance \(p\) of yes.
- **Binomial**: the number of yeses in \(n\) independent yes/no trials.
- **Poisson**: the number of events in a fixed window when they happen independently at average rate \(\lambda\).
- **Over-dispersion**: more spread in the data than the model allows.
- **Negative binomial**: a count distribution with a mean and a separate dispersion parameter.

**Practice questions**

1. A pharmacy counts antimalarial prescriptions each day. Over a month the mean is 8 and the variance is 30. Estimate \(\alpha\) by the method of moments. What does it tell you?

    ??? note "Answer"
        \(\alpha \approx (30 - 8) / 8^2 = 22 / 64 \approx 0.34\). It's well above 0, so the counts are more spread out than a Poisson allows (the variance is nearly four times the mean). A negative binomial will describe them better.

2. What value of \(\alpha\) turns a negative binomial into a Poisson, and why?

    ??? note "Answer"
        \(\alpha = 0\). The variance is \(\mu + \alpha\mu^2\), so with \(\alpha = 0\) the variance equals the mean, which is exactly the Poisson's assumption.

3. A Poisson model's 95% range for district case counts contains 1 of 50 districts. What does that tell you?

    ??? note "Answer"
        The model is far too confident. A good 95% range should contain about 47 or 48 of 50 districts. The data is much more spread out than the Poisson allows, so the model's uncertainty can't be trusted for decisions.

## Further reading

- [Seeing Theory: probability distributions](https://seeing-theory.brown.edu/probability-distributions/index.html), interactive visual introduction from Brown University
- [An Introduction to Statistical Learning](https://www.statlearning.com/), free textbook; section 4.6 covers Poisson regression
- [Negative binomial regression in statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.discrete.discrete_model.NegativeBinomial.html), for fitting it properly in Python
