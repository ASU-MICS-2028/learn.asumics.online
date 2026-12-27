---
title: "Gradient descent"
course: machine-learning-essentials
topic: supervised-learning
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 6.md (61:15 to 93:21)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 11.md (16:00 to 18:21)
  - School/Machine Learning Essentials/lectures/lec4_supervisedLearning.pptx (slides 23 to 27)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (knowledge/derivations.md b.5)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (configs/models.yaml, docs/learning/P2_logistic_regression_baseline.md)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (reports/report.md)
  - github.com/ASU-MICS-2028/mle-group-2-capstone (src/pricewise/models/boosting.py)
  - github.com/ASU-MICS-2028/mle-group-3-capstone (src/experiments.py, docs/experiment_protocol.md)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (report/paper/sections/05_methods.md)
---

# Gradient descent

## What you'll learn

How a model finds its best numbers by taking small steps downhill on its loss, what happens when those steps are too small or too big, and when to stop.

## Before you start

Read [what machine learning is](../01-foundations/01-what-is-machine-learning.md) for features, labels, loss and mean squared error, and [linear regression](01-linear-regression.md) for how least squares finds a line in one go.

## Lost on a hill in the dark

Picture yourself on a hillside at night with no torch, trying to reach the stream at the bottom of the valley. You can't see it. All you can do is feel the ground under your feet.

So you feel which way the ground tilts down, take a step that way, and feel again. When the ground goes flat, you've arrived.

That's **gradient descent**. The hillside is the loss: every spot is one choice of the model's numbers, and the height there is how wrong the model is with them.

In the first lesson, the computer found the best fare line for us: 61 pesewas a kilometre on top of GH₵2.76. This lesson is about how a computer can find numbers like those when nobody hands it a formula.

## A one-number problem

Start smaller than a line. Forget distance for a moment. If you had to quote one fare for every trip, whatever its length, what number should you pick?

Here are the six trips from the first lesson again (made-up numbers): GH₵4.00, 5.00, 6.00, 7.00, 8.50 and 10.00. Call your one guess \(c\). The loss is the mean squared error of guessing \(c\) for every trip:

$$L(c) = \frac{(4 - c)^2 + (5 - c)^2 + (6 - c)^2 + (7 - c)^2 + (8.5 - c)^2 + (10 - c)^2}{6}$$

Guess \(c = 0\) and the loss is about 49.71. Guess \(c = 6\) and it's about 4.71. If you drew \(L(c)\) for every \(c\), you'd get a bowl. Somewhere in that bowl is a bottom, and we want to find it without trying every number.

## The slope tells you which way is down

To know which way to step, you need the slope of the loss where you're standing. The slope has a proper name, the **derivative**, but the idea is plain: if you nudge your number up a tiny bit, how much does the loss change?

Try it at \(c = 0\). Nudge \(c\) up to 0.01 and the loss drops from about 49.708 to about 49.573, a fall of about 0.135. Divide by the size of the nudge:

$$\text{slope} \approx \frac{-0.135}{0.01} = -13.5$$

A slope of −13.5 means "push \(c\) up by a little and the loss falls by about 13.5 times that much". The minus sign says the ground goes down to the right, so you should move \(c\) up.

You don't have to nudge every time. With a bit of school calculus, the derivative of this loss works out to

$$\text{slope at } c = 2\,(c - 6.75)$$

where 6.75 is the average of the six fares. At \(c = 0\) that gives \(2 \times (0 - 6.75) = -13.5\), the same as the nudge.

When a model has more than one number to learn, it has one slope per number. The list of all those slopes is called the **gradient**. With one number, the gradient is just the slope.

## The update rule

Each step, you move against the slope:

$$\text{new value} = \text{old value} - \text{step size} \times \text{slope}$$

or in symbols, with \(\eta\) (the Greek letter eta) for the step size:

$$c_{\text{new}} = c_{\text{old}} - \eta \times \text{slope}$$

