---
title: "Sampling, the bootstrap and how sure you can be"
course: machine-learning-essentials
topic: foundations
order: 3
video: {type: animation, youtube: null}
sources:
  - School/Machine Learning Essentials/lectures/lec1_probability&sampling.pptx (slides 28 to 44)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 3.md (79:02 to 81:24)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-1 notebooks/prosit1.ipynb (section 4, section 11)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-1 README (Methods, Table 2, Limitations)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-1 README (headline results, the analysis in one paragraph)
---

# Sampling, the bootstrap and how sure you can be

## What you'll learn

Why an answer from a sample changes with every new sample, and how to say by how much. You'll meet the central limit theorem, confidence intervals, ways to choose a sample and the bootstrap.

## Before you start

[Counting things: Poisson and negative binomial](02-counting-with-poisson-and-negative-binomial.md) helps, because the examples use lopsided counts, but it isn't required. You should know what an average is.

## Two officers, two answers

A district has 2,000 clinics. The health office wants the average number of malaria cases a clinic sees in a week, but nobody has time to call all 2,000. So two officers each phone 40 clinics, picked at random.

The first officer gets an average of 8.1 cases. The second gets 10.4. Neither made a mistake; they just reached different clinics. So which number do you report, and how sure can you be?

## Population and sample

- The **population** is everything you want to know about: all 2,000 clinics.
- A **sample** is the part you actually look at: the 40 clinics one officer phoned.
- A **parameter** is a true fact about the population, like the real average across all 2,000 clinics. Nobody in the office knows it.
- A **statistic** is a number you work out from your sample, like 8.1.

Both officers missed the parameter by some amount. Nobody can say exactly how much, but you can say how much a 40-clinic average usually misses by.

## Why the sample average wobbles

Imagine a hundred officers, each phoning their own 40 clinics. You'd get a hundred different averages, most near the true value and a few further away. Those averages have their own spread, called the **sampling distribution**. Its standard deviation (how far a typical value sits from the middle) is the **standard error**.

The standard error shrinks as the sample grows. If one clinic's count has standard deviation \(\sigma\) (sigma), the average of \(n\) clinics has standard error

$$\text{SE} = \frac{\sigma}{\sqrt{n}}$$

So four times as many clinics only halves the wobble. A small standard error means officers would agree with each other, which isn't the same as being right if they all phoned the same kind of clinic.

## The central limit theorem

Weekly malaria counts are lopsided: most clinics see a handful of cases and a few see dozens. You'd expect their averages to be lopsided too. The **central limit theorem** says they aren't: averages of reasonably large random samples follow something close to a bell curve, whatever shape the original numbers had.

This code makes up a district of 2,000 clinics with lopsided counts, then runs 3,000 pretend surveys of 40 clinics each:

```python
import numpy as np

rng = np.random.default_rng(1)

# A made-up district: 2,000 clinics, weekly malaria cases (lopsided counts)
cases = rng.negative_binomial(n=1, p=0.1, size=2000)
print(cases.mean().round(2), np.median(cases), cases.max())   # 8.95 6.0 87

# 3,000 surveys, each phoning 40 different clinics at random
means = np.array([rng.choice(cases, 40, replace=False).mean() for _ in range(3000)])
print(means.mean().round(2), means.std().round(2))   # 8.95 1.48

def bars(values, edges):
    counts, _ = np.histogram(values, edges)
    for left, c in zip(edges, counts):
        print(f"{left:>3} {'#' * round(40 * c / counts.max())}")

bars(np.minimum(cases, 40), range(0, 50, 5))   # one clinic at a time (40 or more share the last bar)
bars(means, range(4, 16))                      # the mean of 40 clinics
```

It prints:

```text
8.95 6.0 87
8.95 1.48
  0 ########################################
  5 ######################
 10 ###############
 15 #######
 20 #####
 25 ###
 30 #
 35 #
 40 #
  4 
  5 ###
  6 ###########
  7 ############################
  8 ########################################
  9 ######################################
 10 #######################
 11 ###########
 12 ###
 13 
 14 
```

The first chart, single clinics, is a pile near zero with a long tail to the right (the busiest clinic has 87 cases; everything from 40 up shares the last bar). The second, 3,000 survey averages, is close to a bell. Their average, 8.95, matches the true district average. Their spread, 1.48, is the standard error, close to the formula: the clinics' standard deviation is about 9.6, and \(9.6 / \sqrt{40} \approx 1.5\).

## Confidence intervals

About 95% of sample averages land within 1.96 standard errors of the true average. Flip that round: 95% of the time, the true average is within 1.96 standard errors of your sample's average. So from one sample you can build a range:

$$\bar{x} \pm 1.96 \times \text{SE}$$

where \(\bar{x}\) is your sample's average. That range is a **95% confidence interval**. You don't know \(\sigma\), so you use your sample's standard deviation instead (with very small samples, people use a number a bit bigger than 1.96 to allow for that).

If a hundred officers each built one, about 95 intervals should contain the true average. You can test that:

