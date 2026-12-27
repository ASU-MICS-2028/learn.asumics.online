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

What data leakage is, the ways it usually gets in, how to look for it, and the habits our groups used to keep it out. Every capstone group had to check their work for leakage, so this one matters.

## Before you start

You should know what a training set and a test set are: you train a model on one part of the data and check it on another part it hasn't seen. Nothing else is needed.

## A score that's too good to be true

Imagine you build a model to predict which students will fail a course, and it gets nearly every student right. Then you look at the columns it learnt from and find one called `resit_exam_booked`.

Students only book a resit after they fail. The model hasn't learnt anything about who struggles. It reads the answer off a column that gets filled in afterwards. Run it at the start of next semester, when nobody has booked a resit yet, and it has nothing to go on.

That's **data leakage**: during training, the model sees information it won't have when someone actually uses it. The score you measured is real. It just answers an easier question than the one you care about.

Leaks get in by two main routes. Either a column knows too much, or the way you split the data lets the test set in.

## Route 1: a column that knows too much

### It's filled in because of the outcome

Some columns only get a value because the thing you're predicting already happened. The resit column is one. A "late payment fee charged" column in a loans table is another: the fee exists because the borrower fell behind. This is called **target leakage** (the target is the thing you're predicting).

### It comes from the future

Say you're predicting tomorrow's kenkey sales at a chop bar, and one column is "this week's total sales". If this week includes tomorrow, the model is reading the future. This is **temporal leakage**. It's easy to miss in weekly or monthly totals, running averages and anything typed in later by hand.

### How to catch both

Pick the exact moment the prediction is made. Then go through every column and write down the latest moment it describes. Anything from after the prediction moment, or that exists only because of the outcome, comes out.

```mermaid
flowchart LR
    A["Columns describing<br/>up to 17:59 today"] -->|allowed| P(("Prediction<br/>made at 18:00"))
    B["Readings from<br/>tonight onwards"] -.->|leak| P
    P --> T["Tomorrow's outcome<br/>(the target)"]
```

## Route 2: a split that lets the test set in

### Preparing the data before you split it

Say your loans table has missing incomes, and you fill each gap with the median income. If you work out that median from every row and only then split off a test set, the test rows helped choose a number the model trains with. The same goes for building your list of categories, or picking your "best" columns, from the full table. This is called **train-test contamination**.

Filling gaps or rescaling columns this way usually changes things only a little. Picking columns is where it gets dangerous. As the code further down shows, a list of columns picked using every row can make pure noise look useful.

### The same thing on both sides

If one record, or a near copy of it, is in both the training set and the test set, the model can recognise it instead of predicting it. In the credit-scoring data our class used, a loan funded by two lenders appeared as two rows. Split those rows at random and the same loan can land on both sides. Sensors a few metres apart do the same thing, because they read almost the same values.

Data collected over time has its own version of this. Shuffle a year of daily rows into train and test at random, and each test day sits between training days from the same week. The model is mostly filling gaps. For anything that happens over time, train on older rows and test on newer ones.

## Two checks to make every time

- Compare two splits. Score the model with a random split, then with a split by date or by customer. If the random split wins by a lot, find out why. It might be leakage, or the newer data might really be different. Either way, report the stricter score.
- Cut the data and recompute. Take the data up to some date and build your columns. Then build them again from the full data and compare the rows before that date. If any value changed, that column was using information from later on.

## Habits that keep leaks out

These are the habits our groups ended up with in their own projects.

1. Give every column an "as of" time, and write a test that fails if a column ever looks ahead.
2. Put the data preparation and the model together in one **pipeline**: a single object that runs every step in order. Filling gaps, rescaling and picking columns then only ever learn from the data the model trains on.
3. Split the way the model will be used. Data collected over time gets split by time. A customer with many rows stays on one side.
4. Lock away a final test set and score it once. If you keep checking it while you tune, you slowly fit the model to it too.

Here's habit 2 in code. It uses cross-validation, which splits the data into five parts, trains on four and tests on the fifth, five times over, then averages the scores. The data is pure noise: 5,000 random columns and random labels. No honest model should beat a coin toss.

```python
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 5000))    # 5,000 meaningless columns
y = rng.integers(0, 2, size=200)    # random labels

# Leaky: pick the 20 "best" columns using every row, then cross-validate
X_picked = SelectKBest(f_classif, k=20).fit_transform(X, y)
print(cross_val_score(LogisticRegression(), X_picked, y, cv=5).mean())   # about 0.79

# Honest: the picking happens again inside each of the five rounds
model = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
print(cross_val_score(model, X, y, cv=5).mean())                         # about 0.51
```

