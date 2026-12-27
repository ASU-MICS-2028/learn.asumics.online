---
title: Principal component analysis
course: machine-learning-essentials
topic: unsupervised-learning
order: 2
video: {type: animation, youtube: null}
sources:
  - School/Machine Learning Essentials/lectures/unsupervisedLearning.pptx (slides 29 to 41; no recording covers them)
  - School/lessons/ml-taught.md (PCA row, slides only)
  - github.com/ASU-MICS-2028/mle-group-1-capstone knowledge/ (principal-component-analysis.md, explained-variance-ratio.md, pca-limitations.md), to confirm what was taught
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 knowledge/books.md (HOMLP Ch 7 notes)
  - All mle-group-* repos searched for PCA or other dimension reduction in code (none found)
---

# Principal component analysis

## What you'll learn

How to squeeze many related columns into a few new ones without losing much, what a principal component is, how to decide how many to keep, and where the method lets you down.

## Before you start

You should know what a column (feature) is and what the variance is: the average squared distance from the mean, which tells you how spread out the numbers are. It helps to have read [Cleaning and preparing data](../02-preparing-data/01-cleaning-and-preprocessing.md) and [Data leakage](../02-preparing-data/02-data-leakage.md).

## Too many columns saying the same thing

A district health office has a spreadsheet of 120 clinics, each with 40 columns: patients seen each month, malaria tests done, nets handed out, staff on duty, beds, and so on. The office wants a picture of which clinics are alike.

You can't draw 40 columns. You can draw two. And many of the 40 move together anyway: a clinic that sees more patients also does more tests, hands out more nets and has more staff. Those columns are mostly repeating one fact, "this is a busy clinic", in different units.

So can you swap the 40 columns for two or three new ones that keep most of what the data says? That's what **principal component analysis** (PCA) does. It finds new columns, called **principal components**, each one a mix of the old ones. The first few carry most of the information, so you keep those and drop the rest.

Fewer columns also means faster training.

PCA is **unsupervised**: it never looks at a label or a target. It only looks at how the columns spread out and move together.

## The idea: find where the data spreads most

If every clinic had exactly 3 beds, you couldn't tell clinics apart by beds. So PCA hunts for the directions where the dots differ most.

So PCA asks one question: if I could look at the data along only one line, which line would show the most spread? That line is the **first principal component** (PC1). Then it asks the same question again, with one rule: the new line must sit at right angles to PC1. That gives PC2. With 40 columns you can keep going up to PC40, each at right angles to all the earlier ones, each showing no more spread than the one before.

Because of the way PCA picks these lines, the new columns are **uncorrelated**: knowing a clinic's PC1 value tells you nothing about its PC2 value.

## A tiny example you can follow by eye

Six pupils sat two short quizzes, each marked out of 10:

| Pupil | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Quiz 1 | 2 | 4 | 5 | 6 | 8 | 5 |
| Quiz 2 | 2 | 4 | 6 | 5 | 8 | 5 |

Picture these as six dots, quiz 1 across and quiz 2 up. Four dots sit exactly on the diagonal line where both marks are equal. Pupils C and D sit just off it, one on each side. The cloud of dots is long and thin, stretched along the diagonal.

### Step 1: centre the data

Both quizzes average 5. Take 5 off every mark, so the middle of the cloud sits at zero. Pupil A becomes (−3, −3) and pupil C becomes (0, 1).

### Step 2: measure spread and how the columns move together

With the centred marks, the squared distances for quiz 1 are 9, 1, 0, 1, 9 and 0. They add up to 20. Divide by one less than the number of pupils (software divides by one less than the count when the data is a sample; it nudges the answer up a little):

$$\text{variance of quiz 1} = \frac{20}{5} = 4$$

Quiz 2 works out to 4 as well. So the total spread in the data is \(4 + 4 = 8\).

To see how the two quizzes move together, multiply each pupil's two centred marks and add them up: \(9 + 1 + 0 + 0 + 9 + 0 = 19\). Divide by 5 to get 3.8. This is the **covariance**: positive when the columns rise together, negative when one rises as the other falls, near zero when they're unrelated. The table of all the variances and covariances is called the **covariance matrix**:

$$\begin{pmatrix} 4 & 3.8 \\ 3.8 & 4 \end{pmatrix}$$

### Step 3: find the directions

From this table, PCA works out the directions of most spread. You can see the answer for this example without any sums. The cloud stretches along the diagonal, so PC1 points along the diagonal. PC2 points across it, at right angles.

As an arrow of length 1, the diagonal is \((0.71, 0.71)\): 0.71 across and 0.71 up. The 0.71 is \(1/\sqrt{2}\), the size each part needs so the arrow's length is exactly 1 (\(0.71^2 + 0.71^2 = 1\), by Pythagoras). PC2 is \((-0.71, 0.71)\).

Textbooks call these directions **eigenvectors** of the covariance matrix, and the spread along each one its **eigenvalue**. Software finds them for you.

### Step 4: share out the spread