```python
import numpy as np

rng = np.random.default_rng(1)
cases = rng.negative_binomial(n=1, p=0.1, size=2000)
true_mean = cases.mean()

hits = 0
for _ in range(1000):
    sample = rng.choice(cases, 40, replace=False)
    se = sample.std(ddof=1) / np.sqrt(40)   # ddof=1: the sample standard deviation
    low, high = sample.mean() - 1.96 * se, sample.mean() + 1.96 * se
    hits += low <= true_mean <= high

print(hits)                          # 928: intervals that caught the true mean
print(low.round(2), high.round(2))   # 5.17 9.68: the last one
```

928 of 1,000 caught it, a little short of 950, because these counts are very lopsided and 40 clinics isn't many. The bell curve is only an approximation.

Before you phone anyone, there's a 95% chance the interval you're about to build will catch the true average. Once it's built, it either did or it didn't. The last one above, 5.17 to 9.68, caught 8.95, but we only know that because the district is made up. With real data you never get to check.

Back to the two officers. The first one's 40 clinics give 8.1, with an interval of 6.0 to 10.2. The second one's give 10.4, with an interval of 7.0 to 13.8. The ranges overlap a lot, so the officers don't really disagree. All 80 clinics together give 9.25, with a tighter interval of 7.2 to 11.3.

## Three ways to choose a sample

How you pick the sample matters as much as how big it is.

### Simple random sampling

Every unit has the same chance of being picked, like drawing names from a hat. That's what our officers did with the list of clinics. For households spread over a region it gets expensive: 50 random households could mean 50 separate journeys.

### Stratified sampling

A study of market prices splits traders by region (the groups are called strata) and draws some from each, so no region gets left out by bad luck. You need to know each trader's region before you start.

### Cluster sampling

A survey team picks 30 villages at random and visits every household in each one, or a set number of them (real surveys usually do the second). That's far cheaper than chasing 600 scattered households, which is why national household surveys work this way. But neighbours share roads, a clinic and habits, so their answers look alike, and 600 households from 30 villages tell you less than 600 drawn one by one.

The two are easy to confuse: stratified sampling visits every group and picks a few people in each, while cluster sampling picks a few groups and visits the people inside.

### Weights

Surveys like these often give each household a weight (how many households in the population it stands for), and the answer changes depending on whether you use them, so say which one you report.

## Sampling bias

**Sampling bias** happens when the way you collect the sample makes some people more likely to be in it than others.

- An officer phones only clinics near the main road, because their numbers are easiest to find. Remote clinics, which may see more malaria, never get counted.
- Busy clinics are the ones most likely to ignore the call, so the clinics that answer look quieter than the district really is.

A bigger sample doesn't fix any of this. Phoning 1,500 roadside clinics instead of 40 just gives you a narrower interval around the same wrong answer. Before you trust a number, think about who never made it into your sample, and whether they'd tell a different story.

## The bootstrap

The interval formula works for averages, but a median, a ratio or a ranking has no neat formula. The **bootstrap** gets around this. You can't collect a hundred fresh samples, so you treat your sample as a small copy of the population and draw new samples from it:

1. From your \(n\) values, draw \(n\) at random **with replacement** (put each one back, so it can be picked again). This is one resample.
2. Work out your statistic on the resample.
3. Repeat a couple of thousand times.
4. The middle 95% of those results is your interval: cut off the lowest 2.5% and the highest 2.5%.

Some resamples leave out the busiest clinic and some include it twice, so their spread copies how much your answer would wobble with a fresh sample.

Here it is for one week's counts from 12 clinics (made-up numbers):

```python
import numpy as np

rng = np.random.default_rng(0)
cases = np.array([3, 9, 2, 25, 6, 15, 4, 11, 7, 1, 30, 8])   # 12 clinics, one week
print(round(cases.mean(), 2))                                  # 10.08

boot_means = []
for _ in range(2000):
    resample = rng.choice(cases, size=len(cases), replace=True)
    boot_means.append(resample.mean())

low, high = np.percentile(boot_means, [2.5, 97.5])
print(round(low, 1), round(high, 1))                           # 5.6 15.4
```

The average is 10.08, and a different 12 clinics could easily have given anything from 5.6 to 15.4. Swap `resample.mean()` for `np.median(resample)` and the same code gives you an interval for the median.

With only 12 values the bootstrap is rough too. It can only reshuffle the clinics you have, so it can't show you the clinics your sample never reached.

## Clustered data needs a cluster bootstrap

The bootstrap has one rule people forget: resample the way the data was collected. If the data came from a cluster sample, drawing single households pretends each was picked on its own, and the interval comes out too narrow. The fix is the **cluster bootstrap**: resample whole villages, keeping each village's households together. This made-up survey asks 20 households in each of 30 villages whether they use mobile money. Each village has its own rate, so neighbours tend to answer alike:

