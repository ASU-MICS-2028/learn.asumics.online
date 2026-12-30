---
title: "Finding a beacon: a simple rule first, then an anomaly detector"
course: information-security-and-incident-response
topic: detection
order: 2
video: {type: mixed, youtube: null}
sources:
  - ProSit 04 Lab Guide 1 (ML for detection), Part C steps 4 to 12 and the protocol template (checking only; the guide's code, features, seed, day split, drift change, budget, data and wording not used). Students wrote a team protocol before modelling, built a rule baseline, trained an Isolation Forest on earlier days, measured both once labels were released, and checked early against late test days for drift
  - usenix.org/system/files/sec22-arp.pdf, Arp et al., Dos and Don'ts of Machine Learning in Computer Security, USENIX Security 2022 (ten pitfalls; 30 papers studied; P3 data snooping with test, temporal and selective snooping; P6 inappropriate baseline, simple models and non-learning methods as baselines; P9 lab-only evaluation, non-stationarity)
  - scikit-learn.org outlier detection guide, section 2.7.3.2 (isolation by random feature and random split value, path length averaged over the forest, shorter paths for anomalies; outlier detection vs novelty detection)
  - scikit-learn.org IsolationForest API page (score_samples, lower is more abnormal; Liu et al. 2008 cited)
  - lamda.nju.edu.cn/publication/icdm08b.pdf, Liu, Ting and Zhou, Isolation Forest, ICDM 2008 (anomalies are few and different), doi 10.1109/ICDM.2008.17
  - attack.mitre.org/tactics/TA0011 (Command and Control tactic description) and attack.mitre.org/techniques/T1568 (Dynamic Resolution, opening sentence; sub-technique T1568.002 Domain Generation Algorithms)
  - All code and data written for this lesson and run with Python 3.14.10, numpy 2.6.0, pandas 3.1.2 and scikit-learn 1.10.0; outputs pasted as printed
  - ML 02-02, ML 04-02, ML 03-04, ML 03-05 and sibling lessons 05-01 and 05-03 (linked, not repeated)
  - Setting invented (Nkabom Ship Supplies, a ship chandler in Kpone, in place of the assigned freight clearing agent, which a Cyber Security Essentials practice question already uses; Kuntanase in the practice questions)
---

# Finding a beacon: a simple rule first, then an anomaly detector

## What you'll learn

What a beacon is and why its timing gives it away. On made-up connections, you'll build a timing rule from past rows only, train an Isolation Forest on earlier days, compare them at fixed alerts a day, and check a later week for drift.

## Before you start

Python with numpy, pandas and scikit-learn. [Reading network logs with Zeek](01-reading-network-logs-with-zeek.md) shows the kind of log imitated here. Machine Learning Essentials covers [data leakage](../../machine-learning-essentials/02-preparing-data/02-data-leakage.md), [precision and imbalance](../../machine-learning-essentials/04-evaluating-models/02-precision-recall-and-imbalance.md), and the [decision trees](../../machine-learning-essentials/03-supervised-learning/04-decision-trees.md) and [forests](../../machine-learning-essentials/03-supervised-learning/05-random-forests-and-boosting.md) behind an Isolation Forest.

## Nii's two mornings a week

Nkabom Ship Supplies is a ship chandler in Kpone, supplying vessels at Tema port. The owner, Naa Korkoi Ashiokai, has twelve office PCs. Nii Nortey looks after them two mornings a week, and the router logs every connection.

Nii has read about a free anomaly detector in scikit-learn, a Python library. Naa Korkoi pays him for half an hour of alerts a day, enough to check two properly. She wants to know if the free tool is worth his mornings, or whether his own rule will do.

## What a beacon is

Malware on a machine usually needs orders, so it calls the attacker's **command-and-control (C2) server** on a timer: "anything for me?". Each call is a **beacon**. MITRE ATT&CK, the public catalogue of attacker behaviour, files this under Command and Control: "The adversary is trying to communicate with compromised systems to control them."

People don't browse every ten minutes all night, so timing is the clue. Attackers know this. Some add **jitter**, a random stretch or squeeze on each wait; some keep moving to new addresses "to evade common detections", which ATT&CK calls Dynamic Resolution (T1568).

## The lab rules

Use only your own computer, or a VM or container on it, with data the code makes up. No malware, no exploit code, leave your antivirus on, and never run detection tests on a network you don't own. [Networks and reconnaissance](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md#permission-first) explains why, including what the [Cybersecurity Act 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) says.

## Step 1: make a month of connections

The script builds 30 days of an office like Nkabom's; the comments explain each part. From day 12, `pc07` (the storekeeper's PC) carries a planted beacon to `pixel-stats.example` every 10 minutes. From day 24 it hops to a new `.example` domain every two hours. Because you planted it, you know the answer, which real logs never tell you.

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # fixed seed: the same table every run
DAY = 86400                      # seconds in a day
rows = []

