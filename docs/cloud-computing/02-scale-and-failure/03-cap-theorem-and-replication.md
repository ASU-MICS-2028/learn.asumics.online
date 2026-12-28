---
title: "The CAP theorem, replication and consistency"
course: cloud-computing
topic: scale-and-failure
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 5.md (25:43 to 55:41; 42:18 replicas across zones; 44:20 and 45:36 bank vs social media)
  - School/Cloud Computing/lectures/week04_lecture.pptx (slide 6 ACID vs BASE, slide 19 leader-follower replication)
  - School/Cloud Computing/final exam/index.html (CAP, eventual consistency, read replica lag)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 (docs/sync.md)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (README.md, offline features and How the checks work)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (docs/data-tier.md section 3, docs/api-tier.md section 4, docs/architecture-decisions.md SQL vs NoSQL decision)
  - groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf (Gilbert and Lynch 2012, citing their SIGACT News 2002 proof)
  - infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed (Brewer 2012)
  - docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html
---

# The CAP theorem, replication and consistency

## What you'll learn

Why cloud systems keep several copies of the same data, what goes wrong when those copies can't talk to each other, and what the CAP theorem says you must choose when that happens. You'll also see how to make that choice one piece of data at a time.

## Before you start

You should know what an availability zone is (one or more separate data centres in the same cloud region) and why we run two copies of a server. Both are in [Scalability, elasticity and fault tolerance](01-scalability-elasticity-fault-tolerance.md).

## The cable between Accra and Tamale

Imagine a mobile wallet company with two copies of its database, one in Accra and one in Tamale. Every payment is written to both, so if one building loses power the other carries on.

One afternoon a road crew cuts the fibre between the two cities. Both data centres are still running and both can still reach phones nearby. They just can't reach each other.

Ama has GH¢ 500 in her wallet. She withdraws GH¢ 400 at an agent in Accra. A few seconds later, a GH¢ 300 school fees payment she set up last month tries to go through the Tamale copy, which still thinks she has GH¢ 500.

What should the Tamale copy do? Pay, and risk Ama's balance going below zero? Or refuse, and leave a school waiting for money Ama may well have? This lesson is about that question.

## Why keep copies at all

Keeping the same data on more than one machine is called **replication**, and each copy is a **replica**. The wallet company keeps two so that a power cut in one building doesn't stop payments (how much downtime that saves is in [the nines and disaster recovery](02-availability-and-disaster-recovery.md)). Copies also share the work: people check their balance far more often than they pay, and any copy can answer a balance check.

### Leader and followers

The most common set-up is **leader-follower** replication (also called primary-replica). Every write goes to one machine, the leader, which passes each change on to the others, the followers. Reads can go to any of them.

```mermaid
flowchart LR
    App["App"] -->|"writes"| L[("Leader<br/>zone 1")]
    L -->|"copies each change"| F1[("Follower<br/>zone 2")]
    L -->|"copies each change"| F2[("Follower<br/>zone 3")]
    App -.->|"reads"| F1
    App -.->|"reads"| F2
```

With synchronous copying, the leader waits until a follower confirms it has the change before telling the app "saved". The follower is never behind, but every write is as slow as the slowest follower, and if a follower stops answering, writes stop too. With asynchronous copying, the leader says "saved" straight away and sends the change on afterwards. Writes are fast, but for a moment the follower is behind.

Say Ama changes the name on her wallet from "Ama M." to her full name. The leader saves it, but her next screen loads from a follower that hasn't caught up, so the old name comes back and she thinks the save failed. That gap is called **replication lag**. It's usually a fraction of a second, but it grows under heavy load.

AWS's managed database service, RDS, offers both kinds. Its read replicas are copied asynchronously, so they can lag behind. Its standby in a Multi-AZ instance deployment is copied synchronously and can't serve reads: it only waits to take over.

## The three letters

The CAP theorem talks about three things a replicated system would like to have.

C is consistency. Every read gets the most recent write, as if there were only one copy of the data. If Ama's withdrawal has gone through anywhere, every replica must act as though it knows about it. This is a different, narrower meaning from the C in ACID (a database's promise to keep its own rules, such as no negative balances). Here it means "all copies agree, right now".

A is availability. Every request that reaches a working server gets a real answer, not an error or an endless wait. The answer may be out of date.

P is partition tolerance. The system keeps going even when the network between its servers drops messages. A **partition** is when the servers split into groups that can't reach each other, like Accra and Tamale after the cable cut.

## Why you can't have all three

Eric Brewer first described the idea in 1998 and set it out as a conjecture (a claim not yet proved) in a keynote talk in 2000. In 2002 Seth Gilbert and Nancy Lynch proved it. The idea of their proof fits in a few lines.