The spread along PC1 is 7.8 and along PC2 is 0.2. For a two-column table like this one, they're the variance plus the covariance (4 + 3.8) and the variance minus it (4 − 3.8). They add up to 8, the same total as before. PCA doesn't create or destroy spread. It turns the axes so that almost all of it lands on the first one.

So PC1 holds \(7.8 / 8 = 97.5\%\) of the variance.

### Step 5: give each pupil a new number

A pupil's PC1 value (their **score**) is their centred marks, weighted by the arrow and added up. For pupil A:

$$\frac{(-3) + (-3)}{\sqrt{2}} \approx -4.24$$

Here PC1 has a clear meaning: equal parts of each quiz, so it's really "how well this pupil did overall". PC2 measures the difference between the two quizzes. It's zero for every pupil except C and D, who did one mark better on one quiz than the other. Drop PC2 and that is all you lose.

Here's the same thing in code:

```python
import numpy as np
from sklearn.decomposition import PCA

# Six pupils, two quizzes, each marked out of 10
X = np.array([[2, 2], [4, 4], [5, 6], [6, 5], [8, 8], [5, 5]])

pca = PCA(n_components=2).fit(X)
print(pca.mean_.tolist())                                  # [5.0, 5.0]
print(pca.components_.round(2).tolist())                   # [[0.71, 0.71], [-0.71, 0.71]]
print(pca.explained_variance_.round(2).tolist())           # [7.8, 0.2]
print(pca.explained_variance_ratio_.round(3).tolist())     # [0.975, 0.025]

scores = pca.transform(X)
print(scores[:, 0].round(2).tolist())   # [-4.24, -1.41, 0.71, 0.71, 4.24, 0.0]
```

The sign of a component can come out either way: another version of the software might print \([-0.71, -0.71]\) for PC1 and flip every score. An arrow and its opposite describe the same line, so nothing is wrong.

## How many components to keep

With two quizzes the choice was easy. With 64 columns it isn't. The usual tool is the **explained variance ratio**: the share of the total spread each component holds. Add those shares up as you go, and you see how much of the data the first k components keep.

The digits data that comes with scikit-learn is a good place to try this. It has 1,797 tiny images of handwritten digits, 8 pixels by 8. Each pixel is a column, so 64 columns.

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_digits(return_X_y=True)     # 1,797 small images, 64 pixel columns
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=0)

# Fit on the training rows only, then see how the variance adds up
pca = make_pipeline(StandardScaler(), PCA()).fit(X_train)
running = np.cumsum(pca[-1].explained_variance_ratio_)
for k in [2, 10, 20, 30, 40]:
    print(k, round(float(running[k - 1]), 2))
# 2 0.22
# 10 0.59
# 20 0.79
# 30 0.9
# 40 0.95
print(int(np.argmax(running >= 0.95)) + 1)   # 40

# Does a model still work with fewer columns?
for k in [10, 20, 40]:
    model = make_pipeline(StandardScaler(), PCA(n_components=k), LogisticRegression(max_iter=2000))
    model.fit(X_train, y_train)
    print(k, round(model.score(X_test, y_test), 3))
# 10 0.898
# 20 0.94
# 40 0.964
full = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(X_train, y_train)
print(64, round(full.score(X_test, y_test), 3))   # 64 0.967
```

The first two components keep only 22% of the spread, enough for a rough plot. It takes 40 components to reach 95%, and with those 40 the model gets 96.4% of the test images right, against 96.7% with all 64 columns.

There are three common ways to pick k:

1. Pick a share to keep, often 90% or 95%, and take the smallest k that reaches it. In scikit-learn, `PCA(n_components=0.95)` does this for you (here it keeps 40).
2. Plot each component's share in order and look for the bend where the curve flattens out, the same [elbow idea](01-clustering-and-k-means.md#the-elbow-method) used for choosing the number of clusters in k-means.
3. If PCA feeds a model, treat k like any other setting: try a few values with [cross-validation](../04-evaluating-models/01-cross-validation.md) and keep the one that scores best.

## Rescale first

PCA chases spread, and spread depends on units. Here are eight houses for rent, with monthly rent in cedis and number of bedrooms:

```python
import numpy as np
from sklearn.decomposition import PCA
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Eight houses for rent: monthly rent in cedis, and number of bedrooms
X = np.array([[400, 1], [650, 1], [900, 2], [1200, 2],
              [1500, 3], [1800, 3], [2600, 4], [3000, 4]])

raw = PCA(n_components=1).fit(X)
print(raw.components_.round(3).tolist())        # [[1.0, 0.001]]

