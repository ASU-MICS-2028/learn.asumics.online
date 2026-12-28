---
title: From the perceptron to neural networks
course: machine-learning-essentials
topic: neural-networks
order: 1
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 10.md (01:38 to 57:31)
  - School/Machine Learning Essentials/lectures/Introduction to Neural Networks.pptx (slides 4 to 31)
  - github.com/ASU-MICS-2028/mle-group-1-capstone README
  - github.com/ASU-MICS-2028/mle-group-2-capstone README (line 77, classical models first)
  - github.com/ASU-MICS-2028/mle-group-3-capstone README and reports/experiments/README.md (round 3)
  - github.com/ASU-MICS-2028/mle-group-4-capstone report/paper/sections/05_methods.md and 06_results.md
---

# From the perceptron to neural networks

## What you'll learn

What an artificial neuron does, why one neuron on its own can't learn some very simple patterns, and how stacking neurons into layers fixes that. You'll work a small network out by hand and see how its last layer turns numbers into a prediction.

## Before you start

You should be happy with [linear regression](../03-supervised-learning/01-linear-regression.md) (a weighted sum of inputs plus a constant) and [logistic regression](../03-supervised-learning/03-logistic-regression.md) (the same sum squashed into a probability). This lesson builds straight on both.

## A light that a straight line can't learn

Picture a long hostel corridor with a light switch at each end. You can turn the light on or off from either end. The light is on when exactly one switch is up. If both are down, it's off. If both are up, it's off too.

Write "up" as 1 and "down" as 0, and the light follows this table:

| Switch 1 | Switch 2 | Light |
|---|---|---|
| 0 | 0 | off (0) |
| 0 | 1 | on (1) |
| 1 | 0 | on (1) |
| 1 | 1 | off (0) |

This pattern is called **XOR** ("exclusive or": one or the other, but not both).

Logistic regression can't learn it from the two switches alone. Neither can any other model that splits the data with one straight line. This lesson is about why, and about the fix, which is the idea behind every neural network.

## One artificial neuron

In the brain, a nerve cell (a neuron) fires only when the signals reaching it from other cells add up to enough. An artificial neuron copies that loose idea with simple arithmetic. It does two things:

1. It multiplies each input by a **weight** and adds them up, plus one extra number called the **bias**.
2. It passes that total through an **activation function**, which decides what comes out.

With two inputs \(x_1\) and \(x_2\), step 1 gives

$$z = w_1 x_1 + w_2 x_2 + b$$

and step 2 gives the neuron's output \(a = f(z)\), where \(f\) is the activation function.

A big positive weight pushes the neuron to fire and a negative one holds it back. The bias sets how easily it fires.

Step 1 on its own is exactly linear regression. Logistic regression is the same neuron with the sigmoid (below) as its activation. So you've already met single neurons, just under other names.

The oldest version, from the 1950s, is called the **perceptron**. It uses the simplest activation there is: output 1 if \(z\) is at least 0, otherwise output 0.

## Activation functions

The activation function is the part that makes a network more than a weighted sum. Three come up again and again.

The **step function** is the perceptron's on-off switch:

$$\text{step}(z) = \begin{cases} 1 & \text{if } z \ge 0 \\ 0 & \text{otherwise} \end{cases}$$

The **sigmoid**, \(\sigma(z) = 1 / (1 + e^{-z})\), is a smooth version of the step that squeezes any number into the range 0 to 1 (you met it in [logistic regression](../03-supervised-learning/03-logistic-regression.md)).

**ReLU** (short for rectified linear unit) keeps positive numbers as they are and turns negative ones into 0:

$$\text{ReLU}(z) = \max(0, z)$$

Here are all three on the same five inputs:

```python
import numpy as np

def step(z):
    return (z >= 0).astype(float)

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def relu(z):
    return np.maximum(0, z)

z = np.array([-3.0, -1.0, 0.0, 1.0, 3.0])
print(step(z).tolist())                  # [0.0, 0.0, 1.0, 1.0, 1.0]
print(sigmoid(z).round(2).tolist())      # [0.05, 0.27, 0.5, 0.73, 0.95]
print(relu(z).tolist())                  # [0.0, 0.0, 0.0, 1.0, 3.0]
```

Modern networks rarely use the step, because its flat sides give the network no hint about which way to change a weight (the [next lesson](02-backpropagation.md) shows why a network needs slopes). ReLU is the usual choice inside a network: it's cheap to work out and trains well. Sigmoid mostly turns up in the last layer, when you want a probability.

## Why one neuron can't do XOR

A single perceptron fires when \(w_1 x_1 + w_2 x_2 + b \ge 0\). The points where that sum is exactly 0 form a straight line. So all a perceptron can do is draw one line and say "1 on this side, 0 on that side".

A little algebra shows no line works. For the perceptron to get all four rows right, it needs:

- (0, 0) off: \(b < 0\)
- (0, 1) on: \(w_2 + b \ge 0\)
- (1, 0) on: \(w_1 + b \ge 0\)
- (1, 1) off: \(w_1 + w_2 + b < 0\)

Add the two middle lines and you get \(w_1 + w_2 + 2b \ge 0\), so \(w_1 + w_2 + b \ge -b\). The first line says \(b\) is negative, so \(-b\) is positive. That means \(w_1 + w_2 + b\) is positive, which breaks the last line. No choice of weights works.

This small puzzle mattered. After Marvin Minsky and Seymour Papert's 1969 book *Perceptrons* set out what single perceptrons couldn't do, XOR among them, interest and funding for neural networks dried up for years.

## Stacking neurons into layers

If one neuron can't do it, use more. One neuron can learn "switch 1 up, switch 2 down". Another can learn the opposite. A third neuron then fires if either of them does.

So put two neurons side by side, each looking at both switches, and add a third that combines their answers. That's a **multilayer perceptron**, or MLP:

```mermaid
flowchart LR
    x1((Switch 1)) --> h1((h1))
    x1 --> h2((h2))
    x2((Switch 2)) --> h1
    x2 --> h2
    h1 --> y((Light))
    h2 --> y
```

The inputs make up the **input layer**. The neurons in the middle form a **hidden layer** (hidden because their values never appear in the data). The last neuron is the **output layer**. Every neuron takes input from every neuron in the layer before it, each connection with its own weight. Information flows one way, left to right, so this is also called a **feedforward network**.

You can stack as many hidden layers as you like. The number of layers is the network's **depth**. The number of neurons in a layer is its **width**. Each extra neuron brings more weights, and every weight has to be set from examples. So a bigger network can fit more complicated patterns, but with too few examples it ends up fitting noise. Group 3 in our class saw this: on about 1,000 days of air-quality data, a network with two hidden layers did worse than one with a single layer.

In 1989 George Cybenko proved that a network with one hidden layer of sigmoid neurons can get as close as you like to any continuous pattern (one with no sudden jumps) over a limited range of inputs, as long as that layer has enough neurons. Later work showed the same holds for ReLU. This is called the **universal approximation theorem**. It says such a network exists. It doesn't say how many neurons you'll need, or that training will find the right weights.

## A forward pass by hand

Running inputs through a network to get its answer is called a **forward pass**. Let's do one for the corridor light, using ReLU in the hidden layer and no activation on the output.

Here are the weights. They were picked by hand; the next lesson shows how a network finds its own:

- \(h_1 = \text{ReLU}(x_1 - x_2)\)
- \(h_2 = \text{ReLU}(x_2 - x_1)\)
- \(\text{light} = h_1 + h_2\)

So \(h_1\) gives switch 1 a weight of 1 and switch 2 a weight of −1. \(h_2\) does the reverse. Both biases are 0. The output gives each hidden neuron a weight of 1.

