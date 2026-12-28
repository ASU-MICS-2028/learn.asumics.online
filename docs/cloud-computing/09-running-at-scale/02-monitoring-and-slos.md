---
title: "Monitoring, golden signals, SLOs and error budgets"
course: cloud-computing
topic: running-at-scale
order: 2
video: {type: mixed, youtube: null}
sources:
  - School/Cloud Computing/prosit 3/week10_lab_Students.docx (Part B dashboard and alert, homework SLO extension, observability box)
  - School/Cloud Computing/lectures/week02_lecture.pptx (slide 17, logs, metrics, traces)
  - School/Cloud Computing/final exam/index.html (scaling, monitoring, SLOs; formulas; SLA/SLO/SLI terms; exam scenario on a low-traffic alarm, numbers changed)
  - sre.google/sre-book/monitoring-distributed-systems (four golden signals, symptoms vs causes, black-box vs white-box)
  - sre.google/sre-book/service-level-objectives and sre.google/sre-book/embracing-risk (SLI, SLO, SLA, error budgets)
  - sre.google/workbook/implementing-slos (SLI as good events over all events)
  - sre.google/workbook/alerting-on-slos (burn rate, page at 2% of the budget in one hour)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 deploy/terraform/monitoring.tf (slow and edge_errors alarms; the file also has database alarms)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 README.md line 231, backend/monitoring.py (System health screen, 4 alarms, SNS email)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 evidence/lab10/5-dashboard-evidence.md (golden-signals dashboard; error-rate alarm counts load balancer 5xx as well as target 5xx, which is why it fired on 30 Nov; email subscription not yet set up, marked half done)
---

# Monitoring, golden signals, SLOs and error budgets

## What you'll learn

How to tell whether a live app is working for its users: what to measure, how to set a reliability target (an SLO), how much failure it allows (the error budget), and how to set alerts and dashboards that point at real trouble.

## Before you start

You should know how to turn 99.9% into minutes of downtime, from [The nines: availability maths and disaster recovery](../02-scale-and-failure/02-availability-and-disaster-recovery.md), and what a load balancer is, from [Load balancers and CDNs](../05-networking/02-load-balancers-and-cdns.md).

## A green dashboard and a hungry bus

You run a small app for a chop bar at the Nkawkaw bus stop, on the Accra to Kumasi road. Travellers order jollof or fufu from their phones while the bus is still an hour away, pay by mobile money, and the food is packed and waiting when the bus pulls in for its 20-minute stop.

One Friday three passengers on the same bus say their orders "kept spinning" and never went through. You open your cloud dashboard. Server CPU is 30%. Both servers pass their health checks. Everything is green.

Your dashboard was watching the servers, not the orders. The mobile-money step was timing out after 30 seconds, and the servers sat idle while they waited.

## Logs, metrics and traces

Take one of Friday's failed orders. Three kinds of data can tell you about it.

A **log** tells that order's story, one event at a time: the order arrived, the app asked the mobile-money provider to charge the phone, and 30 seconds later the request gave up. 
A **metric** is a number measured again and again over time. A graph of failed payments per minute would have shown the line climbing from zero on Friday afternoon, long before anyone complained. Metrics are cheap to keep, so they feed graphs and alerts.

A **trace** follows one request as it passes from part to part, and times each step. For the failed order it would show a few milliseconds in your API, a few in the database, and the whole 30 seconds in the call to the mobile-money provider. Traces matter most once your app is split into [microservices](../03-containers-and-microservices/03-microservices.md).

Logs are far more useful when each line is **structured**: named fields (usually one JSON object per line) instead of a free sentence. A program can count `{"path": "/orders", "status": 502, "ms": 30000}` far more easily than "Order failed, took ages", so many metrics are just structured logs counted. Here are ten requests from the chop bar app:

```python
import json
from math import ceil

# One line per request, as the app writes them: structured logs.
lines = [
    '{"path": "/orders", "status": 201, "ms": 180}',
    '{"path": "/orders", "status": 201, "ms": 210}',
    '{"path": "/menu", "status": 200, "ms": 90}',
    '{"path": "/orders", "status": 201, "ms": 240}',
    '{"path": "/menu", "status": 200, "ms": 110}',
    '{"path": "/orders", "status": 502, "ms": 30000}',
    '{"path": "/menu", "status": 200, "ms": 95}',
    '{"path": "/orders", "status": 201, "ms": 260}',
    '{"path": "/orders", "status": 201, "ms": 7400}',
    '{"path": "/menu", "status": 200, "ms": 120}',
]
requests = [json.loads(line) for line in lines]


def percentile(values, p):          # nearest-rank method
    values = sorted(values)
    return values[ceil(p / 100 * len(values)) - 1]


times = [r["ms"] for r in requests]
errors = [r for r in requests if r["status"] >= 500]

print(len(requests), len(errors))              # 10 1
print(round(sum(times) / len(times)))          # 3870
print(percentile(times, 50))                   # 180
print(percentile(times, 90))                   # 7400
```

The average says every traveller waits almost 4 seconds. Nobody did. Half finished within 180 milliseconds, and nine in ten finished within 7.4 seconds. (This mixes in the failed order's 30 seconds; the next section says why you'd keep failures apart.)

## The four golden signals

Google's free Site Reliability Engineering (SRE) book names four signals to watch first, if you watch nothing else, for a service that users talk to. It calls them the four golden signals.

Latency is how long a request takes. Report it as a **percentile**, not an average. Line up the request times from fastest to slowest: the 95th percentile (p95) sits 95% of the way along, so only the slowest 5% took longer. Keep failed requests apart from successful ones: a payment that fails in 5 milliseconds makes things look faster than they are.

Traffic is how much demand there is: requests per second, orders per hour. Latency rising while traffic is flat means something broke; latency rising with traffic means you're running out of room.

Errors are the share of requests that fail: the obvious ones (an HTTP 5xx status, the server saying "I broke") and the quiet ones, like an order slower than you promised. Teams usually count 5xx as their fault, since a 4xx (like 404, "not found") usually means the client asked for something wrong.

Saturation is how full your busiest resource is: CPU, memory, disk, or database connections in use. It warns you early, as most systems slow down badly before 100%. When three buses pull in at once and 150 people order together, the first thing to fill is often the database's connection limit, not the app server's CPU.

## SLIs, SLOs and SLAs

An **SLI** (service level indicator) is a number you measure, best written as good events divided by all events: "the share of order requests that succeed within 2 seconds".

An **SLO** (service level objective) is your target for that number over a period of time: "99.9% of order requests succeed within 2 seconds, measured over a rolling 30 days" (always the last 30 days up to now, so a bad day drops out a month later). It's an internal goal your team chooses.

An **SLA** (service level agreement) is a promise to a customer with a penalty, like a refund, if you miss it. Set it looser than your SLO, so you get a warning before the penalty bites.

Why not aim for 100%? The SRE book's own example: someone on a smartphone that works 99% of the time can't tell a 99.99% service from a 99.999% one. A traveller in a moving bus loses more orders to the signal than to your server. Each extra nine costs more, so pick the lowest target that keeps travellers happy.

## Error budgets

If the target is 99.9%, then 0.1% failure is allowed. That allowance is the **error budget**. In time, it's 43.2 minutes in 30 days (the [availability lesson](../02-scale-and-failure/02-availability-and-disaster-recovery.md) shows the sum). Counting requests is often more useful. Say the chop bar app handles about 40,000 requests a day, so 1,200,000 in 30 days. At 99.9%, the budget is:

$$(1 - 0.999) \times 1{,}200{,}000 = 1{,}200 \text{ failed requests}$$

On day 10 a new release breaks the payment step. In one busy hour, 700 of 2,500 requests fail before the team rolls back. That leaves 500 of the 1,200 (about 42%) for the other 20 days.

The **burn rate** shows how fast you're spending: the error rate you're seeing divided by the error rate the SLO allows. A burn rate of 1 uses the budget up exactly at the end of the 30 days. In that bad hour the error rate was \(700 \div 2{,}500 = 28\%\), and the SLO allows 0.1%, so the burn rate was 280.

