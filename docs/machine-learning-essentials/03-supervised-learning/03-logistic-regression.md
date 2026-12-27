---
title: Logistic regression and classification losses
course: machine-learning-essentials
topic: supervised-learning
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 6.md (133:32 to 163:20)
  - School/Machine Learning Essentials/lectures/lec4_supervisedLearning.pdf (slides 29 to 46)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (docs/adr/0016-final-classification.md, docs/model_card.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 README
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 README
  - github.com/ASU-MICS-2028/mle-group-1-capstone (README, report/derivations.md)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (README, evidence/step10_test/2026-12-11_test_scoring.md)
---

# Logistic regression and classification losses

## What you'll learn

How to turn a weighted sum of features into a probability between 0 and 1, how to read what the model learnt, why we train it with log loss instead of squared error, and how to fit one in a few lines of Python.

## Before you start

You should know how [linear regression](01-linear-regression.md) fits a straight line, and roughly how [gradient descent](02-gradient-descent.md) walks downhill to find the best weights. Both come up here.

## A line that says 130%

A mobile money lender in Kumasi wants to know which customers will repay a small loan. For each past customer it has how much money comes into their wallet each month, and whether they repaid (1) or didn't (0).

The first thing you might try is linear regression: fit a straight line through the 0s and 1s and read the line's height as the chance of repaying. Say the line comes out as

$$\text{chance of repaying} = -0.2 + 0.003 \times \text{monthly inflow in GH₵}$$

For a customer with GH₵ 500 a month, that gives \(-0.2 + 1.5 = 1.3\), a 130% chance of repaying. For a customer with nothing coming in, it gives \(-0.2\), a negative chance. Neither means anything.

A straight line keeps going up and down forever, but a probability has to stay between 0 and 1. So how do we keep the weighted sum of a line but always get a real probability?

## The sigmoid: squashing a score into a probability

The fix is to work out a score with a line, then pass it through a function that squashes any number into the range 0 to 1. That function is the **sigmoid**:

$$\sigma(z) = \frac{1}{1 + e^{-z}}$$

Here \(z\) is the score and \(e\) is the number 2.718... on your calculator. What matters is the shape, an S:

| Score \(z\) | \(-4\) | \(-2\) | \(0\) | \(2\) | \(4\) |
|---|---|---|---|---|---|
| \(\sigma(z)\) | 0.018 | 0.119 | 0.5 | 0.881 | 0.982 |

A big positive score gives nearly 1, a big negative score nearly 0, and a score of 0 gives 0.5, a coin toss. The output never goes past 1 or below 0.

## The model: a weighted sum, then a squash

Logistic regression does two steps. With two features, monthly inflow and the number of times a customer has been late on past loans:

$$z = b + w_1 \times \text{inflow} + w_2 \times \text{late}$$

$$p = \sigma(z)$$

The \(w\)s are **weights** (one per feature) and \(b\) is the **intercept**, the score when every feature is zero. The first line is the same weighted sum as linear regression. The second line squashes it into \(p\), the chance of repaying.

```mermaid
flowchart LR
    A["Inflow, late payments"] --> B["Weighted sum<br/>z = b + w1 x inflow + w2 x late"]
    B --> C["Sigmoid<br/>p = 1 / (1 + e^-z)"]
    C --> D["Chance of repaying,<br/>between 0 and 1"]
    D --> E{"Above the<br/>threshold?"}
    E -->|yes| F[Lend]
    E -->|no| G[Don't lend]
```

Choosing the threshold is a separate decision, covered in the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md).

## Reading a weight

The sign of a weight tells you the direction:

- A positive weight means more of this feature makes "yes" more likely.
- A negative weight means more of it makes "yes" less likely.
- A weight near zero means the feature barely matters, once the others are taken into account.

The size is a little harder, because of the squash. Adding 1 to the score doesn't add a fixed amount to the probability: near 0.5 it moves a lot, near 0 or 1 it hardly moves. What a weight does change by a fixed amount is the **odds**.

The odds are the chance of yes divided by the chance of no, \(p / (1 - p)\). A customer with an 80% chance of repaying has odds of \(0.8 / 0.2 = 4\), which you'd say as "4 to 1". The rule is:

> Each extra unit of a feature multiplies the odds by \(e^{w}\), where \(w\) is that feature's weight.

So a weight of \(-0.88\) on "late payments" means each extra late payment multiplies the odds of repaying by \(e^{-0.88} \approx 0.41\). The odds fall to about two fifths of what they were.

## Why not count mistakes?

To train the model we need a **loss**: a number that says how badly it's doing, so we can change the weights to make that number smaller.

The obvious loss for a yes/no task is to count the mistakes. This is the **zero-one loss**: 1 for every wrong answer, 0 for every right one. It's fine for reporting results but useless for training. Nudge a weight a little and almost never does an answer flip, so the count is flat in most places and jumps in steps. Gradient descent needs a slope to follow.

## Why not squared error?

