---
title: "MLOps: putting a model into production"
course: cloud-computing
topic: iot-edge-and-ml
order: 3
video: {type: mixed, youtube: null}
sources:
  - School/Cloud Computing/prosit 3/week13_lab_Students.docx (Lab 13 Parts A to E and homework extension; naive baseline first, MLflow tracking and registry, FastAPI endpoint, predictions joined to later actuals, retrain threshold, retrain-and-promote sketch)
  - School/lessons/cloud-taught.md (MLOps taught in Lab 13 only, no lecture or slides; SageMaker never used in class)
  - cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning (lifecycle, retraining triggers, data and concept drift)
  - mlflow.org/docs/latest/ml/model-registry (versions and registry)
  - docs.aws.amazon.com/sagemaker (model registry, real-time, serverless and batch transform inference, Model Monitor)
  - arxiv.org/abs/1810.03993 (model cards)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 deploy/ml/register_model.py (S3 registry with card.json per version; live only if it beats the naive baseline and its MAE is within 2% of the live version's, otherwise candidate)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 ml/README.md, ml/artifacts/registry.json, ml/artifacts/summary.json, ml/sca_ml/registry.py (flood-1 production, flood-2 shadow with litter features, precision 0.94 recall 0.57 vs 0.91 and 0.65; shadow predictions never shown to officers; simulated data)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 decisions/32-drift-log.md, ml/drift.py, evidence/lab13/32-drift-run.txt, ml/models/pm25-forecast.json (retrain line 9.62, 7-day average above it 3 days in a row; replay 21 Oct to 2 Dec 2026 fired 14-18 and 20-24 Nov, 6.29 at the end; first version used 10.8 and said no drift)
---

# MLOps: putting a model into production

## What you'll learn

What it takes to turn a model that works once in a notebook into a service that keeps working: the steps of the machine learning lifecycle, versioning data and models, the ways to serve predictions, and how to spot when a live model has quietly gone wrong.

## Before you start

You should know what a CI/CD pipeline does, from [DevOps and CI/CD pipelines](../08-devops-and-automation/01-devops-and-ci-cd.md), and how to watch a live service, from [Monitoring, golden signals, SLOs and error budgets](../09-running-at-scale/02-monitoring-and-slos.md). It helps to know what training and testing a model means, from [What machine learning is](../../machine-learning-essentials/01-foundations/01-what-is-machine-learning.md).

## A model that worked in August

You run an ice factory on the edge of Kintampo. Truck drivers on the Kumasi to Tamale road buy bags of ice for their coolers. Freeze too little and they go to the next factory; freeze too much and it fills the cold room you pay to run.

In August your nephew trains a model in a notebook: a linear regression (a straight-line fit) that predicts tomorrow's sales from today's sales, tomorrow's midday temperature forecast and whether tomorrow is market day. Tested on the last 11 days of August, it's off by 44 bags on average. The simplest guess, "tomorrow sells what today sold", is off by 70. Every evening he runs it and texts you a number.

By March he's back at school and someone else runs it on another laptop. One evening it says 3,100 bags, more than the factory has ever sold in a day. Nobody can say which copy of the notebook this is or which data trained it.

So what does it take to keep a model working after the day it's trained?

## From a notebook to a service

The August notebook had five gaps:

- it read a CSV file someone exported once, so it never saw new data;
- only a person could run it, so on evenings nobody did, there was no forecast;
- nothing recorded which data and settings made the model;
- nobody compared its predictions with real sales;
- retraining meant someone remembering how.

**MLOps** (machine learning operations) is the practice of closing those gaps. It takes DevOps habits and adds what's special about ML: the code can stay the same while the data changes under it, and a model can get worse without a single error message.

## The ML lifecycle

A model in production goes round a loop.

```mermaid
flowchart LR
    D[Data] --> T[Train]
    T --> E[Evaluate]
    E -->|beats baseline| R[Register]
    E -->|loses| T
    R --> P[Deploy]
    P --> M[Monitor]
    M -->|drift or decay| D
```

Data: pull it from where it lives (the sales database, the weather service), and check it on the way in: no missing days, temperatures between, say, 15 and 45 degrees.

Train: run the same script from a commit in Git, so anyone can rerun it and get the same model.

Evaluate: test on data the model never saw. For anything over time, train on the earlier days and test on the later ones; a random shuffle lets the model peek at the future, a form of [data leakage](../../machine-learning-essentials/02-preparing-data/02-data-leakage.md). Then compare with a **naive baseline**, the simplest guess anyone could make without a model. If the model can't beat it, it doesn't ship, and saying so is a perfectly good result.

Cloud providers sell each step as a service. AWS SageMaker has training jobs, a model registry, real-time endpoints, batch jobs and a drift monitor (Model Monitor); Google's Vertex AI and Azure Machine Learning are similar. Or build the loop from open-source parts, like MLflow and a small web service.

## Versioning data and models

A trained model comes from three things: the code, the data and the settings (like how many past days it looks at). Git versions the code. The other two are on you.

For data, never overwrite. Save each training set under a dated name in object storage, like `training/2026-08-31/sales.csv`, and record its hash (a short code that changes if a single byte changes).

For models, keep a **model registry**: a list of every trained version with its scores, where it came from and its role. Common roles are:

- production: the one whose predictions are used;
- shadow: fed the same live inputs, its predictions recorded but never used, so you can compare it with production on real data;
- candidate: tested, but not good enough to promote;
- retired: replaced, kept so you can roll back.

MLflow, which we used in the lab, logs each run's settings and scores and keeps a registry, so a service can load "version 3 of the ice forecast" by name.

Each version should carry a **model card**, a short note on what the model is for, how it was trained, how it scored and its limits (the [fairness lesson](../../machine-learning-essentials/04-evaluating-models/03-fairness-and-responsible-ml.md) says more).

## Serving predictions

**Batch prediction** runs the model on a schedule over a whole set of inputs and saves the answers. The factory plans once a night, so a job at 8 p.m. that writes tomorrow's number to the database is all it needs.

A **real-time endpoint** is a web address that takes one input and answers within a second or so. A WhatsApp bot where a driver asks "will there be 50 bags at 3 p.m.?" needs one, because the question can come at any time. In Lab 13 we built one: a small FastAPI service with a `/health` route and a `/predict` route.

| | Batch | Real-time endpoint |
|---|---|---|
| When it runs | on a schedule | on each request |
| Cost | pay for the run | pay while it's ready |
| Good for | nightly plans, scoring every customer | apps, chat bots, fraud checks at payment |

What runs the model is a separate choice. A [serverless function](../07-serverless-and-events/01-serverless.md) suits a small model called now and then, but the first call after a quiet spell waits while the model loads. A [container](../03-containers-and-microservices/01-virtual-machines-and-containers.md) that stays running suits a big model or steady traffic, but you pay all day.

A new model version is a release like any other, so [canary releases and rollbacks](../08-devops-and-automation/01-devops-and-ci-cd.md) apply to it too.

## How a live model goes wrong

Watch the service itself with [the golden signals](../09-running-at-scale/02-monitoring-and-slos.md). But models also fail quietly: the endpoint answers in 40 milliseconds with a 200 OK, and the answer is nonsense.

**Data drift** is when the inputs stop looking like the training data. In March, Kintampo's midday temperatures sit around 34 degrees. The model only saw August's 25 to 29, so it stretches its line and hopes.

**Concept drift** is when the link between inputs and answer changes while the inputs look normal. Say a new factory opens on the Techiman road and takes some of your drivers. The slow fall in accuracy that follows is called **model decay**.

A broken pipeline can look like drift. The 3,100 bags came from a new weather service that sent Fahrenheit: 80 instead of 27. The fix is an input check, not a new model.

The surest sign is the model's error, but the real answer can take a year to arrive (think of a loan). Inputs arrive at once, so watch them.

## A drift check in plain Python

One common score for "has this input moved?" is the **population stability index** (PSI). Split the training values into a few equal-sized groups and see what share of the live values lands in each:

$$\text{PSI} = \sum_{\text{groups}} (a - e) \ln\frac{a}{e}$$

where \(e\) is a group's share in the training data and \(a\) its share in the live data. Matching shares give 0. Here are the factory's temperature inputs, ten days at a time:

```python
from math import log
from statistics import mean

# Midday temperature (degrees C) on the 20 August days the model learnt from.
august = [26.1, 27.4, 25.8, 28.0, 26.9, 27.7, 25.2, 26.5, 28.3, 27.1,
          26.0, 25.6, 27.9, 26.8, 27.3, 28.6, 26.2, 25.9, 27.0, 26.6]

# What the live service saw, ten days at a time.
live = {
    "early september": [26.3, 27.5, 25.7, 27.9, 26.7, 28.2, 25.5, 27.0, 26.4, 27.6],
    "late september":  [26.5, 27.8, 26.0, 28.1, 27.5, 26.9, 28.4, 27.2, 25.4, 27.9],
    "march":           [33.8, 34.6, 32.9, 35.1, 34.0, 36.0, 34.9, 33.1, 35.4, 34.2],
    "new feed":        [79.0, 81.3, 78.4, 82.4, 80.4, 81.9, 77.4, 79.7, 82.9, 80.8],
}


def edges_from(values, bins=4):
    """Cut points that split the training values into equal-sized groups."""
    s = sorted(values)
    return [s[len(s) * i // bins] for i in range(1, bins)]


def shares(values, edges):
    counts = [0] * (len(edges) + 1)
    for v in values:
        counts[sum(v >= e for e in edges)] += 1
    return [max(c / len(values), 0.0001) for c in counts]   # avoid log(0)


def psi(expected, actual, bins=4):
    """Population stability index: how far actual's spread has moved from expected's."""
    edges = edges_from(expected, bins)
    e, a = shares(expected, edges), shares(actual, edges)
    return sum((ai - ei) * log(ai / ei) for ei, ai in zip(e, a))


def verdict(score):                 # a common rule of thumb, not a law
    if score < 0.1:
        return "stable"
    if score < 0.25:
        return "watch it"
    return "drifted"


print(edges_from(august), round(mean(august), 1))   # [26.1, 26.9, 27.7] 26.8
for name, values in live.items():
    score = psi(august, values)
    print(name, round(mean(values), 1), round(score, 2), verdict(score))
# early september 26.9 0.04 stable
# late september 27.2 0.23 watch it
# march 34.4 6.91 drifted
# new feed 80.4 6.91 drifted
```

A common rule of thumb: below 0.1 is stable, 0.1 to 0.25 is worth watching, above that has drifted. Late September's average barely moved, but 4 of its 10 days landed in the hottest group (2.5 expected) and fewer in the cooler two, so the score rose to 0.23. March and the new feed both put every day in the top group, which is the most PSI can measure with four groups, so both score 6.91: it can't tell 34 from 80. The means tell them apart. 34 degrees is a hot month in Kintampo; 80 is a unit mistake. Retrain for the first, fix the feed for the second.

## When to retrain

Four common triggers:

- a schedule, such as the first of every month (simple, but blind to what changed);
- the error crossing a line, such as the model doing worse than the naive baseline several days in a row, so one strange day can't set it off;
- an input drifting, as in the PSI check;
- a change you know about: a new bag size, a new price, a new competitor.

Whatever the trigger, the new model passes the same gate as the first: test it on recent unseen data against the baseline and the production model, and promote it only if it wins. Retraining on bad data teaches the model the bad data, so the Fahrenheit week gets thrown out, not learnt from.

## In the course

We learnt this in a lab only, Lab 13; there was no lecture or slides on MLOps, and SageMaker never came up. The lab asked each team to pick one ML feature for the third prosit, a smart-city system for Accra built on sensor data. In one session we built a naive baseline, trained a model to beat it, tracked runs in MLflow, served it behind a FastAPI endpoint, and logged each prediction to compare with the real reading later. Losing to the baseline and saying so was an accepted result.

- Group 1 built their own model registry in S3. Their `register_model.py` saves every trained version with a card, and puts a version live only if it beats the naive baseline and its error is no worse than the live version's (allowing 2%). Otherwise it's kept as a "candidate". [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2 trained two versions of their flood-risk model. The second added litter features and scored precision 0.94 and recall 0.57, against the first's 0.91 and 0.65. It didn't beat the first, so their registry runs it in shadow: its predictions are recorded but never shown to officers. All their models were trained and tested on simulated data. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 set a retrain rule for their PM2.5 (fine dust) forecast: retrain when the 7-day average error stays above 9.62 µg/m³, the error of the best naive guess in the model's test, 3 days in a row. Replaying the model over 21 Oct to 2 Dec 2026, for forecasts 1 to 24 hours ahead the rule fired twice in November, then the 7-day average fell back to 6.29 by 2 Dec without a retrain. Their own conclusion: a retrain then would mostly have chased a bad week. A first version, which compared against a weaker guess (10.8 µg/m³) and scored fewer of the forecasts, reported no drift at all. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- A notebook proves a model can work. MLOps keeps it working: fresh data, automatic runs, versions, monitoring and retraining.
- The lifecycle is a loop: data, train, evaluate, register, deploy, monitor, and back. A model that can't beat a naive baseline doesn't ship.
- Version the data and settings as well as the code. A registry holds each version, its scores and its role; a model card says what it's for and its limits.
- Batch suits work on a schedule; a real-time endpoint suits questions that arrive one at a time. Serverless suits small models called now and then; a running container suits big models or steady traffic.
- Models fail quietly. Watch inputs for drift, compare predictions with real answers for decay, and check inputs on the way in so a pipeline bug isn't mistaken for either.

**Definitions**

- **MLOps**: training, releasing, watching and retraining ML models in a repeatable, mostly automated way.
- **Naive baseline**: the simplest guess anyone could make without a model, such as "tomorrow is like today".
- **Model registry**: a record of every trained model version, with its scores, how it was made and its role.
- **Model card**: a short note with a model saying what it's for, how it was trained, how it scored and its limits.
- **Batch prediction**: running the model on a schedule over many inputs and saving the answers.
- **Real-time endpoint**: a web address that returns a prediction for one input on request.
- **Data drift**: live inputs no longer looking like the training data.
- **Concept drift**: the link between the inputs and the right answer changing.
- **Model decay**: a live model's accuracy falling over time.
- **Population stability index (PSI)**: a score for how far a value's spread has moved from the training data.

**Practice questions**

1. A bank's model scores every loan application overnight so staff can review them in the morning. A second model checks each mobile-money transfer for fraud before it goes through. Which should be batch and which a real-time endpoint?

    ??? note "Answer"
        Loan scoring can be batch: nobody waits, and a nightly job is cheap and easy to rerun. The fraud check must be a real-time endpoint: each transfer arrives on its own and the customer is waiting.

2. A maize price model's error has been creeping up for two months. Its inputs (rainfall, last week's price, fuel price) all pass their PSI checks as stable. What kind of problem is this most likely to be, and what would you do?

    ??? note "Answer"
        Concept drift: the inputs look as they did, but their link to the price has changed (a new buyer in the market, say). Retrain on recent data, and promote the new version only if it beats both the old one and the naive baseline on data it never saw.

3. Your nightly drift check gives one input a PSI of 7. Its training average was 12; this week's average is 12,000. Should the retrain trigger fire?

    ??? note "Answer"
        No. A jump by a factor of 1,000 is almost certainly a pipeline problem, such as a unit change (grams to milligrams), not a change in the world. Retraining would teach the model the mistake. Fix the feed, add an input check, and throw out the affected days.

## Further reading

- [MLOps: continuous delivery and automation pipelines in machine learning](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning), Google Cloud's guide, from a manual notebook to a full pipeline
- [Rules of machine learning](https://developers.google.com/machine-learning/guides/rules-of-ml), Google's practical advice, including starting with a simple baseline and watching live models
- [MLflow model registry](https://mlflow.org/docs/latest/ml/model-registry/), the docs for the tool we used in the lab
- [Amazon SageMaker Model Monitor](https://docs.aws.amazon.com/sagemaker/latest/dg/model-monitor.html), how one cloud provider checks live inputs and predictions for drift
- [Model cards for model reporting](https://arxiv.org/abs/1810.03993), the open paper that proposed model cards
- [Hidden technical debt in machine learning systems](https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html), on why the model is a small part of a production ML system
