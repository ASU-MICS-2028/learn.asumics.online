---
title: "Scalability, elasticity and fault tolerance"
course: cloud-computing
topic: scale-and-failure
order: 1
video: {type: mixed, youtube: null}
sources:
  - School/Cloud Computing/lectures/week02_lecture.pptx (slides 4 to 9)
  - School/Cloud Computing/Complete/prosit 1/week02_lab_Students.docx (Lab 2)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 14.md (24:17 to 25:06)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 2.md (99:41 to 103:57)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/infrastructure.md change log 2026-10-07, docs/adr/0026-private-network-and-autoscaling.md, docs/decision-log.md, deploy/terraform/asg.tf)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (README.md, infra/README.md, docs/cloud-infrastructure.md)
  - about.netflix.com/en/news/completing-the-netflix-cloud-migration (Netflix, 11 February 2016)
  - openconnect.netflix.com
  - netflix.github.io/chaosmonkey/Configuration-file-format/
---

# Scalability, elasticity and fault tolerance

## What you'll learn

What scalability, elasticity and fault tolerance each mean and why each needs its own fix, why servers should forget you between clicks, and what kept one group's site up while its servers kept failing.

## Before you start

It helps to know what cloud computing is and that you can rent servers by the hour. [What cloud computing is](../01-cloud-foundations/01-what-is-cloud-computing.md) covers that. A **server** here just means a computer in a data centre that answers requests from phones and browsers.

## Results day

Picture a small website where students check their exam results. Most of the year, one cheap rented server handles it easily. Then results go live at 10:00 on Thursday, and thousands of students are refreshing the page. At 10:00 the server is getting twelve times more requests than it can answer. Pages time out, students refresh, which adds more load, and around 10:20 the server runs out of memory and crashes. Now nobody gets anything.

What should the people running the site have built? "Buy a bigger server" is the first answer most of us give. It's the weakest fix.

## Three words, three different problems

- **Scalability**: could the site have grown at all? If the owners had wanted twelve servers' worth of capacity at 10:00, was there any way to add it?
- **Elasticity**: would that capacity have turned up on its own at 10:00, with nobody watching a dashboard, and gone away again by evening so they weren't renting twelve servers in March?
- **Fault tolerance**: when the one server crashed, did anything carry on answering students?

These come apart in practice. A site can be scalable but not elastic: you *can* add servers, but only when an engineer notices and clicks a button. A site can be elastic but not fault tolerant: it adds web servers automatically, but they all talk to one database, and when that database dies, extra web servers do nothing.

## Scaling up or scaling out

**Vertical scaling** (scaling up) means moving to a bigger machine: more CPU, more memory. **Horizontal scaling** (scaling out) means adding more machines of the same size and sharing the work between them.

Scaling up is tempting because your code doesn't change. But swapping to a bigger machine usually means stopping the small one first, so the site goes dark while you upgrade. There's a largest machine the provider sells, and you pay for the big size every hour, even when it's quiet. And you still have exactly one machine: if it dies, the site dies. One part whose failure takes down the whole system is called a **single point of failure**.

The MapReduce lecture near the end of the semester made the same comparison: one very big machine has a ceiling and is a single point of failure, while lots of cheap ordinary machines let you keep growing.

With scaling out, you add servers without touching the running ones, and losing one of four costs a quarter of your capacity, not all of it. The catch is that you need a **load balancer** in front: it takes each incoming request and passes it to one of the servers behind it. (Load balancers get their own lesson later.)

## Why servers should forget you

Scaling out comes with a trap. Here's the wrong way first.

The results site lets Ama log in, then shows her results on the next page. When she logs in, the server notes "Ama is logged in" in its own memory. With one server, that works. Now put two servers behind a load balancer that takes turns sending requests to each:

```python
from itertools import cycle

def visit(store_type):
    memory = [{}, {}]          # each server's own memory
    shared = {}                # one store every server reads (a database or Redis)
    turn = cycle([0, 1])       # the load balancer takes turns
    for action in ["log in", "see results"]:
        s = next(turn)
        sessions = memory[s] if store_type == "local" else shared
        if action == "log in":
            sessions["ama"] = "logged in"
            print(f"  server {s}: welcome, Ama")
        elif "ama" in sessions:
            print(f"  server {s}: here are your results")
        else:
            print(f"  server {s}: please log in again")

print("Sessions kept on each server:")
visit("local")
print("Sessions kept in a shared store:")
visit("shared")

# Sessions kept on each server:
#   server 0: welcome, Ama
#   server 1: please log in again
# Sessions kept in a shared store:
#   server 0: welcome, Ama
#   server 1: here are your results
```

Ama logged in on server 0, but her next click went to server 1, which has never heard of her. A server that remembers things about users that only it knows is called **stateful**, and you can't freely add or swap such servers.