Take two replicas, A and B, and cut the network between them. A client writes a new value to A, which can't tell B. Now another client asks B for the value.

```mermaid
sequenceDiagram
    participant C1 as Client 1
    participant A as Replica A
    participant B as Replica B
    participant C2 as Client 2
    Note over A,B: network cut: no messages get through
    C1->>A: balance = 100
    A--xB: change can't get through
    C2->>B: what's the balance?
    Note over B: answer 500 (old): not consistent<br/>or wait for A: not available
```

B has two options, and both break something:

- B answers with the value it has. That's available, but the answer is old, so it isn't consistent.
- B refuses, or waits until it can reach A. That keeps it consistent, but a working server didn't answer, so it isn't available.

There is no third option. B can't know about a write it never received. So during a partition, a system can be consistent or available, never both.

## "Pick two" is the wrong way to say it

You'll often see CAP drawn as a triangle with the instruction "pick any two". Two points make "pick two" misleading.

First, P isn't really optional. Any system spread over more than one machine can have its network fail. You don't get to pick "C and A, no P", because you don't control whether partitions happen. What you choose is how the system behaves when one does.

Second, the choice only applies during a partition. Brewer points out that partitions are rare, so when the network is healthy there's no reason to give up either consistency or availability. A good system has both most of the time and only switches into a "partition mode" when it detects a split.

A server usually spots a split with a timeout. Replica B sends a change to A and waits. If no reply comes within, say, two seconds, B must decide: keep waiting (consistent, but slow) or carry on without A (available, but possibly out of step). Brewer puts the heart of CAP at exactly this timeout.

## Ama's wallet in code

Here's the Accra and Tamale story in Python. Each replica is a dictionary holding a balance.

```python
def withdraw(here, there, amount, link_up, choice):
    if link_up:
        if here["balance"] < amount:
            return "refused: not enough money"
        here["balance"] -= amount
        there["balance"] = here["balance"]   # tell the other copy straight away
        return f"paid {amount}, balance now {here['balance']}"
    if choice == "consistency":
        return "refused: can't reach the other copy, try again later"
    # choice == "availability": answer from this copy alone
    if here["balance"] < amount:
        return "refused: not enough money"
    here["balance"] -= amount
    return f"paid {amount}, balance now {here['balance']} (other copy not told)"

accra, tamale = {"balance": 500}, {"balance": 500}
print("link up:", withdraw(accra, tamale, 400, link_up=True, choice="consistency"))
print("  Tamale now shows", tamale["balance"])

for choice in ["consistency", "availability"]:
    accra, tamale = {"balance": 500}, {"balance": 500}
    print(choice)
    print("  Accra: ", withdraw(accra, tamale, 400, link_up=False, choice=choice))
    print("  Tamale:", withdraw(tamale, accra, 300, link_up=False, choice=choice))
    spent = (500 - accra["balance"]) + (500 - tamale["balance"])
    print("  true balance once the link is back:", 500 - spent)

# link up: paid 400, balance now 100
#   Tamale now shows 100
# consistency
#   Accra:  refused: can't reach the other copy, try again later
#   Tamale: refused: can't reach the other copy, try again later
#   true balance once the link is back: 500
# availability
#   Accra:  paid 400, balance now 100 (other copy not told)
#   Tamale: paid 300, balance now 200 (other copy not told)
#   true balance once the link is back: -200
```

The availability choice pays both, and when the link comes back the company finds it has handed out GH¢ 200 that Ama never had. The program keeps things short by refusing on both sides; a real consistency-first system with its leader in Accra would usually still pay in Accra and refuse only in Tamale.

## Choosing, one piece of data at a time

Neither answer is wrong in general. The right one depends on what a mistake costs, and for Ama's wallet a mistake is money that doesn't exist.

Now take a market-price board showing today's maize price at Techiman. If the Tamale copy shows a price a few minutes old during a cut, a trader loses almost nothing, and an error page would help nobody. A board like that leans towards availability.

So don't ask whether a whole system is consistency-first or availability-first (people write CP or AP). Ask it for each kind of data.

Systems that choose availability usually promise **eventual consistency**: if no new writes come in, all the replicas will agree after a while. They don't promise when. Many NoSQL databases (ones that store data as documents or key-value pairs instead of SQL tables) work this way, and the group of properties is sometimes called **BASE** (basically available, soft state, eventually consistent), as a contrast to ACID.

Choosing availability also means you need a plan for when the copies meet again and disagree: who wins if two people changed the same record while cut off? That conflict problem gets its own lesson in the storage topic.

## In the course