The leaky version reports about 79% accuracy on data with no pattern in it at all. The 20 columns were chosen after looking at every label, including the ones it was later tested on.

## In the course

In the capstone, each group picked an African problem with a real decision-maker and built a model from raw data to a working tool. Every group had to include a leakage check.

- Group 1 ranked Ghana's 16 regions each Monday by the chance of a flood that week. Their first rule: a column for week *t* may only use information from before week *t* starts, and they never shuffle across time. They also wrote down the tempting leak: rain that falls *during* the predicted week is the best predictor of a flood, and no one could use it to warn people in advance. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2 predicted next month's crop prices in 12 markets. They tested with walk-forward folds (train on all earlier months, test on the next 12), kept a final holdout set locked and scored it once, and wrote tests that fail if a column uses future data. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 predicted next-day air quality across Accra. Their leakage check lists every column, the latest moment it describes and whether it's allowed at their 18:00 decision time (the diagram above follows their set-up). They also flagged three sensors sitting side by side as a risk for any split by site. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 picked the 10 transformer areas in Accra most likely to have an outage of an hour or more in the next 24 hours. Their tests include leakage tests and the cut-and-recompute check, and their final test results were scored once and locked. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

The credit-scoring problem, where a lender wanted to decide whom to lend to using another country's loan records, had some of the clearest leaks. The numbers below are PR-AUC and AUC, scores for how well a model separates defaulters from everyone else, where higher is better. The [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md) explains them.

- Group 3 found that the "total amount to repay" column gets updated after a default. Divided by the loan amount, it separated defaulters almost perfectly (an AUC of 0.98). Their naive pipeline scored a PR-AUC of 0.825. The honest one, which dropped the leaky columns, counted each loan once and tested on later loans, scored 0.145. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 2 showed how much the split matters. Their LightGBM model scored a PR-AUC of 0.30 with random folds, 0.19 when each customer's loans were kept together, and 0.15 when tested on the newest loans. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)

In the bed-nets problem, Group 2 measured contamination directly. Fitting their gap-filler on all the data instead of only the training data shifted the filled-in median population by 8,984 people, about 9%. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-1)

## Revision

**Key points**

- Leakage means the model trains on information it won't have when it's used.
- Two main routes: a column that knows too much (filled in because of the outcome, or from the future), or a split that lets the test set in (data prepared before splitting, or the same record on both sides).
- Pick the prediction moment and check every column's "as of" time against it.
- Put data preparation, especially picking columns, inside a pipeline so it only learns from training data.
- Split the way the model will be used, and score a locked test set once.

**Definitions**

- **Data leakage**: information reaching the model during training that it won't have when it's used.
- **Target leakage**: a column whose value depends on the outcome having already happened.
- **Temporal leakage**: a column that uses information from after the prediction moment.
- **Train-test contamination**: a data preparation step that learnt from data including the test set.
- **Pipeline**: data preparation steps and a model bundled into one object, so every step learns from the same data.

**Practice questions**

1. You standardise all your columns (rescale each to an average of 0 and a standard deviation of 1), then split the data 80/20 and train. What's wrong, and how do you fix it?

    ??? note "Answer"
        The averages and standard deviations were worked out using the test rows too, so the test set helped shape training. Split first, work out the averages and standard deviations from the 80% only, and use those same numbers on the 20%. A pipeline does this for you. (With just rescaling the effect is often small, but the habit matters for steps like picking columns.)

2. A hospital model predicts sepsis with 98% accuracy. Its most important column is "antibiotics prescribed". Should you trust it?

    ??? note "Answer"
        Probably not. If antibiotics are prescribed because a doctor already suspects sepsis, the column hands the model the answer: target leakage. Check when the column gets filled in compared with when the model would run. If it's later, drop it and test again. The honest score will likely be much lower.

3. Your model scores much higher with random cross-validation than when you train on 2022 and test on 2023. What might be going on?

    ??? note "Answer"
        Likely temporal leakage. Random splits let the model learn from later rows to predict earlier ones, and similar rows from the same weeks land on both sides. It could also be that 2023 simply looks different from 2022. Either way, report the score from the time-based split, because it matches how the model will be used.

## Further reading

- [Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html), scikit-learn's guide to leakage in data preparation, with code
- [Data leakage](https://www.kaggle.com/code/alexisbcook/data-leakage), a short free Kaggle Learn lesson with a worked example
- [Leakage and the reproducibility crisis in ML-based science](https://reproducible.cs.princeton.edu/), Kapoor and Narayanan's survey of how leakage has affected published research