The fix is to make the web servers **stateless**: they keep nothing about Ama between her clicks. Her login goes somewhere every server can read, such as the main database or Redis (a fast database that keeps data in memory). Another option is to give her browser a signed token, a token the server signs so it can trust it later; then the browser carries the proof of login itself. Either way, a server can be added, switched off or replaced without anyone being logged out.

The record of who's logged in now lives in the database, so that's the part you protect.

## Elasticity: growing and shrinking by itself

Once the web servers are stateless, adding and removing them is safe. Elasticity means the cloud does it for you.

Let's put made-up numbers on results day. Each server can answer 100 requests a second. Here is the load through the day, and three ways to plan for it:

```python
import math

# Requests per second in each hour of results day, midnight to 23:00.
# Results come out at 10:00.
load = [20, 10, 10, 10, 10, 20, 40, 80, 120, 150, 1200, 900,
        600, 400, 300, 250, 200, 180, 160, 150, 120, 80, 50, 30]
PER_SERVER = 100  # requests per second one server can answer

def run(name, servers_each_hour):
    server_hours = sum(servers_each_hour)
    bad_hours = sum(1 for l, s in zip(load, servers_each_hour) if l > s * PER_SERVER)
    print(f"{name:<11} server-hours: {server_hours:>3}   hours with users turned away: {bad_hours}")

run("2 servers", [2] * 24)
run("12 servers", [12] * 24)
run("elastic", [max(2, math.ceil(l / PER_SERVER)) for l in load])

# 2 servers   server-hours:  48   hours with users turned away: 6
# 12 servers  server-hours: 288   hours with users turned away: 0
# elastic     server-hours:  73   hours with users turned away: 0
```

With two servers all day, students are turned away for six hours, from 10:00 until 16:00. Twelve servers all day costs 288 server-hours, almost four times the elastic plan. The elastic plan runs 1,200 ÷ 100 = 12 servers at 10:00 and drops back as the rush fades.

Notice the `max(2, ...)`. Even at 3am the elastic plan keeps two servers. One would handle the load, but with two, a single failure doesn't take the site down.

On a real cloud, you get this from an **auto scaling group**: a set of identical servers that the cloud grows and shrinks for you. You give it a smallest number of servers, a largest number and a rule, such as "keep average CPU near 60%" or "keep each server under 80 requests a second", and it adds or removes servers to follow the rule.

One caveat: the simulation pretends new servers appear instantly. Real ones can take several minutes to boot and start taking traffic, so teams scale early before a known rush. [Auto scaling and load testing](../09-running-at-scale/01-auto-scaling-and-load-testing.md) goes into this.

## Fault tolerance: an evening of failing servers

On 7 October 2026, Group 1 switched on production for their farmer platform: two servers in an auto scaling group, behind a load balancer that keeps calling a `/health` page on each one to check it's alive.

Between 18:06 and 18:25, their inbox filled with alarm emails. A newly started server stalled on its first `apt-get update` (the command that downloads software updates). New servers had 7 minutes to start answering health checks. It didn't, so the auto scaling group threw it away and started another, which stalled the same way. That happened three times. The other server and the site stayed up the whole time.

The cause: one Ubuntu update server couldn't be reached from their network, and the download had no time limit. They switched to a nearby copy of the update server, added time limits and retries, and gave new servers 15 minutes to boot.

Three things kept it an inbox full of emails rather than an outage.

### There was always a second server, somewhere else

The two servers sat in different **availability zones**: one or more separate data centres in a region, with their own power and network, so trouble in one zone doesn't reach the other. While the new server failed, the old one answered every request.

### Something checked, and replaced what failed

The load balancer only sent traffic to servers whose `/health` page answered, so students never reached the half-built server. The auto scaling group swapped it out without anyone typing a command. That swap only works because the servers are stateless: a fresh server is an exact stand-in for the old one, with nothing lost.

### A person was told

Automatic replacement kept the site up, but it couldn't fix the cause; it would have kept replacing servers forever. The alarm emails got a person to look, find the stuck download and fix it.

### When the failure is someone else's service

Say the results site takes a small fee by mobile money, and the payment provider starts timing out after 30 seconds. Every waiting request ties up a server, and soon the whole site is stuck. A **circuit breaker** stops calling the provider after a few failures in a row, tells users "payments are slow, try again shortly" and keeps results loading. After a minute it lets one request through to test whether the provider is back.

For users on weak mobile networks, a common failure is the phone losing signal halfway through a form, which is why apps for them work offline first ([offline-first apps](../04-storage-and-data/02-offline-first-and-sync.md) covers this).

How much downtime is acceptable, and how to measure it, is in [the nines and disaster recovery](02-availability-and-disaster-recovery.md). Keeping two copies of the *data* in step is in [CAP theorem and replication](03-cap-theorem-and-replication.md).

## Breaking things on purpose

