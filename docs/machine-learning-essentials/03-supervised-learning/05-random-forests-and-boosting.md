---
title: "Random forests and boosting"
course: machine-learning-essentials
topic: supervised-learning
order: 5
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 7.md (93:36 to 101:45)
  - School/Machine Learning Essentials/lectures/lec5_supervisedLearning_survey.pdf (slides 17 to 29)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (docs/adr/0018-loan-amount-model.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (docs/interpretation.md)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (reports/report.md)
  - github.com/ASU-MICS-2028/mle-group-1-capstone README
  - github.com/ASU-MICS-2028/mle-group-2-capstone README
  - github.com/ASU-MICS-2028/mle-group-3-capstone (src/models.py, reports/results_models.csv)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (evidence/step10_test/2026-12-11_test_scoring.md, report/paper/sections/06_results.md)
---

# Random forests and boosting

## What you'll learn

Why many different decision trees predict better than one, how a random forest makes them different, and how boosting builds trees one after another so each fixes the last one's mistakes.

## Before you start

Read [decision trees](04-decision-trees.md) first. The bootstrap in [sampling and uncertainty](../01-foundations/03-sampling-and-uncertainty.md) and the step size in [gradient descent](02-gradient-descent.md) will also help.

## Perfect on old mornings, worse on new ones

You grow a decision tree on made-up records from a chop bar: will the waakye sell out before noon? It gets the morning's rain, whether the school next door is open, the day, the price and four columns of pure noise. On the 1,400 mornings it learned from, it's right every time. On 600 mornings it hasn't seen, it's right 78.5% of the time.

A deep tree keeps splitting until every leaf is pure, so it learns the quirks of its training rows as if they were rules. Grow it on a slightly different sample and you get a different tree with different mistakes.

The fix sounds too simple: grow hundreds of trees and let them vote. A random forest does that and scores 83.0% on the same 600 mornings. Why should more of a flawed model be better?

## Why a crowd of trees beats one

At Techiman market, ask one trader to guess the weight of a sack of yams and she might be off by 10 kg. Ask 200 traders and average their guesses, and the average usually lands closer than most single guesses. Some guess high, some low, and the misses cancel.

That only works if the guesses are different. If every trader copies the loudest one, you have one guess repeated 200 times, and averaging fixes nothing.

Trees behave the same way. A deep tree has low **bias** (it isn't pulled in one wrong direction on average) but high **variance** (its predictions swing a lot depending on which rows it trained on). Averaging many trees keeps the low bias and cancels much of the swing, as long as the trees make different mistakes. A model built by combining many models like this is called an **ensemble**.

## Random forests: different rows, different features

A random forest makes its trees different in two ways.

First, each tree learns from its own **bootstrap sample**: you draw as many rows as you have, at random and with replacement, as in the [sampling lesson](../01-foundations/03-sampling-and-uncertainty.md). Some mornings get drawn twice and some not at all. On average a bootstrap sample holds about 63% of the distinct rows. Training models on bootstrap samples and combining them is called **bagging** (short for bootstrap aggregating).

Second, at every split, the tree may only look at a random handful of the features: in our chop bar data, only 2 of the 8, picked afresh at each split (scikit-learn's default is the square root of the number of features). Without this, one strong feature like rain would win the first split in nearly every tree, and the trees would end up alike.

Then the trees combine. For a yes/no question, each tree votes and the majority wins. For a number, like tomorrow's price, the forest averages the trees' predictions. (scikit-learn averages the trees' probabilities, which nearly always gives the same answer as a vote.)

Forest trees are grown deep with no pruning. Each one overfits its own sample, and the averaging cleans that up.

A forest can also tell you which features it used. Its built-in score adds up how much each feature's splits lowered the impurity, and it can mislead: a column of random decimals offers hundreds of places to split, and some of them look good by luck. Shuffling one column in the test data and watching how far the score drops is a fairer test. Neither says a feature causes the outcome.

## Boosting: trees that fix each other's mistakes

Boosting also uses many trees, but it builds them one after another. Each new tree is trained on what the model so far still gets wrong.

Here it is by hand on the six trotro trips from the [gradient descent lesson](02-gradient-descent.md) (made-up fares, GH₵, by distance). We use stumps: trees with a single split.

1. Start by guessing the average fare, GH₵6.75, for every trip.
2. Work out each miss: real fare minus guess.
3. Grow a stump that predicts the misses. The best single split is at 7 km: trips up to 7 km are on average 1.25 below the guess, and longer trips 2.50 above it.
4. Add the stump's prediction to the guess, but only half of it. That half is the **learning rate**, here 0.5.

| Distance (km) | Fare | Start guess | Miss | Stump says | New guess | New miss |
|---|---|---|---|---|---|---|
| 2 | 4.00 | 6.75 | −2.75 | −1.25 | 6.125 | −2.125 |
| 4 | 5.00 | 6.75 | −1.75 | −1.25 | 6.125 | −1.125 |
| 5 | 6.00 | 6.75 | −0.75 | −1.25 | 6.125 | −0.125 |
| 7 | 7.00 | 6.75 | +0.25 | −1.25 | 6.125 | +0.875 |
| 9 | 8.50 | 6.75 | +1.75 | +2.50 | 8.000 | +0.500 |
| 12 | 10.00 | 6.75 | +3.25 | +2.50 | 8.000 | +2.000 |

The new guess for the 2 km trip is \(6.75 + 0.5 \times (-1.25) = 6.125\). The mean squared error drops from about 4.15 to 1.80. Then the second stump is grown on the new misses, and so on:

$$\text{guess after } M \text{ trees} = \text{average} + \eta \times (\text{tree}_1 + \text{tree}_2 + \dots + \text{tree}_M)$$

where \(\eta\) is the learning rate. scikit-learn can do the same thing:

```python
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor

distance = np.array([2, 4, 5, 7, 9, 12]).reshape(-1, 1)   # one column of features
fare = np.array([4.0, 5.0, 6.0, 7.0, 8.5, 10.0])

for trees in [1, 2, 3, 10, 100]:
    model = GradientBoostingRegressor(n_estimators=trees, max_depth=1, learning_rate=0.5)
    model.fit(distance, fare)
    guess = model.predict(distance)
    loss = float(np.mean((fare - guess) ** 2))
    print(trees, ", ".join(f"{g:.3f}" for g in guess), "loss", round(loss, 3))

# 1 6.125, 6.125, 6.125, 6.125, 8.000, 8.000 loss 1.802
# 2 5.312, 5.312, 6.531, 6.531, 8.406, 8.406 loss 0.812
# 3 4.953, 4.953, 6.172, 6.891, 8.766, 8.766 loss 0.424
# 10 4.069, 4.878, 6.097, 6.816, 8.691, 9.950 loss 0.017
# 100 4.004, 4.993, 6.010, 6.990, 8.507, 9.996 loss 0.0
```

The first line matches our table. By 100 stumps the model has learned all six fares almost exactly, including whatever was luck in them. With six trips, that's memorising, and it's how boosting overfits: it keeps chasing the last few misses until only noise is left.

## Boosting is gradient descent with trees

For squared error, the misses point straight downhill on the loss, the direction the [gradient descent lesson](02-gradient-descent.md) steps in. So each new tree is one step downhill, and the learning rate is the step size. For other losses, like the log loss used for yes/no questions, each tree is fitted to the slope of that loss instead of the plain misses. That's where the name **gradient boosting** comes from.

So the learning rate and the number of trees trade against each other: halve the step and you need about twice as many trees to get as far, but you're less likely to jump past the good answer into the noise. People usually pick a small learning rate, like 0.05 or 0.1, and stop adding trees once the score on held-out data stops improving (early stopping, from the gradient descent lesson).

Boosting trees are usually shallow, since each only fixes a bit of what's left.

## One tree, a forest and boosting side by side

Back to the chop bar. In this made-up data, rain, the school and the price matter, Saturdays help a little, and the four noise columns mean nothing at all.

```python
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

# Made-up data: does a chop bar sell out of waakye before noon?
rng = np.random.default_rng(1)
n = 2000
rain = rng.exponential(5, n)            # mm of rain that morning
school = rng.integers(0, 2, n)          # 1 if the school next door is open
day = rng.integers(0, 7, n)             # 0 = Monday ... 5 = Saturday, 6 = Sunday
price = rng.uniform(5, 15, n)           # cedis a plate
noise = rng.normal(0, 1, (n, 4))        # four columns that mean nothing

score = (1.5 * school - 0.25 * rain + 1.0 * (day == 5) - 0.3 * (price - 10)
         + 0.8 * school * (rain < 3))   # a dry school day is extra good
sold_out = (score + rng.normal(0, 1, n) > 0.5).astype(int)
X = np.column_stack([rain, school, day, price, noise])

X_train, X_test, y_train, y_test = train_test_split(X, sold_out, test_size=0.3, random_state=0)
print("always say no:", round(1 - y_test.mean(), 3))

models = {
    "one tree": DecisionTreeClassifier(random_state=0),
    "random forest": RandomForestClassifier(n_estimators=300, oob_score=True, random_state=0),
    "gradient boosting": GradientBoostingClassifier(n_estimators=300, learning_rate=0.05,
                                                    max_depth=3, random_state=0),
}
for name, model in models.items():
    model.fit(X_train, y_train)
    print(f"{name}: train {model.score(X_train, y_train):.3f}, test {model.score(X_test, y_test):.3f}")

print("out-of-bag:", round(models["random forest"].oob_score_, 3))

# always say no: 0.63
# one tree: train 1.000, test 0.785
# random forest: train 1.000, test 0.830
# gradient boosting: train 0.949, test 0.835
# out-of-bag: 0.834
```

`model.score` returns accuracy, the share of mornings the model gets right. Saying "won't sell out" every day would already be right 63% of the time, so that's the bar to clear.

The single tree is perfect on its training rows and drops to 78.5% on new ones. The forest is also perfect on training rows, since each of its trees memorised its own sample, but the vote gets 83.0% on new mornings.

The last line is a free check. Each tree never saw about 37% of the training rows, the ones left out of its bootstrap sample: its **out-of-bag** rows. Predict each row using only the trees that never saw it, and you get the **out-of-bag score**, here 83.4%, close to the test score without touching the test rows. It's only as honest as a random split, though. With data in time order, you still test on later data, as the [data leakage lesson](../02-preparing-data/02-data-leakage.md) explains.

Boosting doesn't memorise the training rows (94.9%) and scores 83.5%, a hair above the forest. That's the usual pattern. The forest got there with almost no choices from us: more trees would only cost time, and noisy labels don't throw it much. Boosting needed a learning rate, a number of trees and a depth, and with a bigger learning rate or many more trees it would start chasing noise. So a forest is hard to break, and boosting usually wins if you tune it with care on honest held-out data.

Neither forests nor boosting can extrapolate: past the edge of the training data, every tree gives the same answer it gave at the edge, so the prediction goes flat. A tree model can't forecast a price higher than any it has seen.

In practice you'll also meet XGBoost and LightGBM, free libraries that do gradient boosting fast on large tables, and most groups in our class tried LightGBM.

## In the course

In the credit-scoring problem, a mobile money lender in Ghana wanted to decide whom to lend to and how much, but its labelled loans came from Kenya. Tree ensembles were the main rivals to plain linear models. Several groups scored models by PR-AUC (a score for how well a model puts the rare cases near the top of its list, see the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md)).

- Group 1 predicted loan amounts. On later loans, measured as the average miss on a log scale (MAE), LightGBM scored 0.581 against 0.630 for ridge regression (a linear model). [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Group 2 found their LightGBM leaning on the lender's funding share and the month the loan was paid out (by SHAP, another way of scoring features). These mostly marked when a loan was issued, not who the borrower was. Taking out the date features raised LightGBM's PR-AUC on 2023-onward loans from 0.148 to 0.153. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3's LightGBM beat logistic regression under random (stratified) cross-validation, PR-AUC 0.233 against 0.184, but lost on later loans, 0.106 against 0.129. The default LightGBM and the forest fitted the 2022 lending boom closely and lost the most ground afterwards. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 4's work on the loan problem isn't public.

In the capstones, each group chose its own African problem.

- Group 1 ranked Ghana's 16 regions each week by flood risk. On 2023, the year they tuned on, the forest (0.28) and LightGBM (0.30) didn't beat their logistic regression. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2 forecast next month's crop prices in 12 markets. On the practice years, LightGBM's average miss was GH₵0.357 per kg against 0.358 for "next month = this month": a match, not a win. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 predicted whether a sensor site's air would be unhealthy tomorrow, using scikit-learn's `HistGradientBoostingClassifier` for boosting. In their first model comparison (trained on 2023/24, scored on 2024/25), a single tree scored a PR-AUC of 0.869 and the forest 0.945. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 picked 10 transformer areas in Accra to inspect each morning. A random forest, LightGBM and logistic regression tied on their 2023 test. On the 2022 validation year, permutation importance (shuffling each feature in turn) was led by each site's own outage history; sensor coverage also carried signal, which they note may reflect the grid or only how well a site is measured. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Averaging many trees cancels much of a single tree's swing, but only if the trees make different mistakes.
- A random forest makes trees different with bootstrap samples and a random few features at each split. Its out-of-bag rows give a free test score.
- Boosting builds shallow trees one after another, each fitted to what's still wrong, with the learning rate as its step size.
- Forests are hard to break. Boosting usually wins with careful tuning, and on small or simple problems a plain model can tie both.

**Definitions**

- **Ensemble**: a model made by combining the predictions of many models.
- **Bagging**: training each model on its own bootstrap sample and combining them by vote or average.
- **Random forest**: bagged decision trees where each split may only consider a random subset of the features.
- **Out-of-bag score**: a forest's score worked out, row by row, from only the trees that never saw that row.
- **Boosting**: building models one after another, each trained on the mistakes of the ones before.
- **Gradient boosting**: boosting where each new tree is fitted to the slope of the loss, a step downhill.
- **Learning rate**: the share of each new tree's correction that boosting adds.

**Practice questions**

1. You have 1,000 rows and grow a random forest. Roughly how many distinct rows does each tree see, and what happens to the rest?

    ??? note "Answer"
        About 630, because a bootstrap sample holds about 63% of the distinct rows. The other 370 or so are that tree's out-of-bag rows. The forest uses them to score itself: each row is predicted only by the trees that never trained on it.

2. Go back to the trotro table and use a learning rate of 0.1 instead of 0.5. What's the new guess for the 12 km trip after the first stump? Would you need more stumps or fewer to get close to the real fares?

    ??? note "Answer"
        \(6.75 + 0.1 \times 2.50 = 7.00\). Each stump now adds a fifth as much as before, so you need many more stumps to get close. In return, each step is smaller, so the model is less likely to overshoot and chase noise early.

3. A forest predicts maize prices from past prices in a market. Every price in its training data was below GH₵10 per kg. Next year prices jump to GH₵14. What will the forest predict, and why?

    ??? note "Answer"
        Something no higher than the top of what it saw, around the highest prices in training. Past the edge of the training data, every tree gives the same answer it gave at the edge, so the forest's prediction goes flat.

## Further reading

- [Ensembles: gradient boosting, random forests, bagging and more](https://scikit-learn.org/stable/modules/ensemble.html), scikit-learn's user guide
- [Decision forests](https://developers.google.com/machine-learning/decision-forests), Google's free course on random forests and gradient boosted trees
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 8 covers bagging, random forests and boosting