A slow leak matters too. If 0.3% of requests fail all day, every day, the burn rate is \(0.3 \div 0.1 = 3\), and the month's budget is gone in \(30 \div 3 = 10\) days.

```python
SLO = 0.999                 # 99.9% of requests succeed
DAYS = 30
REQUESTS = 1_200_000        # about 40,000 a day


def budget(slo, total):
    return (1 - slo) * total


def burn_rate(bad, total, slo):     # 1 means "on track to use exactly all of it"
    return (bad / total) / (1 - slo)


print(round(budget(SLO, DAYS * 24 * 60), 1))   # 43.2   minutes of full outage
allowed = budget(SLO, REQUESTS)
print(round(allowed))                           # 1200   failed requests

# Day 10: a bad release breaks payments; 700 requests fail in one busy hour of 2,500.
left = allowed - 700
print(round(left), round(left / allowed * 100))  # 500 42   (requests left, % left)
print(round(burn_rate(700, 2_500, SLO)))         # 280

# A slow leak: 0.3% of requests fail, all day, every day.
rate = burn_rate(3, 1_000, SLO)
print(round(rate, 1), round(DAYS / rate, 1))     # 3.0 10.0   (burn rate, days until empty)
```

Agree in advance what the budget is for. A common rule: while there's budget left, ship new features freely; when it runs out, stop and work on reliability until it recovers.

## Alerting on symptoms

An alert should **page** someone (ring or text their phone, day or night) only when users are hurting now and a person needs to act. Everything else can wait in a dashboard or a ticket.

So you alert on **symptoms** (what users feel: orders failing, orders slow), not **causes** (CPU at 90%, one server restarting). In the SRE book's terms, a symptom is what's broken and a cause is why. Friday's payment timeout left the CPU low, so a CPU alarm would have stayed quiet while passengers left hungry. Cause metrics belong on the dashboard, for whoever is fixing things.

Three rules make alerts worth trusting.

Wait for enough data. No buses stop at Nkawkaw between midnight and 5 a.m., so the app is nearly silent. If 3 requests arrive in five minutes and one payment times out, the error rate is 33%, and an "errors above 5%" alarm wakes you over a single blip. Require a minimum number of requests, or a longer window, before it can fire.

Tie alerts to the budget. The SRE workbook suggests paging when 2% of a month's budget goes in one hour, which is a burn rate of about 14 (\(0.02 \times 720\) hours in 30 days \(= 14.4\)). The 280 above is far past that. A slow burn like the 3 gets a ticket for working hours.

Write the alert for the person who gets it, saying what users feel and where to look first: "Order success below 99% for 10 minutes; check the payment provider and the last release". "Alarm: threshold crossed" sends them hunting.

A **health endpoint** is a small URL on your app, like `/health`, that answers "OK" if the app is running. The load balancer uses it to pick which servers get traffic. An **uptime check** calls your public URL from outside your network every minute or so, acting like a user. The SRE book calls the first kind white-box monitoring (numbers the system reports about its own insides) and the second black-box (testing from outside, as a user would). Keep at least one black-box check: a broken DNS record or an expired certificate stops every traveller reaching you, while your servers, which never see those requests, stay green.

## Dashboards

A dashboard is a page of graphs to look at, not something that wakes anyone. For the chop bar, the first screen could show:

- how much of this month's error budget is left;
- orders per minute, with the bus arrival times marked, so a busy spell is easy to tell apart from trouble;
- the share of payments that fail, and how long the mobile-money call takes (p50 and p95);
- database connections in use, since that's what fills when three buses arrive together;
- release times on every graph, so a jump in errors right after a deploy stands out.

Put cause metrics, like each server's CPU and memory, on a second page for debugging.

## In the course

We learnt this in a lab, not a lecture. Lab 10 asked each team to build a cloud dashboard covering the four golden signals and wire one real alert to it (error rate above 5% for 5 minutes was the suggested rule). The week 2 slides, from a lecture that wasn't recorded, had one slide on logs, metrics and traces. Writing an SLO and its monthly error budget was an optional homework task, and the revision sheet drilled the sum.