Work through the row where only switch 1 is up. \(h_1 = \text{ReLU}(1 - 0) = 1\). \(h_2 = \text{ReLU}(0 - 1) = 0\), because ReLU turns the −1 into 0. Then the light is \(1 + 0 = 1\). On, as it should be.

All four rows:

| Switch 1 | Switch 2 | \(h_1\) | \(h_2\) | \(h_1 + h_2\) |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 | 1 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 0 |

When both switches match, both hidden neurons get 0 and stay quiet.

In code, a whole layer is one matrix multiplication. Each column of `W1` holds the weights into one hidden neuron:

```python
import numpy as np

def relu(z):
    return np.maximum(0, z)

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])   # the two switches

W1 = np.array([[1, -1],     # weights into h1 and h2 from switch 1
               [-1, 1]])    # ... and from switch 2
b1 = np.array([0, 0])
W2 = np.array([1, 1])       # weights from h1 and h2 to the output
b2 = 0

H = relu(X @ W1 + b1)       # hidden layer
out = H @ W2 + b2           # output layer
print(H.tolist())           # [[0, 0], [0, 1], [1, 0], [0, 0]]
print(out.tolist())         # [0, 1, 1, 0]
```

## Why the activation can't be skipped

Suppose each hidden neuron just passed its weighted sum on, with no ReLU. Say \(h_1 = a_1 x_1 + a_2 x_2 + c_1\) and \(h_2 = d_1 x_1 + d_2 x_2 + c_2\). The output \(u h_1 + v h_2 + e\) then multiplies out to

$$(u a_1 + v d_1)\,x_1 + (u a_2 + v d_2)\,x_2 + (u c_1 + v c_2 + e)$$

That's one weighted sum plus a constant: a single neuron again, whatever the weights. Stacking weighted sums only ever gives another weighted sum, so a deep network with no activations is still a straight-line model.

## The last layer: turning numbers into answers

The hidden layers usually use ReLU. The output layer's activation depends on what you're predicting.

For **regression**, where you predict a number like a price, the output neuron usually has no activation. A sigmoid would trap every answer between 0 and 1, and ReLU would forbid negatives. The exception is an answer that has a floor and a ceiling, such as a share between 0 and 1, where a sigmoid fits.

For **yes-or-no classification**, the output is one sigmoid neuron giving a probability, which you turn into a yes or no with a **threshold** chosen from what each mistake costs ([precision, recall and imbalanced data](../04-evaluating-models/02-precision-recall-and-imbalance.md) shows how).

For **choosing one of several classes**, the output layer has one neuron per class, and **softmax** turns their scores into probabilities that add up to 1:

$$\text{softmax}(z_i) = \frac{e^{z_i}}{\sum_j e^{z_j}}$$

Say a chop bar's model predicts what a customer will order, with scores 2.0 for waakye, 1.0 for jollof and 0.1 for banku. Raise \(e\) to each score: 7.39, 2.72 and 1.11. They add up to 11.21. Divide each by that total:

```python
import numpy as np

def softmax(z):
    e = np.exp(z - z.max())   # subtract the largest score to avoid overflow
    return e / e.sum()

scores = np.array([2.0, 1.0, 0.1])   # waakye, jollof, banku
p = softmax(scores)
print(p.round(3).tolist())           # [0.659, 0.242, 0.099]
print(round(p.sum(), 3))             # 1.0
```

The model gives waakye about a 66% chance, so that's its prediction.

## In the course

Each capstone built a forecast for a real Ghanaian problem. Groups 2 and 3 note that the course asked for classical models first, with a small network only as a comparison, so the networks below were side experiments.