The minus sign does the steering. If the slope is negative (downhill is to the right), subtracting a negative pushes \(c\) up. If the slope is positive, \(c\) goes down. The **step size**, also called the **learning rate**, controls how far you go each time.

Let's do three steps by hand, starting at \(c = 0\) with a step size of 0.25.

| Step | \(c\) | Loss | Slope \(2(c - 6.75)\) | Move \(-0.25 \times \text{slope}\) |
|---|---|---|---|---|
| 0 (start) | 0 | 49.71 | −13.5 | +3.375 |
| 1 | 3.375 | 15.54 | −6.75 | +1.6875 |
| 2 | 5.0625 | 6.99 | −3.375 | +0.84375 |
| 3 | 5.906 | 4.86 | −1.6875 | |

Three steps took the loss from 49.71 to 4.86. The moves get smaller on their own, because the slope shrinks as you get near the bottom. At the bottom, \(c = 6.75\), the slope is zero, so the move is zero however big your step size is. That's how you know you've arrived.

The lowest the loss can go here is about 4.15, not 0. One number can't match six different fares.

## Picking the step size

The step size is something you choose before training starts, not something the model learns. Choosing it badly breaks things in two different ways.

Too small and you crawl. Every step is safe but tiny, and you need thousands of them. Too large and you overshoot: you jump right over the bottom and land on the other side of the bowl. If it's only a bit too large you zigzag across and still settle, but much too large and every jump lands higher than the last, and the loss grows without limit.

Here are three step sizes on the one-number problem, starting at \(c = 0\) and taking 20 steps each. The code prints the loss after steps 1, 5, 10 and 20.

```python
import numpy as np

fare = np.array([4.0, 5.0, 6.0, 7.0, 8.5, 10.0])

def loss(c):        # mean squared error if you guess c for every trip
    return np.mean((fare - c) ** 2)

def slope(c):       # the derivative of that loss
    return 2 * (c - fare.mean())

for step_size in [0.01, 0.25, 1.1]:
    c = 0.0
    losses = []
    for step in range(20):
        c = c - step_size * slope(c)
        losses.append(round(float(loss(c)), 2))
    print(step_size, [losses[i] for i in (0, 4, 9, 19)])

# 0.01 [47.9, 41.37, 34.56, 24.45]
# 0.25 [15.54, 4.19, 4.15, 4.15]
# 1.1 [69.76, 286.26, 1750.9, 66970.61]
```

With 0.01, after 20 steps the loss is still 24.45, nowhere near the bottom of 4.15. With 0.25 it reaches the bottom by step 10. With 1.1 the very first step throws \(c\) from 0 to 14.85, far past 6.75, and from there it gets worse every step.

You don't have to keep one fixed size. **Line search** tries a few step sizes at each step and keeps the one that lowers the loss most. You can also start big and shrink the step size as you get closer to the bottom.

## Fitting the fare line

Now the real job: two numbers at once, the price per kilometre \(w\) and the starting amount \(b\), in

$$\text{fare} = w \times \text{distance} + b$$

The loss is still the mean squared error, but now it's a bowl over two directions, so there are two slopes. Each one says how the loss changes if you nudge that one number and hold the other still:

$$\text{slope for } w = \frac{2}{n}\sum_{i=1}^{n} (\text{guess}_i - \text{fare}_i) \times \text{distance}_i \qquad \text{slope for } b = \frac{2}{n}\sum_{i=1}^{n} (\text{guess}_i - \text{fare}_i)$$

Here \(n\) is the number of trips (6) and the big \(\Sigma\) means "add up over every trip". Read them as: take each miss, weight it by the distance for \(w\) (a miss on a long trip says more about the price per kilometre), and average.

The code starts both numbers at 0, steps both at once, and stops when neither moves by more than 0.000001 in a step.