- Two of Group 1's alarms on their telehealth system watch what users feel: one fires when the slowest 10% of requests (p90) take over 2 seconds for 10 minutes, noting that 2G users will give up, and another fires when more than 5% of requests fail with 5xx, measured at CloudFront (the content delivery network in front of the app), for 10 minutes. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's telehealth system shows the state of its 4 CloudWatch alarms on a System health screen for admins. If the API server is down that screen can't load, so the alarms also email the team. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3's smart-city dashboard covers the four golden signals. Their error-rate alarm counts the load balancer's own 5xx errors as well as the servers'. That mattered on the day it fired: the servers were still starting, the load balancer answered with 503s itself, the servers returned none, and an alarm on server errors only would have stayed green. Nobody had subscribed to its email yet, so they marked that part of the lab half done. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

Group 2's work on the farmer platform isn't public.

## Revision

**Key points**

- The four golden signals are latency, traffic, errors and saturation. Report latency as percentiles, not averages.
- An SLI is what you measure, an SLO is your target for it, an SLA is a promise to a customer with a penalty.
- The error budget is the failure the SLO allows; burn rate is how fast you're spending it.
- Page people for symptoms users feel, with enough data to be sure. Have at least one check from outside your system.

**Definitions**

- **Log**: a timestamped record of one event.
- **Metric**: a number measured repeatedly over time.
- **Trace**: one request's path through the system, with the time each step took.
- **Percentile**: p95 is the value that 95% of measurements fall at or below.
- **SLI** (service level indicator): the measured number, best as good events divided by all events.
- **SLO** (service level objective): the target for an SLI over a time window.
- **Error budget**: the amount of failure the SLO allows in its window.
- **Burn rate**: the current error rate divided by the error rate the SLO allows.
- **Page**: an alert that interrupts a person straight away, by phone call or text.
- **Health endpoint**: a URL on the app that reports whether it is working.
- **Uptime check**: a regular request to your service from outside, acting like a user.

**Practice questions**

1. Your SLO is 99.95% availability over 30 days. How many minutes of downtime does that allow? An outage on day 3 lasted 9 minutes. How much is left, as minutes and as a percentage of the budget?

    ??? note "Answer"
        A 30-day month has 43,200 minutes, so the budget is \(0.0005 \times 43{,}200 = 21.6\) minutes. After 9 minutes, 12.6 minutes are left, which is \(12.6 \div 21.6 \approx 58\%\) of the budget.

2. A team has one alert: "server CPU above 80% for 5 minutes". Users of their ticket app complain that checkout sometimes takes 20 seconds, but the alert never fires. What's wrong with the alert, and what would you put in its place?

    ??? note "Answer"
        It watches a cause, not a symptom. Checkout can be slow while CPU is low, for example while the app waits on a payment provider. Alert on what users feel instead, such as "p95 checkout latency above 3 seconds for 10 minutes", with a minimum number of requests so a quiet hour can't trigger it. Keep CPU on the dashboard to help find the cause.

3. Your SLO is 99.9% over 30 days. Over the last hour, 50 of 10,000 requests failed. What's the burn rate, and should someone be woken up?

    ??? note "Answer"
        The error rate is \(50 \div 10{,}000 = 0.5\%\). The SLO allows 0.1%, so the burn rate is \(0.5 \div 0.1 = 5\). At that pace the 30-day budget runs out in \(30 \div 5 = 6\) days. That's well under the workbook's paging line of about 14 over an hour (2% of the month's budget in one hour), so a ticket for working hours fits. If it climbed past 14, you'd page.

## Further reading

- [Monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/), the free SRE book chapter on the four golden signals and alerting on symptoms
- [Service level objectives](https://sre.google/sre-book/service-level-objectives/), the chapter on SLIs, SLOs and SLAs
- [Embracing risk](https://sre.google/sre-book/embracing-risk/), on error budgets and why 100% is the wrong target
- [Implementing SLOs](https://sre.google/workbook/implementing-slos/), from the free SRE workbook, on choosing SLIs as good events over all events
- [Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/), from the free SRE workbook, on burn rates and low-traffic services
- [Example error budget policy](https://sre.google/workbook/error-budget-policy/), a real policy you can copy and adapt