scaled = make_pipeline(StandardScaler(), PCA(n_components=1)).fit(X)
print(scaled[-1].components_.round(2).tolist()) # [[0.71, 0.71]]
```

Without rescaling, PC1 is almost pure rent. Rent ranges over 2,600 cedis and bedrooms over three, so PCA decides rent is where all the spread is. Rent wins only because its numbers are bigger. After standardising (each column rescaled to a mean of 0 and a standard deviation of 1), PC1 becomes "bigger, dearer house", an equal mix of both (with only two columns, standardising always gives equal weights).

So standardise before PCA unless every column is already in the same units, like the two quizzes. [Cleaning and preparing data](../02-preparing-data/01-cleaning-and-preprocessing.md#rescaling-numbers) shows how. Deal with outliers at the same stage: one extreme row adds a lot of spread on its own, so it can drag a component towards itself.

## What PCA can't do

### Components are hard to name

In the quiz example PC1 meant "overall mark". That was luck: two columns, equal weights. In the digits data each component is a mix of 64 pixels with positive and negative weights, and none of them means anything you can say in a sentence.

"Your PC3 was too low" is no use to a person turned down for a loan. If you must explain decisions, keep the original columns.

### It only finds straight-line patterns

Picture dots arranged in a ring, like people seated round a table. The pattern is clear (they all sit the same distance from the middle), but no straight line captures it. PCA reports two components of equal spread and finds nothing.

### Fit it on training data only

PCA learns means and directions from the data, so fit it on training rows only. The digits code does this with a pipeline; see [Data leakage](../02-preparing-data/02-data-leakage.md).

### It never looks at the label

PCA keeps the directions where the data spreads most, with no idea what you want to predict. The direction that separates your classes can be a small one that PCA ranks last and you drop. In the quiz example, say you wanted to know which pupils found quiz 2 easier. That difference lives entirely in PC2, the 2.5% you'd throw away. If PCA feeds a model, check the model's score with and without it.

## In the course

PCA was taught from slides, and no group used it in the work they've made public. No prosit or capstone repo fits PCA, or any similar method that builds new columns out of old ones. Group 4's prosit repos are empty, so their work on those problems isn't public.

- Group 1 kept study notes on PCA, explained variance and its limits in their capstone repo. [Group 1's PCA note](https://github.com/ASU-MICS-2028/mle-group-1-capstone/blob/main/knowledge/principal-component-analysis.md)
- For the loan problem, Group 1's reading-list notes, drawn from a textbook's chapter list, mention PCA as an optional step and flag that components would be hard to explain to a declined applicant. Their code doesn't use it. [Group 1's reading-list notes](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2/blob/main/knowledge/books.md)

## Revision

**Key points**

- PCA swaps many related columns for a few new ones that keep most of the spread.
- PC1 is the direction of most spread. Each later component is at right angles to the earlier ones and holds less.
- The components share out the total variance. The explained variance ratio says how much each one keeps.
- Choose how many to keep from a target share (like 95%), the elbow in the plot, or cross-validation.
- Standardise first unless the columns share units, and fit PCA on training data only, inside a pipeline.
- Components are hard to name, only capture straight-line patterns, ignore the label, and their signs can flip.

**Definitions**

- **Principal component analysis (PCA)**: an unsupervised method that replaces the columns with new, uncorrelated ones ordered by how much of the spread each holds.
- **Principal component**: one of those new columns, a weighted mix of the original columns along one direction.
- **Covariance**: a number that shows whether two columns rise together (positive), move opposite ways (negative) or are unrelated (near zero).
- **Eigenvector and eigenvalue**: in PCA, the direction of a component and the amount of spread along it.
- **Explained variance ratio**: the share of the total variance one component holds.
- **Score**: a row's value on a component, found by weighting its centred values by the component's direction.

**Practice questions**

1. You run PCA on 10 standardised columns. The first three components explain 55%, 25% and 10% of the variance. How many would you keep to reach at least 85%, and what share of the spread do you lose?

    ??? note "Answer"
        Three. Two components keep \(55 + 25 = 80\%\), which isn't enough. Three keep \(80 + 10 = 90\%\). You lose the other 10%, spread across the remaining seven components.

2. A mobile-money company wants to flag fraud. It runs PCA on 30 standardised columns, keeps the first 5 components (90% of the variance) and trains a classifier on them. The classifier catches almost no fraud, but one trained on all 30 columns does well. How can that happen when 90% of the variance was kept?

    ??? note "Answer"
        PCA never looked at the fraud label. It kept the directions where the transactions spread most, and those are mostly about ordinary differences between customers. The pattern that marks fraud sits in a direction with little spread, inside the 10% that was dropped. Compare the model's score with and without PCA.

3. You fit PCA on all 5,000 rows, keep 20 components, then split into training and test sets and train a model. Your friend runs the same code on another computer and gets the same accuracy, but every PC1 value has the opposite sign. Which of these is a problem: the fitting order, the sign flip, or both?

    ??? note "Answer"
        Only the fitting order. Fitting PCA before the split lets the test rows shape the components (train-test contamination). Split first and fit PCA on the training rows, which a pipeline does for you. The sign flip is harmless: an arrow and its opposite describe the same line.

## Further reading

- [Principal component analysis explained visually](https://setosa.io/ev/principal-component-analysis/), an interactive page where you drag the points and watch the components move
- [Decomposing signals in components](https://scikit-learn.org/stable/modules/decomposition.html), scikit-learn's guide to PCA and related methods, with code
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 12 of the second edition or the Python edition covers PCA
