---
title: "How networks learn: backpropagation"
course: machine-learning-essentials
topic: neural-networks
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 11.md (16:52 to 52:20, plus 02:18 to 03:56 on vanishing gradients)
  - School/Machine Learning Essentials/lectures/Introduction to Neural Networks.pptx (slides 32 to 46 and 64)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (configs/models.yaml, src/models/lightning_modules.py, docs/DECISIONS.md D-29)
  - github.com/ASU-MICS-2028/mle-group-3-capstone (docs/experiment_protocol.md round 3)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (README, report/paper/sections/05_methods.md)
---

# How networks learn: backpropagation

## What you'll learn

How a network turns its mistakes into better weights: what a loss is, how the chain rule shares out the blame, one backward pass by hand, a small network trained in code, and why very deep networks can stop learning.

## Before you start

You should know what a neuron, a weight, a bias and an activation function are, and how a forward pass works. [From the perceptron to neural networks](01-perceptron-to-mlp.md) covers all of that. You should also know how [gradient descent](../03-supervised-learning/02-gradient-descent.md) walks downhill on a loss, because backpropagation feeds it.

## A network that knows nothing

Picture a trotro app that predicts ride times. You type in the distance and a neural network guesses how long the ride takes. Its weights start out random, so its first answers are off: it says a 20 km ride takes about 44 minutes, and you know it took an hour. What should it change?

To fix the guess, you need to know how much each weight is to blame. **Backpropagation** works this out. It starts at the mistake and passes the blame backwards through the network, one layer at a time.

## Step 1: measure the mistake with a loss

First you need one number that says how wrong the guesses were: the **loss**.

For predicting a number, two losses are common:

- One breakdown at Kaneshie makes a ride 90 minutes late. Mean squared error (MSE) squares each miss and averages them, so that one ride costs 8,100 while a 10-minute miss costs 100. A few odd rides like that can drag the whole model around. Its slope is smooth everywhere, which makes it easy to work with.
- Mean absolute error (MAE) averages the size of each miss, so the breakdown costs 90 and the small miss 10. It's in minutes, like the answer, and odd rides bother it less. But it has a sharp corner at zero, where the slope isn't defined.

For yes-or-no questions, the usual loss is **binary cross-entropy**. The network gives a probability, and the loss is small when it gives a high probability to what really happened. The loss shoots up when the network gives a high probability to the wrong answer: 0.99 for "scam" on an honest message costs far more than 0.6.

## Step 2: the chain rule, in plain words

Gradient descent needs to know how the loss changes when you nudge each weight. That's the slope of the loss with respect to that weight, written \(\partial L / \partial w\) (read it as "how much \(L\) moves when \(w\) moves").

But a weight doesn't touch the loss directly. It changes a neuron's input, which changes its output, which changes the next layer, and so on until the guess, which changes the loss. The **chain rule** says: to get the slope along a chain, multiply the slopes of each link.

Here's an everyday version. Every extra cedi on the price of fuel adds 50 pesewas to a trotro fare. Every extra cedi on the fare means a commuter skips 2 waakye breakfasts a month. So every extra cedi on fuel means \(0.5 \times 2 = 1\) skipped breakfast.

In a network, each link is one small step, like a weight times an input or an activation function, and each step's slope is easy on its own. Backpropagation starts at the end. It finds the slope of the loss with respect to the guess, then reuses that number for the layer before, and the one before that, so nothing gets worked out twice. That reuse is why it's fast enough for networks with millions of weights.

This is also why networks don't use the step function. Its slope is 0 everywhere except at the jump, so any chain through it gets multiplied by 0 and no blame reaches the weights before it. Sigmoid and ReLU have slopes that pass blame back.

## A backward pass by hand

Take the smallest network that still has a hidden layer: one input, one hidden neuron with a sigmoid, and one output with no activation.

```mermaid
flowchart LR
    X["x = 2<br/>(distance)"] -->|w1| H["h = sigmoid(w1·x + b1)"]
    H -->|w2| Y["guess = w2·h + b2"]
    Y --> L["loss = (guess − y)²"]
```