We looked at Netflix in the first week. Netflix closed the last data centre its streaming service used in 2016 and runs its computing and storage on AWS. The video itself comes from Netflix's own [Open Connect](https://openconnect.netflix.com/) servers, placed inside internet providers' networks.

Netflix says the move began in 2008, when a database corruption stopped it shipping DVDs for three days: a single scaled-up machine had taken everything down.

Netflix also built a tool called Chaos Monkey that switched off servers in its live system at random. [By default](https://netflix.github.io/chaosmonkey/Configuration-file-format/) it ran on weekdays between 9am and 3pm. If servers will fail anyway, better to find out your system can't cope at 11am on a Tuesday, with engineers at their desks, than at 2am on a holiday.

## In the course

There's no recording of the week 2 lecture, so we learnt this from the week 2 slides and Lab 2. In Lab 2, each team started its first cloud server, ran a stress tool to push its CPU up for 60 seconds and found the spike on the monitoring graph. The lab report asked for one fault tolerance or scaling decision the team had made, and one place the design would break under ten times the load.

The first prosit was a platform linking smallholder farmers with extension officers, built to cope with bursts of registrations and patchy rural networks.

- Group 1 started with one server per environment, so a dead server meant a dead app until someone fixed it by hand. They moved production to 2 to 4 servers over two zones, adding servers when average CPU stays above 60%: the set-up that rode out the failures above. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's work on this prosit isn't public.
- Group 3 scaled on requests, not CPU: their auto scaling group grows from 1 to 3 servers when each server gets more than 500 requests a minute (about 8 a second). Their reason: the API spends most of its time waiting on the database, and a server stuck waiting uses little CPU, so CPU can look low while requests pile up. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- Scalability asks whether you can add capacity, elasticity whether it comes and goes on its own, fault tolerance whether the site survives a part failing. Each needs its own fix.
- A bigger machine means downtime to upgrade, a size limit and one machine that can take everything down. More machines behind a load balancer avoid that.
- Adding machines only works if web servers keep nothing about users between requests.
- New servers take time to boot, so scale early for known rushes.
- Keep a second server in another zone, let health checks replace broken ones, and make sure a person hears about it.

**Definitions**

- **Scalability**: whether you can give a system more capacity when load grows.
- **Elasticity**: capacity that the system adds when load rises and removes when it falls, without a person stepping in.
- **Fault tolerance**: a system's ability to keep serving users while some part of it is broken.
- **Vertical and horizontal scaling**: getting more capacity from a bigger machine, or from more machines sharing the work.
- **Single point of failure**: one part whose failure stops the whole system.
- **Stateless service**: a server that keeps nothing about a user between requests, so any copy of it can take the next one.
- **Availability zone**: one or more separate data centres in a region, with their own power and network.
- **Circuit breaker**: a guard that stops calling a failing service for a while, so requests fail fast instead of piling up.

**Practice questions**

1. A shop's website runs on one large server. The owner says, "We can always move to an even bigger server, so we're scalable and fault tolerant." What's right and what's wrong with this?

    ??? note "Answer"
        Partly right about scalability: a bigger machine adds capacity up to the largest one sold, though moving usually means downtime. Wrong about fault tolerance: one server is a single point of failure, however big. Two or more smaller servers behind a load balancer fix both.

2. A team adds an auto scaling group to their app. During a load test it grows from 2 to 6 servers, and users start getting logged out at random. What's the likely cause, and the fix?

    ??? note "Answer"
        The servers are stateful: each keeps login sessions in its own memory. With more servers, the load balancer sends a user's next request to a server that never saw them log in. Move logins to a shared store (the database, Redis, or a signed token in the browser) so any server can answer.

3. A clinic booking app sends an SMS reminder after each booking, through an outside SMS provider. One morning the provider goes down and every booking hangs for 30 seconds, then fails. What two changes would keep bookings working?

    ??? note "Answer"
        First, don't let the SMS decide whether the booking succeeds: save the booking, confirm it, and send the reminder later when the provider is back. Second, add a circuit breaker: after a few failed calls, stop calling the SMS provider for a while so bookings don't each wait 30 seconds, then test it again later.

## Further reading

- [NIST SP 800-145: The NIST definition of cloud computing](https://csrc.nist.gov/pubs/sp/800/145/final), a short paper that includes the meaning of rapid elasticity
- [Reliability pillar of the AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html), AWS's free guide to designing for failure
- [Addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/), a chapter of Google's free SRE book on how overload spreads from one server to the next
- [Circuit breaker](https://martinfowler.com/bliki/CircuitBreaker.html), Martin Fowler's short explanation with a diagram
- [Completing the Netflix cloud migration](https://about.netflix.com/en/news/completing-the-netflix-cloud-migration), Netflix's 2016 post on why it moved to AWS
- [Chaos Monkey](https://netflix.github.io/chaosmonkey/), Netflix's own page for the tool
