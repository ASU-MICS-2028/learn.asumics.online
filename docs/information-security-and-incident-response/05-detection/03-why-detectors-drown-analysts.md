---
title: "Why detectors drown analysts: base rates, benign triggers and vendor claims"
course: information-security-and-incident-response
topic: detection
order: 3
video: {type: presenter, youtube: null}
sources:
  - ProSit 04 Lab Guide 1 on machine learning for detection, Part A1 (why detection is hard, after Sommer and Paxson), Part A3 to A5 (measures, the base-rate fallacy worked, benign triggers and alert fatigue after Alahmadi et al.), the scenario, Part D1 (playbook entry recording true, false or benign trigger; a three-sentence answer to the company head); checking only, its example numbers, scenario and wording not reused
  - Axelsson, The base-rate fallacy and the difficulty of intrusion detection, ACM TISSEC 3(3), 186-205, August 2000, DOI 10.1145/357830.357849; abstract read via Crossref (the false alarm rate is the limiting factor; it must be perhaps unattainably low); full text not read, cited only
  - Sommer and Paxson, Outside the Closed World, IEEE Symposium on Security and Privacy 2010, author PDF on icir.org (sections III-A outlier detection and the closed world assumption, III-B high cost of errors, III-C semantic gap, III-D diversity of traffic and aggregation, III-E evaluation data incl. DARPA 1998 and 1999 and KDD Cup, IV-B and IV-C narrow scope and simpler approaches)
  - Alahmadi, Axon and Martinovic, 99% False Positives, USENIX Security 2022, open PDF (survey n=20, interviews n=21; 45% of survey respondents under 5K alerts daily; one in 100 alerts a real threat for one participant; benign triggers defined as true alarms the organisation chooses to ignore for a business reason; vendors and researchers should separate false alarms from benign triggers; alarm burnout and desensitisation; REACT properties)
  - Arp et al., Dos and Don'ts of Machine Learning in Computer Security, USENIX Security 2022, open PDF (pitfalls P1 sampling bias, P7 inappropriate performance measures, P8 base rate fallacy, P9 lab-only evaluation)
  - ML 04-02, Cyber 06-05 and 05-02 (linked, not repeated)
---

# Why detectors drown analysts: base rates, benign triggers and vendor claims

## What you'll learn

Why a detector that is right 99.5% of the time can bury you in false alarms, why anomaly detection on networks is hard, what a benign trigger is, how to set an alert budget, and how to read a vendor's accuracy figure.

## Before you start

You need precision and recall from Machine Learning Essentials' [Confusion matrix, precision, recall and imbalanced data](../../machine-learning-essentials/04-evaluating-models/02-precision-recall-and-imbalance.md). Cyber Security Essentials' [Intrusion detection, honeypots and wireless security](../../cyber-security-essentials/06-network-security/05-intrusion-detection-and-wireless.md) explains intrusion detection, and signature against anomaly detection.

## A week at Abrabopa Provisions

Abrabopa Provisions is a wholesaler in Manso-Nkwanta. It sells rice, oil, sugar and soap by the carton to small shops. The owner, Boakyewaa Bonsu, has six office computers, two tills, a small server for stock and invoicing, and Wi-Fi her van drivers' phones use to sync orders.

Yaw Gyasi, an IT contractor she pays to visit on Mondays, looks after all of it. On a Monday in June he switched on the intrusion detection feature of the office's new firewall box. Its brochure said it "detects 95% of attacks, with a false alarm rate below 0.5%".

The box sees about 50,000 connections a day (a connection is one computer talking to another). By his next visit there were about 1,800 alerts. He opened the first 40. Not one was an attack.

Yaw wanted to know why a box that is right more than 99% of the time was wrong about almost everything it showed him.

## The base-rate fallacy, worked

