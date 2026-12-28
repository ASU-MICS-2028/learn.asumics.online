---
title: "The nines: availability maths and disaster recovery"
course: cloud-computing
topic: scale-and-failure
order: 2
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/lectures/week02_lecture.pptx (slides 10 to 13)
  - School/Cloud Computing/final exam/index.html (formulas table, DR strategies)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 9.md (summary, 06:35 to 07:08)
  - School/Cloud Computing/Papers/Cloud_Load_Balancers_Need_to_Stay_Off_the_Data_Path.pdf (section on Alibaba's dual-zone setup)
  - aws.amazon.com/compute/sla (Region-Level 99.99%, Instance-Level 99.5%, 10% credit)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 docs/runbooks/disaster-recovery.md (drill), docs/adr/0005-hosting-delivery-and-operations.md (RPO)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 README.md, backend/sca_backend/uptime.py
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 scripts/verify-backup-restore.sh
---

# The nines: availability maths and disaster recovery

## What you'll learn

How to turn "99.9% available" into hours of downtime, how to work out the availability of a whole system from its parts, why a second copy helps so much, and how to plan for the day something big breaks: how long you can be down (RTO) and how much data you can lose (RPO).

## Before you start

You should know what fault tolerance and redundancy mean: a system that keeps working when one part fails, usually because there's a second copy. [Scalability, elasticity and fault tolerance](01-scalability-elasticity-fault-tolerance.md) covers those. Basic percentages and multiplication are all the maths you need.

## Four parts, each "three nines"

You're building an app that lets traders at Kejetia market take orders and get paid by mobile money. A customer's order passes through four parts: a load balancer (the front door that hands each request to a server), one app server, a database, and the mobile-money payment service. You check each one's promise. Every part says 99.9% available, or "three nines".

The 0.1% left over is the time each part may be down: about 9 hours a year each.

But you have four of them, and an order needs all four. Over a year, the app as a whole should expect about 35 hours down. That's a day and a half of traders who can't take orders.

Where did the extra 26 hours come from, and how do you get them back? The rest of this lesson answers both.

## From nines to downtime

Availability is the share of time a system is working. To turn it into downtime, take what's left over and multiply by the length of time you care about:

$$\text{downtime} = (1 - A) \times \text{time}$$

A year has \(365 \times 24 = 8{,}760\) hours. For three nines:

$$(1 - 0.999) \times 8{,}760 = 0.001 \times 8{,}760 = 8.76 \text{ hours}$$

A 30-day month has \(30 \times 24 \times 60 = 43{,}200\) minutes, so three nines allows \(0.001 \times 43{,}200 = 43.2\) minutes a month.

Here's the same sum for each number of nines:

| Availability | Name | Down per year | Down per 30-day month |
|---|---|---|---|
| 99% | two nines | 3.65 days | 7.2 hours |
| 99.9% | three nines | 8.76 hours | 43.2 minutes |
| 99.99% | four nines | 52.6 minutes | 4.3 minutes |
| 99.999% | five nines | 5.3 minutes | 26 seconds |

Each extra nine cuts the allowed downtime by ten. Going from 99% to 99.9% means finding and fixing whatever caused most of your 3.65 days. Going from 99.99% to 99.999% means every fault in a whole year has to be spotted and fixed within about 5 minutes in total, which only automatic failover can manage. (Some tables use a year divided by 12 for a month, so you'll also see 43.8 minutes for three nines.)

## Parts in a row: multiply

When every part has to work for the system to work, the parts are in **series**. The system is up only when all of them are up at once. If the parts fail separately, you multiply their availabilities:

$$A_{\text{series}} = A_1 \times A_2 \times \dots \times A_n$$

For the market app's four parts:

$$0.999 \times 0.999 \times 0.999 \times 0.999 \approx 0.99601$$

That's 99.6%. The time left over is \(0.00399 \times 8{,}760 \approx 35\) hours a year. Adding the four parts' downtime (\(4 \times 8.76 = 35.04\) hours) gives almost the same answer, because outages this rare hardly ever overlap.

Two things follow:

- A chain is always less available than its weakest link. Every part you add in series can only make the total worse.
- Your app can't promise more than the services it depends on. If the payment service is down 9 hours a year, so is your checkout.

## Copies side by side: multiply the failures

Now give the app two servers behind the load balancer. Either one can handle every order. When one copy is enough, the copies are in **parallel**, and the system is down only if all of them are down at once.

So work with the chance of being down. A server at 99.5% is down 0.5% of the time, or 0.005. If the two fail separately, both are down together \(0.005 \times 0.005 = 0.000025\) of the time. Up is everything else:

$$A_{\text{parallel}} = 1 - (1 - A)^n = 1 - 0.005^2 = 0.999975$$

A server that's down nearly 44 hours a year becomes a pair that's down about 13 minutes a year.

Cloud providers sell this idea. A **region** is a provider's cluster of data centres in one part of the world (AWS's Cape Town region is one), and each region is split into **availability zones**: separate sites with their own power and cooling. AWS promises 99.5% for a single virtual server (an EC2 instance). For servers in two or more availability zones in one region it promises 99.99%, and it only counts you as down when your servers in every zone are cut off at once: the parallel idea, written into a contract.

```mermaid
flowchart LR
    P[Customer's phone] --> LB[Load balancer 99.99%]
    LB --> S1[App server 99.5%]
    LB --> S2[App server 99.5%]
    S1 --> DB[(Database 99.9%)]
    S2 --> DB
```

## A whole system: both rules together

Real systems mix the two. Take the diagram above with these numbers: load balancer 99.99%, app servers 99.5% each, database 99.9%. Work it from the inside out. First treat the two servers as one block (99.9975%), then multiply along the chain.

With only one server:

$$0.9999 \times 0.995 \times 0.999 \approx 0.99391$$

That's 99.39%, about 53.4 hours down a year.

With two servers:

$$0.9999 \times 0.999975 \times 0.999 \approx 0.99888$$

That's 99.89%, about 9.9 hours down a year. One extra server took out more than 43 hours.

The database, at 99.9%, now causes about 9 of the 10 hours left. It's the one part with no copy, a [single point of failure](01-scalability-elasticity-fault-tolerance.md). The next nine has to come from there.

Here's the same arithmetic in Python, so you can change the numbers and try your own:

```python
from math import prod

HOURS_A_YEAR = 365 * 24  # 8,760


def series(*parts):          # every part must work
    return prod(parts)


def parallel(a, n):          # n copies, any one will do
    return 1 - (1 - a) ** n


def hours_down(a):
    return (1 - a) * HOURS_A_YEAR


chain = series(0.999, 0.999, 0.999, 0.999)
print(round(chain * 100, 2), round(hours_down(chain), 1))   # 99.6 35.0

pair = parallel(0.995, 2)
print(round(pair * 100, 4))                                 # 99.9975

one = series(0.9999, 0.995, 0.999)   # balancer, one server, database
two = series(0.9999, pair, 0.999)    # balancer, two servers, database
print(round(one * 100, 2), round(hours_down(one), 1))       # 99.39 53.4
print(round(two * 100, 2), round(hours_down(two), 1))       # 99.89 9.9
```

## When the maths lies

The parallel formula makes copies look almost magic. It rests on three assumptions, and each one breaks in real life.

The copies must fail separately. Put copies in different availability zones (see the [previous lesson](01-scalability-elasticity-fault-tolerance.md)) so one power cut takes out only one.

The switch-over must work: if the load balancer never notices a dead server, the copy is decoration.

The survivor must be able to carry everything. If each of your two servers runs at 80% busy and one dies, the other gets 160% of what it can handle and falls over too. A paper reviewed in class, on Alibaba Cloud's load balancers (Zhang et al., "Cloud Load Balancers Need to Stay Off the Data Path", IEEE Transactions on Cloud Computing, 2025, DOI 10.1109/TCC.2025.3595172), describes exactly this: in their two-zone setup, each load balancer is kept below 50% busy so that either one can take over the other's work. That means paying for twice the capacity you use on a normal day.

One more thing about promises. When a provider says 99.99%, that's a service level agreement (SLA): a promise with a refund attached. If AWS misses its 99.99% for a region in a month, you can claim back a share of that month's bill as credit, starting at 10%. Your traders still lost their orders.

## Disaster recovery: when a whole piece is gone

Availability is about everyday faults, like a crashed server. Disaster recovery (DR) is about the bad days: a script wipes the orders table, or a whole region goes offline. For those days you decide two numbers in advance.

**RTO** (recovery time objective) is the longest your users can wait for the system to come back, counted from the moment it breaks.

**RPO** (recovery point objective) is how far back in time you're willing to lose work. An RPO of 1 hour means "after a disaster, the last hour of orders may be gone, but nothing older".

Here's a worked example. A clinic's booking system backs up its database every night at 01:00. At 15:00 a faulty script deletes every booking. The team notices at 15:30, restores last night's backup, and has the system running again at 17:30.

- Data lost: everything from 01:00 to 15:00, so 14 hours of bookings.
- Time down: 15:00 to 17:30, so 2.5 hours.

Say the clinic had set an RTO of 4 hours and an RPO of 1 hour. The recovery time was fine. The data loss was 14 times what they'd agreed to.

Nightly backups can't meet a 1-hour RPO, however fast you restore them. To lose less, you need backups more often. Most managed databases (a database the cloud provider runs and patches for you) offer point-in-time recovery, which keeps a running log of every change so you can restore to any second inside a window of days. That shrinks the RPO from hours to minutes.

A copy of the database that updates live (a replica) doesn't solve this on its own. When the script deletes every booking, the replica faithfully deletes them too, within seconds. Replicas protect you from a broken machine. Backups protect you from a wrong action. [The CAP theorem, replication and consistency](03-cap-theorem-and-replication.md) covers how replicas work.

## Four ways to be ready

Lower RTO and RPO cost more money. There are four common setups, from cheapest to most ready. Picture each one for the clinic:

```mermaid
flowchart LR
    A[Backup and restore] --> B[Pilot light]
    B --> C[Warm standby]
    C --> D[Active/active]
```

- Backup and restore: the clinic keeps only its backups somewhere safe, and builds a new database and servers from them after the disaster. That's what happened at 15:00, and it's why the afternoon was lost.
- Pilot light: every new booking is copied to a second place as it's made, but the servers there stay switched off. On the bad day you start them up, so you lose only the last few bookings and wait while the servers boot.
- Warm standby: a small copy of the whole booking system runs all the time. You make it bigger and send patients to it.
- Active/active: two full copies serve patients at the same time. If one goes, the other is already carrying the load.

Each step down the list loses less and comes back faster, and costs more. AWS's guide in Further reading gives typical recovery times for each.

Where the copy sits matters too. If the clinic's backups live in the same region as its database, an outage across that region takes both, so a copy meant for that kind of disaster belongs in another region.

Whatever you pick, write the numbers down and test them. A restore nobody has tried tends to fail on the day you need it.

## In the course

We learnt this from the week 2 slides (that lecture wasn't recorded) and practised the sums for the exams. The prosits set uptime targets we had to design for: 99.7% for the rural telehealth system's health services and 99.5% for the smart-city system's sensors.

- Group 1 set an RPO of 5 minutes using point-in-time recovery, and tested it with a restore drill on 12 Nov 2026 that had a running copy of the database in about 12 minutes. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's smart-city system measured availability for the sensors themselves: the share of expected reporting slots that got at least one reading, checked against the 99.5% target, with an alarm that can fire when it drops below. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3's farmer platform has a script that proves its backups restore: it dumps the database, restores the dump into a scratch database, and checks that the row counts match for the tables that matter, such as farmers and payments. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

Group 2's work on the farmer platform isn't public.

## Revision

**Key points**

- Downtime is \((1 - A) \times \text{time}\). Three nines allows 8.76 hours a year, or 43.2 minutes in a 30-day month.
- Parts in series multiply, so a chain is always worse than its weakest part.
- Copies in parallel multiply their chances of being down, so two 99.5% servers give 99.9975%.
- Copies only help if they fail separately, the switch-over works, and the survivor can carry the whole load.
- RTO is how long you can be down. RPO is how much data, in time, you can lose. Pick a DR setup that meets both, then test it.

**Definitions**

- **Availability**: the share of time a system is working, often written as a number of nines.
- **Series**: parts that must all work for the system to work.
- **Parallel**: copies where any one is enough.
- **Region**: a cloud provider's cluster of data centres in one part of the world.
- **Availability zone**: a separate site inside a region, with its own power and cooling.
- **SLA** (service level agreement): a provider's promise of availability, with a credit if it misses.
- **RTO** (recovery time objective): the longest the system may be down after a disaster.
- **RPO** (recovery point objective): the most data, measured in time, you may lose after a disaster.

**Practice questions**

1. A service promises 99.95%. How much downtime does that allow in a year, and in a 30-day month?

    ??? note "Answer"
        The leftover is 0.0005. A year: \(0.0005 \times 8{,}760 = 4.38\) hours. A 30-day month: \(0.0005 \times 43{,}200 = 21.6\) minutes.

2. A system has a load balancer at 99.99%, two app servers at 99% each (either is enough) and a database at 99.95%. What's its availability, and roughly how many hours a year is it down? What if you keep only one server?

    ??? note "Answer"
        The pair: \(1 - 0.01^2 = 0.9999\). The whole: \(0.9999 \times 0.9999 \times 0.9995 \approx 0.9993\), so 99.93%, about \(0.0007 \times 8{,}760 \approx 6.1\) hours a year. With one server: \(0.9999 \times 0.99 \times 0.9995 \approx 0.9894\), so 98.94%, about 92.8 hours a year.

3. A mobile-money agent app can lose at most 15 minutes of transactions and must be back within an hour. The budget is tight. The current plan is nightly backups and a rebuild from scratch. Does that work, and what would you choose instead?

    ??? note "Answer"
        No. Nightly backups give an RPO of up to 24 hours, far more than 15 minutes, and rebuilding everything from scratch usually takes hours. A pilot light fits: copy the data to a second region all the time (an RPO of minutes) and keep the servers ready but switched off, so they can be started within the hour. A warm standby would also work, but costs more than the targets need.

## Further reading

- [Embracing risk](https://sre.google/sre-book/embracing-risk/), a free chapter of Google's Site Reliability Engineering book, on why aiming for 100% is a mistake
- [Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html), AWS's free guide to the four DR setups
- [Availability](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/availability.html), from the reliability part of the AWS Well-Architected Framework, with worked availability sums
- [Amazon Compute Service Level Agreement](https://aws.amazon.com/compute/sla/), a real SLA to read alongside this lesson