The input is the distance in tens of kilometres, so 20 km is \(x = 2\). The answer is the ride time in hours, and this ride took \(y = 1\). Start with \(w_1 = 0.5\), \(b_1 = 0\), \(w_2 = 1\) and \(b_2 = 0\). The loss for one ride is the squared miss.

### Forward

$$z = w_1 x + b_1 = 0.5 \times 2 + 0 = 1$$

$$h = \text{sigmoid}(1) \approx 0.7311$$

$$\hat{y} = w_2 h + b_2 = 1 \times 0.7311 + 0 = 0.7311$$

$$L = (0.7311 - 1)^2 \approx 0.0723$$

The guess is about 44 minutes for an hour's ride.

### Backward

(The numbers below were worked out unrounded, so a last digit can differ from multiplying the rounded ones.)

Start at the loss. The slope of \((\hat{y} - y)^2\) with respect to the guess is \(2(\hat{y} - y)\):

$$\frac{\partial L}{\partial \hat{y}} = 2 \times (0.7311 - 1) \approx -0.5379$$

It's negative, so raising the guess would lower the loss. That fits: the guess is too low.

The output weights are one link away. The guess is \(w_2 h + b_2\), so nudging \(w_2\) moves the guess by \(h\), and nudging \(b_2\) moves it by 1:

$$\frac{\partial L}{\partial w_2} = -0.5379 \times 0.7311 \approx -0.3932 \qquad \frac{\partial L}{\partial b_2} = -0.5379$$

Now step back into the hidden neuron. Nudging \(h\) moves the guess by \(w_2 = 1\). The sigmoid's slope at its output \(h\) is \(h(1 - h) = 0.7311 \times 0.2689 \approx 0.1966\). Multiply along the chain:

$$\frac{\partial L}{\partial z} = -0.5379 \times 1 \times 0.1966 \approx -0.1058$$

Last link: \(z = w_1 x + b_1\), so nudging \(w_1\) moves \(z\) by \(x = 2\), and nudging \(b_1\) moves it by 1:

$$\frac{\partial L}{\partial w_1} = -0.1058 \times 2 \approx -0.2115 \qquad \frac{\partial L}{\partial b_1} = -0.1058$$

Every slope is negative, so every weight and bias should go up, \(b_2\) the most and \(b_1\) the least.

### Update

