---
title: Confusion matrix, precision, recall and imbalanced data
course: machine-learning-essentials
topic: evaluating-models
order: 2
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 13.md
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 10.md
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Final Presentation.md
  - School/Machine Learning Essentials/lectures/Convolutional Neural Networks.pptx (slides 40 to 44)
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 README
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 README
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 README
  - github.com/ASU-MICS-2028/mle-group-1-capstone README
  - github.com/ASU-MICS-2028/mle-group-3-capstone README
  - github.com/ASU-MICS-2028/mle-group-4-capstone README
---

# Confusion matrix, precision, recall and imbalanced data

## What you'll learn

Why accuracy can mislead you when one outcome is rare, how to read a confusion matrix, what precision and recall measure, how to set a cut-off from what mistakes cost, and which scores to report.

## Before you start

You should know what a classifier is: a model that sorts things into groups, like "will default" or "won't default". It helps to know that a model should be tested on data it hasn't seen. [Data leakage](../02-preparing-data/02-data-leakage.md) explains why that test has to be honest.

## When 98% accuracy is useless

A lender has 1,000 past loans, and 20 of them defaulted: 1 in 50. You build a model that approves everyone. It's right about the 980 good loans and wrong about the 20 defaults:

$$\text{accuracy} = \frac{980}{1000} = 98\%$$

98% sounds excellent. The model caught zero defaults, which was the whole point of building it.

When one group is rare, accuracy mostly tells you how common the other group is. You need scores that look at the rare group directly.

## The confusion matrix

Every prediction from a yes/no classifier lands in one of four boxes. Here "positive" means the thing we're trying to catch, a default.

| | Actually defaulted | Actually repaid |
|---|---|---|
| **Model says default** | True positive (TP) | False positive (FP) |
| **Model says repay** | False negative (FN) | True negative (TN) |

- A **false positive** is a false alarm: a good customer turned away.
- A **false negative** is a miss: a default you approved.

Say a better model flags 60 of the 1,000 loans as risky. Of those 60, 14 really defaulted. It missed the other 6 defaults.

| | Defaulted | Repaid | Total |
|---|---|---|---|
| **Flagged** | TP = 14 | FP = 46 | 60 |
| **Not flagged** | FN = 6 | TN = 934 | 940 |
| **Total** | 20 | 980 | 1,000 |

Its accuracy is \((14 + 934) / 1000 = 94.8\%\), lower than the approve-everyone model. But it catches 14 of the 20 defaults, and accuracy doesn't show that.

## Precision and recall

**Recall** asks: of all the real defaults, how many did we catch?

$$\text{recall} = \frac{TP}{TP + FN} = \frac{14}{14 + 6} = 0.70$$

**Precision** asks: of all the loans we flagged, how many really defaulted?

$$\text{precision} = \frac{TP}{TP + FP} = \frac{14}{14 + 46} \approx 0.23$$

So this model catches 70% of defaults, and about 1 in 4 of its warnings is right. Whether that's good enough depends on what each mistake costs.

The two pull against each other. Flag more loans and you catch more defaults (recall goes up), but you also raise more false alarms (precision goes down). Flag fewer and the opposite happens.

The **F1 score** rolls the two into one number. It's a kind of average (the harmonic mean) that stays low if either one is low:

$$F_1 = \frac{2 \times \text{precision} \times \text{recall}}{\text{precision} + \text{recall}} = \frac{2 \times 0.233 \times 0.70}{0.233 + 0.70} \approx 0.35$$

F1 is handy for comparing models. But it treats a miss and a false alarm as equally bad, which is rarely true.

## Setting the cut-off is a business decision

Most classifiers don't say "default" or "repay". They give a probability, like 0.08, and you choose a cut-off, called the **threshold**, above which you act. The usual 0.5 is almost never right for a rare outcome.

Set the threshold from what the mistakes cost. Suppose:

- approving a loan that defaults loses GH₵ 1,080
- turning away a good customer loses the GH₵ 120 profit you'd have made

Take a loan with default probability \(p\). On average, declining it costs you \((1 - p) \times 120\) and approving it costs you \(p \times 1080\). Decline when approving costs more:

$$p \times 1080 > (1 - p) \times 120 \quad\Rightarrow\quad p > \frac{120}{120 + 1080} = 0.10$$

So you'd decline anyone with more than a 10% chance of default, far below 0.5.

Other jobs move the threshold in other ways. For a flood warning, a missed flood is the worst mistake, so the threshold goes lower. A repair crew that can only visit ten sites a day pushes it higher, because only the top few warnings will get acted on.

## Scoring every threshold at once

Instead of picking one threshold, you can try them all. Start high and lower the threshold step by step, and at each step note the precision and recall.

```mermaid
flowchart LR
    A[High threshold] --> B[Few flags: high precision, low recall]
    B --> C[Lower the threshold]
    C --> D[More flags: recall rises, precision falls]
```

Plot those points and you get a **precision-recall curve**. The area under it, **PR-AUC**, scores how well the model puts the rare cases near the top of its list. (Software usually works it out under the name "average precision".)

