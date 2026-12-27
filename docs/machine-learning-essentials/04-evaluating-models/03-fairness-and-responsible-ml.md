---
title: Fairness and responsible machine learning
course: machine-learning-essentials
topic: evaluating-models
order: 3
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 1.md (22:19 to 27:50)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 9.md
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 12 part 2.md (01:19 to 03:22)
  - Barocas, Hardt and Narayanan, Fairness and Machine Learning (fairmlbook.org), Classification chapter
  - github.com/ASU-MICS-2028/mle-group-1-prosit-2 (docs/model_card.md, docs/adr/0020-fairness-mitigation.md)
  - github.com/ASU-MICS-2028/mle-group-2-prosit-2 (docs/audit/audit.md)
  - github.com/ASU-MICS-2028/mle-group-3-prosit-2 (README, reports/audit.md)
  - github.com/ASU-MICS-2028/mle-group-1-capstone README (section on who gets warned)
  - github.com/ASU-MICS-2028/mle-group-2-capstone (README, reports/fairness.md)
  - github.com/ASU-MICS-2028/mle-group-3-capstone (docs/model_card.md sections 3 and 8.2, docs/fairness.md section 2.3)
  - github.com/ASU-MICS-2028/mle-group-4-capstone docs/model_card.md
---

# Fairness and responsible machine learning

## What you'll learn

Where unfairness in a model comes from, how to measure it by comparing groups, why the different kinds of fairness clash, and what to do about it, including when a model moves to a new country.

## Before you start

Read [Confusion matrix, precision, recall and imbalanced data](02-precision-recall-and-imbalance.md) first. This lesson uses false positives, false negatives, recall, precision and thresholds without explaining them again.

## Two borrowers, one model

A mobile-money lender has a model that decides who gets a small loan. On paper it looks good: it approves most people and catches most defaults.

Then someone splits the results by type of borrower. Customers who have borrowed many times before are almost always approved. First-time applicants are turned away far more often.

Nobody told the model to treat newcomers worse. So where did the gap come from, and is it unfair?

## Where unfairness comes from

A model learns patterns from past data. If the past was unequal, the model learns that too. There are three common routes.

### The labels carry an unequal history

The label is the answer the model learns to predict, such as "defaulted" or "repaid". Labels record what happened under old rules.

Say a lender only ever lent to salaried workers. Its records say nothing about whether traders repay, because they were never given the chance. A model trained on those records treats traders as unknown, and unknown usually means risky.

This feeds on itself:

```mermaid
flowchart LR
    A[Past lending decisions] --> B[Records only for people<br/>who got loans]
    B --> C[Model trained on those records]
    C --> D[New decisions favour people<br/>like past borrowers]
    D --> A
```

### Some groups are missing or thin in the data

A model is usually most accurate for the groups it has seen most often. If 9 in 10 of your training rows come from Accra, the model has learnt Accra well and Bolgatanga badly. The overall score hides this, because Accra rows dominate the average.

### A harmless-looking column stands in for a protected trait

A **protected trait** is something people shouldn't be judged on, like gender, ethnicity, religion or age. Removing that column doesn't stop the model using it, because other columns can carry the same information.

Home address can point to ethnicity in a city where communities live in different areas. The type of phone someone uses can point to income. Years of borrowing history can point to age. A column that does this is called a **proxy**.

## Measuring it: compare the groups

You can't see unfairness in one overall number. You have to split the results by group and put the groups side by side.

Here's a different, made-up model, with 1,000 repeat borrowers and 1,000 first-time borrowers. Their real default rates differ: 20 of the repeat borrowers defaulted (2%), and 100 of the first-timers did (10%). The model catches 80% of defaulters in each group and wrongly declines 10% of good payers in each group. The code works out the rates people usually mean by "fair":

```python
def make_group(defaulters, good, caught, wrongly_declined):
    # one entry per applicant: (did they default?, did the model decline them?)
    rows = [(1, 1)] * caught + [(1, 0)] * (defaulters - caught)
    rows += [(0, 1)] * wrongly_declined + [(0, 0)] * (good - wrongly_declined)
    return rows

groups = {
    "repeat borrowers": make_group(defaulters=20, good=980, caught=16, wrongly_declined=98),
    "first-time borrowers": make_group(defaulters=100, good=900, caught=80, wrongly_declined=90),
}

for name, rows in groups.items():
    approved = [d for d, declined in rows if declined == 0]
    good_declines = [declined for d, declined in rows if d == 0]
    declined_defaults = [d for d, declined in rows if declined == 1]
    print(name)
    print("  approval rate:          ", round(len(approved) / len(rows), 3))
    print("  good payers declined:   ", round(sum(good_declines) / len(good_declines), 3))
    print("  defaults among approved:", round(sum(approved) / len(approved), 3))
    print("  defaults among declined:", round(sum(declined_defaults) / len(declined_defaults), 3))

# repeat borrowers
#   approval rate:           0.886
#   good payers declined:    0.1
#   defaults among approved: 0.005
#   defaults among declined: 0.14
# first-time borrowers
#   approval rate:           0.83
#   good payers declined:    0.1
#   defaults among approved: 0.024
#   defaults among declined: 0.471
```