def add(src, dst, times, out_mean, beacon=0):
    for t in times:
        rows.append((t, src, dst, int(rng.normal(out_mean, out_mean / 10)), beacon))

def every(start, end, gap, jitter):
    """Times from start to end, each gap stretched or shrunk by up to +/- jitter."""
    times, t = [], start
    while t < end:
        times.append(t)
        t += gap * rng.uniform(1 - jitter, 1 + jitter)
    return times

pcs = [f"pc{i:02d}" for i in range(1, 13)]
sites = [f"site{i:02d}" for i in range(1, 26)]
popular = (1 / np.arange(1, 26)) / sum(1 / np.arange(1, 26))  # a few sites get most visits

for d in range(30):
    day0 = d * DAY
    for pc in pcs:
        # browsing between 07:30 and 18:00, less on Sundays
        visits = rng.poisson(10 if d % 7 == 6 else 60)
        for t in rng.uniform(day0 + 7.5 * 3600, day0 + 18 * 3600, visits):
            dst = rng.choice(sites, p=popular) if rng.random() < 0.9 else f"rare{rng.integers(99999)}"
            add(pc, dst, [t], 1500)
        # each PC checks for software updates hourly in office hours
        add(pc, "updates", every(day0 + 8 * 3600, day0 + 17 * 3600, 3600, 0.02), 800)
    # pc03 was left on a public ship-tracking page for Tema: it refreshes every 5 minutes
    add("pc03", "shiptrack.example", every(day0, day0 + DAY, 300, 0.01), 600)
    # the planted beacon on pc07: from day 12, every 10 minutes, all night too
    if d >= 11:
        for start in range(0, DAY, 7200):  # in two-hour blocks
            # from day 24 it moves to a new domain every block
            dst = "pixel-stats.example" if d < 23 else f"px{d + 1}-{start // 7200}.example"
            add("pc07", dst, every(day0 + start + rng.uniform(0, 600), day0 + start + 7200, 600, 0.08), 350, beacon=1)