```python
import numpy as np

rng = np.random.default_rng(7)

# A made-up survey: 30 villages, 20 households in each.
# Each village has its own rate of mobile money use, so neighbours are alike.
village_rate = rng.beta(2, 2, size=30)
uses_momo = rng.random((30, 20)) < village_rate[:, None]   # one row per village
print(uses_momo.mean().round(3))                           # 0.517: share of all 600 households

def interval(boot):
    low, high = np.percentile(boot, [2.5, 97.5])
    return round(float(low), 3), round(float(high), 3), round(float(high - low), 3)

# Wrong: treat the 600 households as 600 separate draws
households = uses_momo.ravel()
naive = [rng.choice(households, 600).mean() for _ in range(2000)]

# Right: draw whole villages, then take every household in them
cluster = [uses_momo[rng.integers(0, 30, 30)].mean() for _ in range(2000)]

print(interval(naive))     # (0.477, 0.555, 0.078)
print(interval(cluster))   # (0.423, 0.612, 0.188)

width_ratio = interval(cluster)[2] / interval(naive)[2]
print(round(width_ratio, 2), round(width_ratio ** 2, 1))   # 2.41 5.8: times wider, design effect
```

Same data, same estimate of 51.7%. Resampling households gives 47.7% to 55.5%; resampling villages gives 42.3% to 61.2%, 2.41 times as wide. The second one is honest: 30 different villages could easily have given anything in that wider range.

The square of that ratio, 5.8, is the **design effect**. It's squared because an interval's width follows the standard error, a standard deviation, while design effects compare variances, and a variance is just the standard deviation squared. Put simply, these 600 households carry about as much information as \(600 / 5.8 \approx 103\) households drawn one at a time.

## In the course

Our first problem: health planners have a limited batch of insecticide-treated nets and must decide which districts get them, using clinic case counts and a national household survey. The survey picked villages first, then households within them, so honest intervals needed a cluster bootstrap.

- Group 1 compared a simple household bootstrap with a cluster bootstrap that resamples whole villages, 2,000 resamples each, and found the cluster interval more than twice as wide, with a design effect of about 5 in the Northern Region. They also bootstrapped each district's 48 monthly records and ranked districts by the district's malaria rate times the share of households without a net, using the top of the rate's 95% interval, so districts with thin, noisy data get the benefit of the doubt. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-1)
- Group 2 worked out national net ownership with and without the survey weights, and compared a simple bootstrap with a cluster bootstrap (2,000 replicates each) for rural Upper East. Ignoring the village clustering made the interval about 22% too narrow. Their ranking used point estimates, and they say so: the uncertainty is reported but not built into the allocation rule. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-1)
- Group 3 found that for rural Northern Region net ownership, the cluster bootstrap interval was 2.12 times as wide as a household bootstrap, a design effect of about 4.5. Their allocation rule weights each district by the upper confidence bound of its expected cases times its unmet coverage gap. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-1)
- Group 4's work on this problem isn't public.

## Revision

**Key points**

- A sample average wobbles from sample to sample. Its spread is the standard error, which shrinks with \(\sqrt{n}\).
- Averages of reasonably large random samples follow something close to a bell curve, even for lopsided data.
- A 95% confidence interval comes from a method that catches the true value in about 95% of samples.
- A bigger sample shrinks random wobble but does nothing about sampling bias.
- The bootstrap resamples your data with replacement. Resample the way the data was collected: whole clusters for a cluster sample.

**Definitions**

- **Population**: everything you want to know about.
- **Sample**: the part of the population you actually measure.
- **Standard error**: the standard deviation of a statistic across many possible samples.
- **Confidence interval**: a range built from a sample by a method that contains the true value a stated share of the time.
- **Stratified sampling**: splitting the population into groups and sampling from every group.
- **Cluster sampling**: picking whole groups at random and measuring the people inside them.
- **Bootstrap**: estimating uncertainty by resampling your data with replacement many times.
- **Design effect**: how many times bigger the variance is under a cluster design than under a simple random sample of the same size.

**Practice questions**

1. A sample of 100 trotro journeys gives an average fare with a standard error of 0.40 cedis. Roughly what would the standard error be with 400 journeys?

    ??? note "Answer"
        About 0.20 cedis. Four times the journeys means \(\sqrt{4} = 2\), so the standard error halves.

2. A researcher reports a 95% confidence interval of 62% to 68% for the share of households with a radio, and says "there's a 95% chance the true share is between 62% and 68%". What's wrong with that?

    ??? note "Answer"
        The true share is fixed, so it's either in that range or it isn't. The 95% describes the method: repeat the survey many times and about 95% of the intervals would contain the true share.

3. A survey visits 40 schools and tests every pupil in each. An analyst bootstraps by resampling pupils and gets a narrow interval. What should they do instead, and what will happen to the interval?

    ??? note "Answer"
        Resample whole schools, keeping each school's pupils together (a cluster bootstrap). Pupils in one school share teachers, so they're alike. The interval will get wider, and that's the honest one.

## Further reading

- [Seeing Theory: frequentist inference](https://seeing-theory.brown.edu/frequentist-inference/index.html), interactive pictures of estimation, confidence intervals and the bootstrap
- [Sampling distribution simulation](https://onlinestatbook.com/stat_sim/sampling_dist/), draw samples from a shape you choose and watch the averages form a bell
- [OpenIntro Statistics](https://www.openintro.org/book/os/), a free textbook; chapters 1 and 5 cover sampling designs and confidence intervals
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; section 5.2 covers the bootstrap