Each line is a different idea of fairness:

- Equal approval rates: does each group get approved as often? Here, no (88.6% against 83%).
- Equal mistakes: are good payers in each group wrongly declined as often? Here, yes (10% in both). Missed defaults are equal too: 20% in each group.
- Equal meaning: does a decision mean the same risk for everyone? Of the people declined, 14% of repeat borrowers would really have defaulted, against 47% of first-timers (this is the precision from the last lesson). Of the people approved, 0.5% against 2.4%. No.

## You usually can't have even two

The model above has equal mistakes, but unequal approval and unequal meaning. Can you also make approval equal?

First-timers would need the same 88.6% approval as repeat borrowers, so you'd decline 114 of them instead of 170. That means approving 56 people you used to decline. Whoever those 56 are, something else breaks:

- If they're all good payers, wrongly declined first-timers fall to 34 of 900, about 4%, against 10% for repeat borrowers.
- If they're all defaulters, you now catch only 24 of 100 first-time defaults, against 16 of 20 repeat ones.
- Any mix lands in between, and at least one kind of mistake ends up unequal.

The root of it is the 2% against 10%. When two groups really do default at different rates, any two of these ideas clash in general: equal approval with equal mistakes, equal approval with equal meaning, and (unless the model is perfect) equal mistakes with equal meaning. Pushing one into balance pushes another out. The *Fairness and Machine Learning* textbook proves each pair. Its names for the three ideas are independence, separation and sufficiency.

So fairness is a choice, and someone has to make it from the harm. For example, if wrongly turning away a good payer shuts a family out of credit, equal mistakes on good payers might come first. Write down which you picked and why, so others can check it.

## What to do about it

These habits make unfairness visible:

- Split every result by group: approval rates, both kinds of mistake and precision, with the number of people in each. Ask who's thin or missing, and whether "not in the data" has been read as "safe" or "risky".
- Change the decision, not just the columns. Dropping a proxy rarely works, because the model finds it again in other columns. Offering a small first loan instead of a flat decline lets a newcomer build a record.
- Talk to the people affected. They can tell you which mistake hurts more before you've built anything. Write down the limits in a **model card** (what the model is for, how it does for each group, where not to use it) and a **datasheet** (who collected the data and who's in it).
- For decisions that change lives, let a person review them, and give the affected person a reason and a way to ask for a second look.

## Taking a model somewhere new

A model trained on one population can't be checked for accuracy or fairness on another until you have outcomes (who actually repaid) from that population. A Kenyan credit model used in Ghana has never seen a Ghanaian applicant, and still gives a confident-looking number. So start small with a cap on lending, collect real outcomes, and don't let the model decline anyone on its own until you've checked it on local data.

## In the course

There was no lecture on fairness, but it came up several times. In the first lecture it was listed as one of the things we'd learn to deal with, and this lesson's textbook was on the reading list. The groups audited their models for fairness in the credit-scoring problem, and every capstone group did a fairness review, for which model cards and datasheets were suggested but not required.

