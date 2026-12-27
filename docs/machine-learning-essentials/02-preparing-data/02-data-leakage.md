---
title: "Data leakage: answers hidden in your features"
course: machine-learning-essentials
topic: preparing-data
order: 2
video: {type: presenter, youtube: null}
sources:
  - School/Machine Learning Essentials/lectures/lec3_datapreprocessingAndleakge.pptx (slides 21 to 34)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 2.md
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Final Presentation.md
  - github.com/ASU-MICS-2028/mle-group-1-capstone (README, AGENTS.md, docs/decisions/0004-temporal-split.md, knowledge/forecast-leakage.md, knowledge/capstone-scope-rules.md)
  - github.com/ASU-MICS-2028/mle-group-2-capstone README
  - github.com/ASU-MICS-2028/mle-group-3-capstone (README, docs/leakage_check.md, docs/brief_checklist.md)
  - github.com/ASU-MICS-2028/mle-group-4-capstone README
  - github.com/ASU-MICS-2028/mle-group-2-prosit-1 README (Table 3)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 README
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (README, reports/claims_table.md, reports/report.md)
---

# Data leakage: answers hidden in your features

## What you'll learn

What data leakage is, the four ways it usually gets in, how to go looking for it, and the habits our groups used to keep it out. Every capstone group had to write a leakage audit, so this is one to get right.

## Before you start

It helps to know what a training set and a test set are: you train a model on one part of the data and check it on another part it hasn't seen. Nothing else is needed.

## A score that's too good to be true

Imagine you build a model to predict which students will fail a course, and it gets nearly every student right. Then you look at the features and find one called `resit_exam_booked`. Students only book a resit after they fail. The model hasn't learnt anything about who struggles; it reads the answer off a column that gets filled in afterwards. Run it at the start of next semester, when nobody has booked a resit yet, and it has nothing to go on.

That's **data leakage**: the model gets to see, during training, information it won't have when someone actually uses it. The score you measured is real. It just answers an easier question than the one you care about.

Leaks get in by two main routes. Either a column knows too much, or the split lets the test set in.

## Route 1: a column that knows too much

### It's filled in by the outcome

Some columns only get their value because the thing you're predicting already happened. The resit column is one. A "late payment fee charged" column in a loan dataset is another: the fee exists because the borrower fell behind. This is usually called **target leakage**.

### It comes from the future

Suppose you're predicting tomorrow's kenkey sales at a chop bar, and one feature is "this week's total sales". If this week includes tomorrow, the model is reading the future. This is **temporal leakage**. It's easy to miss with weekly or monthly totals, rolling averages and anything filled in later by hand.

The way to catch both is the same: fix the moment the prediction is made, then check every column against it. For each feature, write down the latest moment it describes. Anything that describes a moment after the prediction, or exists only because of the outcome, comes out.

## Route 2: a split that lets the test set in

### Preprocessing that sees every row

Say your loans table has missing incomes and you fill each gap with the median income. If you work out that median from every row and only then split off a test set, the test rows have helped choose a number used in training. The same goes for building your list of categories, or choosing your "best" features, from the full table. This is **train-test contamination**.

A median or a scaler usually moves things only a little. Choosing features is where it gets dangerous, as the code further down shows: chosen on all the rows, a feature list can make pure noise look predictive.

### The same thing on both sides

If one record, or a near copy of it, sits in both training and test, the model can recognise it instead of predicting it. In the credit-scoring data our class used, a loan funded by two lenders appeared as two rows; split those rows randomly and the same loan can land on both sides. Sensors placed a few metres apart do the same thing, reading almost identical values.

Time-ordered data has its own version of this. Shuffle a year of daily rows randomly into train and test and each test day sits between training days from the same week, so the model is mostly filling gaps. For anything that happens over time, fit on older rows and score on newer ones.

## Two checks worth making every time

- Compare splits. Score the model with a random split and with a split by date or by customer. If the random split wins by a lot, find out why. It may be leakage, or newer data may really be different; either way, the stricter split is the number to report.
- Cut the data and recompute. Take the data up to some date, build the features, then build them again with the full data and compare the rows before that date. If any feature value changed, it was using information from later on.

```mermaid
flowchart LR
    A["Features describing<br/>up to 17:59 today"] -->|allowed| P(("Prediction<br/>made at 18:00"))
    B["Readings from<br/>tonight onwards"] -.->|leak| P
    P --> T["Tomorrow's outcome<br/>(the target)"]
```

## Habits that keep leaks out

These are the habits our groups ended up with, in their own projects.

1. Give every feature an as-of time, and write a test that fails if a feature ever looks ahead.
2. Bundle the preprocessing with the model in one pipeline. Imputing, scaling, encoding and feature selection then get fitted only on whatever data the model is trained on. That also makes cross-validation honest, because the steps are refitted inside every fold.
3. Split the way the model will be used. Time-ordered data gets split by time. Customers with many rows get kept together on one side.
4. Seal a final test set and score it once. If you keep checking the test set while you tune, you slowly fit to it too.