Linear regression uses squared error: the gap between prediction and truth, squared. You could use it here too. Take a customer who repaid (\(y = 1\)) and see what each loss charges for different predictions:

| Model's chance of repaying | Squared error \((1 - p)^2\) | Log loss \(-\ln p\) |
|---|---|---|
| 0.9 | 0.01 | 0.105 |
| 0.5 | 0.25 | 0.693 |
| 0.1 | 0.81 | 2.303 |
| 0.01 | 0.98 | 4.605 |

Look at the last two rows. The model said there was a 1% chance this customer would repay, and they did. Squared error charges 0.98, barely more than the 0.81 it charged for saying 10%. It can never charge more than 1, however sure and however wrong the model was.

It's worse during training: where the sigmoid is flat, near 0 or 1, the push squared error gives to fix a confidently wrong answer almost disappears.

## Log loss: a confident wrong answer costs a lot

**Log loss**, also called **cross-entropy**, charges the model according to the probability it gave to what actually happened:

$$\text{loss} = -\big[\,y \ln p + (1 - y) \ln(1 - p)\,\big]$$

It looks worse than it is. Only one half is ever switched on:

- If the customer repaid (\(y = 1\)), the loss is \(-\ln p\).
- If they didn't (\(y = 0\)), the loss is \(-\ln(1 - p)\).

Either way, it's minus the log of the chance the model gave to the truth. Give the truth a high chance and the loss is small. Give it a tiny chance and the loss shoots up, with no ceiling.

Here's a worked example with three customers, all of whom repaid:

- Ama's model score gave her a 0.9 chance. Loss: \(-\ln 0.9 = 0.105\).
- Kofi got 0.5, a shrug. Loss: \(-\ln 0.5 = 0.693\).
- Yaw got 0.01: the model was nearly sure he'd default. Loss: \(-\ln 0.01 = 4.605\).

Yaw's loss alone is more than six times Kofi's and over forty times Ama's. Training averages the loss over every customer, so one confident mistake like Yaw's pulls hard on the weights.

Some books, and our class slides, label the groups \(-1\) and \(+1\) and write the same loss as \(\ln(1 + e^{-yz})\), where \(z\) is the score before the squash.

## Training it with gradient descent

There's no neat formula that gives the best weights in one go, the way there is for linear regression. So we use [gradient descent](02-gradient-descent.md): start with some weights, work out which way each one should move to lower the average log loss, take a small step, and repeat.

The slope of log loss turns out to be pleasantly simple. For one customer, the slope for weight \(w_j\) is

$$(p - y) \times x_j$$

where \(x_j\) is that customer's value for feature \(j\). If the model said 0.9 and the customer repaid, \(p - y = -0.1\): a small nudge. If it said 0.01 and they repaid, \(p - y = -0.99\): a big nudge. Each step moves every weight by the learning rate times the average of these over all customers.

Log loss with a sigmoid is one bowl with no false dips, so gradient descent won't get stuck in the wrong place.

## The decision boundary

Once you pick a threshold, every possible customer lands on one side or the other. The line between the two sides is the **decision boundary**.

With a threshold of 0.5, you lend when \(p > 0.5\), which happens exactly when the score \(z > 0\). So the boundary is where

$$b + w_1 \times \text{inflow} + w_2 \times \text{late} = 0$$

With two features that's a straight line on a chart of inflow against late payments. Customers on one side get a loan, customers on the other don't. Choosing a different threshold slides the line across without tilting it.

A straight boundary is the model's main limit. If the people who repay and the people who don't can't be split by a straight line (for example, if both very low and very high inflow tend to default), logistic regression on the raw features will do poorly. You'd need to build extra features or pick a different model.

## Try it

Here's a full example on made-up data. We invent 1,000 mobile money customers, decide who repays using a rule we choose, and see whether logistic regression can recover it. Log loss for guessing 50% for everyone is 0.693, so that's the number to beat.

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(1)
n = 1000
inflow = rng.gamma(2, 300, n)          # average money coming in each month, GH₵
late = rng.poisson(1, n)               # late repayments on past loans

# Made-up rule for who repays: more inflow helps, each late payment hurts
score = -0.5 + 0.004 * inflow - 0.9 * late
repaid = rng.random(n) < 1 / (1 + np.exp(-score))

X = np.column_stack([inflow, late])
X_train, X_test, y_train, y_test = train_test_split(X, repaid, test_size=0.3, random_state=0)

model = LogisticRegression().fit(X_train, y_train)
w_inflow, w_late = model.coef_[0]
print("weights:", round(w_inflow, 4), round(w_late, 2), "intercept:", round(model.intercept_[0], 2))
# weights: 0.0035 -0.88 intercept: -0.27

new = np.array([[800, 0],     # GH₵ 800 a month, never late
                [200, 3]])    # GH₵ 200 a month, late three times
print("chance of repaying:", model.predict_proba(new)[:, 1].round(2))
# chance of repaying: [0.92 0.1 ]