In the credit-scoring problem (see [the last lesson](02-precision-recall-and-imbalance.md#in-the-course)), all three public groups found the same biggest gap: first-time borrowers. (Group 4's work on this problem isn't public.)

- Group 1 found that 53% of first-time borrowers who would have repaid were wrongly declined, against 8% for borrowers with known repayment records. First loans really did default more (10.9% against 1.3%), so they ranked the ideas of fairness: equal meaning (honest scores) first, equal mistakes second, approval rates reported but not forced equal. Dropping three "borrow often" columns and offering first-timers a starter loan of about 10% of a typical loan (in Kenya, only below 24% predicted risk) took wrongly refused first-time good payers from 53% to 4%. [Group 1's repo](https://github.com/ASU-MICS-2028/mle-group-1-prosit-2)
- Group 2 found 48.7% of first-time borrowers approved against 97.9% of repeat borrowers. The history columns picked out first-time borrowers almost perfectly (0.91 on a 0 to 1 scale), so dropping one wouldn't help. They changed the decision instead: first-time borrowers with a predicted risk between 0.10 and 0.30 get a starter loan of 25% of the request, which lifted their approval from 48.7% to 81%. For Ghana, they advised a capped pilot of about 3,500 loans over about 3 months before any automatic lending. [Group 2's repo](https://github.com/ASU-MICS-2028/mle-group-2-prosit-2)
- Group 3 removed six borrowing-history columns. Their PR-AUC (a ranking score explained in the last lesson) moved only from 0.145 to 0.144, and good borrowers with no earlier loans were still declined about 27% of the time (against 30% before). Their data had no gender, age or location column, so they recommended collecting gender, age band and region from a sample, with consent, for auditing only. [Group 3's repo](https://github.com/ASU-MICS-2028/mle-group-3-prosit-2)

The capstones each found a group the data served less well:

- Group 1's flood labels came from news reports, and cities get more coverage. A plain top-3 warning rule caught 1 of 28 flood weeks in the 8 sparser regions in 2023, the year they tuned on. Adding a per-region rule took that to 15 of 28. On the 2024 to 2025 test years the gain was smaller, from 24% to 35%. [Group 1's capstone](https://github.com/ASU-MICS-2028/mle-group-1-capstone)
- Group 2 kept only crop-price series with 10 or more years of data, which kept 3 of 22 northern markets against 9 of 22 southern and middle ones. Their warning caught 12.0% of real price rises of more than 10% in the north and 21.3% in the south and middle, but with so little northern data they couldn't tell that gap from chance. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 had two air-quality sensor sites 9.5 km apart. On the test season the model caught 29 of 39 unhealthy days at one site and 0 of 9 at the other. A separate warning cut-off (threshold) per site took the second site to 2 of 9, with false alarms there going from 2 to 4, and one fewer catch at the first site. [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4 found one district had 22% of outages but got 11% of the alerts. Sharing some of the top-10 slots between districts cut that kind of imbalance from 21% to 14% of alerts. It cost some recall (0.113 to 0.103) and about 80% of the model's gain over the simple yesterday's-outage rule, so they left it off by default as a choice for the utility. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Unfairness usually comes from the data: labels that record an unequal past, groups that are missing or thin, and proxy columns.
- Measure it by splitting results by group and comparing approval rates, both kinds of mistake and what a decision means.
- When groups really differ in how often the outcome happens, these ideas of fairness clash, usually even two at a time. Choose, and write down why.
- Dropping a proxy column rarely removes its effect. Changing the decision often does more.
- Involve the people affected, write a model card and datasheet, and let a person review big decisions.
- A model trained on one population can't be checked on another until you have outcomes from that population.

**Definitions**

- **Protected trait**: a characteristic people shouldn't be judged on, such as gender, ethnicity, religion or age.
- **Proxy**: a column that carries information about a protected trait, such as address standing in for ethnicity.
- **Model card**: a short document saying what a model is for, how it performs for each group and where it shouldn't be used.
- **Datasheet**: a short document describing a dataset: who collected it, how, and who is and isn't in it.

**Practice questions**

1. A clinic's model flags patients for a follow-up visit. In Town A, 40 of 400 patients were really at risk and the model flagged 30 of them, plus 36 who weren't at risk. In Town B, 10 of 400 were at risk and the model flagged 5 of them, plus 39 who weren't. Compare the share of at-risk patients caught and the share of not-at-risk patients wrongly flagged in each town.

    ??? note "Answer"
        Town A: caught 30 / 40 = 75% of at-risk patients, and wrongly flagged 36 / 360 = 10% of the rest. Town B: caught 5 / 10 = 50%, and wrongly flagged 39 / 390 = 10%. Wrong flags are equal, but the model misses at-risk patients in Town B twice as often (50% missed against 25%). With only 10 at-risk patients in Town B, check whether that gap could be chance before acting, but don't ignore it.

2. An insurer uses a model's score to set each customer's price: a score of 5% means a 5% chance of a claim, and the price follows from that. Which idea of fairness matters most here, and why?

    ??? note "Answer"
        Equal meaning. The price is worked out straight from the score, so a 5% score must mean 5% risk for everyone. If 5% really meant 2% for one group, that group would pay too much for the same risk. Equal approval matters less here, because the score sets a price rather than a yes or no.

3. A hospital in Tamale wants to use a model trained on patients in Europe to decide who gets a scan. What would you ask before agreeing?

    ??? note "Answer"
        Has it been tested on patients like those in Tamale, with their real outcomes? How do its mistakes compare across groups there? Without local outcomes you can't know its accuracy or fairness. A safer start is to use it alongside doctors' judgement on a small group, collect outcomes, check results by group, and retrain it on local data before letting it decide anything on its own.

## Further reading

- [Fairness and Machine Learning](https://fairmlbook.org), a free textbook by Barocas, Hardt and Narayanan. The chapter on classification covers the three ideas of fairness and why they clash.
- [Datasheets for Datasets](https://arxiv.org/abs/1803.09010), Gebru and others, the paper that proposed datasheets
- [Model Cards for Model Reporting](https://arxiv.org/abs/1810.03993), Mitchell and others, the paper that proposed model cards
- [Fairness](https://developers.google.com/machine-learning/crash-course/fairness), a short free module from Google's Machine Learning Crash Course