- Group 1's flood warnings used logistic regression and didn't try a network. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 3 predicted unhealthy air days in Accra and tried two networks. They scored them by PR-AUC, which measures how well a model puts the real cases near the top of its list ([precision, recall and imbalanced data](../04-evaluating-models/02-precision-recall-and-imbalance.md) explains it). One hidden layer of 16 neurons scored 0.886, a tie with their logistic regression. Two layers of 32 and 16 scored 0.820. With about 1,000 training days and 8 inputs, the bigger network learned noise. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 ranked Accra areas by outage risk. In a separate round of network experiments, apart from their main models (the [logistic regression lesson](../03-supervised-learning/03-logistic-regression.md) has those), their MLP was shaped 31–64–32–1: 31 inputs, hidden layers of 64 and 32, and one output. On the test year it scored an average precision (much the same idea as PR-AUC) of 0.169. The rule "a long outage yesterday means one today" scored 0.094. They count this as a looser check, because the test year had been opened before they made their final choice. Three other kinds of network and a weighted logistic regression all landed between 0.166 and 0.174, so the extra complexity didn't help. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- A neuron takes a weighted sum of its inputs, adds a bias, and passes the result through an activation function.
- One neuron draws one straight line, so it can't learn patterns like XOR.
- A hidden layer lets several neurons draw several lines, and the next layer combines them.
- Without non-linear activations, any stack of layers collapses back into one straight-line model.
- ReLU is the usual hidden-layer choice. The output layer has no activation for regression, a sigmoid for yes-or-no, and softmax for one-of-several.
- Bigger networks need more data. On small, simple problems they often do no better than logistic regression.

**Definitions**

- **Weight**: a number that sets how much one input counts towards a neuron's total.
- **Bias**: a number added to a neuron's total that sets how easily it fires.
- **Activation function**: the function applied to a neuron's total, such as step, sigmoid or ReLU.
- **Perceptron**: a single neuron with a step activation.
- **Hidden layer**: a layer of neurons between the inputs and the output.
- **Multilayer perceptron (MLP)**: a feedforward network with one or more hidden layers.
- **Depth and width**: the number of layers, and the number of neurons in a layer.
- **Forward pass**: running inputs through the network, layer by layer, to get an output.
- **Softmax**: turns a list of scores into probabilities that add up to 1.

**Practice questions**

1. A perceptron has weights \(w_1 = 2\), \(w_2 = -1\), bias \(b = -1\) and a step activation. What does it output for \(x = (1, 0)\) and for \(x = (1, 1)\)?

    ??? note "Answer"
        For (1, 0): \(z = 2 - 0 - 1 = 1\), which is at least 0, so it outputs 1. For (1, 1): \(z = 2 - 1 - 1 = 0\), which is also at least 0, so it outputs 1 too.

2. A network has 31 inputs, a hidden layer of 64 neurons, a second hidden layer of 32 and one output neuron. Every neuron has a bias. How many weights and biases does it have in total?

    ??? note "Answer"
        Inputs to first hidden layer: \(31 \times 64 + 64 = 2048\). First to second: \(64 \times 32 + 32 = 2080\). Second to output: \(32 + 1 = 33\). Total: 4,161 numbers for training to set.

3. Take the corridor-light network from this lesson and remove both ReLUs, so \(h_1 = x_1 - x_2\) and \(h_2 = x_2 - x_1\). What does it output for each of the four switch settings?

    ??? note "Answer"
        The output is \(h_1 + h_2 = (x_1 - x_2) + (x_2 - x_1) = 0\) for every setting, so the light never comes on. Without ReLU, the two hidden neurons cancel out. With it, the negative one is turned into 0 and only the positive one counts.

## Further reading

- [Neural Networks and Deep Learning, chapter 1](http://neuralnetworksanddeeplearning.com/chap1.html), Michael Nielsen's free online book, which starts from perceptrons and sigmoid neurons
- [Multilayer perceptrons](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html), from the free textbook Dive into Deep Learning
- [But what is a neural network?](https://www.youtube.com/watch?v=aircAruvnKk), a 3Blue1Brown video that draws the layers out
- [TensorFlow Playground](https://playground.tensorflow.org/), where you can train a small network in your browser and watch the hidden neurons draw their lines
