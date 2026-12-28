---
title: "What machine learning is"
course: machine-learning-essentials
topic: foundations
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 1.md (18:26)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 5.md (00:52 to 30:59)
  - School/Machine Learning Essentials/lectures/01_Introduction to Machine Learning.pptx (slides 7 to 9 and 20 to 27)
  - KB/ashesi/notes/Machine Learning Essentials/Terms/ (Machine Learning, Types of Machine Learning)
  - github.com/ASU-MICS-2028/mle-group-1-capstone README and knowledge/capstone-scope-rules.md
  - github.com/ASU-MICS-2028/mle-group-2-capstone README
  - github.com/ASU-MICS-2028/mle-group-3-capstone README
  - github.com/ASU-MICS-2028/mle-group-4-capstone README
  - github.com/ASU-MICS-2028/mle-group-1-prosit-1, mle-group-2-prosit-1, mle-group-3-prosit-1 READMEs
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2, mle-group-2-prosit-2, mle-group-3-prosit-2 READMEs
---

# What machine learning is

## What you'll learn

What people mean by machine learning, and the handful of words every later lesson uses: features, labels, model, loss, regression and classification. You'll also meet the main kinds of learning, briefly, so you know where each later lesson fits.

## Before you start

Nothing. This is a good place to start.

## A rule you can't write

Say you run a mobile money shop and you want to warn your customers about scam text messages. You start writing rules. If the message says "you have won", flag it. If it asks for your PIN, flag it.

It works for a week. Then the scammers write "Congratulations, your number was selected" instead, and your rule misses it. You add another rule, and another. A real message from a cousin saying "I won the match, send me your number" gets flagged. After a month you have 60 rules, half of them fighting each other.

Now try something different. Collect 5,000 old messages, and next to each one write whether it turned out to be a scam. Hand that pile to a computer and let it work out what scam messages have in common.

That second way is **machine learning**: instead of writing the rule by hand, you give the computer examples and it learns the rule from them. When a new message arrives, it uses what it learnt to make a guess. In class we called it learning by example.

## When it's worth it

The scam filter suits machine learning because nobody can write the rule down, there are thousands of old messages to learn from, and the scammers keep changing their wording, so the model can be retrained on new messages while hand-written rules go stale. Counting a customer's change is the opposite: a simple rule already gets it exactly right, and if you'd only kept 20 old messages, or marked half of them wrongly, the computer would learn those mistakes too.

## Examples, features and labels

Let's use a smaller problem with numbers in it. You want to guess a trotro fare from how far the trip is. You ask around and write down six trips. These numbers are made up for this lesson:

| Distance (km) | Fare (GH₵) |
|---|---|
| 2 | 4.00 |
| 4 | 5.00 |
| 5 | 6.00 |
| 7 | 7.00 |
| 9 | 8.50 |
| 12 | 10.00 |

Each row is one **example**: one trip. The columns you use to make the guess are the **features**. Here there's only one, the distance, but a real table could have more: the time of day, the route, whether it's raining. The column you want to guess is the **label** (also called the target). Here it's the fare.

In the scam problem, each message is an example, things like the words in it and who sent it are features, and "scam" or "not scam" is the label.

Two things about the table matter a lot. How many examples it has, and how different they are from each other. If every trip you wrote down was between 4 and 5 km, the computer would have no idea what a 12 km trip costs.

## The model is just numbers

Look at the table and you might guess the fare goes up by a bit over half a cedi for each kilometre, starting from about GH₵3. Written as a formula:

$$\text{fare} = w \times \text{distance} + b$$

Here \(w\) is how much each kilometre adds and \(b\) is the starting amount. This is the equation of a straight line, the same \(y = mx + c\) from school maths.

That formula with actual numbers in it is the **model**. The shape (a straight line) is something you choose. The numbers \(w\) and \(b\) are what the computer learns. They're called **parameters**. A big model, like the ones that read photos, has millions of parameters instead of two, but it's the same idea: a set of numbers that turns features into a guess.

**Training** means searching for the parameters that make the best guesses on your examples.

## A loss says how wrong it is

To search for the best numbers, the computer needs a way to score a set of numbers. The score it uses is a **loss**: a number that says how wrong the guesses are. Lower is better, and zero means every guess was perfect.

Try a bad guess first: 1 cedi per kilometre and nothing to start, so \(w = 1\) and \(b = 0\). Then a 2 km trip is guessed at GH₵2 when it really cost GH₵4. Do that for all six trips and look at the misses:

| Distance | Real fare | Guess | Miss | Miss squared |
|---|---|---|---|---|
| 2 | 4.00 | 2 | 2.0 | 4.00 |
| 4 | 5.00 | 4 | 1.0 | 1.00 |
| 5 | 6.00 | 5 | 1.0 | 1.00 |
| 7 | 7.00 | 7 | 0.0 | 0.00 |
| 9 | 8.50 | 9 | -0.5 | 0.25 |
| 12 | 10.00 | 12 | -2.0 | 4.00 |