```python
import numpy as np

distance = np.array([2, 4, 5, 7, 9, 12])
fare = np.array([4.0, 5.0, 6.0, 7.0, 8.5, 10.0])

w, b = 0.0, 0.0
step_size = 0.01

for step in range(1, 20001):
    miss = (w * distance + b) - fare           # guess minus real fare
    slope_w = 2 * np.mean(miss * distance)     # how the loss changes with w
    slope_b = 2 * np.mean(miss)                # how the loss changes with b
    new_w = w - step_size * slope_w
    new_b = b - step_size * slope_b
    if abs(new_w - w) < 1e-6 and abs(new_b - b) < 1e-6:
        break                                  # hardly moving any more: stop
    w, b = new_w, new_b
    if step in (1, 10, 100, 1000):
        mse = np.mean((w * distance + b - fare) ** 2)
        print(f"step {step}: w={w:.3f} b={b:.3f} loss={mse:.3f}")

print("stopped after", step, "steps")
print(round(w, 2), round(b, 2))
print(np.round(np.polyfit(distance, fare, 1), 2))   # least squares, for comparison

# step 1: w=1.012 b=0.135 loss=1.747
# step 10: w=0.926 b=0.220 loss=1.344
# step 100: w=0.831 b=0.995 loss=0.660
# step 1000: w=0.620 b=2.710 loss=0.024
# stopped after 2290 steps
# 0.61 2.76
# [0.61 2.76]
```