Now gradient descent takes over. Each weight moves against its slope, scaled by a **learning rate** (how big a step to take; see [picking the step size](../03-supervised-learning/02-gradient-descent.md#picking-the-step-size)):

$$w_{\text{new}} = w_{\text{old}} - \text{learning rate} \times \frac{\partial L}{\partial w}$$

With a learning rate of 0.1, \(w_1\) goes from 0.5 to \(0.5 - 0.1 \times (-0.2115) \approx 0.5212\). The code below does all four weights. It also checks one slope another way: nudge \(w_1\) by a millionth and see how much the loss moves. If the chain rule was done right, the numbers match.

```python
import math

x, y = 2.0, 1.0                 # 20 km, took 1 hour

def run(w1, b1, w2, b2):
    h = 1 / (1 + math.exp(-(w1 * x + b1)))      # sigmoid
    guess = w2 * h + b2
    return h, guess, (guess - y) ** 2

w = [0.5, 0.0, 1.0, 0.0]        # w1, b1, w2, b2
h, guess, loss = run(*w)

# backward pass: chain rule from the loss back to each weight
d_guess = 2 * (guess - y)
d_z = d_guess * w[2] * h * (1 - h)
grads = [d_z * x, d_z, d_guess * h, d_guess]
print("loss", round(loss, 4), "gradients", [round(g, 4) for g in grads])

# check the w1 slope by nudging w1 a tiny amount
nudged = run(w[0] + 1e-6, *w[1:])[2]
print("nudge check for w1", round((nudged - loss) / 1e-6, 4))

# one gradient descent step, learning rate 0.1
w = [wi - 0.1 * g for wi, g in zip(w, grads)]
print("new weights", [round(v, 4) for v in w], "new loss", round(run(*w)[2], 4))

# loss 0.0723 gradients [-0.2115, -0.1058, -0.3932, -0.5379]
# nudge check for w1 -0.2115
# new weights [0.5212, 0.0106, 1.0393, 0.0538] new loss 0.0309
```

## The training loop

Put the pieces together and you have the loop every neural network trains with.

```mermaid
flowchart LR
    A[Random weights] --> B[Forward pass]
    B --> C[Work out the loss]
    C --> D[Backward pass: slope for every weight]
    D --> E[Update weights]
    E -->|repeat| B
```

Each update usually uses a mini-batch of rows, and one pass through all the data is an epoch ([batches and epochs](../03-supervised-learning/02-gradient-descent.md#all-the-data-one-row-or-a-handful) are covered in the gradient descent lesson).

The update is often done by an **optimiser** such as Adam, which remembers past slopes and gives each weight its own step size. The slopes still come from backpropagation. The weights and biases it changes are the network's **parameters**. Settings you choose before training, like the number of layers or the learning rate, are hyperparameters.

Here's the loop on a real problem. One perceptron can't learn XOR (output 1 when the two inputs differ), as the [previous lesson](01-perceptron-to-mlp.md) showed. A network with three hidden neurons can, if backpropagation trains it. Two would do in theory, as the previous lesson showed, but a third makes training less likely to get stuck. All four rows fit in one batch, so each update is one epoch.

```python
import numpy as np

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([[0], [1], [1], [0]])          # XOR: 1 when the inputs differ

rng = np.random.default_rng(0)
W1, b1 = rng.normal(size=(2, 3)), np.zeros(3)   # 2 inputs -> 3 hidden neurons
W2, b2 = rng.normal(size=(3, 1)), np.zeros(1)   # 3 hidden -> 1 output

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

lr = 1.0
for epoch in range(5001):
    # forward pass
    H = sigmoid(X @ W1 + b1)
    p = sigmoid(H @ W2 + b2)
    loss = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))

    # backward pass
    d_out = (p - y) / len(X)                 # sigmoid + cross-entropy gives this
    d_W2, d_b2 = H.T @ d_out, d_out.sum(axis=0)
    d_hid = (d_out @ W2.T) * H * (1 - H)
    d_W1, d_b1 = X.T @ d_hid, d_hid.sum(axis=0)

    # update
    W1 -= lr * d_W1; b1 -= lr * d_b1
    W2 -= lr * d_W2; b2 -= lr * d_b2

    if epoch in (0, 100, 500, 1000, 5000):
        print("epoch", epoch, "loss", round(float(loss), 3))

print("predictions", [round(float(v), 2) for v in p.ravel()])

# epoch 0 loss 0.747
# epoch 100 loss 0.693
# epoch 500 loss 0.181
# epoch 1000 loss 0.018
# epoch 5000 loss 0.002
# predictions [0.0, 1.0, 1.0, 0.0]
```

The backward pass is the same chain rule as before, done for a whole layer at once with matrices. The line `d_out = (p - y) / len(X)` is short because the sigmoid's slope and the cross-entropy's slope cancel out, leaving prediction minus answer, averaged over the four rows.

At epoch 100 the loss is still 0.693, what you get by saying 0.5 for everything. By epoch 500 it has dropped to 0.181. Change the seed in `default_rng(0)` and that wait changes: with seed 8, the loss is still 0.355 after 1,000 epochs.

## Why deep networks can stop learning

Look again at the hand example. The slope for \(w_1\) picked up a factor of 0.1966 from the sigmoid on its way back. The sigmoid's slope is never bigger than 0.25, and it's close to zero when the neuron's input is far from zero.

Now imagine ten hidden layers, each with a sigmoid. The slope for a weight near the input gets multiplied by one of these small numbers at every layer. Even in the best case:

$$0.25^{10} \approx \frac{1}{1{,}000{,}000}$$

The early layers get slopes so tiny that gradient descent barely moves them, so they stay close to random while the later layers do the learning. This is the **vanishing gradient** problem, and it's a big reason deep networks built from sigmoids were hard to train.

The most common fix is a different activation. ReLU (from the previous lesson) has a slope of exactly 1 for any positive input, so the signal doesn't shrink as it goes back. Other fixes, like skip connections that give the slope a shortcut back to early layers, come up in [From LeNet to ResNet and vision transformers](05-cnn-architectures.md).

## In the course

Every network below was trained by backpropagation, and none became the model a group shipped.

- In the loan prosit, Group 2 trained a network with two hidden layers (64 and 32 neurons) and a learning rate of 0.001. They trained it with Adam and a binary cross-entropy loss weighted so each default counted about 54 times as much as a repaid loan. They still deployed logistic regression, partly because the network was a black box that couldn't give fast, plain reasons for each decision. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- In their air-quality capstone, Group 3 trained each of their two small networks from 5 random starts (seeds 0 to 4) and averaged the five, so one lucky start couldn't decide the result. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- In their outage capstone, Group 4 trained each network with and without extra weight on the rare outage cases in the cross-entropy loss. They used AdamW (a version of Adam) with a learning rate of 0.001, batches of 256 and at most 25 epochs, on a Colab GPU, and averaged three random starts. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Random starting weights carry nothing from your data. Backpropagation tells the network how much each weight is to blame for a mistake.
- The loss turns all the mistakes into one number. Squared error lets one huge miss dominate, absolute error counts every minute the same, and binary cross-entropy suits yes-or-no questions.
- The chain rule gets a weight's slope by multiplying the slopes of each step between that weight and the loss.
- Backpropagation starts at the loss and works backwards, reusing each layer's result for the layer before it. One forward and one backward pass give every slope.
- In deep networks with sigmoids, slopes shrink layer by layer and early layers stop learning. ReLU and skip connections help.

**Definitions**

- **Backpropagation**: the method that works out the slope of the loss for every weight by passing the error backwards through the network with the chain rule.
- **Loss**: a single number measuring how far the network's guesses are from the right answers.
- **Chain rule**: the slope along a chain of steps is the product of the slopes of each step.
- **Parameters**: the weights and biases that training changes.
- **Vanishing gradient**: when slopes shrink so much on the way back that early layers barely learn.

**Practice questions**

1. In the hand example, suppose the hidden neuron's output had been \(h = 0.9\) instead of 0.7311, with everything else the same (\(w_2 = 1\), \(x = 2\), and \(\partial L / \partial \hat{y} = -0.5379\)). What would the slope for \(w_1\) be? Is it bigger or smaller than before, and why?

    ??? note "Answer"
        The sigmoid's slope is \(h(1 - h) = 0.9 \times 0.1 = 0.09\). So \(\partial L / \partial w_1 = -0.5379 \times 1 \times 0.09 \times 2 \approx -0.0968\). That's less than half the earlier -0.2115. The sigmoid is flatter near its top, so less of the blame gets through. This is the vanishing gradient problem in one layer.

2. Someone builds the hand example's network with a step function in the hidden neuron instead of a sigmoid. After many updates, \(w_2\) and \(b_2\) have changed but \(w_1\) and \(b_1\) are exactly where they started. Why?

    ??? note "Answer"
        The slope for \(w_1\) and \(b_1\) has to pass through the hidden neuron's slope. A step function's slope is 0 everywhere except at the jump, so the chain is multiplied by 0 and those slopes are always 0. Gradient descent never moves them. \(w_2\) and \(b_2\) sit after the hidden neuron, so their slopes don't pass through it and they still learn.

3. A friend says: "I'll skip backpropagation and get each slope by nudging the weight a little and rerunning the network." Their network has 50,000 weights. Would this give the right slopes? Why don't people do it?

    ??? note "Answer"
        It would give nearly the right slopes, and it's a good way to check backpropagation code, as the hand example did. But it needs one extra forward pass per weight, so 50,000 forward passes for a single update. Backpropagation gets all 50,000 slopes from one forward pass and one backward pass.

## Further reading

- [Backpropagation](https://developers.google.com/machine-learning/crash-course/neural-networks/backpropagation), from Google's free Machine Learning Crash Course
- [Backpropagation, intuitively](https://www.3blue1brown.com/lessons/backpropagation), a visual lesson by 3Blue1Brown
- [How the backpropagation algorithm works](http://neuralnetworksanddeeplearning.com/chap2.html), chapter 2 of Michael Nielsen's free online book