Squaring each miss makes every miss positive and punishes big misses more than small ones. The average of the squared misses is called the **mean squared error** (MSE):

$$\text{MSE} = \frac{4 + 1 + 1 + 0 + 0.25 + 4}{6} = \frac{10.25}{6} \approx 1.71$$

Training tries other values of \(w\) and \(b\), keeps the changes that lower the loss, and stops when it can't get any lower.

```mermaid
flowchart LR
    E["Examples<br/>(features and labels)"] --> M["Model with<br/>its current numbers"]
    M --> G["Guesses"]
    G --> L["Loss: how wrong<br/>were the guesses?"]
    L -->|"adjust the numbers"| M
```

Here's the same thing in Python. The library works out the best numbers for us.

```python
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

distance = np.array([[2], [4], [5], [7], [9], [12]])   # feature: km
fare = np.array([4.0, 5.0, 6.0, 7.0, 8.5, 10.0])        # label: cedis

# A guess made by hand: 1 cedi per km, nothing to start
print(round(mean_squared_error(fare, distance.ravel()), 2))   # 1.71

model = LinearRegression().fit(distance, fare)
print(round(model.coef_[0], 2), round(model.intercept_, 2))  # 0.61 2.76
print(round(mean_squared_error(fare, model.predict(distance)), 3))  # 0.024
print(round(model.predict([[6]])[0], 2))                     # 6.44
print(round(mean_absolute_error(fare, model.predict(distance)), 2))  # 0.13
```

The model learnt \(w = 0.61\) and \(b = 2.76\): about 61 pesewas a kilometre on top of GH₵2.76. Its loss on the six trips is 0.024, against 1.71 for our hand guess. Ask it about a 6 km trip, which isn't in the table, and it says about GH₵6.44.

One catch. The MSE is in "squared cedis", which means nothing to a trotro driver. So people often train with one score and report another that's in the same units as the label, like the average miss in cedis. For our fitted model that's about GH₵0.13, so it's off by about 13 pesewas a trip on average (the last line of the code). The two scores should move together: when one goes down, so should the other.

## Regression or classification

The fare is a number that can land anywhere on a scale: GH₵6.44, GH₵7.10, GH₵9.95. Guessing a number like that is called **regression**. How much money a mobile money agent will send next week, or how many kilograms of cocoa a farm will harvest, are regression problems too.

The scam filter is different. There are only two possible answers, scam or not scam. Picking from a fixed set of answers is called **classification**. The set can have more than two answers: a photo of a cassava leaf could be healthy, have mosaic disease or have brown streak.

Often the same problem can go either way, depending on the label you choose. Guessing a trip's fare in cedis is regression. Guessing whether it's a cheap, normal or expensive trip is classification. You can also chain them: guess next month's price of maize (regression), then turn that into "sell now" or "hold" (classification).

Under the hood, many classifiers give you a chance between 0 and 1, like "73% likely to be a scam". You then pick a cut-off to turn it into a yes or a no. You can also sort cases by that chance and act on the top few, which is how a ranking works.

## Kinds of learning

Everything so far has a label for every example. That's only one kind of machine learning. The kinds differ mainly in where the answers come from, or whether there are answers at all.

```mermaid
flowchart TD
    A[What do your examples come with?] --> B[A correct answer for each one]
    A --> C[No answers at all]
    A --> D[Answers you can make from the data itself]
    A --> E[No examples yet: a reward after each action]
    B --> F[Supervised learning]
    C --> G[Unsupervised learning]
    D --> H[Self-supervised learning]
    E --> I[Reinforcement learning]
```

### Supervised learning

Every example comes with its label, and the model learns to go from features to label. The trotro fares and the scam filter are both supervised. Most of this course is about supervised learning, including linear regression, the straight-line model above done properly.

### Unsupervised learning

There are no labels, only features. Say you have a year of transactions for 10,000 mobile money customers but nobody has sorted them into types. An unsupervised method can group customers who use the service in similar ways: market traders who send many small amounts, people who get one big transfer from abroad each month, and so on. Nobody told it those groups exist. It also has no right answer to check itself against, which makes its results harder to judge. [Clustering and k-means](../05-unsupervised-learning/01-clustering-and-k-means.md) covers the most common example.

### Self-supervised learning

There are no labels to start with, but the model makes its own from the data. Take a million sentences in Twi, cover up the next word at each point, and train a model to guess it from the words before. The label (the next word) was in the data all along, so nobody had to write any labels by hand. This is how the large language models behind chatbots get their start.

There are in-between cases too. If only some examples have labels, say 200 of your 5,000 scam messages marked by hand, that's semi-supervised learning. If every example has a label but some of the labels are wrong, it's often called weakly supervised.

### Reinforcement learning

Here there's no table of examples at all. A program (called an agent) takes actions, sees what happens, and gets a reward or a penalty. Over many tries it learns which actions lead to the most reward.