conn = pd.DataFrame(rows, columns=["ts", "src", "dst", "out_bytes", "beacon"]).sort_values("ts", ignore_index=True)
conn["day"] = (conn["ts"] // DAY + 1).astype(int)
print(len(conn), "connections;", conn["beacon"].sum(), "from the beacon")
```

```text
33889 connections; 2737 from the beacon
```

The `beacon` column is the answer key: the detectors never see it.

## Step 2: one row per pair-day

Nii reviews alerts each morning, so the lab judges each **pair-day**: one machine talking to one destination on one day. Each row holds the day's connections (`n`), the share at night (20:00 to 06:00), the average bytes sent, and how many days the office has known the destination (`dst_age`).

The timing measure is this lesson's own, **steadiness**: the share of gaps between connections within 10% of that day's typical (median) gap. A beacon scores near 1, browsing near 0. Every number on day 17's row comes from day 17 or earlier; `dst_age` looks back to the destination's first day.

```python
def show(df):
    for row in df.round(2).to_dict("records"):
        print("  ".join(f"{k}={v}" for k, v in row.items()))

def steadiness(times):
    """Share of gaps within 10% of the pair's typical (median) gap that day."""
    gaps = np.diff(np.sort(times))
    if len(gaps) < 10:
        return 0.0  # too few gaps to judge
    typical = np.median(gaps)
    return float(np.mean(abs(gaps - typical) <= 0.1 * typical))

conn["night"] = (conn["ts"] % DAY < 6 * 3600) | (conn["ts"] % DAY >= 20 * 3600)
pair_day = conn.groupby(["day", "src", "dst"])
daily = pair_day.agg(n=("ts", "size"), out_bytes=("out_bytes", "mean"),
                     night=("night", "mean"), beacon=("beacon", "max")).reset_index()
daily["steady"] = pair_day["ts"].apply(steadiness).values
first_seen = conn.groupby("dst")["day"].min()  # first day anyone here used this destination
daily["dst_age"] = daily["day"] - daily["dst"].map(first_seen)

print(len(daily), "pair-days")
show(daily[(daily.day == 17) & (daily.n >= 24)][["src", "dst", "n", "steady", "night", "dst_age"]])
```

```text
8206 pair-days
src=pc03  dst=shiptrack.example  n=288  steady=1.0  night=0.42  dst_age=16
src=pc07  dst=pixel-stats.example  n=144  steady=0.95  night=0.42  dst_age=5
```

Only two pairs made 24 or more connections on day 17. The first is `pc03`, which someone left on a public ship-tracking page for Tema that refreshes every 5 minutes, day and night. Of the 8,206 rows, 96 are the beacon's; [Why detectors drown analysts](03-why-detectors-drown-analysts.md) covers what that rarity does to alerts.

## Step 3: a timing rule first

Write the rule and the [alert budget](03-why-detectors-drown-analysts.md#alert-budgets) down before you see any results. Arp and colleagues, who studied 30 security papers, list weak baselines among ten common pitfalls and want simple and non-learning methods in the comparison.

Nii's rule: a pair-day with at least 24 connections and steadiness of at least 0.6 is "regular", and he checks the two most regular each morning. Days 17 to 23 are the test week.

```python
BUDGET = 2  # alerts Nii can check each day

def top(df, score):
    # highest score first; ties broken by name so every run picks the same rows
    ranked = df.sort_values([score, "src", "dst"], ascending=[False, True, True], kind="stable")
    return ranked.groupby("day").head(BUDGET)

def report(name, alerts, first, last):
    a = alerts[alerts.day.between(first, last)]
    days = a[a.beacon == 1].day.nunique()
    print(f"{name}, days {first}-{last}: {len(a)} alerts, beacon caught on "
          f"{days} of {last - first + 1} days, precision {a.beacon.mean():.2f}")

regular = daily[(daily.n >= 24) & (daily.steady >= 0.6)]
rule_alerts = top(regular, "steady")
report("rule", rule_alerts, 17, 23)
```

```text
rule, days 17-23: 14 alerts, beacon caught on 7 of 7 days, precision 0.50
```

**Precision** is the share of alerts that were real; the rest are the ship tracker.

## Step 4: an Isolation Forest trained on earlier days

An **Isolation Forest** (Liu, Ting and Zhou, 2008) is built from random trees, like ML's forests but without labels. Following scikit-learn's guide, each tree picks a feature at random, then a split value at random between its lowest and highest values, and repeats. Odd rows ("few and different", in the paper's words) get cut off in few splits, so a short average path means "probably an anomaly". Train it on days 1 to 16 only:

```python
from sklearn.ensemble import IsolationForest

FEATURES = ["n", "steady", "night", "out_bytes", "dst_age"]
X = daily[FEATURES].assign(out_bytes=np.log1p(daily.out_bytes))  # log1p squashes big byte counts
past = daily.day <= 16
forest = IsolationForest(n_estimators=100, random_state=42).fit(X[past])
daily["oddness"] = -forest.score_samples(X)  # higher = easier to isolate

forest_alerts = top(daily[~past], "oddness")
report("forest", forest_alerts, 17, 23)
print("beacon pair-days inside the training days:", daily[past].beacon.sum())
```

```text
forest, days 17-23: 14 alerts, beacon caught on 7 of 7 days, precision 0.50
beacon pair-days inside the training days: 5
```

A tie, with the forest's other alert also on the ship tracker. The beacon was in five training days; scikit-learn's guide separates **outlier detection** (training data may hold outliers) from **novelty detection** (it's clean), and you rarely know which you have.

## Step 5: check a later week for drift

**Drift** means the data changes after you build the detector. Score days 24 to 30, when the beacon hops domains, with both detectors unchanged.

```python
report("rule", rule_alerts, 24, 30)
report("forest", forest_alerts, 24, 30)
show(forest_alerts[forest_alerts.day == 24][["src", "dst", "n", "dst_age", "oddness"]])
```

```text
rule, days 24-30: 7 alerts, beacon caught on 0 of 7 days, precision 0.00
forest, days 24-30: 14 alerts, beacon caught on 7 of 7 days, precision 0.50
src=pc03  dst=shiptrack.example  n=289  dst_age=23  oddness=0.84
src=pc07  dst=px24-1.example  n=12  dst_age=0  oddness=0.78
```

The rule goes blind: each new domain gets only about 12 calls before the beacon moves on, so no beacon row reaches 24. The forest still catches it on every day. On day 24, 90 of the 310 rows are brand-new destinations, mostly one-off browsing; the beacon's also have steady timing. Arp and colleagues warn against judging a detector only in the lab; a common case ignores how the data keeps changing.

## What Nii tells Naa Korkoi

On this data the free tool earned its place in the later week, where the rule saw nothing. Both waste an alert a day on the ship tracker, a [benign trigger](03-why-detectors-drown-analysts.md#false-alarms-and-benign-triggers), so the cheapest fix is closing that browser tab. Made-up data is kinder than a real office, so next he repeats the test on Nkabom's own router log (readers: use your own router).

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

In a machine-learning lab, students got a table of network connections with a hidden beacon and wrote down how they would judge a detector before any modelling. They then compared a simple rule with an Isolation Forest trained on earlier days, checked later days for drift and went through Arp and colleagues' ten pitfalls.

## Revision

**Key points**

- A beacon is malware checking in with its command server on a timer. Jitter and hopping domains hide it.
- Fix the rule, features and alert budget before you see results, build the simple rule first, and compare both at the alerts people can check.
- Each day's features come only from that day or earlier, and the test days stay out of training.
- An Isolation Forest flags rows that random splits cut off quickly. A forgotten web page is odd too.
- Test again on a later period: here the rule failed once the beacon hopped domains.

**Definitions**

- **Beacon**: a regular call from compromised software to the attacker's command-and-control server, asking for orders.
- **Pair-day**: one machine talking to one destination on one day, the row each detector scores.
- **Isolation Forest**: an anomaly detector that scores each row by how few random splits it takes to isolate it.
- **Drift**: a change in the data, normal or attacker, after a detector was built.

**Practice questions**

1. At a rabbit farm in Kuntanase, the owner's nephew copies Nii's rule. After the first week he lowers the steadiness threshold from 0.6 to 0.4 "because it catches more". Who should pick the threshold, and when?

    ??? note "Answer"
        The person answering the alerts knows what a regular job looks like, so the nephew can propose it, but from the training days alone and written down before the test. Lowering it after seeing which alerts were real tunes the rule to the answer. If 0.4 looks better, record it as a change and test it on a fresh week, within his budget.

2. A classmate trains the forest on all 30 days and reports that it catches the beacon on 7 of 7 later days. Should Naa Korkoi trust that?

    ??? note "Answer"
        No: the test days were in the training data, which Arp and colleagues call test snooping (see [temporal leakage](../../machine-learning-essentials/02-preparing-data/02-data-leakage.md#it-comes-from-the-future)). The honest run also got 7 of 7 here, but you only know that because you ran it; with other data the snooped number could flatter a forest that would fail.

3. Naa Korkoi asks Nii to check only one alert a day. What happens, and what would you suggest?

    ??? note "Answer"
        With one slot the ship tracker wins every day, so both detectors catch the beacon on 0 of 7 days in each week. Closing the tab, or listing the page as a known job, frees the slot. Three a day lifts the forest's later-week precision to 0.67, but that's a budget decision, made before the next test.

## Further reading

- Arp et al., [Dos and Don'ts of Machine Learning in Computer Security](https://www.usenix.org/system/files/sec22-arp.pdf) (USENIX Security 2022), the ten pitfalls
- scikit-learn, [Novelty and outlier detection](https://scikit-learn.org/stable/modules/outlier_detection.html), including Isolation Forest, and the [IsolationForest reference](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html)
- Liu, Ting and Zhou, [Isolation Forest](https://www.lamda.nju.edu.cn/publication/icdm08b.pdf) (ICDM 2008), the original paper
- MITRE ATT&CK, [Command and Control](https://attack.mitre.org/tactics/TA0011/) and [Dynamic Resolution](https://attack.mitre.org/techniques/T1568/)
