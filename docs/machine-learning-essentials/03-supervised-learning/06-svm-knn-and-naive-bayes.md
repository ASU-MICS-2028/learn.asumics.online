---
title: SVMs, nearest neighbours and naive Bayes
course: machine-learning-essentials
topic: supervised-learning
order: 6
video: {type: presenter, youtube: null}
sources:
  - School/Machine Learning Essentials/lectures/lec5_supervisedLearning_survey.pptx (slides 30 to 45; the recording stops before these)
  - School/lessons/ml-taught.md (SVMs, KNN and naive Bayes rows)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (src/classification_experiments.py, docs/adr/0016-final-classification.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (configs/models.yaml, docs/WORKLOG.md, reports/tables/task2_model_summary.csv)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (reports/report.md, reports/05_model_board.csv)
  - github.com/ASU-MICS-2028/mle-group-1-capstone (learnings/results_index.md, docs/changes/0013-model-comparison.md)
  - github.com/ASU-MICS-2028/mle-group-3-capstone (reports/report/sections/06_results.tex)
---

# SVMs, nearest neighbours and naive Bayes

## What you'll learn

Three more classifiers: k-nearest neighbours copies the closest past cases, naive Bayes counts and multiplies chances, and a support vector machine draws the widest possible street between two groups. You'll work each one by hand, then run all three in Python.

## Before you start

You should know what a classifier is and how [logistic regression](03-logistic-regression.md) draws a line between two groups. It helps to have seen [decision trees](04-decision-trees.md) and [random forests](05-random-forests-and-boosting.md). You'll also need the idea of [rescaling numbers](../02-preparing-data/01-cleaning-and-preprocessing.md#rescaling-numbers) from the data cleaning lesson.

## Three ways to decide

A mobile money lender has a new customer. She's used mobile money for 3 years and has paid late once. Will she repay?

You could look up the past customers most like her and see what they did. Or you could draw a dividing line between past repayers and defaulters and see which side she falls on. Those are the first and third models here. The second, naive Bayes, counts how often things happen in each group, which suits text.

## k-nearest neighbours: ask the people who look like you

**k-nearest neighbours** (kNN for short) labels a new case by finding the \(k\) past cases closest to it and letting them vote. There's no training step: it keeps every past example and does all its work when you ask for a prediction.

Here are six past borrowers, described by years on mobile money and number of late payments. Our new customer is at (3, 1). The distance is the straight-line distance you'd measure with a ruler on a graph:

$$\text{distance} = \sqrt{(\text{years difference})^2 + (\text{late payments difference})^2}$$

| Borrower | Years | Late payments | Outcome | Distance to (3, 1) |
|---|---|---|---|---|
| A | 4 | 0 | repaid | \(\sqrt{1 + 1} = 1.41\) |
| B | 3 | 2 | defaulted | \(\sqrt{0 + 1} = 1.00\) |
| C | 5 | 1 | repaid | \(\sqrt{4 + 0} = 2.00\) |
| D | 1 | 3 | defaulted | \(\sqrt{4 + 4} = 2.83\) |
| E | 1 | 1 | repaid | \(\sqrt{4 + 0} = 2.00\) |
| F | 2 | 0 | repaid | \(\sqrt{1 + 1} = 1.41\) |

With \(k = 1\), the single closest borrower is B, who defaulted. So the model says decline.

With \(k = 3\), the three closest are B, A and F. Two repaid and one defaulted, so the model says lend.

### Choosing k

With \(k = 1\), B alone decided. Maybe B had a family emergency that has nothing to do with our customer. A small \(k\) follows odd cases like that, which is called overfitting. A large \(k\) averages over so many people that it stops noticing real local patterns. In practice you try several values and keep the one that does best on data the model hasn't seen. For a yes/no question, pick an odd \(k\) so the vote can't tie.

### Units and speed

Add monthly income in cedis to the table, and a difference of GH₵ 200 swamps a difference of 3 late payments, just because the numbers are bigger. So rescale your columns first, as the [data cleaning lesson](../02-preparing-data/01-cleaning-and-preprocessing.md#rescaling-numbers) shows.

Working out six distances took us a minute. A lender with 2 million past customers has to work out 2 million distances for every new applicant, and keep all 2 million rows to hand.

## Naive Bayes: count, then multiply

**Naive Bayes** classifies using chances counted from past examples. Take a mobile money company sorting customer complaints into "wrong transfer" (money sent to the wrong person) and "other".

Say 500 past complaints have been sorted by hand: 150 wrong transfers and 350 others. You count how often two words appear:

| Word | In wrong transfers (of 150) | In other complaints (of 350) |
|---|---|---|
| "reverse" | 90, so 0.60 | 14, so 0.04 |
| "wrong number" | 60, so 0.40 | 21, so 0.06 |

A new complaint arrives: "I sent it to the wrong number, please reverse it." Which pile does it go in?

### Bayes' rule and the naive part

$$P(\text{wrong transfer} \mid \text{words}) \propto P(\text{wrong transfer}) \times P(\text{words} \mid \text{wrong transfer})$$

In words: how likely the complaint is to be a wrong transfer goes up in step with how common wrong transfers are, times how typical these words are of them.

Working out the chance of seeing "reverse" and "wrong number" together would need many complaints with both. Naive Bayes takes a shortcut: it pretends each word turns up independently of the others within each pile. Then you can multiply the chance of each word on its own. The first number in each line is the pile's share of complaints (150 and 350 out of 500):

$$\text{wrong transfer score} = 0.3 \times 0.60 \times 0.40 = 0.072$$

$$\text{other score} = 0.7 \times 0.04 \times 0.06 = 0.00168$$

To turn the scores into a probability, divide by their total:

$$P(\text{wrong transfer}) = \frac{0.072}{0.072 + 0.00168} \approx 0.98$$

The independence idea is false (someone who writes "wrong number" is more likely to ask you to "reverse" it), which is why it's called naive.

### One unseen word zeroes everything

The next complaint says: "I bought airtime, then sent money to the wrong number. Reverse it." In the 500 past complaints, "airtime" appeared in 25 others and in no wrong transfers. So the chance of "airtime" in a wrong transfer is \(0/150 = 0\), and multiplying by it sets the wrong transfer score to 0, whatever the other words say.

The fix is **smoothing**: add one to every count, and two to each total (one for "word present", one for "word absent"). Then \(0/150\) becomes \(1/152\), about 0.0066: small, but not zero. Smooth every count the same way, redo the sums, and the complaint comes out about 77% likely to be a wrong transfer. "Airtime" pulls it down, but no longer cancels the rest.

Training is just counting, so naive Bayes stays quick even with thousands of words and a few hundred labelled complaints.

## Support vector machines: the widest street

A **support vector machine** (SVM) draws a line between two groups, like logistic regression does. The difference is how it picks the line.

Take one feature, monthly inflow, and six past customers:

- defaulted: GH₵ 200, GH₵ 350, GH₵ 500
- repaid: GH₵ 900, GH₵ 1,100, GH₵ 1,400

With one feature, the "line" is just a cut-off. Any cut between GH₵ 500 and GH₵ 900 separates the groups perfectly. A cut at GH₵ 520 works, but it sits right next to the GH₵ 500 defaulter. A new customer at GH₵ 540 lands on the "repay" side, though she looks much more like the defaulters.

The SVM picks the cut with the most room on both sides. Picture a street between the two groups, and make it as wide as it can be without any customer standing in it. Here the street runs from GH₵ 500 to GH₵ 900, and the cut goes down the middle at GH₵ 700. The space either side is called the **margin**.

With two features the cut is a straight line on a graph, and with more it's a flat sheet called a hyperplane.

### Support vectors

Only two customers set that street: the GH₵ 500 defaulter and the GH₵ 900 repayer, the ones standing on its edges. These are the **support vectors**. Move the GH₵ 1,400 customer to GH₵ 5,000 and nothing changes. Move the GH₵ 900 customer to GH₵ 800 and the cut shifts to GH₵ 650.

Once trained, it only needs to keep those.

### Soft margin and C

Now add a seventh customer who brought in GH₵ 1,000 a month and still defaulted. No cut separates the groups anymore, so an SVM that refuses any mistakes has no answer at all.

A **soft margin** lets some customers stand in the street, or even on the wrong side, at a price. The setting **C** sets that price:

- Large C: mistakes are expensive. The SVM tries hard to get every training customer right, with a narrow street, and risks fitting the odd cases.
- Small C: mistakes are cheap. The SVM keeps a wide street and accepts that the GH₵ 1,000 defaulter is on the wrong side.

Like \(k\) in kNN, you pick C by trying a few values and checking them on data the model hasn't seen.

### The kernel trick, briefly

Sometimes no straight line works: say defaulters sit at both very low and very high inflow, with repayers in the middle. A kernel lets the SVM act as if you'd added new columns (such as inflow squared) where a straight cut does work, without ever building them. The usual one, called RBF, gives curved, blob-shaped borders.

### Two things to watch

With 6 customers, finding the widest street is instant. With 2 million, the SVM has to weigh customers against each other in pairs, and training can run for hours, so people often train it on a sample. Like kNN, it measures distances, so rescale first. And it tells you how far a customer is from the cut, not a chance of default. To set a threshold from costs, you need an extra step that turns distances into probabilities.

## Try it

Here are all three on the same made-up data: 600 mobile money customers, with monthly inflow, late payments and a rule we chose for who repays. We also run kNN without rescaling to see what goes wrong.

```python
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

rng = np.random.default_rng(7)
n = 600
inflow = rng.gamma(2, 400, n)       # money coming in each month, GH₵
late = rng.poisson(1.2, n)          # late repayments on past loans

# Made-up rule for who repays: more inflow helps, each late payment hurts
score = -1 + 0.003 * inflow - 1.2 * late
repaid = rng.random(n) < 1 / (1 + np.exp(-score))

X = np.column_stack([inflow, late])
X_train, X_test, y_train, y_test = train_test_split(X, repaid, test_size=0.3, random_state=0)

models = {
    "kNN, k=15, not scaled": KNeighborsClassifier(n_neighbors=15),
    "kNN, k=15, scaled": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=15)),
    "naive Bayes": GaussianNB(),
    "SVM, C=1, scaled": make_pipeline(StandardScaler(), SVC(C=1.0)),
}
for name, model in models.items():
    model.fit(X_train, y_train)
    print(f"{name:22} test accuracy: {model.score(X_test, y_test):.2f}")
# kNN, k=15, not scaled  test accuracy: 0.62
# kNN, k=15, scaled      test accuracy: 0.72
# naive Bayes            test accuracy: 0.74
# SVM, C=1, scaled       test accuracy: 0.72
```

`StandardScaler` rescales each column, and `make_pipeline` makes sure it learns the rescaling from the training rows only. `GaussianNB` is the version of naive Bayes for numbers instead of words: it assumes each feature follows a bell curve within each group.

Without rescaling, kNN dropped from 0.72 to 0.62, because inflow (hundreds of cedis) drowned out late payments (0 to 6).

The other three land close together. The gap between 0.74 and 0.72 is a handful of the 180 test customers, and it changes if you split the data differently. On real data, try all three alongside logistic regression and a random forest, and judge them on data they haven't seen. Accuracy is fine here because the groups are close to even; for rare outcomes, see the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md).

## In the course

No group picked kNN or an SVM as its final model, and the SVM was slow enough that Group 2 trained it on a sample and Group 1's capstone found it took most of the run time. In the credit-scoring problem, a lender in Ghana wanted to decide whom to lend to using labelled loans from Kenya, where only about 1 in 50 defaulted. Groups tried kNN and SVMs among their candidates; none used naive Bayes. The scores below are PR-AUC, which measures how well a model puts the cases you're looking for near the top of its list (see the [precision and recall lesson](../04-evaluating-models/02-precision-recall-and-imbalance.md)). Guessing scores the share of those cases, so each one comes with that level.

- Group 1 tried kNN with 31 neighbours. On future loans it scored a PR-AUC of 0.064, against 0.108 for the logistic regression they picked and 0.018 for guessing. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Group 2 tried kNN (25 neighbours, closer ones counting more) and an RBF SVM, trained on a 12,000-row sample because it was slow. Testing with each customer's loans kept together, the SVM had the higher ROC-AUC (the chance that a random defaulter gets a higher score than a random good borrower): 0.805 against 0.769. But its PR-AUC was 0.073, the weakest of their trained models, against 0.155 for kNN and 0.018 for guessing. The sample left about 220 defaulters; they note that this explains the weak PR-AUC is "a guess, not tested". [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3 compared 14 candidates on folds split by date. kNN scored a PR-AUC of 0.137, ahead of their random forest (0.122) and every LightGBM version, and close to logistic regression (0.143). The RBF SVM scored 0.080, with guessing at 0.049. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)
- Group 4's work on this problem isn't public.

Two capstones also tried an SVM:

- Group 1's flood warnings compared an RBF SVM with logistic regression, a random forest and LightGBM. On 2023 the SVM's PR-AUC was 0.277, against 0.386 for logistic regression and 0.109 for guessing, though the ranges overlapped. The SVM took up most of the roughly 10 minutes the comparison ran for. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 3 predicted unhealthy air days at Accra sensor sites, and these aren't rare (166 of 664 site-days, so guessing scores about 0.25). Of the models they compared, only the SVM and a decision tree scored below the rule "tomorrow is like today" (PR-AUC on validation folds: SVM 0.876, rule 0.884, their chosen logistic regression 0.891). [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)

## Revision

**Key points**

- kNN labels a new case by a vote of its \(k\) closest examples; rescale first, and expect slow predictions on big data.
- Naive Bayes multiplies chances counted in each group, pretending features are independent; smoothing stops one unseen word from zeroing a group.
- An SVM picks the widest street between the groups, set only by the support vectors, and C sets how much each mistake costs.

**Definitions**

- **k-nearest neighbours (kNN)**: a classifier that labels a new case by majority vote of the \(k\) most similar past cases.
- **Naive Bayes**: a classifier that uses Bayes' rule and assumes features are independent within each group.
- **Smoothing**: adding a small count (usually one) to every count so no chance comes out as exactly zero.
- **Margin**: the empty space between an SVM's dividing line and the closest examples on each side.
- **Support vectors**: the training examples on the edge of the margin (or inside it), which alone decide where the line goes.
- **Kernel**: a way for an SVM to draw curved borders by acting as if extra columns had been added, without building them.

**Practice questions**

1. Using the six borrowers in the kNN table, what would \(k = 5\) say for the customer at (3, 1)?

    ??? note "Answer"
        The five closest are B (1.00), A and F (1.41), then C and E (2.00). That's four repaid and one defaulted, so lend.

2. Of 400 market-price text messages, 100 are adverts and 300 are real price updates. The word "promo" appears in 40 adverts and 3 price updates. The word "maize" appears in 10 adverts and 150 price updates. Without smoothing, is a message containing both "promo" and "maize" more likely an advert or a price update?

    ??? note "Answer"
        Advert score: \(0.25 \times (40/100) \times (10/100) = 0.25 \times 0.4 \times 0.1 = 0.01\). Price update score: \(0.75 \times (3/300) \times (150/300) = 0.75 \times 0.01 \times 0.5 = 0.00375\). The advert score is higher, so the model says advert, with probability \(0.01 / (0.01 + 0.00375) \approx 0.73\).

3. An SVM separates repayers from defaulters. A colleague removes 500 repayers who are far from the dividing line, all well outside the margin, and retrains. What happens to the line, and why?

    ??? note "Answer"
        Nothing. The line depends only on the support vectors, the examples on or inside the edges of the street. Examples far from the line don't affect it, so removing them leaves it where it was.

## Further reading

- [Nearest neighbours](https://scikit-learn.org/stable/modules/neighbors.html), [naive Bayes](https://scikit-learn.org/stable/modules/naive_bayes.html) and [support vector machines](https://scikit-learn.org/stable/modules/svm.html) in the scikit-learn user guide, with the settings you can change
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 2 introduces k-nearest neighbours, chapter 4 covers naive Bayes and chapter 9 covers support vector machines