Picture a program learning to play oware. Nobody tells it the right move in each position. It plays thousands of games, gets a reward when it wins and a penalty when it loses, and slowly works out which moves tend to lead to wins. There's no single correct answer for each move, only better and worse ones. [Reinforcement learning](../07-beyond-cnns/03-reinforcement-learning.md) has the details.

## In the course

Machine Learning Essentials was run as problem-based learning: each group got a messy real-world problem to solve, and the lectures ran alongside it. There were two shorter problems and a capstone.

The first problem was about bed nets: health planners had a limited batch of insecticide-treated nets and had to decide which districts in Ghana should get them, using clinic case counts and a household survey. The [Poisson and negative binomial lesson](02-counting-with-poisson-and-negative-binomial.md) comes from it.

The second was credit scoring: a mobile money lender wanted to decide whom to lend to in Ghana, but its labelled loans came from Kenya. It held both kinds of supervised problem. Groups 1, 2 and 3 each built a classifier to guess whether a borrower would default, and a regression model to suggest how much to lend. Group 4's work on the two shorter problems isn't public.

For the capstone, each group picked an African problem with a real person who'd use the answer, and built a model from raw data to a working tool.

- Group 1 ranked Ghana's 16 regions every Monday by the chance of at least one reported flood that week. Under the hood it's a classifier (flood week or not), and its chances are sorted into a ranking so officers know where to send staff first. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2 did both. A regression model guesses next month's wholesale price of maize, local rice, cassava or yam in GH₵ per kg, and a classifier gives the chance that the price rises by more than 10%, which feeds a sell-now-or-hold signal. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 built a classifier: will a sensor site in Greater Accra have average PM2.5 (fine dust in the air) above 35 micrograms per cubic metre (µg/m³) tomorrow, yes or no? [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 built a classifier for whether a transformer area in Accra will have a new outage of 60 minutes or more in the next 24 hours, and used its chances to pick the 10 transformer areas to inspect each morning. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Machine learning means learning a rule from examples instead of writing it by hand.
- Each example has features (what you know) and a label (what you want to guess).
- A model is a shape you choose plus numbers (parameters) that the computer learns.
- A loss scores how wrong the guesses are. Training adjusts the parameters to make the loss as small as it can.
- Regression guesses a number on a scale. Classification picks from a fixed set of answers.
- The main kinds of learning differ in where the answers come from: supervised (given labels), unsupervised (no labels), self-supervised (labels made from the data) and reinforcement (rewards for actions).

**Definitions**

- **Machine learning**: getting a computer to learn a rule from examples instead of programming the rule by hand.
- **Example**: one row of data, such as one trip or one message.
- **Feature**: a piece of information used to make the guess, such as the distance.
- **Label**: the answer you want the model to guess, such as the fare. Also called the target.
- **Model**: the formula, with its learnt numbers, that turns features into a guess.
- **Parameter**: one of the numbers the model learns during training.
- **Loss**: a score for how wrong the model's guesses are. Lower is better.
- **Mean squared error**: the average of the squared differences between guesses and real values.
- **Regression**: guessing a number on a continuous scale.
- **Classification**: guessing which of a fixed set of classes an example belongs to.

**Practice questions**

1. A clinic wants to guess how many patients will turn up tomorrow, using the day of the week and whether it rained today. What are the features, what's the label, and is it regression or classification?

    ??? note "Answer"
        The features are the day of the week and whether it rained today. The label is tomorrow's number of patients. It's regression, because the answer is a number on a scale. (Strictly it's a count, so it can't be negative or a fraction. The [Poisson lesson](02-counting-with-poisson-and-negative-binomial.md) covers models made for counts.)

2. A model guesses three fares as GH₵5, GH₵8 and GH₵6. The real fares were GH₵4, GH₵8 and GH₵9. What's the mean squared error?

    ??? note "Answer"
        The misses (real minus guess, as in the table) are -1, 0 and 3. Squared, they're 1, 0 and 9. The average is \((1 + 0 + 9) / 3 = 10 / 3 \approx 3.33\). The one big miss of 3 makes up almost all of the loss.

3. You have 20,000 photos of cassava leaves and no notes on which are diseased. Which kind of learning could you use straight away, and what would you need to do to use supervised learning?

    ??? note "Answer"
        Straight away, unsupervised learning: it could group leaves that look alike, though nobody would know yet what each group means. For supervised learning you'd need labels, for example an expert marking a set of photos as diseased or healthy. If only some get labelled, say 500 of the 20,000, that's semi-supervised learning.

## Further reading

- [Introduction to machine learning](https://developers.google.com/machine-learning/intro-to-ml), Google's short free course on the kinds of learning, with quizzes
- [Machine learning crash course](https://developers.google.com/machine-learning/crash-course), Google's longer free course; the linear regression and loss modules follow on from this lesson
- [Introduction to machine learning notes](https://introml.mit.edu/notes/), free lecture notes from MIT's introductory course
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 2 covers regression, classification, mean squared error and supervised versus unsupervised learning