Gradient descent lands on \(w = 0.61\) and \(b = 2.76\), the same answer least squares gives in one go (`np.polyfit` is numpy's least-squares line). The first step throws \(w\) up to about 1.01, a cedi a kilometre, because the distances are big numbers and so the slope for \(w\) is big. It takes about a thousand steps to come back.

That's why the step size here is 0.01 and not 0.25. Change it to 0.02 and this same code blows up: after 1,000 steps \(w\) is a number with 64 digits. The right step size depends on the size of your numbers, which is one reason people rescale their features before training.

Most models have no formula like least squares (see [linear regression](01-linear-regression.md)), so they have to search like this.

Losses for bigger models, like **neural networks** (models built from many layers of simple sums), can have many dips. You can settle into a small dip (a **local minimum**) and think you're done while the lowest point (the **global minimum**) is somewhere else.

## All the data, one row, or a handful

Every step above used all six trips to work out the slope. That's **batch gradient descent**. It's steady, but with six million loans, one step means going through six million rows.

**Stochastic gradient descent** (SGD; stochastic means random) uses one row picked at random for each step. Steps are very fast but jumpy, because one odd row can point you the wrong way. On average it still heads downhill.

**Mini-batch gradient descent** is the middle road and what most people use: each step uses a small random group of rows, say 100.

One full pass through the training data is called an **epoch**. With 5,000 scam messages and batches of 100, one epoch is 50 steps.

## When to stop

You need a rule for ending the loop. The usual ones:

- Stop when the numbers barely change from one step to the next. Near the bottom the slope is close to zero, so the moves are tiny. Our line code stopped after 2,290 steps this way.
- Stop after a fixed number of steps or epochs, so a slow run doesn't go on forever.
- Stop when the model stops getting better on rows set aside from training. This is **early stopping**. Its **patience** is how many checks in a row you'll wait without improvement before you stop. It stops a model from memorising its training rows.

## In the course

In the loan prosit, a mobile money lender wanted to decide whom to lend to in Ghana using Kenyan loan records. Several groups used LightGBM, a popular tree-based model. It adds one small tree at a time, each nudging the guesses downhill on the loss, and the learning rate shrinks how much each new tree counts.

- Group 1 wrote out the gradient descent update for logistic regression in their derivation notes, noting it's simple but can be slow. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Group 2 trained logistic regression with their own loop, in batches of 1,024 loans, as a check on scikit-learn. Early stopping watched 10% of the training customers, never the test data, and stopped after 5 epochs without improvement. Training ended after 8 to 17 epochs and matched scikit-learn's scores. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3 found that with defaults this rare, a full boosting step with no learning rate to shrink it diverges, which is why boosting needs a learning rate. (It's the same trouble as the step size of 1.1 above.) [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 4's work on the loan problem isn't public.

In the capstones, the data came in time order, and that changed how early stopping worked.

- Group 2 chose how many trees their crop price model needed by training on all but the last 12 months, watching those months, and stopping once 30 trees in a row didn't help. They then refitted on all the training data with that many trees. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 switched early stopping off for their small neural networks, because the rows it held out would be a random slice, not a time-ordered one. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4's neural models stopped once their validation score hadn't improved for 5 epochs. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- The loss is like a hillside over the model's numbers. Training means finding the lowest point.
- To step downhill, use new = old − step size × slope.
- Too small a step size crawls. Too large overshoots, and much too large blows up.
- Batch, stochastic and mini-batch differ in how many rows each step uses.
- Stop when the numbers barely move, after a set number of steps, or when the score on held-out rows stops improving.

**Definitions**

- **Gradient descent**: finding the numbers that make the loss smallest by repeatedly stepping against the slope.
- **Derivative**: how much a quantity changes when you nudge the number it depends on by a tiny amount.
- **Gradient**: the list of derivatives of the loss, one for each number the model learns.
- **Step size (learning rate)**: how far each step moves, chosen before training.
- **Local minimum**: a dip in the loss that's lower than everything around it but not the lowest point overall.
- **Batch gradient descent**: working out each step's slope from all the training rows.
- **Stochastic gradient descent**: working out each step's slope from one random row.
- **Mini-batch gradient descent**: working out each step's slope from a small random group of rows.
- **Epoch**: one full pass through the training data.
- **Early stopping**: ending training once the score on held-out rows stops improving.
- **Patience**: how many checks in a row early stopping waits without improvement.

**Practice questions**

1. Using the one-number fare problem (slope \(= 2(c - 6.75)\)), start at \(c = 10\) with a step size of 0.25. What's \(c\) after one step, and after two?

    ??? note "Answer"
        At \(c = 10\) the slope is \(2 \times (10 - 6.75) = 6.5\). The move is \(-0.25 \times 6.5 = -1.625\), so \(c = 8.375\). Then the slope is \(2 \times 1.625 = 3.25\), the move is \(-0.8125\), and \(c = 7.5625\). The slope was positive, so \(c\) went down, towards 6.75 from above.

2. You train a model and print its loss every 100 steps: 12.1, 30.5, 210.8, 4,977.3. What's the most likely problem, and what would you try?

    ??? note "Answer"
        The loss is growing, and fast, so the step size is too large: every step overshoots the bottom and lands higher up the other side. Try a smaller step size, for example a tenth of it. If your features are on very different scales, rescaling them also helps.

3. You have 20,000 training rows and use mini-batches of 500. How many steps are in one epoch? If early stopping has a patience of 5 epochs and the held-out score was last better at epoch 12, when does training stop?

    ??? note "Answer"
        \(20{,}000 / 500 = 40\) steps per epoch. With a patience of 5, training waits through epochs 13 to 17 without improvement and stops after epoch 17, usually keeping the numbers from epoch 12.

## Further reading

- [Gradient descent](https://developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent), from Google's free Machine Learning Crash Course, with a loss curve for a linear model
- [Hyperparameters](https://developers.google.com/machine-learning/crash-course/linear-regression/hyperparameters), the next page of the same course, on learning rate, batch size and epochs
- [Gradient descent notes](https://introml.mit.edu/notes/gradient_descent.html), free lecture notes from MIT's introductory machine learning course, including stochastic gradient descent
- [Gradient descent, how neural networks learn](https://www.3blue1brown.com/lessons/gradient-descent), a visual lesson by 3Blue1Brown
- [Minibatch stochastic gradient descent](https://d2l.ai/chapter_optimization/minibatch-sgd.html), a chapter of the free book Dive into Deep Learning, with code