Here's what point 2 looks like in code. The data below is pure noise, 5,000 random columns and random labels, so no honest model should beat a coin toss:

```python
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 5000))    # 5,000 meaningless features
y = rng.integers(0, 2, size=200)    # random labels

# Leaky: pick the 20 "best" features using every row, then cross-validate
X_picked = SelectKBest(f_classif, k=20).fit_transform(X, y)
print(cross_val_score(LogisticRegression(), X_picked, y, cv=5).mean())   # about 0.79

# Honest: the selection happens inside each fold
model = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
print(cross_val_score(model, X, y, cv=5).mean())                         # about 0.51
```

The leaky version reports about 79% accuracy on data with no signal at all, because the features were chosen after looking at the test folds' labels.

## In the course

In the capstone, each group picked an African problem with a real decision-maker and built a model from raw data to a working tool, and every one of them had to include a leakage audit.

- Group 1 ranked Ghana's 16 regions each Monday by the chance of a flood that week. Their first rule: a feature for week *t* may only use information from before week *t* starts, and they never shuffle across time. They also wrote down the tempting leak: rain that falls *during* the predicted week is the best predictor of a flood, and no one could use it to warn people in advance. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2 predicted next month's crop prices in 12 markets. They tested with walk-forward folds (train on all earlier months, test on the next 12), kept a final holdout sealed and scored it once, and wrote tests that fail if a feature uses future data. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 predicted next-day air quality across Accra. Their leakage audit lists every column, the latest moment it describes and whether it's allowed at their 18:00 decision time (the diagram above follows their set-up). They also flagged three sensors sitting side by side as a risk for any split by site. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 picked the 10 transformer areas in Accra most likely to have an outage of an hour or more in the next 24 hours. Their test suite includes leakage tests and a truncation test, and their final test results were scored once and locked. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

The credit-scoring problem, where a lender wanted to decide whom to lend to using another country's loan records, had some of the clearest leaks:

- Group 3 found that the "total amount to repay" column gets updated after a default. Divided by the loan amount, it separated defaulters almost perfectly (an AUC of 0.98). Their naive pipeline scored a PR-AUC of 0.825. The honest one, which dropped the leaky columns, counted each loan once and tested on later loans, scored 0.145. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 2 showed how much the split matters: their LightGBM model scored a PR-AUC of 0.30 with random folds, 0.19 when each customer's loans were kept together, and 0.15 when tested on the newest loans. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)

And in the bed-nets problem, Group 2 measured contamination directly: fitting their imputer on all the data instead of the training data only shifted the filled-in median population by 8,984 people, about 9%. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-1)

## Revision

**Key points**

- Leakage means the model trains on information it won't have when it's used.
- Two main routes: a column that knows too much (it's filled in by the outcome, or comes from the future), or a split that lets the test set in (shared preprocessing, or the same record on both sides).
- Fix the prediction moment and check every feature's as-of time against it.
- Fit preprocessing (especially feature selection) inside a pipeline, so it's refitted in every fold.
- Split the way the model will be used, and score a sealed test set once.

**Definitions**

- **Data leakage**: information reaching the model during training that it won't have at prediction time.
- **Target leakage**: a feature whose value depends on the outcome having already happened.
- **Temporal leakage**: a feature that uses information from after the prediction moment.
- **Train-test contamination**: a preprocessing step fitted on data that includes the test set.
- **Pipeline**: preprocessing steps and a model bundled into one object, so fitting it fits every step on the same data.

**Practice questions**

1. You standardise all your features, then split the data 80/20 and train. What's wrong, and how do you fix it?

    ??? note "Answer"
        The scaler's mean and standard deviation were worked out using the test rows too, so the test set helped shape training. Split first, fit the scaler on the 80% only, and apply that fitted scaler to the 20%. Putting the scaler in a pipeline does this for you. (With just a scaler the effect is often small, but the habit matters for steps like feature selection.)

2. A hospital model predicts sepsis with 98% accuracy. Its most important feature is "antibiotics prescribed". Should you trust it?

    ??? note "Answer"
        Probably not. If antibiotics are prescribed because a doctor already suspects sepsis, the column hands the model the answer: target leakage. Check when the column gets filled in compared with when the model would run. If it's later, drop it and test again; the honest score will likely be much lower.

3. Your model scores much higher with random cross-validation than when you train on 2022 and test on 2023. What might be going on?

    ??? note "Answer"
        Likely temporal leakage: random folds let the model learn from later rows to predict earlier ones, and similar rows from the same weeks land on both sides. It could also be that 2023 simply looks different from 2022. Either way, the time-based score is the one to report, because it matches how the model will be used.

## Further reading

- [Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html), scikit-learn's guide, with code, to leakage in preprocessing
- [Data leakage](https://www.kaggle.com/code/alexisbcook/data-leakage), a short free Kaggle Learn lesson with a worked example
- [Leakage and the reproducibility crisis in ML-based science](https://reproducible.cs.princeton.edu/), Kapoor and Narayanan's survey of how leakage has affected published research