You'll also see **ROC-AUC**. It's the chance that the model gives a random defaulter a higher score than a random good borrower.

Always ask what guessing would score:

- For ROC-AUC, guessing scores 0.5, however rare the positives are.
- For PR-AUC, guessing scores the share of positives. With 1 default in 50, that's 0.02.

That's why PR-AUC is the more honest score for rare outcomes. A ROC-AUC of 0.75 can sound decent while the model is still poor at finding the few cases you care about. Whenever you report a PR-AUC, put what guessing would score next to it.

## Working with a rare outcome

A few habits help:

- If you split the data at random, make sure every part gets its fair share of the rare cases (this is called stratifying). With data collected over time, split by time instead, and check each part still has enough rare cases.
- Pick the score from the decision: recall when misses are costly, precision when false alarms are costly, or a threshold worked out from costs like the one above.
- Report what the user will do. "Warning the top 3 regions catches 56% of flood weeks" is easier to act on than an AUC.
- Be careful with tricks that make the model pay more attention to the rare cases, like giving them extra weight or copying them. They can help, but they push the model's probabilities up. If you set a threshold from those probabilities, check that they still match reality: when the model says 10%, about 10% should really default.

## In the course

In our credit-scoring problem, a mobile-money lender in Ghana wanted to decide fairly and openly whom to lend to. Its labelled loans came from Kenya, and only about 1 in 50 defaulted, so accuracy was useless from the start.

- Group 1 framed the decision around both kinds of harm (a wrong approval pushes a family into debt, a wrong refusal shuts them out of credit). They built a scorer that returns a probability with plain reasons, plus a live demo. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Group 2 compared models by PR-AUC, keeping each customer's loans on one side when they tested. Their best models (a neural network at 0.207 and a random forest at 0.204) had ranges overlapping plain logistic regression at 0.175, so neither clearly beat it. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3 picked logistic regression from 14 candidates and set the threshold from a table of costs in cedis: decline when the chance of default is above 0.062. Their PR-AUC was 0.145 and their ROC-AUC 0.725, both averaged over test folds of later loans, split by date. With a default rate of 1.63%, a PR-AUC of 0.145 is about 9 times what guessing would score. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)

The capstones carried the same habits:

- Group 1's flood warnings scored a PR-AUC of 0.33 on 2024 to 2025, against 0.07 for guessing. Warning the top 3 regions each week caught 56% of flood weeks. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 3 treated a missed unhealthy-air day as the worst mistake, so they set a recall target while keeping precision useful. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 framed outage risk as a daily top-10 list of areas for a maintenance planner to check. They tested their models against a simple rule, that an outage yesterday makes one today more likely, so a model had to beat that rule to be worth using. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- When one group is rare, accuracy mostly tells you how common the other group is.
- Recall is the share of real positives you catch. Precision is the share of your flags that are right.
- Raising recall usually lowers precision, and the threshold sets the balance.
- Set the threshold from what each mistake costs, not 0.5.
- Guessing scores the share of positives on PR-AUC, so always report it alongside.

**Definitions**

- **Confusion matrix**: a table of true positives, false positives, false negatives and true negatives.
- **Recall** (also called sensitivity): \(TP / (TP + FN)\).
- **Precision**: \(TP / (TP + FP)\).
- **F1 score**: a single number combining precision and recall, which stays low if either is low.
- **Threshold**: the probability above which you act on a prediction.
- **PR-AUC**: the area under the precision-recall curve, a score over every threshold.

**Practice questions**

1. An air-quality model looks back over 500 days, 25 of which were unhealthy. It warned on 40 days, and 20 of those were unhealthy. Work out recall, precision and accuracy.

    ??? note "Answer"
        TP = 20, FP = 20, FN = 5, TN = 455. Recall = 20 / 25 = 0.80. Precision = 20 / 40 = 0.50. Accuracy = (20 + 455) / 500 = 0.95.

2. A missed flood week costs a district GH₵ 2,000 in damage a warning would have prevented. Each false alarm wastes GH₵ 250 on preparations (a correct warning pays for itself). Above what flood probability should the district be warned?

    ??? note "Answer"
        Warn when \(p \times 2000 > (1 - p) \times 250\), which gives \(p > 250 / 2250 \approx 0.11\). So warn whenever the chance of a flood is above about 11%.

3. Two models predict a rare event (2% of cases). Model A has ROC-AUC 0.80 and PR-AUC 0.06. Model B has ROC-AUC 0.78 and PR-AUC 0.15. Which would you pick?

    ??? note "Answer"
        Probably Model B. Guessing scores 0.02 on PR-AUC, so A is 3 times that and B is 7.5 times. B is much better at putting the rare cases near the top of its list, which is what matters when you can only act on a few, even though its ROC-AUC is slightly lower.

## Further reading

- [Classification: accuracy, recall, precision](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall), from Google's free Machine Learning Crash Course
- [The precision-recall plot is more informative than the ROC plot on imbalanced datasets](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0118432), Saito and Rehmsmeier, an open-access paper
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 4 covers classification and error rates
