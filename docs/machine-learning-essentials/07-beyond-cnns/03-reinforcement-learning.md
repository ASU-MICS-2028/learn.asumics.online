---
title: Reinforcement learning
course: machine-learning-essentials
topic: beyond-cnns
order: 3
video: {type: animation, youtube: null}
sources:
  - School/Machine Learning Essentials/lectures/01_Introduction to Machine Learning.pptx (slides 24 to 26)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 13.md (75:36 to 76:11)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 14.md (63:13, RL announced for the next week)
  - School/lessons/ml-taught.md (Reinforcement learning row, marked LIGHT)
  - Sutton and Barto 2018, Reinforcement Learning, An Introduction, 2nd edition (chapters 1, 2, 3 and 6), incompleteideas.net
  - github.com/ASU-MICS-2028/mle-group-1-capstone knowledge/types-of-supervision.md (line 16), knowledge/reinforcement-learning.md
  - github.com/ASU-MICS-2028/mle-group-2-capstone README (lines 6, 43, 73, 75)
---

# Reinforcement learning

## What you'll learn

How a program learns from rewards when nobody gives it the right answers, and why it has to balance trying new things against sticking with what works. You'll also see Q-learning find a route through a tiny grid, and when reinforcement learning is more than you need.

## Before you start

Read [What is machine learning?](../01-foundations/01-what-is-machine-learning.md) for the main kinds of learning. A little Python helps for the code.

## A seller with no answer key

Ama sells kelewele in the evenings, at Circle, Madina or Kaneshie, one spot a night. Every spot has good and bad nights, and nobody can tell her which is best. She has to go, sell, count the money, and decide where to go tomorrow.

Supervised learning needs labelled examples, inputs paired with the right answer. Ama only has the money from the spots she chose. If she always goes to Circle, she never finds out what Madina would have paid.

How should she choose, night after night, so that she earns the most over 300 nights? That's the question reinforcement learning answers.

## The words

In **reinforcement learning** (RL), nobody tells the agent which move was right. It only finds out how much reward each move brought, and it has to work out from that what to do next time.

The parts have names:

- The **agent** is the one deciding: Ama, or a program.
- The **environment** is everything the agent acts on: the city, the customers, the weather.
- The **state** is what the agent can see right now, like which square of a board it's on.
- An **action** is a choice the agent can make: go to Madina.
- The **reward** is the number that comes back after each action: the night's profit, or a penalty.
- The **policy** is the agent's rule for picking an action in each state. Learning means improving it.

```mermaid
flowchart LR
    A[Agent] -->|action| E[Environment]
    E -->|reward| A
    E -->|new state| A
```

The agent wants the biggest total reward over many steps, so it will sometimes take a small loss now (the long way round a pothole) for more later.

## Exploring or exploiting

Ama's problem, the same few options every round, is called a **multi-armed bandit**, after slot machines ("one-armed bandits") that each pay out at a different hidden rate. Every night she is pulled two ways:

- **Exploit**: go to the spot that has paid best so far.
- **Explore**: try another spot, in case her early nights there were just unlucky.

Pure exploiting has a trap. If her first night at Madina is slow (rain, a funeral nearby), she never goes back and never learns it's her best spot. Pure exploring wastes nights at spots she knows are poor.

A simple middle way is **epsilon-greedy**. Pick a small number \(\varepsilon\) (the Greek letter epsilon), like 0.1. Each night, with chance \(\varepsilon\) pick a spot at random, and otherwise pick the best one so far.

In the code, the true average profits (GH₵ 60 at Circle, 80 at Madina, 70 at Kaneshie) are hidden from Ama, and each night wobbles around them by about GH₵ 25. Her guess for a spot is the average of her nights there. We play 300 nights, then repeat that 500 times with different luck and average.

