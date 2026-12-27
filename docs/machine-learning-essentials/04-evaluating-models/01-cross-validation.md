---
title: Train, validate, test and cross-validation
course: machine-learning-essentials
topic: evaluating-models
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 6.md (166:07 to 176:05)
  - School/Machine Learning Essentials/lectures/lec5_supervisedLearning_survey.pptx (slides 6 and 48)
  - School/Machine Learning Essentials/lectures/lec4_supervisedLearning.pptx (slides 51 to 54)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (docs/adr/0014-time-test-known-outcomes.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (docs/DECISIONS.md D-7)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (reports/report.md, noise floor paragraph)
  - github.com/ASU-MICS-2028/mle-group-1-capstone (learnings/a-setting-tuned-on-one-year-can-break-on-others.md)
  - github.com/ASU-MICS-2028/mle-group-2-capstone (README holdout section, reports/models.md MAE by fold)
  - github.com/ASU-MICS-2028/mle-group-3-capstone README (status paragraph)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (params.yaml, evidence/step09_splits/2026-12-10_features_v2.md, tests/README.md)
---

# Train, validate, test and cross-validation

## What you'll learn

Why we split data three ways instead of two, what the validation set is for, how k-fold cross-validation works step by step, which kind of folds to use for your data, and how to read the scores that come back.

## Before you start

You should know that a model is trained on one part of the data and checked on another part it hasn't seen. [Data leakage](../02-preparing-data/02-data-leakage.md) explains why that check has to be honest, and [overfitting](../03-supervised-learning/07-bias-variance-and-regularisation.md) explains what goes wrong when a model learns its training data too well. It helps to have met a **hyperparameter**: a setting you choose before training, like how deep a tree may grow.

## Forty tries at a coin flip

Here's a model that can't possibly work. The data is 10 columns of random numbers, and the label is a coin flip. You try 40 settings of a nearest-neighbours model (it predicts by looking at the most similar rows, and the setting is how many it looks at) and keep whichever scores best on your 50-row test set.

```python
import numpy as np
from sklearn.neighbors import KNeighborsClassifier

rng = np.random.default_rng(6)

def coin_flips(n):
    # 10 columns of noise and a label that is a pure coin flip
    return rng.normal(size=(n, 10)), rng.integers(0, 2, n)

X_train, y_train = coin_flips(200)
X_test, y_test = coin_flips(50)        # a small test set
X_new, y_new = coin_flips(10_000)      # what the model meets later

best_n, best_score = None, 0
for n in range(1, 41):                  # try 40 settings
    model = KNeighborsClassifier(n_neighbors=n).fit(X_train, y_train)
    score = model.score(X_test, y_test)
    if score > best_score:
        best_n, best_score = n, score

model = KNeighborsClassifier(n_neighbors=best_n).fit(X_train, y_train)
print("best setting on the test set:", best_n)
print("its test score:", round(best_score, 2))
print("on 10,000 new rows:", round(model.score(X_new, y_new), 2))

# best setting on the test set: 23
# its test score: 0.6
# on 10,000 new rows: 0.51
```

60% on the test set, for a coin flip. On fresh data it drops back to 51%, which is what it really is.

Nothing leaked from the future here, and no row sat on both sides. The test set just got used to make a choice. With 50 rows, some settings get lucky, and picking the luckiest one picks the luck too. So how do you choose settings and still end up with a score you can trust?

## Three sets, three jobs

Think of a football team before the season. Training games are where the players learn. Friendlies are where the coach tries out line-ups and picks the one that works. The league match is the one that counts, and it's played once. A coach who keeps replaying the same friendly until his team wins it has learnt nothing about the league.

Data gets split the same way:

- The **training set** is the training games. The model learns from it.
- The **validation set** is the friendlies. You use it to compare models and pick settings: how many neighbours, how deep a tree, which columns to keep. Nothing is learnt from it directly, but every choice you make by looking at it bends towards it a little.
- The **test set** is the league match. You lock it away at the start and score it once, at the very end, after every choice is made.

```mermaid
flowchart LR
    D[All your data] --> T[Test set<br/>locked away]
    D --> R[The rest]
    R --> TR[Training set<br/>the model learns]
    R --> V[Validation set<br/>compare and choose]
    TR --> M[Final choice]
    V --> M
    M -->|score once| T
```

A common split is something like 60% training, 20% validation and 20% test.

## The trouble with one validation set

A single validation set has two problems when data is small.

First, it eats data. Say you have 200 rows. Lock away 40 for testing and 40 for validation and the model only trains on 120.

Second, the score depends on which rows happened to land in it. Here are 100 made-up loan records and one logistic regression model, scored on five different random 80/20 splits:

```python
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold, cross_val_score, train_test_split

X, y = make_classification(n_samples=100, n_features=8, flip_y=0.25, random_state=1)
model = LogisticRegression()

# One validation set, five different random splits
for seed in range(5):
    X_tr, X_va, y_tr, y_va = train_test_split(X, y, test_size=0.2, random_state=seed)
    print("split", seed, round(model.fit(X_tr, y_tr).score(X_va, y_va), 2))

# Five-fold cross-validation
folds = KFold(n_splits=5, shuffle=True, random_state=0)
scores = cross_val_score(model, X, y, cv=folds)
print("fold scores:", scores.round(2).tolist())
print("mean:", round(scores.mean(), 2), " std:", round(scores.std(), 2))

# split 0 0.55
# split 1 0.9
# split 2 0.8
# split 3 0.75
# split 4 0.75
# fold scores: [0.55, 0.9, 0.8, 0.9, 0.9]
# mean: 0.81  std: 0.14
```

Same model, same data. One split says 55%, another says 90%. If you'd only made one split, you'd have no idea which kind you got. The last three lines are the fix, explained next. (The std, or standard deviation, is how far a typical score sits from the average.)

## k-fold cross-validation, step by step

**Cross-validation** uses every row for validation once, so no single lucky or unlucky split decides the score. The most common kind is **k-fold**:

1. Shuffle the rows and cut them into \(k\) equal parts, called **folds**.
2. Hold out fold 1. Train on the other \(k - 1\) folds and score on fold 1.
3. Put fold 1 back, hold out fold 2, train on the rest, score fold 2.
4. Keep going until every fold has been held out once.
5. Report the average of the \(k\) scores, and how much they spread.

Take 10 rows and \(k = 5\), so each fold has 2 rows:

| Round | Validate on | Train on |
|---|---|---|
| 1 | rows 1, 2 | rows 3 to 10 |
| 2 | rows 3, 4 | rows 1, 2 and 5 to 10 |
| 3 | rows 5, 6 | rows 1 to 4 and 7 to 10 |
| 4 | rows 7, 8 | rows 1 to 6, 9, 10 |
| 5 | rows 9, 10 | rows 1 to 8 |

Each row is validated on exactly once and trained on four times. You train five separate models, and each one is scored on rows it never saw.

In the code above, the five folds scored 0.55, 0.9, 0.8, 0.9 and 0.9, for an average of 0.81.

The \(k\) models are thrown away afterwards. They were only there to measure. When you've made your choices, you train one final model on all the training data.

## How many folds?

The choice of \(k\) is a trade.

- A small \(k\) means each model trains on less data. With \(k = 2\), each round trains on only half, so the score comes out a bit worse than the final model will really do.
- A large \(k\) means more rounds. With \(k = 50\) on 50 rows, you train 50 models.

That last case has a name: **leave-one-out** cross-validation, where every fold is a single row. It squeezes the most training data out of a tiny dataset, which is why it's used when you really can't spare rows, but it's slow on anything big.

Five or ten folds is the usual choice. They give each model 80% or 90% of the data without taking forever.

## Stratified folds for rare outcomes

When one outcome is rare, random folds can share it out badly. Here are 100 loans, 10 of them defaults, cut into five folds:

```python
import numpy as np
from sklearn.model_selection import KFold, StratifiedKFold

y = np.array([1] * 10 + [0] * 90)    # 10 defaults in 100 loans
X = np.zeros((100, 1))               # the columns don't matter here

for name, folds in [("plain", KFold(5, shuffle=True, random_state=0)),
                    ("stratified", StratifiedKFold(5, shuffle=True, random_state=0))]:
    counts = [int(y[val].sum()) for _, val in folds.split(X, y)]
    print(name, "defaults in each validation fold:", counts)

# plain defaults in each validation fold: [3, 2, 4, 0, 1]
# stratified defaults in each validation fold: [2, 2, 2, 2, 2]
```

With plain folds, one fold has no defaults at all. You can't measure how many defaults a model catches in a fold that has none, and the other folds' scores jump around with their counts. **Stratified** folds cut each outcome separately, so every fold gets the same share of defaults. For classification with a rare outcome, use stratified folds by default. (The [precision and recall lesson](02-precision-recall-and-imbalance.md) covers which score to use for rare outcomes.)

## When rows aren't independent: groups and time

Plain and stratified folds both assume each row is a separate case. When rows come in groups or over time, random folds leak, and the [leakage lesson](../02-preparing-data/02-data-leakage.md) explains why. Here are the folds to use instead.

**Grouped** folds keep every row from one group (a customer, a clinic, a sensor site) in the same fold. In scikit-learn that's `GroupKFold`.

**Time-based** folds (also called walk-forward or rolling-origin) always train on earlier rows and validate on the next stretch:

```python
from sklearn.model_selection import TimeSeriesSplit

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]
for train, val in TimeSeriesSplit(n_splits=4, test_size=1).split(months):
    print("train", [months[i] for i in train], "-> validate", [months[i] for i in val])

# train ['Jan', 'Feb', 'Mar', 'Apr'] -> validate ['May']
# train ['Jan', 'Feb', 'Mar', 'Apr', 'May'] -> validate ['Jun']
# train ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'] -> validate ['Jul']
# train ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'] -> validate ['Aug']
```

The training window grows as you go. Sometimes you also leave a gap between the training rows and the validation rows, when a label takes time to become known (a 30-day loan's outcome isn't known on day 1).

## Choosing settings, then testing once

Here's the whole routine on made-up data with 600 rows. Lock the test set away, use five-fold cross-validation on the rest to pick the number of neighbours, then score the test set once.

```python
from sklearn.datasets import make_classification
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = make_classification(n_samples=600, n_features=10, n_informative=4,
                           flip_y=0.1, random_state=1)

# 1. Lock the test set away first
X_dev, X_test, y_dev, y_test = train_test_split(X, y, test_size=0.2, stratify=y,
                                                random_state=0)

def knn(n):
    return make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=n))

# 2. Score each setting with 5-fold cross-validation on the other 480 rows
folds = StratifiedKFold(5, shuffle=True, random_state=0)
means = {}
for n in [1, 5, 25, 125]:
    scores = cross_val_score(knn(n), X_dev, y_dev, cv=folds)
    means[n] = scores.mean()
    print(f"neighbours={n:<4} folds {scores.round(2).tolist()}  mean {scores.mean():.2f}")

# 3. Refit the winner on all 480 rows, then score the test set once
best_n = max(means, key=means.get)
model = knn(best_n).fit(X_dev, y_dev)
print("chosen:", best_n, " test score:", round(model.score(X_test, y_test), 2))

# neighbours=1    folds [0.76, 0.79, 0.73, 0.74, 0.76]  mean 0.76
# neighbours=5    folds [0.76, 0.82, 0.81, 0.8, 0.79]  mean 0.80
# neighbours=25   folds [0.71, 0.82, 0.79, 0.78, 0.74]  mean 0.77
# neighbours=125  folds [0.64, 0.79, 0.7, 0.74, 0.62]  mean 0.70
# chosen: 5  test score: 0.78
```

The scaler sits inside a pipeline, so in each round it only learns from the four training folds. Fitting it on all 480 rows first would let the validation rows shape the scaling. One neighbour overfits, 125 blur everything, and five wins.

The test score, 0.78, comes in a little under the winner's cross-validation score of 0.80. A small drop like this is normal. Part of it is the luck of picking the best of four, and 120 test rows wobble by a few points anyway. The test set is the one number no choice was made on.

If you look at that 0.78, don't like it, change something and test again, the test set has become a second validation set. If that happens, say so when you report the score.

scikit-learn's `GridSearchCV` does steps 2 and 3 for you: it tries every setting in a list with cross-validation and refits the best one on all the rows you gave it.

## Nested cross-validation, when you can't spare a test set

Sometimes the data is too small to lock away 20%. **Nested cross-validation** puts one cross-validation inside another: the inner loop picks the setting, and the outer loop scores the whole recipe (\"pick the setting with five folds, then fit\") on rows the inner loop never saw. scikit-learn's nested cross-validation example, in Further reading, shows it in code.

## Reading the spread across folds

Cross-validation gives you \(k\) scores, not one. Look at all of them before you look at the average.

The spread tells you how much to trust a difference. In the routine above, 5 neighbours averaged 0.80 and 25 averaged 0.77, while the single folds for 25 neighbours ranged from 0.71 to 0.82. So a gap of 0.03 on its own isn't much. What makes it convincing is that the two were scored on the same five folds, and 5 neighbours scored at least as well as 25 on every one of them.

One bad fold is a clue. If four folds score 0.80 and one scores 0.55, find out what's in that fold: a different year, a different region, a batch of odd records. With time-based folds, each fold is a different stretch of time, so a big spread often means the world changed, and the latest folds are the ones most like the future.

The folds share most of their training rows, so treat the standard deviation as a rough guide, not an exact error bar. The [sampling lesson](../01-foundations/03-sampling-and-uncertainty.md) covers the bootstrap, a sturdier way to put a range on a score.

## In the course

In the loan prosit, a mobile money lender in Ghana wanted to use Kenyan loan records to decide whom to lend to. Customers borrowed again and again, and the market changed over time, so building the folds took care.

- Group 1's first time folds let the model learn from older loans that weren't yet due when the test block began (the share of such loans was 37% in the first fold). They fixed it by training only on loans due before the test block starts, with whole days kept in one block. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Group 2 compared models on folds grouped by customer, but quoted the score from training before 2023 and testing on 2023 onwards as the honest forecast. The [leakage lesson](../02-preparing-data/02-data-leakage.md) has their numbers. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3 found that pooling every fold's predictions and scoring them together inflated ranking scores: a constant baseline, which gives everyone the same score, got a ROC-AUC of 0.44 instead of 0.5. So they scored each fold separately and averaged. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)

Group 4's work on this problem isn't public.

In the capstones, every group split by time:

- Group 1 first searched their penalty setting from 0.01 upwards. The best was 0.01, at the edge, so they extended the search to 0.001. Their rule: if the best value is at the edge of the grid, extend the grid. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2's price errors across five walk-forward folds ran from 0.226 to 0.484 GHS/kg. Their sealed holdout year came in at 1.422, about four times worse, and they say that year was much harder. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 meant to score their test season once, but in the end looked at it more than once, and labelled every later look. That's the honest way to handle the slip warned about in "Choosing settings, then testing once". [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 left a 24-hour gap at each split boundary so no label window crosses into the next split. That dropped 1,408 rows, and a test fails if any window crosses. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Train on the training set, make choices on the validation set, and score the test set once at the end.
- Any set you make choices on gives a flattering score afterwards, because the choice picks up its luck.
- k-fold cross-validation trains \(k\) models, validates each on a different fold, and averages the \(k\) scores. Every row is validated on once.
- Small \(k\) trains on less data; large \(k\) costs more fits. Five or ten is usual.
- Use stratified folds for rare outcomes, grouped folds when rows come in groups, and time-based folds when data comes in over time.
- Look at every fold's score, not just the average. A difference smaller than the spread may be luck.

**Definitions**

- **Training set**: the data the model learns from.
- **Validation set**: data held back from training to compare models and choose settings.
- **Test set**: data locked away and scored once, after every choice is made.
- **Cross-validation**: splitting the data into folds and taking turns to validate on each one.
- **Fold**: one of the \(k\) equal parts the data is cut into.
- **Leave-one-out**: cross-validation where every fold is a single row.
- **Stratified folds**: folds that each get the same share of every outcome.
- **Nested cross-validation**: an inner cross-validation that picks settings, inside an outer one that scores the whole recipe.

**Practice questions**

1. You have 1,000 rows and use 5-fold cross-validation. How many rows are in each validation fold? How many does each model train on? How many models do you train? How many would leave-one-out need?

    ??? note "Answer"
        Each fold has 1,000 / 5 = 200 rows. Each model trains on the other 800. You train 5 models (plus one final model on all 1,000 once you've decided). Leave-one-out would train 1,000 models, each on 999 rows.

2. Two models are scored on the same five folds. Model A: 0.81, 0.79, 0.84, 0.62, 0.80. Model B: 0.78, 0.77, 0.80, 0.76, 0.79. Work out each average. Which would you pick, and what would you check first?

    ??? note "Answer"
        A averages 3.86 / 5 = 0.772 and B averages 3.90 / 5 = 0.780, so they're almost level. A wins on four folds but collapses on fold 4. Before picking, look at what's in fold 4. If it's like the data the model will meet (say the most recent months), B's steadiness counts for a lot. If it's a batch of broken records, fix the data and run it again.

3. A friend tunes a model with 10-fold cross-validation, scores the test set and gets 0.71. Disappointed, she adds new columns, retunes and scores the test set again: 0.76. She reports 0.76. What's wrong?

    ??? note "Answer"
        The second test score was used to make a choice (keep the new columns), so the test set has turned into a validation set and 0.76 is flattering. She should have compared the two versions with cross-validation and only then scored the test set once. If she reports 0.76, she should say the test set was used twice, or score the final model on new data that hasn't been touched.

## Further reading

- [Cross-validation: evaluating estimator performance](https://scikit-learn.org/stable/modules/cross_validation.html), scikit-learn's guide to every kind of fold, with pictures
- [The importance of data splitting](https://mlu-explain.github.io/train-test-validation/) and [Cross-validation](https://mlu-explain.github.io/cross-validation/), two short interactive explainers from Amazon's MLU-Explain
- [Dividing the original dataset](https://developers.google.com/machine-learning/crash-course/overfitting/dividing-datasets), from Google's free Machine Learning Crash Course
- [Nested versus non-nested cross-validation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html), scikit-learn's example showing how much the non-nested score flatters
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 5 covers cross-validation