p_test = model.predict_proba(X_test)[:, 1]
print("log loss on test set:", round(log_loss(y_test, p_test), 3))
# log loss on test set: 0.474
print("log loss if we always say 50%:", round(log_loss(y_test, np.full(len(y_test), 0.5)), 3))
# log loss if we always say 50%: 0.693
```

(scikit-learn uses a faster cousin of gradient descent and adds a small penalty by default.)

The weights came out close to the rule we used to make the data (0.004 and \(-0.9\)). Reading them:

- Inflow has a positive weight. Each extra GH₵ 100 a month multiplies the odds of repaying by about \(e^{100 \times 0.0035} \approx 1.4\).
- Late payments have a negative weight. Each one multiplies the odds by about \(e^{-0.88} \approx 0.41\).

The decision boundary at 0.5 is where \(-0.27 + 0.0035 \times \text{inflow} - 0.88 \times \text{late} = 0\). A customer who has never been late needs only about GH₵ 78 a month to land on the "repay" side. Each late payment pushes that up by about GH₵ 250.

`predict_proba` gives the probabilities. scikit-learn also has `predict`, which applies a threshold of 0.5 for you. For anything where the two mistakes cost different amounts, take the probabilities and set your own threshold.

## In the course

In the credit-scoring problem, a lender in Ghana wanted to decide whom to lend to, but its labelled loans came from another country, Kenya. Logistic regression turned out to be hard to beat.

- Group 1 picked logistic regression. When they chose it, on later loans it scored a PR-AUC (a score for how well a model puts the rare defaulters near the top of its list, explained in the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md)) of 0.1075 against 0.0683 for a random forest, and it declines a loan when the chance of default is above 2.1% in Kenya. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Groups 2 and 3 also ended up with logistic regression; the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md) has their numbers.

Two capstones used it too:

- Group 1 predicted, for each of Ghana's 16 regions, whether a flood would be reported that week. Their model is logistic regression with a strong penalty that keeps the weights small. On 2023, the year they tuned on, it ranked flood weeks best (PR-AUC 0.39 against 0.30 for LightGBM), but the ranges overlapped, so they chose it because people can read it: each weight is a change in the odds of a flood. In a one-feature example, each extra 10 mm of rain in the past week multiplies the odds of a reported flood by 1.37. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 4 predicted which transformer areas in Accra would have a new outage of an hour or more starting in the next 24 hours. On their 2023 test, logistic regression scored a PR-AUC of 0.181, close to a random forest (0.194) and LightGBM (0.190), and they report the three as tied. All three beat a simple rule based on outages in the past 7 days (0.166). [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- A straight line can't give a probability, so logistic regression squashes a weighted sum with the sigmoid into a number between 0 and 1.
- A weight's sign gives the direction. Each extra unit of a feature multiplies the odds by \(e^{w}\).
- Log loss punishes confident wrong answers with no ceiling, and gradient descent finds the weights that make it smallest.

**Definitions**

- **Sigmoid**: the S-shaped function \(1 / (1 + e^{-z})\) that turns any score into a number between 0 and 1.
- **Logistic regression**: a classifier that passes a weighted sum of features through the sigmoid to give a probability.
- **Odds**: the chance of yes divided by the chance of no, \(p / (1 - p)\).
- **Log loss** (also called cross-entropy): minus the log of the probability the model gave to what actually happened.

**Practice questions**

1. A model has \(z = -1 + 0.002 \times \text{inflow} - 0.8 \times \text{late}\). A customer brings in GH₵ 1,000 a month and has been late once. What's their chance of repaying? Would they get a loan at a threshold of 0.5?

    ??? note "Answer"
        \(z = -1 + 2 - 0.8 = 0.2\), so \(p = 1 / (1 + e^{-0.2}) \approx 0.55\). That's above 0.5, so yes, though only just.

2. A customer defaulted (\(y = 0\)). Model A gave them a 0.7 chance of repaying and Model B gave 0.95. Work out each model's log loss for this customer.

    ??? note "Answer"
        When \(y = 0\), the loss is \(-\ln(1 - p)\). Model A: \(-\ln 0.3 \approx 1.204\). Model B: \(-\ln 0.05 \approx 2.996\). Both were wrong, but B was much more sure of itself, so it pays more than twice as much.

3. The weight on "late payments" is \(-0.7\). A colleague says "each late payment lowers the chance of repaying by 0.7". What's wrong, and what's the right reading?

    ??? note "Answer"
        A probability can't drop by 0.7 for every late payment, or two would take it below zero. The weight changes the score, and through it the odds: each late payment multiplies the odds by \(e^{-0.7} \approx 0.50\), so it roughly halves them. How much the probability itself moves depends on where it started.

## Further reading

- [Logistic regression](https://developers.google.com/machine-learning/crash-course/logistic-regression), from Google's free Machine Learning Crash Course, with interactive sigmoid and log loss examples
- [Logistic regression in the scikit-learn user guide](https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression), with the maths and the settings you can change
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 4 covers logistic regression