```python
import numpy as np

true_profit = [60, 80, 70]   # average profit per night (GH₵), hidden from the seller
spots = ["Circle", "Madina", "Kaneshie"]

def run(epsilon, nights=300, seed=0):
    rng = np.random.default_rng(seed)
    estimate = [0.0, 0.0, 0.0]   # the seller's guess for each spot
    visits = [0, 0, 0]
    total = 0.0
    for night in range(nights):
        if night < 3:
            spot = night                       # try each spot once
        elif rng.random() < epsilon:
            spot = int(rng.integers(3))        # explore: pick any spot
        else:
            spot = int(np.argmax(estimate))    # exploit: pick the best so far
        profit = rng.normal(true_profit[spot], 25)
        visits[spot] += 1
        estimate[spot] += (profit - estimate[spot]) / visits[spot]  # running average
        total += profit
    return total / nights, visits

for epsilon in [0.0, 0.1, 0.5]:
    results = [run(epsilon, seed=s) for s in range(500)]
    avg = np.mean([r[0] for r in results])
    best_share = np.mean([r[1][1] / 300 for r in results])
    print(f"epsilon={epsilon}: GH₵ {avg:.1f} a night, Madina on {best_share:.0%} of nights")

# epsilon=0.0: GH₵ 76.5 a night, Madina on 70% of nights
# epsilon=0.1: GH₵ 77.6 a night, Madina on 80% of nights
# epsilon=0.5: GH₵ 74.6 a night, Madina on 63% of nights
```

The best possible is GH₵ 80 a night. Never exploring gets stuck at the wrong spot in a fair share of runs, after one bad first night at Madina. Exploring half the time wastes nights at Circle long after she knows it's the worst. A little exploring does best.

## Adding states: a robot in a tiny grid

In a bandit, today's choice doesn't change tomorrow's situation. In most RL problems it does: where you go now decides where you can go next.

Take a delivery robot on a grid of six squares, two rows of three:

| | Column 1 | Column 2 | Column 3 |
|---|---|---|---|
| **Top row** | 0 (start) | 1 | 2 |
| **Bottom row** | 3 | 4 (pothole) | 5 (goal) |

The robot starts on square 0 and can move up, down, left or right. Every ordinary step has a reward of −1, so it should hurry. The goal earns +10 and the pothole −10, and either ends the trip. The robot doesn't know the safe route (right, right, down) yet.

### Value: how good is a move?

The robot needs a score for each move that counts what comes after it too. This is called an **action value**, or Q-value. In Q-learning the score for action \(a\) in state \(s\) is written \(Q(s, a)\): "the total reward I expect if I do this now and play well from then on".

Later rewards count a bit less. Each step further away is multiplied by \(\gamma\) (gamma), here 0.9, so a reward of 10 one step later is worth \(0.9 \times 10 = 9\) now.

### The Q-learning update

The robot keeps a table of Q-scores, one per square and move, all starting at 0. After each step it nudges one:

$$Q(s, a) \leftarrow Q(s, a) + \alpha \big( r + \gamma \max_{a'} Q(s', a') - Q(s, a) \big)$$

You were in state \(s\), took action \(a\), got reward \(r\) and landed in \(s'\). The highest score in square \(s'\) is \(\max_{a'} Q(s', a')\), so \(r + \gamma \max_{a'} Q(s', a')\) is a fresh guess at what the move was worth. You move the old score part of the way towards it, by the learning rate \(\alpha\) (alpha), here 0.5. On the goal or the pothole there is no "after", so that max counts as 0.

### Working it by hand

Use \(\alpha = 0.5\) and \(\gamma = 0.9\), with every score starting at 0.

Suppose on its first trip the robot wanders to square 1 and moves right, to square 2. Reward −1, and every score in square 2 is still 0:

$$Q(1, \text{right}) = 0 + 0.5 \times (-1 + 0.9 \times 0 - 0) = -0.5$$

From square 2 it moves down onto the goal. Reward +10, and the trip ends:

$$Q(2, \text{down}) = 0 + 0.5 \times (10 + 0 - 0) = 5$$

Suppose on the next trip it reaches square 1 again and moves right again. This time square 2 has a score of 5 in it:

$$Q(1, \text{right}) = -0.5 + 0.5 \times (-1 + 0.9 \times 5 - (-0.5)) = -0.5 + 0.5 \times 4 = 1.5$$

The goal's reward is flowing backwards, one square at a time.

### Running it

The robot picks moves by epsilon-greedy (\(\varepsilon = 0.2\)). After 500 trips we print, for each square it can stand on, its best move and the four scores (up, down, left, right).

```python
import numpy as np

# A 2-by-3 grid. Squares are numbered 0 to 5:
#   0 (start)  1               2
#   3          4 (pothole, -10) 5 (goal, +10)
moves = {"up": -3, "down": 3, "left": -1, "right": 1}
actions = list(moves)
goal, pothole = 5, 4

def step(square, action):
    row, col = divmod(square, 3)
    if (action == "up" and row == 0) or (action == "down" and row == 1) \
       or (action == "left" and col == 0) or (action == "right" and col == 2):
        new = square                      # bumped into the edge, stay put
    else:
        new = square + moves[action]
    if new == goal:
        return new, 10, True
    if new == pothole:
        return new, -10, True
    return new, -1, False                 # every ordinary step costs 1

rng = np.random.default_rng(1)
Q = np.zeros((6, 4))                      # one score per square and action
alpha, gamma, epsilon = 0.5, 0.9, 0.2

for episode in range(500):
    square, done = 0, False
    while not done:
        if rng.random() < epsilon:
            a = int(rng.integers(4))
        else:
            a = int(np.argmax(Q[square]))
        new, reward, done = step(square, actions[a])
        best_next = 0 if done else Q[new].max()
        Q[square, a] += alpha * (reward + gamma * best_next - Q[square, a])
        square = new

for square in [0, 1, 2, 3]:
    best = actions[int(np.argmax(Q[square]))]
    scores = [round(float(q), 1) for q in Q[square]]
    print(square, best, scores)

# 0 right [4.6, 3.1, 4.6, 6.2]
# 1 right [6.2, -10.0, 4.6, 8.0]
# 2 down [8.0, 10.0, 6.2, 8.0]
# 3 up [4.6, -2.0, -1.9, -7.5]
```

From the start the best moves are right, right, down: the safe route. The scores have settled where the update says they should: down from square 2 is worth 10, right from square 1 is \(-1 + 0.9 \times 10 = 8\), and right from square 0 is \(-1 + 0.9 \times 8 = 6.2\).

Right from square 3, into the pothole, scores −7.5, not −10: each try moves it halfway, so the robot fell in from there only twice. Its choices are already correct even though not every score has settled.

## From tables to neural networks

Oware or a robot arm has far more states than a table could hold. In one common approach, a neural network takes in the state and outputs a score for each action. This is **deep reinforcement learning**, and the [neural network lessons](../06-neural-networks/01-perceptron-to-mlp.md) cover how such a network learns.

## Where it's used, and where it's overkill

RL suits problems where:

- the agent makes a run of decisions, and early ones change what's possible later
- you can say what a good outcome is (a reward) but not what the right move is at each step
- the agent can try things millions of times, usually in a simulator, without real harm

Games fit all three, which is why they're where RL became famous. AlphaGo learned first from human games, then got stronger by playing itself, and in 2016 beat one of the world's best Go players. RL is also used to control robots and to train chatbots: people compare answers, a second model learns to predict which they prefer, and its score acts as the reward.

It's overkill much more often than it's needed:

- If you have past examples with the right answers, use supervised learning. Predicting whether a loan defaults is a labelled problem, not an RL one.
- If your choice doesn't change what happens next, you have at most a bandit. One farmer selling her maize doesn't move the market price, so past prices give you labelled data: a forecast plus a sensible rule does the job.
- If exploring is dangerous or slow, be careful. You can't let a program try random doses on patients, and one reward a month takes years to learn from.

## In the course

Reinforcement learning got a short introduction in Machine Learning Essentials. The first lecture's slides set it beside supervised and unsupervised learning and showed the state, action and reward loop. It came up once more when a student asked whether dropout was related to it (it isn't). A short RL session was announced for the following week, but our notes have no record of it. Most of this lesson comes from Sutton and Barto's free textbook rather than our lectures.

No group used RL in its project. Group 1's study notes in [its capstone repo](https://github.com/ASU-MICS-2028/mle-group-1-capstone) give RL a short definition from the intro slides and record that it was mentioned only in passing.

Group 2's sell-or-hold advice for maize, local rice and yam is the kind of problem from the overkill list above: they used a price forecast and a threshold set by the cost of a wrong call, with no RL. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)

## Revision

**Key points**

- RL learns from rewards for actions, not from labelled answers.
- The agent must balance exploring (trying other options) with exploiting (using the best so far). Epsilon-greedy is a simple way to do both.
- Q-learning keeps a score for every state and action, and nudges each score towards "reward now plus the discounted best score from the next state".
- Use supervised learning when you have labels. RL is for runs of decisions where you can afford lots of trial and error.

**Definitions**

- **Agent**: the one making decisions, inside an **environment** that hands back rewards and new states.
- **State**: what the agent can see right now. An **action** is a choice it can make.
- **Reward**: the number that comes back after an action; negative for a penalty.
- **Policy**: the agent's rule for which action to take in each state.
- **Multi-armed bandit**: an RL problem with the same few options every round and no states.
- **Epsilon-greedy**: choose at random with chance \(\varepsilon\), otherwise choose the best option so far.
- **Q-value**: \(Q(s, a)\), the total discounted reward expected from taking action \(a\) in state \(s\) and playing well afterwards.
- **Discount factor** (\(\gamma\)): what a reward one step later is worth compared with one now.

**Practice questions**

1. Which of these are RL problems? (a) Predicting tomorrow's PM2.5 level from past readings. (b) A program learning to play draughts by playing against itself. (c) Choosing which of four adverts to show on a website, learning from clicks as you go.

    ??? note "Answer"
        (a) is supervised learning: past readings give the true answer for each day. (b) is RL: each move changes the board, and only winning or losing gives a reward. (c) is a multi-armed bandit: you only see clicks for the advert you showed, so you must explore, but one choice doesn't change the next visitor's situation.

2. Ama has spent 5 nights at Kaneshie with profits of GH₵ 50, 90, 70, 60 and 80. With \(\varepsilon = 0.1\), and her guesses for Circle and Madina at 62 and 68, what is her guess for Kaneshie, and what does she do on most nights?

    ??? note "Answer"
        Her guess for Kaneshie is the average, \((50 + 90 + 70 + 60 + 80) / 5 = 70\). That's the highest of the three, so on 9 nights in 10 she exploits and goes to Kaneshie. On the tenth she picks at random, which can still land on Kaneshie.

3. In the grid, the robot is on square 0. Its score for moving right is 2, and the best score on square 1 is 6. It moves right (reward −1). With \(\alpha = 0.5\) and \(\gamma = 0.9\), what is the new \(Q(0, \text{right})\)?

    ??? note "Answer"
        The fresh estimate is \(-1 + 0.9 \times 6 = 4.4\). The new score is \(2 + 0.5 \times (4.4 - 2) = 2 + 1.2 = 3.2\).

## Further reading

- [Reinforcement Learning: An Introduction](http://incompleteideas.net/book/the-book-2nd.html), Sutton and Barto, free online. Chapter 2 covers bandits, chapter 6 Q-learning.
- [Dive into Deep Learning: reinforcement learning](https://d2l.ai/chapter_reinforcement-learning/index.html), a free textbook chapter with code
- [Spinning Up: key concepts in RL](https://spinningup.openai.com/en/latest/spinningup/rl_intro.html), a short free introduction to the words and maths
- [Hugging Face deep RL course](https://huggingface.co/learn/deep-rl-course/unit0/introduction), a free hands-on course
