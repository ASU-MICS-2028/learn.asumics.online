---
title: "Linear regression and least squares"
course: machine-learning-essentials
topic: supervised-learning
order: 1
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 6.md (00:12 to about 40:00)
  - School/Machine Learning Essentials/lectures/lec4_supervisedLearning.pdf (slides 10 to 21, 27 and 28)
  - School/Machine Learning Essentials/mle_quiz_2_marking_scheme.pdf (Question 1, for level only)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (README, docs/adr/0018-loan-amount-model.md, docs/log.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (docs/derivations/linear.md, docs/WORKLOG.md 2026-11-19)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (README, reports/report.md Regression section, src/models.py)
  - github.com/ASU-MICS-2028/mle-group-2-capstone README (Price models, Practice folds tables)
---

# Linear regression and least squares

## What you'll learn

How a computer picks the best straight line through your data, why it squares the misses, and how to get the answer with one formula. You'll work an example by hand, check it in Python, read the numbers in the model and spot when a straight line is the wrong shape.

## Before you start

Read [What machine learning is](../01-foundations/01-what-is-machine-learning.md) first. It explains features, labels, the straight-line fare model and the mean squared error. This lesson picks up where it stopped.

## Where did 0.61 come from?

In the first lesson, we handed six trotro trips to scikit-learn and it came back with a fare of 61 pesewas per kilometre plus GH₵2.76. We never asked how it found those two numbers. It didn't try thousands of guesses. It worked them out in one go, with a formula you can do on paper.

## A small example to work by hand

Say you sell waakye and deliver by motorbike. You want to tell customers how long they'll wait. You time four deliveries (made-up numbers, kept small so the sums are easy):

| Distance (km) | Minutes |
|---|---|
| 1 | 10 |
| 2 | 12 |
| 3 | 18 |
| 4 | 20 |

The model is a straight line:

$$\text{minutes} = \theta_0 + \theta_1 \times \text{km}$$

\(\theta\) is the Greek letter theta. \(\theta_1\) is how many minutes each kilometre adds, and \(\theta_0\) is the time a delivery takes before the bike moves at all (packing the food, finding the customer's gate). These two numbers are the parameters, the ones the model has to learn.

For any choice of the two numbers, each delivery has a miss: the real time minus the line's guess. That miss is called a **residual**. We want the line whose squared residuals add up to the smallest total. That's why the method is called **least squares**.

## Why square the misses?

You can't just add the misses up. A miss of +5 minutes and one of −5 minutes cancel to zero, and a terrible line would look perfect.

You could take the size of each miss and ignore the sign (the absolute value). That's a real option, and someone in our class asked about it. Squaring has two things going for it.

First, it punishes big misses much harder. Being 2 minutes out costs 4. Being 6 minutes out costs 36, nine times as much, not three. A customer will shrug off two minutes late. Six minutes late, they're calling you.

Second, the total of squared misses is a smooth bowl. Plot it against the parameters and it curves gently down to one bottom. (The technical word is convex, and absolute misses make a convex bowl too.) Because the squared bowl is smooth, its bottom is the one place where the slope is exactly zero, and solving for that point gives an exact formula. The absolute-miss bowl has sharp creases, so there's no neat formula for it, and you have to search.

The price you pay: one wild point, say a delivery where the rider got a puncture, has its miss squared too, and it can drag the whole line towards it. Look at your data before you fit.

## The formula

At the bottom of the bowl, nudging \(\theta_0\) or \(\theta_1\) up or down can't make the total any smaller. To write that down for any number of features at once, put the data in a table of numbers, a **matrix**. Call it \(X\). Each row is a delivery. The first column is all 1s, which is how \(\theta_0\) gets included (it's multiplied by 1 every time). The labels go in a column called \(y\):

$$X = \begin{bmatrix} 1 & 1 \\ 1 & 2 \\ 1 & 3 \\ 1 & 4 \end{bmatrix} \qquad y = \begin{bmatrix} 10 \\ 12 \\ 18 \\ 20 \end{bmatrix}$$

Setting the slope of the bowl to zero and tidying up gives the **normal equation**:

$$X^\top X \, \theta = X^\top y \quad\Rightarrow\quad \theta = (X^\top X)^{-1} X^\top y$$

\(X^\top\) (say "X transpose") is \(X\) turned on its side, so rows become columns. The \(^{-1}\) means the inverse, the matrix version of dividing. Because there's no guessing or repeating, this is called a closed-form solution: you plug the numbers in and the answer comes out.

### Working it by hand

Step 1, \(X^\top X\). The top left is the number of deliveries, the other corners are the sum of the distances, and the bottom right is the sum of the distances squared:

$$X^\top X = \begin{bmatrix} 4 & 1+2+3+4 \\ 1+2+3+4 & 1+4+9+16 \end{bmatrix} = \begin{bmatrix} 4 & 10 \\ 10 & 30 \end{bmatrix}$$

Step 2, \(X^\top y\). The top is the sum of the minutes. The bottom is each distance times its minutes, added up:

$$X^\top y = \begin{bmatrix} 10+12+18+20 \\ 10+24+54+80 \end{bmatrix} = \begin{bmatrix} 60 \\ 168 \end{bmatrix}$$

Step 3, the inverse. For a 2 by 2 matrix you swap the two numbers on the main diagonal, flip the sign of the other two, and divide by \(4 \times 30 - 10 \times 10 = 20\):

$$(X^\top X)^{-1} = \frac{1}{20}\begin{bmatrix} 30 & -10 \\ -10 & 4 \end{bmatrix}$$

Step 4, multiply:

$$\theta = \frac{1}{20}\begin{bmatrix} 30 \times 60 - 10 \times 168 \\ -10 \times 60 + 4 \times 168 \end{bmatrix} = \frac{1}{20}\begin{bmatrix} 120 \\ 72 \end{bmatrix} = \begin{bmatrix} 6 \\ 3.6 \end{bmatrix}$$

So the best line is:

$$\text{minutes} = 6 + 3.6 \times \text{km}$$

The line's guesses are 9.6, 13.2, 16.8 and 20.4, so the residuals are 0.4, −1.2, 1.2 and −0.4.

### Checking it in Python

```python
import numpy as np
from sklearn.linear_model import LinearRegression

km = np.array([1, 2, 3, 4])
minutes = np.array([10, 12, 18, 20])

# The normal equation, step by step
X = np.column_stack([np.ones(4), km])     # the column of 1s, then km
print(X.T @ X)            # [[ 4. 10.]
                          #  [10. 30.]]
print(X.T @ minutes)      # [ 60. 168.]
theta = np.linalg.inv(X.T @ X) @ X.T @ minutes
print(theta)              # [6.  3.6]

# scikit-learn gets the same line
model = LinearRegression().fit(km.reshape(-1, 1), minutes)
print(round(model.intercept_, 2), model.coef_.round(2))   # 6.0 [3.6]
```

`@` is Python's sign for multiplying matrices. scikit-learn calls \(\theta_0\) the **intercept** and the other numbers the **coefficients**.

## More than one feature

Rain slows the bike down. Add a second column: 1 if it rained during the delivery, 0 if not.

$$\text{minutes} = \theta_0 + \theta_1 \times \text{km} + \theta_2 \times \text{rain}$$

\(X\) gets one more column, \(\theta\) one more number, and the same normal equation solves it. By hand that's a 3 by 3 slog, so here's the computer on eight deliveries:

```python
import numpy as np
from sklearn.linear_model import LinearRegression

km   = np.array([1, 2, 3, 4, 2, 3, 5, 6])
rain = np.array([0, 0, 0, 0, 1, 1, 1, 0])        # 1 if it rained
minutes = np.array([9, 12, 15, 19, 18, 20, 29, 26])

X = np.column_stack([km, rain])
model = LinearRegression().fit(X, minutes)
print(round(model.intercept_, 2), model.coef_.round(2))   # 4.95 [3.52 5.66]

print(model.predict([[4, 1]]).round(1))     # [24.7]  (4 km in the rain)
```

## Reading the coefficients

The fitted model is:

$$\text{minutes} = 4.95 + 3.52 \times \text{km} + 5.66 \times \text{rain}$$

Each number has a plain meaning:

- 3.52: each extra kilometre adds about 3.5 minutes, if the weather stays the same.
- 5.66: rain adds about 5.7 minutes, for the same distance.
- 4.95: a delivery of 0 km on a dry day takes about 5 minutes. That's the fixed time for packing and handing over.

"If the other features stay the same" matters. Each coefficient is the effect of one feature with the others held still. Drop the rain column here and the km coefficient barely moves (3.52 to 3.59), because in these eight deliveries rain and distance are almost unrelated. If rainy days had also been the long trips, distance would have taken some of the blame for rain.

Three warnings when you read them:

- The size depends on the units. Measure distance in metres and the coefficient becomes 0.00352, even though distance matters just as much. To compare features by size, first put them on the same scale (subtract the average and divide by the spread, called standardising).
- A coefficient shows that a feature and the label move together, not that one causes the other.
- If two features carry the same information (distance in km and distance in metres, both in the table), the model can't tell how to share the credit between them. \(X^\top X\) then has no inverse and the formula breaks. Drop one, or use regularisation (below). Group 2 hit a milder version of this in the loan problem (see In the course).

## Residuals: what the misses tell you

A good line leaves residuals that look like random scatter: some up, some down, no pattern. In the hand example they were 0.4, −1.2, 1.2 and −0.4. Nothing to see.

Now say you time six deliveries further out, and the long ones run into town traffic:

```python
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

km = np.array([1, 2, 3, 4, 5, 6]).reshape(-1, 1)
minutes = np.array([7, 10, 14, 19, 26, 35])

model = LinearRegression().fit(km, minutes)
residuals = minutes - model.predict(km)
print(residuals.round(1).tolist())   # [2.3, -0.2, -1.7, -2.3, -0.8, 2.7]
print(round(r2_score(minutes, model.predict(km)), 3))  # 0.961
```

The residuals go up, then down, then up: a U shape. The real times curve upwards and a straight line can't bend. If you used this line, you'd tell the customer 6 km away to expect about 32 minutes when it really takes 35.

Patterns to look for when you plot residuals against the guesses or against a feature:

- A curve, like the U above: the real relationship bends. Try adding a squared feature (km × km), or a different model.
- A fan, small misses for small values and big misses for big ones: the errors grow with size. Money often behaves like this, and modelling the logarithm of the amount usually helps.
- One group always above or below zero: the model is missing something about that group. Add a feature for it.

## R² in plain words

\(R^2\) (say "R squared") compares your line with the laziest possible model: always guess the average.

$$R^2 = 1 - \frac{\text{sum of squared residuals from your line}}{\text{sum of squared misses from always guessing the average}}$$

In the hand example the average delivery is 15 minutes. Always guessing 15 misses by −5, −3, 3 and 5, and those squared add up to 68. The line's squared residuals add up to \(0.16 + 1.44 + 1.44 + 0.16 = 3.2\). So:

$$R^2 = 1 - \frac{3.2}{68} \approx 0.95$$

An \(R^2\) of 1 means every guess is perfect. 0 means you've done no better than the average. On new data it can even go below 0, if your model does worse than the average would have.

Look back at the traffic example: \(R^2\) was 0.961, and the line was still the wrong shape.

## When the formula isn't the best tool

The normal equation copes well with many rows. It gets slow when there are many features: with \(d\) features, \(X^\top X\) is a \(d\) by \(d\) table, and inverting it takes roughly \(d^3\) steps. With 10 features that's nothing. With 100,000 it's a problem. Most other models have no closed form at all.

The next lesson, on [gradient descent](02-gradient-descent.md), finds the bottom of the bowl a different way: start anywhere and keep stepping downhill. It's slower for small problems but works for big ones and for almost every model in this course.

The other fix, regularisation (adding a small penalty for large coefficients, as ridge regression does), comes in the later lesson on overfitting.

## In the course

In the credit-scoring problem from the first lesson, each group also had to suggest how much to lend. Loan amounts are very lopsided (a few huge loans, many small ones), so the groups fitted their models to the logarithm of the amount.

- Group 1 compared nine models on later loans. Plain least squares and ridge both missed by 0.630 on average on the log scale, against 0.972 for always guessing the average. When they fitted ridge to raw amounts instead of logs, that error jumped to 2.19. They kept ridge as a fallback for anyone who needs readable weights. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Group 2 wrote out the derivation from squared error to the normal equations and to ridge, with tests checking it against scikit-learn. It notes that two near-duplicate columns (the number of past loans and the number of past loans with a known outcome) make \(X^\top X\) hard to invert. Ridge (with a penalty of 10) cut the RMSE in dollars (the square root of the mean squared error) from $2,089 for plain least squares to $1,745, while the log-scale error barely moved (1.1094 to 1.1115). [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3 used ridge on the log amount of repaid loans. Loan lengths ran from 1 to 1,096 days, and fed in raw, the straight line carried on so far past the usual loans that a three-year loan came out at \(e^{57}\) KES. A straight line keeps going past the data it saw. They put loan length on a log scale too and capped predictions at the largest amount ever repaid. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 4's work on this problem isn't public.

In Group 2's capstone, linear models were among those tried for forecasting next month's wholesale crop prices in GH₵ per kg. Ridge didn't beat simply guessing that next month's price equals this month's on the average miss (0.390 against 0.358). It did have a lower RMSE (0.719 against 0.777): fewer large misses but more typical-size ones, which is what squaring the misses rewards. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)

## Revision

**Key points**

- Least squares picks the line whose squared residuals add up to the smallest total. Squaring punishes big misses hard and gives a smooth bowl with an exact formula for its bottom.
- The normal equation \(\theta = (X^\top X)^{-1} X^\top y\) finds the best parameters in one step, for one feature or many.
- Each coefficient is the change in the guess for one more unit of that feature, with the others held still. Its size depends on the units.
- Residuals with a pattern mean the model is missing something, even when \(R^2\) is high.

**Definitions**

- **Linear regression**: a model that guesses a number as a starting amount plus a weighted sum of the features.
- **Residual**: the real value minus the model's guess for one example.
- **Least squares**: choosing the parameters that make the sum of squared residuals as small as possible.
- **Normal equation**: \(X^\top X \theta = X^\top y\), whose solution gives the least squares parameters directly.
- **Intercept**: \(\theta_0\), the guess when every feature is 0.
- **\(R^2\)**: one minus the model's squared residuals divided by the squared misses from always guessing the average.

**Practice questions**

1. You have five examples with one feature, already centred (its average is 0), and a column of 1s:

    $$X = \begin{bmatrix} 1 & -2 \\ 1 & -1 \\ 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix} \qquad y = \begin{bmatrix} 3 \\ 5 \\ 8 \\ 9 \\ 10 \end{bmatrix}$$

    Use the normal equation to find \(\theta\).

    ??? note "Answer"
        \(X^\top X\) has 5 and \(4+1+0+1+4 = 10\) on the diagonal and 0 elsewhere, because the feature adds up to 0. So its inverse has \(\tfrac15\) and \(\tfrac1{10}\) on the diagonal. \(X^\top y = (3+5+8+9+10,\; -6-5+0+9+20) = (35, 18)\). So \(\theta = (35/5,\; 18/10) = (7, 1.8)\), and the model is \(y = 7 + 1.8x\). The residuals are −0.4, −0.2, 1, 0.2 and −0.6, which add up to 0.

2. A model for a chop bar's daily takings in cedis comes out as takings = 150 + 2.4 × customers − 80 × raining. What does each number mean? Can you say rain matters more than customers because 80 is bigger than 2.4?

    ??? note "Answer"
        150 is the guess for a dry day with no customers (a starting point, not a real day). Each extra customer adds about GH₵2.40 if the weather is the same. Rain takes about GH₵80 off for the same number of customers. You can't compare 80 with 2.4 directly: rain is 0 or 1, but customers run into the hundreds, so 100 extra customers add GH₵240. Put the features on the same scale first if you want to compare them.

3. Using the waakye line, minutes = 6 + 3.6 × km, how long should a 5 km delivery take? The line also says a 40 km delivery takes 150 minutes. Why shouldn't you trust that?

    ??? note "Answer"
        \(6 + 3.6 \times 5 = 24\) minutes. For 40 km, \(6 + 3.6 \times 40 = 150\), but the line only saw trips of 1 to 4 km. Nobody knows if a 40 km ride follows the same pattern (highway speeds, a fuel stop), and a straight line just keeps going.

## Further reading

- [Linear regression](https://developers.google.com/machine-learning/crash-course/linear-regression), a module of Google's free Machine Learning Crash Course
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 3 covers linear regression, coefficients, residual plots and \(R^2\)
- [Linear models in scikit-learn](https://scikit-learn.org/stable/modules/linear_model.html), the library's guide to ordinary least squares, ridge and lasso