We learnt CAP in the week 4 lecture. The slide deck mentions it only once, on the ACID and BASE slide. The lecturer worked through the three letters on the board and with a slide of his own, using a bank as the example. If a bank's network splits, the same account could be drawn on in two places before either side knows, so a bank should pick consistency; a social media platform would pick availability instead. The lecture also covered spreading replicas across zones, and the slides covered leader-follower replication with read replicas.

The prosits made us live with these choices. The first was a platform for smallholder farmers and the second a telehealth app for rural health workers, both used where the signal comes and goes.

- Group 1's telehealth app gives every record a version number. The phone sends the version it last saw; if the server's copy has moved on, the server answers with a conflict instead of saving. What happens next depends on the record: a patient's details wait for a person to review both copies, while a referral or a vitals reading takes the server's copy. [Group 1's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's telehealth app chose availability for its risk checks: a health volunteer gets a LOW, MEDIUM or HIGH result even with no signal, and can open patients they viewed earlier from an encrypted copy on the phone. An amber note shows when they're looking at the saved copy and when it was saved, and the server re-checks every result once it syncs. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3's farmer app lets phones register farmers offline and resend when signal returns, so the database must never save the same farmer twice. Every record made offline carries an ID the phone created (`client_id`), and the database refuses a second row with the same one. A resend gets 200 and the row already saved; a different farmer with a phone number that's already registered gets 409. The API never checks first and then inserts, so two copies sent at the same moment can't both get in. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- Replication keeps copies of data on several machines, to survive failures and to spread reads.
- In leader-follower replication, writes go to the leader. Synchronous copying keeps followers up to date but slows writes; asynchronous copying is fast but leaves followers briefly behind (replication lag).
- CAP: during a network partition, a replicated system must choose between consistency (refuse or wait) and availability (answer, possibly with old data).
- Partitions will happen, so "pick two" is misleading. The real choice is how to behave during a partition, and the system can have both C and A the rest of the time.
- Choose per kind of data, based on what a wrong answer costs: money leans to consistency, a price board that can be a few minutes old leans to availability.
- Availability usually comes with eventual consistency and a plan for settling conflicts later.

**Definitions**

- **Replication**: keeping copies of the same data on more than one machine.
- **Replica**: one of those copies.
- **Leader-follower replication**: a set-up where all writes go to one replica (the leader), which passes changes on to the others (followers).
- **Replication lag**: the delay before a follower has a change the leader already has.
- **Consistency (in CAP)**: every read sees the most recent write, as if there were only one copy.
- **Availability (in CAP)**: every request to a working server gets a real answer.
- **Partition**: a network failure that splits servers into groups that can't reach each other.
- **Eventual consistency**: a promise that replicas will agree once writes stop for a while, with no promise of when.
- **BASE**: basically available, soft state, eventually consistent; the style of many NoSQL databases.

**Practice questions**

1. A friend says: "Our app runs on one server, so CAP means we can have consistency and availability, because there's no network to split." Is that right, and what changes when they add a read replica?

    ??? note "Answer"
        Mostly right: with one copy there's nothing to disagree with (though if that server dies, the app is simply down). A read replica adds a second copy and a network between them. If that link fails, the replica must either keep answering with possibly old data (availability) or stop answering (consistency). Even with no failure, an asynchronous replica can be a little behind.

2. A trotro booking app sells seats on each bus. During a partition, should seat booking favour consistency or availability? What about showing the bus's estimated arrival time?

    ??? note "Answer"
        Seat booking should favour consistency: if two replicas each sell the last seat, two people turn up for one seat. Better to say "try again in a moment". The arrival time can favour availability: a time that's a minute out of date is still useful, and showing an error instead helps nobody.

3. In a clinic app, a nurse saves a patient's new blood pressure reading to the leader database, and the patient page then reloads by reading from a read replica. Nurses say the old reading sometimes comes back for a second after saving. What's happening, and how could you fix it?

    ??? note "Answer"
        The read replica is updated asynchronously, so for a moment after the save it doesn't have the new reading yet (replication lag). Fixes: read from the leader for that user for a short time after they write, or have the page show the reading it just saved instead of re-reading it at once.

## Further reading

- [CAP twelve years later: how the "rules" have changed](https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/), Eric Brewer's own look back at the theorem
- [Perspectives on the CAP theorem](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf), Gilbert and Lynch revisit their 2002 proof (PDF)
- [Please stop calling databases CP or AP](https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html), Martin Kleppmann on why the labels mislead
- [Eventually consistent](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html), Werner Vogels (Amazon's CTO) on the kinds of consistency
- [Working with read replicas](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html), AWS's guide to RDS read replicas