Suppose that on a bad day at Abrabopa, 5 of the 50,000 connections belong to an attacker. The **base rate** is the share of all events that are attacks (here 5 in 50,000, or 1 in 10,000). (Most days it's zero, which is worse.) Take the brochure at its word: it catches 95% of attack connections and wrongly flags 0.5% of normal ones.

```mermaid
flowchart TD
    A["50,000 connections in a day"] --> B["5 from an attacker"]
    A --> C["49,995 normal"]
    B --> D["4.75 alerts: real"]
    B --> E["0.25 missed"]
    C --> F["about 250 alerts: false"]
    C --> G["49,745 left alone"]
```

The real alerts are \(5 \times 0.95 = 4.75\). The false ones are \(49{,}995 \times 0.005 \approx 250\). So of about 255 alerts a day, under 5 are real:

$$\text{precision} = \frac{4.75}{4.75 + 250} \approx 1.9\%$$

About 1 alert in 54 is worth Yaw's time. Yet the box's accuracy, counting every correct "attack" and "fine", is \((4.75 + 49{,}745) / 50{,}000 \approx 99.5\%\).

Stefan Axelsson's 2000 abstract says that, under reasonable assumptions, the false alarm rate limits how well an intrusion detection system can work, since making alarms likely to be real needs a false alarm rate that may be out of reach. The **base-rate fallacy** is judging a detector by its rates while ignoring how rare the thing it hunts is.

Keeping the 95% catch rate, here is how far the false alarm rate would have to fall:

| False alarm rate | False alerts a day | Share of alerts that are real | Accuracy |
|---|---|---|---|
| 0.5% (the brochure) | 250 | 1.9% | 99.5% |
| 0.1% | 50 | 8.7% | 99.9% |
| 0.01% | 5 | 48.7% | 99.99% |
| 0.001% | 0.5 | 90.5% | over 99.99% |

For even odds per alert, the box may wrongly flag only about 1 normal connection in 10,500, fifty times better than the brochure.

## Why anomaly detection is hard on networks

A cleverer box might learn what normal looks like and flag anything odd. Robin Sommer and Vern Paxson asked why such systems were rarely used in real networks (IEEE Symposium on Security and Privacy, 2010).

Machine learning is good at sorting things into classes it has seen plenty of, like spam and not-spam. A detector hunting new attacks has no examples of them, so it learns only normal, and needs a near-perfect picture of it.

Normal traffic also varies more than people expect, over seconds to hours. At Abrabopa, month-end invoicing or a phone updating itself looks "unusual" once.

They also name a semantic gap, between "this is unusual" and "this is an attack, and here is what to do". And they found evaluation harder than building the detector, because the public datasets of the time (traffic from 1998 and 1999, and the KDD Cup set made from it) were synthetic and out of date.

Their advice is to define exactly which attacks you want to find, and to check whether a simpler method works as well. [Finding a beacon](02-finding-a-beacon.md) does that, with a rule first and an anomaly detector second.

## False alarms and benign triggers

Yaw's 40 alerts fell into two kinds. A few were the rule going wrong. A signature for a known piece of malware matched a byte pattern inside a compressed photo in a supplier's catalogue PDF. That is a **false alarm**.

Most were different. The invoicing program needs an old version of Java (a layer many programs run on), so the stock server keeps it, and a rule for vulnerable Java versions kept firing. The same program sends its password to the supplier's price server unencrypted, and a rule for passwords in the clear fired, correctly. Each rule saw what it was built to see.

Bushra Alahmadi, Louise Axon and Ivan Martinovic surveyed 20 people in security operations centres (SOCs, teams that watch alerts all day) and interviewed 21 (USENIX Security, 2022). The title echoes one interviewee who said 99% of the alarms they raised were false positives. But analysts described most of these as **benign triggers**: true alarms that the organisation chooses to ignore for a business reason (one of their examples was old Java versions). They want vendors and researchers to count the two separately, since lumping them together makes a working tool look broken.

The difference changes what Yaw does. A false alarm means fix or replace the rule. A benign trigger means a narrow exception (this server, this Java version, until the invoicing program is replaced, reviewed monthly). Turning the whole rule off would also hide an old Java version turning up on a till, where nothing needs it. And both triggers are still weaknesses, so they go in the risk register too.

## Alert budgets

Alahmadi et al. also say checking alarms is tedious and can lead to burnout, then desensitisation, where people stop looking properly. An **alert budget** guards against that: the number of alerts a day your people can check properly, written down and used to set the detector. Between visits Yaw is paid for an hour a day of checking alerts remotely, and a careful check takes him five minutes, so his budget is 12.

With a bad day's 4.75 real alerts inside it, there's room for about 7 false ones: a false alarm rate of about 0.015%, more than thirty times below the brochure's. If the box can't reach that, Yaw can narrow what it watches (only the server and tills, say), or read only the 12 highest-scoring alerts and accept that some real ones fall below the line.

Then track alerts per person per day, and the share real, false or benign. What happens once an alert is real belongs in your [playbooks and severity scale](../01-managing-security/03-plans-playbooks-and-severity.md).

## Reading a vendor's accuracy claim

Five questions, drawn from the papers above and from Daniel Arp and colleagues (USENIX Security, 2022):

1. The false alarm rate is per what: connection, packet, device per day? Multiply by your daily volume and compare with your budget.
2. What base rate did the test have? A test set where 1 connection in 10 is an attack flatters any detector you then run where it's 1 in 10,000. Arp et al. call ignoring this the base-rate fallacy (P8).
3. Is the headline accuracy, or an area under a curve (AUC, one number summing a curve over every threshold)? Arp et al. warn that accuracy alone hides the true and false alarms, and that even ROC curves (catch rate plotted against false alarm rate) can mislead when false alarms must stay low (P7). Ask for precision at your base rate ([ML 04-02](../../machine-learning-essentials/04-evaluating-models/02-precision-recall-and-imbalance.md#scoring-every-threshold-at-once) explains why).
4. Whose traffic, and how old? A lab test or an old dataset says little about a wholesaler's network this year (P1 and P9).
5. How were benign triggers counted? Scored as correct, each still costs you five minutes.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital. Before a lab on spotting a beacon in connection logs, they read notes on why machine learning detection is hard, the base-rate fallacy and benign triggers, and were asked to work out what a vendor's published figures would mean at the lender's traffic volume. At the end they wrote a detection playbook entry recording whether each alert was true, false or a benign trigger, and a short answer for the lender's head, from their own sums and lab results, on whether the vendor's product would fix the team's alert problem.

## Revision

**Key points**

- When attacks are rare, false alarms swamp real ones even at a false alarm rate that sounds tiny (Axelsson, 2000). Work out precision at your own base rate and volume.
- Sommer and Paxson (2010): anomaly detectors learn only normal, traffic varies a lot, and a detector can say something is odd but not what it means or what to do (the semantic gap). Define the target and try a simple rule first.
- Alahmadi et al. (2022): most SOC "false positives" are benign triggers. Fix false alarms; give benign triggers narrow, reviewed exceptions.
- Set an alert budget from the time people have, and turn a vendor's rates into alerts a day on your network.

**Definitions**

- **Base rate**: the share of all events that are attacks (here 5 in 50,000).
- **Base-rate fallacy**: judging a detector by its rates while ignoring how rare attacks are, and so overrating how many alerts are real.
- **False alarm**: an alert where the rule or model went wrong.
- **Benign trigger**: a true alarm, matching what the rule looks for, that the organisation chooses to ignore for a business reason (Alahmadi et al.).
- **Alert budget**: the number of alerts a day the people on duty can check properly, used to set the detector.

**Practice questions**

1. A donkey-cart hire firm in Daboya has a rule that catches 80% of attack connections and wrongly flags 0.2% of normal ones. Its network sees about 8,000 connections a day, and on a bad day perhaps 4 are an attacker's. The manager wants the rule gone. Argue both sides.

    ??? note "Answer"
        Real alerts \(4 \times 0.8 = 3.2\); false ones \(7{,}996 \times 0.002 \approx 16\); precision about 17%. For dropping it: on the many days with no attack, all 16 alerts are false and people stop reading. For keeping it: 19 alerts a day may fit one person's budget. Keep it if someone has the time, and review a few weeks of alerts.

2. At a Daboya transport yard, the accounts software's supplier connects every Thursday with a remote-support tool, and a "remote access tool" rule fires each time. The manager wants the rule off. What would you do?

    ??? note "Answer"
        A benign trigger. Turning the rule off hides an attacker using the same kind of tool; a narrow exception (this tool, this computer, Thursday afternoons) keeps it for everything else. But a stolen supplier account arrives inside the exception, so review it.

3. A salesperson in Daboya offers a detection service that "detects 99% of attacks", with no false alarm rate given. What would you ask, and is the claim worth anything on its own?

    ??? note "Answer"
        Ask the false alarm rate per event (then multiply by your volume), the attack share in the test data, and how benign triggers were counted. A box that alarms on everything detects 100%. Accuracy wouldn't settle it either: a box that never alarms scores over 99.9% when fewer than 1 event in 1,000 is an attack. On its own the claim tells you only that misses may be few.

## Further reading

- Robin Sommer and Vern Paxson, [Outside the Closed World: On Using Machine Learning for Network Intrusion Detection](https://www.icir.org/robin/papers/oakland10-ml.pdf) (IEEE Symposium on Security and Privacy, 2010), the authors' own copy
- Bushra Alahmadi, Louise Axon and Ivan Martinovic, [99% False Positives: A Qualitative Study of SOC Analysts' Perspectives on Security Alarms](https://www.usenix.org/conference/usenixsecurity22/presentation/alahmadi) (USENIX Security 2022, open access)
- Daniel Arp and colleagues, [Dos and Don'ts of Machine Learning in Computer Security](https://www.usenix.org/conference/usenixsecurity22/presentation/arp) (USENIX Security 2022, open access)
- Stefan Axelsson, [The base-rate fallacy and the difficulty of intrusion detection](https://doi.org/10.1145/357830.357849), *ACM Transactions on Information and System Security* 3(3), 2000 (publisher page)
