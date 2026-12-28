---
title: Recurrent neural networks
course: machine-learning-essentials
topic: beyond-cnns
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 10.md (37:28 to 38:47)
  - School/Machine Learning Essentials/lectures/Introduction to Neural Networks.pptx (slide 25)
  - Dive into Deep Learning (d2l.ai), chapter 8 (8.5 backpropagation through time) and section 12.1 (gated recurrent networks)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (report/paper/sections/05_methods.md, 06_results.md, report/draft/C_methods_results.md 5.10, report/draft/GridWatch_V2_Experiments_Team_Handover_Report.pdf)
  - github.com/ASU-MICS-2028/mle-group-2-capstone (docs/model_selection.md section 3)
---

# Recurrent neural networks

## What you'll learn

Why the order of things in a sequence matters, how a recurrent network carries a memory from one step to the next, how it learns, why it forgets things from long ago, and how the LSTM and GRU fix that with gates.

## Before you start

You should know what a neuron, a weight and an activation function are, from [From the perceptron to neural networks](../06-neural-networks/01-perceptron-to-mlp.md). You should also know how a network learns by passing blame backwards, from [Backpropagation](../06-neural-networks/02-backpropagation.md), including its last part on vanishing gradients.

The course gave recurrent networks about a minute in one lecture and one slide: what they're for, and that they loop back to remember. This lesson fills in the rest from the free textbook [Dive into Deep Learning](https://d2l.ai/).

## Two weeks with the same number of power cuts

Akua runs a cold store in Kumasi. Each evening she writes down whether the power went off that day: 1 for a cut, 0 for none. She wants a model that warns her when tomorrow looks risky, so she can run the generator early.

Here are two different weeks:

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| Week A | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| Week B | 0 | 0 | 0 | 0 | 1 | 1 | 1 |

Both weeks had three cuts. If you feed a model "number of cuts this week", it sees 3 both times and gives the same answer. But week B ends with three cuts in a row, and week A ended calm. Most people would worry more after week B.

The difference is in the order. Words work the same way: "the dog bit Kwame" and "Kwame bit the dog" use the same words and mean very different things.

So how does a network keep track of order, and how much of the past can it remember?

You could give a plain network the last seven days as seven inputs. That works for a week, but the window is fixed (a sentence can be 3 words or 30), each day has its own weights (so a pattern learnt on Monday to Wednesday has to be learnt again for Thursday to Saturday), and anything older than the window is invisible.

A **sequence** is data where order carries meaning: daily readings or the words in a sentence. We want something that reads a sequence one step at a time, uses the same weights at every step, and keeps a running memory.

## The idea: a memory carried from step to step

A **recurrent neural network** (RNN) reads one item at a time. Alongside each item, it takes in its own output from the step before. That output is called the **hidden state**, and you can think of it as the network's notes so far.

At each step it does one small sum:

$$h_t = \tanh(w_x \, x_t + w_h \, h_{t-1} + b)$$

In words: take today's input \(x_t\), times a weight. Add yesterday's memory \(h_{t-1}\), times another weight. Add a bias. Squash the total with tanh (an activation function that keeps the answer between -1 and 1). The result \(h_t\) is today's memory, and it gets passed to tomorrow.

It helps to draw the loop "unrolled", one copy of the step per day:

```mermaid
flowchart LR
    H0["h0 = 0"] --> S1["step"]
    X1["day 1: x1"] --> S1
    S1 -->|h1| S2["step"]
    X2["day 2: x2"] --> S2
    S2 -->|h2| S3["step"]
    X3["day 3: x3"] --> S3
    S3 -->|h3| Y["output layer:<br/>risk for tomorrow"]
```

At the end, the last hidden state goes into an ordinary output layer, like a sigmoid for a yes/no answer.

## Working it by hand

Let's run a tiny RNN over three days, with weights we pick ourselves (a trained network would learn them):

- \(w_x = 1.0\), how much today's input counts
- \(w_h = 0.5\), how much yesterday's memory counts
- \(b = 0\)

The memory starts empty: \(h_0 = 0\).

### Sequence A: a cut on day 1, then quiet (1, 0, 0)

Day 1: \(h_1 = \tanh(1.0 \times 1 + 0.5 \times 0) = \tanh(1) = 0.7616\)

Day 2: \(h_2 = \tanh(1.0 \times 0 + 0.5 \times 0.7616) = \tanh(0.3808) = 0.3634\)

Day 3: \(h_3 = \tanh(1.0 \times 0 + 0.5 \times 0.3634) = \tanh(0.1817) = 0.1797\)

Each quiet day lets the memory fade.

### Sequence B: quiet, then a cut on day 3 (0, 0, 1)

Days 1 and 2 have no input and no memory, so \(h_1 = h_2 = 0\).

Day 3: \(h_3 = \tanh(1.0 \times 1 + 0.5 \times 0) = 0.7616\)

Both sequences had one cut, but the final memory is 0.1797 for A and 0.7616 for B.

Here's the same thing in code, with a third sequence where the power went off every day:

```python
import numpy as np

w_x, w_h, b = 1.0, 0.5, 0.0   # the same three numbers are used at every step

def run(xs):
    h = 0.0                    # memory starts empty
    states = []
    for x in xs:
        h = np.tanh(w_x * x + w_h * h + b)
        states.append(round(float(h), 4))
    return states

print("A, cut on day 1:", run([1, 0, 0]))
print("B, cut on day 3:", run([0, 0, 1]))
print("C, cut each day:", run([1, 1, 1]))

# A, cut on day 1: [0.7616, 0.3634, 0.1797]
# B, cut on day 3: [0.0, 0.0, 0.7616]
# C, cut each day: [0.7616, 0.8811, 0.8938]
```

In sequence C the memory climbs and settles near 0.89. Tanh stops it going past 1, however many cuts pile up.

## How an RNN learns: backpropagation through time

Unroll the loop, one copy of the step per day, and the RNN looks like an ordinary deep network with one layer per day.

This is called **backpropagation through time**. The difference is that the "layers" share the same weights, so the slope for \(w_h\) adds up its blame from every step. And the chain is as long as the sequence: thirty days of data means thirty steps back.

To get blame from the last memory \(h_3\) back to an early one, the chain rule multiplies one factor per step. Each factor is \(w_h\) times the slope of tanh at that step. Tanh's slope is \(1 - h^2\), so for sequence A:

$$\frac{\partial h_3}{\partial h_1} = \underbrace{0.5 \times (1 - 0.1797^2)}_{\text{step 3}} \times \underbrace{0.5 \times (1 - 0.3634^2)}_{\text{step 2}} = 0.5 \times 0.9677 \times 0.5 \times 0.8679 \approx 0.21$$

So a small change in the day 1 memory moves the day 3 memory by about a fifth as much. That's after only two steps.

## Why RNNs forget: vanishing gradients

Now stretch the sequence. One cut on day 1, then quiet days. How much does the last memory still depend on day 1?

```python
import numpy as np

def slope_back(w_h, steps):
    # one power cut on day 1, then quiet days
    xs = [1] + [0] * (steps - 1)
    h, hs = 0.0, []
    for x in xs:
        h = np.tanh(1.0 * x + w_h * h)
        hs.append(h)
    # chain rule from the last memory back to day 1:
    # each step multiplies by w_h times the slope of tanh, 1 - h**2
    g = 1.0
    for h in hs[1:]:
        g *= w_h * (1 - h**2)
    return g

for steps in [3, 10, 30, 100]:
    print(steps, "steps:", f"{slope_back(0.5, steps):.2g}", f"{slope_back(0.9, steps):.2g}")

# 3 steps: 0.21 0.4
# 10 steps: 0.0016 0.1
# 30 steps: 1.5e-09 0.011
# 100 steps: 1.3e-30 6.6e-06
```

The first column uses \(w_h = 0.5\), the second \(w_h = 0.9\). With 0.5, after 30 steps the slope is about 1.5 in a billion. With 0.9 it lasts longer, but after 100 steps it's down to about 7 in a million.

This is the **vanishing gradient** problem from the backpropagation lesson, and in an RNN it's worse: a year of daily data is 365 steps, each multiplying by a number below 1. So when the network gets an answer wrong, it gets almost no signal about inputs from long ago. It can't learn that a cut a month back matters, even when it does matter. A plain RNN ends up remembering only a handful of steps.

If each factor is above 1, the product grows instead (\(1.5^{30}\) is about 190,000), and training jumps about wildly: an **exploding gradient**. The fix is to cap the slopes at a set size before each update, called gradient clipping.

## The fix: gates

The trouble is that the memory gets rewritten at every step, and every rewrite multiplies the blame by a small number. A fix would let the network leave its memory alone when it wants to.

A **gate** is a small layer with a sigmoid at the end, so it gives a number between 0 and 1. Multiply something by a gate and you decide how much of it gets through: 0 blocks it, 1 lets it all through. Gates have their own weights and learn from the data when to open and close.

### The LSTM

The **LSTM** (long short-term memory) adds a second memory track, called the cell state, which runs alongside the hidden state. Three gates control it:

- The forget gate decides how much of the old cell memory to keep.
- The input gate decides how much of today's new information to write in.
- The output gate decides how much of the cell memory to show as the hidden state for this step.

The cell memory is updated by keeping some of the old and adding some of the new:

$$c_t = f_t \times c_{t-1} + i_t \times \tilde{c}_t$$

Here \(f_t\) is the forget gate, \(i_t\) is the input gate and \(\tilde{c}_t\) is the new information proposed today. There's no squashing and no weight multiplied in on the direct path from \(c_{t-1}\) to \(c_t\), only the forget gate.

So if the forget gate stays near 1, the memory passes along almost untouched, and blame flowing back along it barely shrinks. A gate that keeps 99% each step still passes back \(0.99^{100} \approx 0.37\) of the signal after 100 steps. A plain RNN that halves it each step passes back \(0.5^{100}\), which is effectively nothing.

### The GRU

The **GRU** (gated recurrent unit) is a simpler version from 2014. It has no separate cell state and only two gates:

- The update gate \(z_t\) decides how much of the old memory to keep.
- The reset gate decides how much of the old memory to use when working out that new one.

The update is a blend:

$$h_t = z_t \times h_{t-1} + (1 - z_t) \times \tilde{h}_t$$

When \(z_t\) is near 1 the old memory is kept; near 0 it's replaced with the new candidate \(\tilde{h}_t\). Same trick as the LSTM: a path where memory can pass through unchanged.

A GRU has fewer weights than an LSTM, and on many problems the two do about as well, so people often try both.

## When to use one, and when not to

For text, transformers have mostly taken over from RNNs. They're the [next lesson](02-transformers-and-attention.md).

For a stream of readings like Akua's, try something simpler first. If you can turn the past into a few columns ("cut yesterday", "cuts in the last 3 days", "days since the last cut"), a logistic regression or a tree model often does as well and is easier to explain.

## In the course

The capstones were prediction problems on Ghanaian data that came in daily or monthly sequences, so sequence models were an option.

- Group 4 ranked which areas of Accra's grid to inspect each morning for outages. They trained a GRU and an LSTM, each reading the last three days of features for a site, three times from different random starts. Neither clearly beat a plain neural network that saw only the latest day, and the sequence models had to skip site-days without unbroken history: they kept 99% of rows at well-covered sites but 79% at poorly covered ones. The group stayed with simpler models. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)
- Group 2 forecast monthly crop prices and ruled out LSTMs and transformers. With 124 to 209 monthly points per series and up to 37% of months missing, they judged a deep sequence model would overfit. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)

## Revision

**Key points**

- Counting or averaging a sequence throws its order away.
- An RNN uses the same weights at every step, so it handles sequences of any length.
- Blame shrinks at every step on the way back, so a plain RNN can't learn from inputs far in the past. Exploding gradients are fixed by clipping.
- LSTMs and GRUs use gates to let memory pass through unchanged, so they remember much further back.
- With little data, or gaps in the history, simpler models with a few hand-made "past" columns often do as well.

**Definitions**

- **Sequence**: data where the order of the items carries meaning.
- **Recurrent neural network (RNN)**: a network that reads a sequence one step at a time, passing a memory from each step to the next.
- **Hidden state**: the memory an RNN carries forward, updated at every step.
- **Backpropagation through time**: training an RNN by unrolling it into one copy per step and backpropagating through the whole chain.
- **Exploding gradient**: when the blame grows so much on its way back that training becomes unstable.
- **Gate**: a sigmoid layer that gives a number from 0 to 1, used to decide how much of something passes through.
- **LSTM**: an RNN with a separate cell memory and forget, input and output gates.
- **GRU**: a simpler gated RNN with update and reset gates and no separate cell memory.

**Practice questions**

1. Use the same tiny RNN as the lesson (\(w_x = 1.0\), \(w_h = 0.5\), \(b = 0\), \(h_0 = 0\)) on the sequence (0, 1, 0). Work out \(h_1\), \(h_2\) and \(h_3\). You'll need \(\tanh(1) = 0.7616\) and \(\tanh(0.3808) = 0.3634\).

    ??? note "Answer"
        \(h_1 = \tanh(0) = 0\). \(h_2 = \tanh(1.0 \times 1 + 0.5 \times 0) = \tanh(1) = 0.7616\). \(h_3 = \tanh(0 + 0.5 \times 0.7616) = \tanh(0.3808) = 0.3634\). It ends between sequence A (0.1797, cut two days earlier) and sequence B (0.7616, cut on the last day), which fits: this cut was one day before the end.

2. A plain RNN multiplies the blame by about 0.8 at each step on the way back. Roughly how much of the signal reaches an input 20 steps back? What would an LSTM with its forget gate at 0.98 pass back over the same 20 steps?

    ??? note "Answer"
        Plain RNN: \(0.8^{20} \approx 0.012\), about 1%. LSTM cell path: \(0.98^{20} \approx 0.67\), about two thirds. The gated path keeps most of the signal, so the LSTM can still learn that the input 20 steps back mattered.

3. A shop owner has 18 months of daily sales, with about a quarter of the days missing because the book got wet. She asks whether she should use an LSTM to predict tomorrow's sales. What would you tell her?

    ??? note "Answer"
        Start simpler. About 540 days with a quarter missing is little data for an LSTM, and the gaps break up the unbroken history it needs. Make a few columns from the past (yesterday's sales, the average of the last 7 recorded days, the day of the week) and try a linear or tree model first.

## Further reading

- [Dive into Deep Learning, chapter 8: Sequence models](https://d2l.ai/chapter_recurrent-neural-networks/index.html), a free open textbook with code; section 8.5 covers backpropagation through time
- [Dive into Deep Learning, section 12.1: Gated recurrent networks](https://d2l.ai/chapter_recurrent-modern/lstm.html), for the LSTM and GRU step by step
- [Understanding LSTM Networks](https://colah.github.io/posts/2015-08-Understanding-LSTMs/), Christopher Olah's blog post, with clear diagrams of each gate
