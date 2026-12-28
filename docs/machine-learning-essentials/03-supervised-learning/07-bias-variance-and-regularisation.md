---
title: "Overfitting, bias-variance and regularisation"
course: machine-learning-essentials
topic: supervised-learning
order: 7
video: {type: mixed, youtube: null}
sources:
  - School/Machine Learning Essentials/lectures/01_Introduction to Machine Learning.pptx (slides 41 to 48)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 11.md (02:18, 08:06 to 13:48)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 13.md (42:00 to 64:26)
  - github.com/ASU-MICS-2028/mle-group-1-capstone (README, docs/decisions/0010-main-model-logistic-regression.md, learnings/a-setting-tuned-on-one-year-can-break-on-others.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (docs/interpretation.md section 2 coefficient table and collinearity note)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (reports/report.md, Regression and Derivations paragraphs)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (report/draft/C_methods_results.md sections 5.4 and 5.8, report/paper/sections/06_results.md)
---

# Overfitting, bias-variance and regularisation

## What you'll learn

Why a model that fits its training data perfectly can fail on new data, what bias and variance mean, and how a penalty in the loss (regularisation) stops a model chasing noise.

## Before you start

Read [linear regression](01-linear-regression.md) first (loss, coefficients, mean squared error), and know why we keep a test set the model never sees ([data leakage](../02-preparing-data/02-data-leakage.md)). [Gradient descent](02-gradient-descent.md) helps but isn't needed.

## A curve that remembers every point

A woman sells sachet water at Kaneshie, and you want to tell her how many bags she'll sell in a given hour. You stand with her and count sales for 15 random hours across a few days, between 6 am and 7 pm.

You try a straight line, a polynomial of degree 4 (a gentle curve) and a polynomial of degree 12 (a very wiggly one). A polynomial of degree \(d\) is just linear regression with extra columns: hour, hour², hour³ and so on up to hour to the power \(d\).

The degree-12 curve passes almost through every one of your 15 counts, missing by about 4 sachets. Then you check it against 200 hours you didn't use, and it misses by 38: worse than the straight line.

What went wrong, and how do you stop it happening?

## Seeing it in code

The "real" pattern is made up: slow in the morning, busiest around 1 pm, quiet in the evening. Every count also jumps around by about 8 sachets for reasons no model can know (a trotro full of thirsty passengers). That random part is the **noise**.

```python
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler, PolynomialFeatures

rng = np.random.default_rng(0)

def sachets(hour):
    # the real pattern: slow morning, busiest around 1 pm, quiet evening
    return 20 + 60 * np.exp(-((hour - 13) / 3) ** 2)

def watch(n):
    hour = rng.uniform(6, 19, n)
    return hour.reshape(-1, 1), sachets(hour) + rng.normal(0, 8, n)

X_train, y_train = watch(15)    # 15 hours you counted
X_test, y_test = watch(200)     # 200 hours the model never saw

for degree in [1, 4, 12]:
    model = make_pipeline(MinMaxScaler(), PolynomialFeatures(degree), LinearRegression())
    model.fit(X_train, y_train)
    train = root_mean_squared_error(y_train, model.predict(X_train))
    test = root_mean_squared_error(y_test, model.predict(X_test))
    print(f"degree {degree:>2}: train {train:5.1f}   test {test:5.1f}")

# Same degree-12 curve, but count 200 hours instead of 15
X_more, y_more = watch(200)
model = make_pipeline(MinMaxScaler(), PolynomialFeatures(12), LinearRegression())
model.fit(X_more, y_more)
print("degree 12, 200 training hours: test",
      round(root_mean_squared_error(y_test, model.predict(X_test)), 1))

# degree  1: train  20.9   test  23.7
# degree  4: train   6.1   test  11.6
# degree 12: train   4.3   test  38.0
# degree 12, 200 training hours: test 8.6
```

The error here is the root mean squared error: the square root of the mean squared error, so it's back in sachets. Read it as "a typical miss". `MinMaxScaler` squeezes the hours into the range 0 to 1 first, because 19 to the power 12 has 16 digits and the sums lose accuracy. (The last line comes up later.)

Degree 4 misses by 12 on new hours, close to the best any model could do when the noise alone is about 8.

## Underfitting and overfitting

The straight line is **underfitting**: it's too simple to follow the real pattern, so it does badly on the training data and on new data alike (21 and 24). A line can't rise and fall.

The degree-12 curve is **overfitting**: it has so much freedom that it bends to pass through the noise in your 15 counts. Between and beyond those points it swings wildly, so on new hours it's way off.

```mermaid
flowchart TD
    A["Check the error on the training data"] --> B{"High?"}
    B -->|yes| U["Underfitting: try a more<br/>flexible model or better features"]
    B -->|no| C{"Much higher on<br/>data it hasn't seen?"}
    C -->|yes| O["Overfitting: simplify, regularise<br/>or get more data"]
    C -->|no| G["A good fit"]
```

## Bias and variance in plain words

Picture two darts players. The first lands every dart in a tight group, but all to the left of the bullseye: a steady aim at the wrong spot. That's **bias**. The second scatters darts all over the board. On average they might be centred, but any one throw could be anywhere. That's **variance**.

Now swap the player for a model, and each throw for training it on a fresh sample of 15 hours.

The straight line has high bias: give it any 15 hours and it still misses the midday peak.

The degree-12 curve has high variance: a different 15 hours gives a completely different wiggly curve.

Train the model on many fresh samples and average its squared test error (the MSE, before taking the square root). That average splits into three parts:

$$\text{MSE} = \text{bias}^2 + \text{variance} + \text{noise}$$

Bias is how far the average of all those guesses sits from the real pattern, squared because we're adding up squared misses. Variance is how much the guesses spread around their own average. The noise part here is \(8^2 = 64\), so even a perfect model has an MSE of 64 (an RMSE of 8). For a fixed amount of data, you can only trade bias against variance.

## The trade-off

As you give a model more freedom (a higher degree, more features, a deeper tree), its bias goes down, because it can follow more shapes. Its variance goes up, because it has more room to follow noise.

So the test error usually falls at first, as the model stops being too simple, then rises again as it starts to overfit. The best model sits at the bottom of that dip.

## More data calms variance

Fit the same degree-12 curve on 200 hours instead of 15 and its test miss drops from 38 to 8.6, about as low as the noise allows. Its 13 numbers can't bend through 200 points spread across the day, so it has to follow the real pattern.

More data doesn't help bias: a straight line trained on a million hours still can't rise and fall. A rule of thumb from class: a bigger, more flexible model needs a bigger dataset to match. When you can't get more data, you need another way to keep a flexible model in check.

## Regularisation: a penalty for big weights

When the degree-12 curve swings wildly, it does it with huge coefficients, big positive and negative numbers that cancel out at your 15 points and blow up between them. A smooth curve uses smaller ones.

**Regularisation** changes the loss so that big weights cost something. Training then makes this as small as possible:

$$\text{loss} = \underbrace{\frac{1}{n}\sum_{i=1}^{n} (y_i - \hat{y}_i)^2}_{\text{how badly it fits}} \; + \; \underbrace{\lambda \times \text{penalty}(w)}_{\text{how big the weights are}}$$

\(y_i\) is a real value, \(\hat{y}_i\) (say "y hat") is the model's guess, and \(w\) stands for the weights (the coefficients). \(\lambda\) (the Greek letter lambda) is a number you choose that sets how hard to push. In scikit-learn, `alpha` plays this role.

Now a weight only gets to be big if it buys a big drop in the error. With \(\lambda = 0\) you're back to plain least squares. With a huge \(\lambda\), every weight is pushed towards zero and the model underfits. In between is a model with less variance, at the price of a little bias. The intercept is normally left out of the penalty.

## Ridge (L2): shrink everything

**Ridge regression** adds the sum of the squared weights:

$$\text{penalty}(w) = w_1^2 + w_2^2 + \dots + w_d^2$$

This is called the L2 penalty. Squaring means big weights cost a lot more than small ones: a weight of 3 costs 9, while a weight of 0.5 costs only 0.25. So ridge goes after the big weights hardest. When two columns are near copies of each other (the problem the [linear regression lesson](01-linear-regression.md) warned about), plain least squares can give them huge weights of opposite sign that cancel out. Ridge keeps both weights small.

Add ridge to the degree-12 curve (with `alpha` set to 0.01, picked by cross-validation on the 15 training hours, explained below) and its test miss drops from 38.0 to 12.9. Same 15 hours, same degree 12.

(`LogisticRegression`, from the [logistic regression lesson](03-logistic-regression.md), adds an L2 penalty by default. Its `C` works backwards: a smaller `C` means a stronger penalty.)

## Lasso (L1): switch some features off

**Lasso** adds the sum of the sizes of the weights, ignoring their signs:

$$\text{penalty}(w) = |w_1| + |w_2| + \dots + |w_d|$$

This is the L1 penalty. Ridge's pull on a weight gets weaker as the weight gets smaller, so weights shrink towards zero but almost never land on it. Lasso's pull stays the same size, so a weight that isn't earning its keep gets pushed to exactly zero and that feature drops out.

That makes lasso a way to pick features. Here's a chop bar's daily takings, in cedis, made up from the number of customers and whether it rained. Two extra columns are pure noise.

```python
import numpy as np
from sklearn.linear_model import Lasso, Ridge
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(7)
n = 60                                   # 60 days at a chop bar
customers = rng.integers(40, 160, n)
rain = rng.integers(0, 2, n)             # 1 if it rained
noise_a = rng.normal(size=n)             # two columns with nothing to do
noise_b = rng.normal(size=n)             # with takings
takings = 2.5 * customers - 60 * rain + rng.normal(0, 25, n)   # in cedis

# Put every column on the same scale so the penalty treats them fairly
X = StandardScaler().fit_transform(np.column_stack([customers, rain, noise_a, noise_b]))
# Each list below is in the order: customers, rain, noise_a, noise_b
for alpha in [0.01, 10, 100]:
    w = Ridge(alpha=alpha).fit(X, takings).coef_
    print(f"ridge, alpha {alpha:<5}", (w.round(1) + 0.0).tolist())
for alpha in [0.01, 10, 40]:
    w = Lasso(alpha=alpha).fit(X, takings).coef_
    print(f"lasso, alpha {alpha:<5}", (w.round(1) + 0.0).tolist())

# ridge, alpha 0.01  [86.7, -24.4, 5.7, -5.3]
# ridge, alpha 10    [74.5, -22.7, 4.7, -4.9]
# ridge, alpha 100   [33.1, -12.5, 2.2, -3.1]
# lasso, alpha 0.01  [86.7, -24.4, 5.7, -5.3]
# lasso, alpha 10    [77.5, -18.0, 0.0, 0.0]
# lasso, alpha 40    [50.1, 0.0, 0.0, 0.0]
```

(The `+ 0.0` turns `-0.0` into a tidy `0.0`.)

With a tiny penalty, both match plain least squares, and the noise columns get small weights by chance. As ridge's penalty grows, every weight shrinks, but none of them reaches zero. Lasso at 10 has dropped both noise columns and kept the two real ones. At 40 it has thrown out rain too, even though rain really does cost the chop bar money.

Put the features on the same scale first (the `StandardScaler` line), or the penalty treats a feature differently just because of its units. And `alpha` doesn't mean the same strength in ridge and lasso: scikit-learn scales them differently (`Ridge` penalises the sum of the squared misses, not the mean).

## Choosing how hard to push

\(\lambda\) is a **hyperparameter**: a setting you choose before training, not a number the model learns. Never choose it on the test set, or the test set stops being a fair check. Try values spread out by factors of 10 (0.001, 0.01, 0.1 and so on) on a **validation set** held back from training, or with cross-validation. The [cross-validation lesson](../04-evaluating-models/01-cross-validation.md) shows how.

## Other ways to fight overfitting

- Stop training early, once the validation score stops improving ([gradient descent](02-gradient-descent.md)).
- Use a simpler model: a lower degree, fewer features, or a shallower tree (see [decision trees](04-decision-trees.md)). Averaging many trees, as [random forests](05-random-forests-and-boosting.md) do, also cuts variance.
- Get more data, as the 200-hour line showed.
- Neural networks have their own tricks (dropout, batch normalisation, data augmentation), covered in [Training CNNs](../06-neural-networks/04-training-cnns.md).

## In the course

These ideas came up in the loan prosit, where a mobile money lender wanted to use Kenyan loan records to decide whom to lend to in Ghana and how much, and in the capstones.

- Group 1 ranked Ghana's 16 regions each week by the chance of a flood, using logistic regression with a strong L2 penalty (`C = 0.001`). An L1 version with extra land features, at the same `C`, scored a PR-AUC of 0.383 on 2023, the year they tuned on. (PR-AUC is a score for ranking rare events; the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md) explains it.) But it scored exactly chance in 2018 and 2019: with only three or four years to train on, every weight looked weak and L1 set them all to zero. They kept the L2 weather-only model, which stayed well above chance in every year (0.17 to 0.39). [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2's default-risk model, logistic regression with an L2 penalty, still gave two near-copy columns weights of opposite sign: −3.62 for the number of past loans and +2.35 for the number of past loans with a known outcome (in log-odds per standard deviation). They read the two together, a net −1.27. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3's loan-amount data had 40 columns but only 35 carried separate information, so plain least squares had no single answer and ridge was needed to get one. Ridge and lasso then tied on RMSE of the log loan amount, on later loans (0.759 and 0.757). [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 4 ranked Accra transformer areas by the chance of an outage. An early version of their LightGBM model, trained on 25,482 rows from 149 sites, had a PR-AUC of 0.51 on its training data and 0.13 on validation: heavy overfitting. When they kept the validation year fixed and only added training rows, LightGBM's validation PR-AUC rose steadily (0.188 to 0.221) while logistic regression stayed flat. Their report says the early run's failure to beat a simple recent-outages rule came mainly from its small four-month validation set, not too little training data. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Underfitting means high error on training and new data. Overfitting means low training error and much higher error on new data.
- Bias is error from a model that's the wrong shape. Variance is error from a model that changes a lot with its training sample. More flexibility lowers bias and raises variance. More data reduces variance, not bias.
- Regularisation adds a penalty for big weights to the loss, trading a little bias for less variance.
- Ridge (L2) shrinks all weights. Lasso (L1) can set some exactly to zero, which drops those features.
- Choose the penalty strength on a validation set or with cross-validation, never on the test set. Scale features first.

**Definitions**

- **Underfitting**: a model too simple to follow the real pattern.
- **Overfitting**: a model that follows the noise in its training data and does badly on new data.
- **Bias**: how far a model's average guess sits from the real pattern.
- **Variance**: how much the model's guesses change when you train it on a different sample.
- **Regularisation**: adding a penalty for large weights to the loss.
- **Ridge regression**: linear regression with an L2 penalty, the sum of the squared weights.
- **Lasso**: linear regression with an L1 penalty, the sum of the sizes of the weights.
- **Hyperparameter**: a setting chosen before training rather than learnt from the data.
- **Validation set**: data held back from training to choose settings, kept apart from the test set.

**Practice questions**

1. A model predicting trotro trip times has a training error of 2 minutes and a test error of 15 minutes. A second model has 11 minutes on both. Which is overfitting, which is underfitting, and what would you try for each?

    ??? note "Answer"
        The first is overfitting (good on data it has seen, bad on data it hasn't): try a simpler model, regularisation, early stopping or more data. The second is underfitting (bad everywhere): try a more flexible model or better features. More regularisation would make it worse.

2. You fit lasso to 50 features with a moderate penalty and 42 of the weights come out as exactly 0. A friend says ridge would have done the same. Are they right?

    ??? note "Answer"
        No. Ridge's pull fades as a weight gets smaller, so weights shrink but almost never reach exactly zero. Ridge would keep all 50 features, each with a smaller weight.

3. You collect ten times more sachet counts. Will that help the straight line? Will it help the degree-12 curve?

    ??? note "Answer"
        Not the straight line: its problem is bias, and a line still can't rise and fall however much data you give it. The degree-12 curve, yes: its problem is variance, and with 200 hours its test miss fell from 38 to 8.6.

## Further reading

- [Overfitting](https://developers.google.com/machine-learning/crash-course/overfitting/overfitting), from Google's free Machine Learning Crash Course
- [Bias-variance trade-off](https://mlu-explain.github.io/bias-variance/), an interactive visual explainer from Amazon's MLU-Explain
- [Underfitting vs. overfitting](https://scikit-learn.org/stable/auto_examples/model_selection/plot_underfitting_overfitting.html), scikit-learn's own polynomial example, with code
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 2 covers the bias-variance trade-off and chapter 6 covers ridge and lasso
