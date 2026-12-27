---
title: Decision trees, entropy and Gini
course: machine-learning-essentials
topic: supervised-learning
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 7.md (17:13, 49:22 to 74:22)
  - School/Machine Learning Essentials/lectures/lec5_supervisedLearning_survey.pdf (slides 9 to 16)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (knowledge/derivations.md section d, learnings/07_classification.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (src/models/trees.py, docs/interpretation.md)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (reports/report.md)
  - github.com/ASU-MICS-2028/mle-group-1-capstone (report/derivations.md)
  - github.com/ASU-MICS-2028/mle-group-3-capstone (reports/methods_derivations.md, README)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (report/paper/sections/14_appendix_tree.md)
---

# Decision trees, entropy and Gini

## What you'll learn

How a decision tree predicts by asking yes/no questions, how it picks the first question using entropy or Gini, why a tree left to grow freely learns the noise in its data, and how to build and print one in scikit-learn.

## Before you start

Nothing is required. If you're new to the idea of a model learning from examples, [what machine learning is](../01-foundations/01-what-is-machine-learning.md) is a good first read.

## The mate's guess

A trotro mate on the Circle to Madina route hates running out of coins. Some passengers hand over the exact GH₵ 7 fare. Others hand over a GH₵ 50 note fresh from the ATM, and he has to find GH₵ 43 in change while the car bounces over potholes. Over the years he has built a rule in his head: "Did they board at the station? Yes. Is it morning? Yes. Then get your coins ready."

That rule is a decision tree: a short list of yes/no questions, asked in order, that ends in a guess. The mate learnt his from experience. A computer has to learn it from a table of past passengers. So how does it decide which question to ask first?

## What a tree looks like

A decision tree is drawn upside down. The first question sits at the top, in the **root**. Each answer leads down a **branch** to either another question or a **leaf**, which holds the final guess.

```mermaid
flowchart TD
    A{Boarded at the station?} -->|No| B[Exact fare]
    A -->|Yes| C{Morning trip?}
    C -->|Yes| D[Needs change]
    C -->|No| E[Exact fare]
```

To make a prediction, you start at the root and follow the answers down to a leaf. A passenger who boards by the roadside goes left at the first question and lands on "exact fare".

## The passenger table

Here are ten passengers the mate remembers. Four needed change and six paid the exact fare. For each one he knows three things: where they got on, the time of day, and whether they were carrying a load (a sack of yam, a basin of tomatoes).

| Passenger | Boarded at station? | Morning? | Carrying a load? | Needed change? |
|---|---|---|---|---|
| 1 | Yes | Yes | Yes | Yes |
| 2 | Yes | Yes | Yes | Yes |
| 3 | Yes | Yes | No | Yes |
| 4 | Yes | Yes | No | Yes |
| 5 | Yes | No | Yes | No |
| 6 | No | Yes | Yes | No |
| 7 | No | Yes | No | No |
| 8 | No | No | No | No |
| 9 | No | No | No | No |
| 10 | No | No | No | No |

The tree can start with any of the three questions. It tries each one and keeps the one that leaves the groups least mixed. A group where everyone has the same answer is called **pure**.

Look down the columns. Splitting on station leaves 4 of 5 needing change on one side and nobody on the other. Morning leaves 4 of 6 against 0 of 4. Load leaves 2 of 4 against 2 of 6, which barely separates anyone. But it's hard to pick between station and morning by eye. We need a number that scores how mixed a group is. The two common ones are entropy and Gini.

## Entropy: how unsure you are

**Entropy** measures how unsure you'd be about a random person picked from a group. If everyone in the group needed change, you're not unsure at all, so the entropy is 0. If it's half and half, you're as unsure as you can be, and with two answers the entropy is 1.

For a group where a share \(p\) needed change and \(1 - p\) didn't, the formula is

$$H = -p \log_2 p - (1 - p) \log_2 (1 - p)$$

The \(\log_2\) is a logarithm in base 2, so the answer comes out in bits. A pure group counts \(0 \times \log_2 0\) as 0.

Start with all ten passengers: 4 out of 10 needed change, so \(p = 0.4\).

$$H_{\text{all}} = -0.4 \log_2 0.4 - 0.6 \log_2 0.6 \approx 0.529 + 0.442 = 0.971$$

Before asking anything, the mate is almost as unsure as he'd be over a coin toss.

## Information gain: how much a question helps

**Information gain** is how much a question lowers the entropy. You work out the entropy of each group after the split, average them weighted by group size, and subtract that from the entropy before:

$$\text{gain} = H_{\text{before}} - \sum_{\text{groups}} \frac{\text{people in group}}{\text{people in total}} \times H_{\text{group}}$$

Take "boarded at the station?" first. In the station group \(p = 0.8\), so \(H = -0.8 \log_2 0.8 - 0.2 \log_2 0.2 \approx 0.722\). The roadside group is pure, so its \(H = 0\). Each group holds 5 of the 10 passengers, so the weighted average is

$$\frac{5}{10} \times 0.722 + \frac{5}{10} \times 0 \approx 0.361$$

and the gain is \(0.971 - 0.361 = 0.610\).

Now "morning?". In the morning group \(p = 4/6\), so \(H \approx 0.918\), and the evening group is pure. The weighted average is \(\frac{6}{10} \times 0.918 \approx 0.551\), and the gain is \(0.971 - 0.551 = 0.420\).

Last, "carrying a load?". The load group is half and half (\(H = 1\)) and the no-load group has \(H \approx 0.918\). The weighted average is \(\frac{4}{10} \times 1 + \frac{6}{10} \times 0.918 \approx 0.951\), and the gain is only \(0.971 - 0.951 = 0.020\).

| Question | Entropy after | Information gain |
|---|---|---|
| Boarded at station? | 0.361 | **0.610** |
| Morning? | 0.551 | 0.420 |
| Carrying a load? | 0.951 | 0.020 |

"Boarded at the station?" wins, so it goes in the root.

## Growing the rest of the tree

After the first split, the tree repeats the process inside each group, using only the people in it. The roadside group is already pure, so it becomes a leaf. The station group (entropy 0.722) still has two questions to try.

- "Morning?" splits it into 4 morning passengers (all needed change) and 1 evening passenger (exact). Both groups are pure, so the entropy after is 0 and the gain is the full 0.722.
- "Carrying a load?" splits it into 3 with a load (2 needed change, 1 didn't, \(H \approx 0.918\)) and 2 without (both needed change). The entropy after is \(\frac{3}{5} \times 0.918 \approx 0.551\), a gain of 0.171.

Morning wins, every leaf is now pure, and we have the tree in the diagram above. The load question never gets asked.

This way of building is called **greedy**: the tree takes the best question for right now and never goes back. It's fast, but it can miss a question that looks weak on its own and only pays off further down.

## Gini: the other score

**Gini impurity** is a second way to score how mixed a group is. Pick one person from the group at random, then guess their answer by drawing at random from the group's own mix of answers. Gini is the chance your guess is wrong.

$$G = 1 - p^2 - (1 - p)^2$$

A pure group has Gini 0. A half-and-half group has Gini \(1 - 0.25 - 0.25 = 0.5\), so where entropy runs from 0 to 1, Gini runs from 0 to 0.5.

For our ten passengers, \(G = 1 - 0.4^2 - 0.6^2 = 0.48\) before any split. The station group has \(G = 1 - 0.8^2 - 0.2^2 = 0.32\) and the roadside group 0, so the weighted Gini is \(0.5 \times 0.32 = 0.16\), a drop of 0.32. Worked the same way, morning drops it by about 0.213 and load by about 0.013.

Same order, same winner. The two scores usually agree, so it rarely matters which you use. scikit-learn uses Gini unless you set `criterion="entropy"`, as in the example at the end.

## When should it stop?

Say one passenger in a red shirt boarded at the station on a Tuesday morning and paid exact. Given enough questions, a tree will build a leaf just for that person, and then guess wrong about the next red-shirted traveller, because that one person was luck. This is **overfitting**: the model learns the noise in its training data instead of the pattern underneath.

Left alone, a tree splits until every leaf is pure, so it will do exactly this. Here it is on 1,000 made-up rows where about 1 in 10 was given a random label, as noise:

```python
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# 1,000 made-up rows; about 10% get a random label, as noise
X, y = make_classification(n_samples=1000, n_features=6, flip_y=0.1, random_state=1)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=1)

for depth in [None, 3]:
    tree = DecisionTreeClassifier(max_depth=depth, random_state=1)
    tree.fit(X_train, y_train)
    train = tree.score(X_train, y_train)
    test = tree.score(X_test, y_test)
    print(f"max_depth={depth}: {tree.get_n_leaves()} leaves, train {train:.2f}, test {test:.2f}")

# max_depth=None: 108 leaves, train 1.00, test 0.75
# max_depth=3: 8 leaves, train 0.86, test 0.78
```

Capped at three questions deep, the tree does worse on its own data and better on new data. `max_depth` is the **depth** limit: the most questions allowed from the root to a leaf. The other common limit is a minimum number of rows in each leaf (`min_samples_leaf`), so no leaf can be built for one red-shirted passenger.

You can also let the tree grow in full and then cut it back, which is called **pruning**. In scikit-learn you set a price per leaf with `ccp_alpha`, and a branch survives only if it lowers the impurity by more than its leaves cost. A bigger price gives a smaller tree. Whichever you use, try a few settings and keep the one that does best on data held back from training.

## Trees for numbers

A regression tree, which predicts a number such as a fare, works the same way, but a leaf predicts the average of the training values that land in it. So instead of entropy or Gini, it picks the split that makes the values inside each group closest to their group's average (the smallest squared error, as in [linear regression](01-linear-regression.md)).

## Reading a tree

The mate's tree fits on the back of a ticket. He could read it to a new conductor in ten seconds, and the conductor would know why to get coins ready for passenger 3. Anyone can follow the questions and see why a tree gave its answer, which you can't do with most neural networks.

Don't trust one tree too much, though. Change one or two of our ten rows and "morning?" could beat "station?" at the root, changing everything below it. Building many trees and combining their votes fixes much of this, which is the idea behind random forests and boosting.

## Try it

Here's the passenger table in scikit-learn. `export_text` prints the tree as indented text, one line per question or leaf:

```python
from sklearn.tree import DecisionTreeClassifier, export_text

# Each row: [station, morning, load], 1 = yes, 0 = no
X = [[1, 1, 1], [1, 1, 1], [1, 1, 0], [1, 1, 0], [1, 0, 1],
     [0, 1, 1], [0, 1, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]]
y = ["change", "change", "change", "change", "exact",
     "exact", "exact", "exact", "exact", "exact"]

tree = DecisionTreeClassifier(criterion="entropy", random_state=0)
tree.fit(X, y)
print(export_text(tree, feature_names=["station", "morning", "load"]))

# |--- station <= 0.50
# |   |--- class: exact
# |--- station >  0.50
# |   |--- morning <= 0.50
# |   |   |--- class: exact
# |   |--- morning >  0.50
# |   |   |--- class: change
```

scikit-learn treats every feature as a number, so "boarded at the station?" becomes "is station above 0.5?".

## In the course

In the credit-scoring problem, a lender in Ghana wanted to decide whom to lend to, but its labelled loans came from Kenya. Most groups tried a single decision tree next to other models.

- Group 1 showed by hand why counting mistakes is a poor split score when defaults are rare. Take a node of 1,000 loans with 18 defaults and send 15 of the defaults into a group of 100. Both groups still predict "no default", so the error rate doesn't move, but Gini drops. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- On later loans, Group 1's pruned tree did worse than logistic regression (PR-AUC 0.0530 against 0.1075; PR-AUC is explained in the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md)).
- Group 2 pruned a tree for their default classifier to depth 6 with 47 leaves. More than half of its total drop in impurity (0.571) came from splits on one question: was the loan Type 1, Kenya's main 7-day product? [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3 tried a decision tree and a random forest among 14 candidates. Unweighted logistic regression had the best PR-AUC (0.143). [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 4's work on this problem isn't public.

In the capstones, three groups worked out a first split by hand:

- Group 1's best Gini split on past-week rain, for flood warnings, was 68.2 mm. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 3's first split for unhealthy air was "today's PM2.5 so far at or below 34.5 µg/m³", almost the same as their simple rule (warn for tomorrow if today is above 35 µg/m³). They say that explains why the rule was so hard to beat. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 scored three first questions by hand. The best was whether a site had more than an hour of outages in the past week (13.2% against 6.3%). Because a split never makes impurity worse, an unlimited tree keeps going until it memorises the data, so the trees in their random forest were limited to depth 6 with at least 20 site-days per leaf. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- A decision tree predicts by asking yes/no questions from the root down to a leaf.
- At each step it picks the question that leaves the groups purest, scored by information gain (entropy) or the drop in Gini.
- Both scores are 0 for a pure group. With two answers, entropy tops out at 1 and Gini at 0.5.
- A tree grown until every leaf is pure overfits. Limit its depth or leaf size, or prune it, and check on held-back data.

**Definitions**

- **Pure**: a group where everyone has the same answer.
- **Entropy**: how unsure you'd be about a random member of a group, \(-\sum p \log_2 p\).
- **Information gain**: entropy before a split minus the size-weighted entropy after it.
- **Gini impurity**: the chance of mislabelling a random member if you guess from the group's mix, \(1 - \sum p^2\).
- **Pruning**: cutting back branches of a grown tree that don't improve it enough to be worth keeping.

**Practice questions**

1. A group of 8 market traders has 2 who restocked this week and 6 who didn't. Work out its entropy and its Gini impurity.

    ??? note "Answer"
        \(p = 2/8 = 0.25\). Entropy \(= -0.25 \log_2 0.25 - 0.75 \log_2 0.75 = 0.5 + 0.311 \approx 0.811\). Gini \(= 1 - 0.25^2 - 0.75^2 = 0.375\).

2. A group of 10 has entropy 1 (5 yes, 5 no). A question splits it into 4 people (4 yes, 0 no) and 6 people (1 yes, 5 no). The second group's entropy is about 0.650. What's the information gain?

    ??? note "Answer"
        The first group is pure, so its entropy is 0. The weighted entropy after is \(0.4 \times 0 + 0.6 \times 0.650 = 0.39\). The gain is \(1 - 0.39 = 0.61\).

3. Your tree gets 100% of training rows right and 70% of test rows. A colleague wants to add more features so it can grow deeper. What would you suggest instead?

    ??? note "Answer"
        The gap says the tree is overfitting, and a deeper tree would make it worse. Limit its depth or leaf size, or prune it with `ccp_alpha`, choosing the setting on data held back from training.

## Further reading

- [Decision trees in the scikit-learn user guide](https://scikit-learn.org/stable/modules/tree.html), with the maths, the stopping settings and pruning
- [Decision tree](https://mlu-explain.github.io/decision-tree/), a free visual explainer that grows a tree split by split
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 8 covers trees and pruning
