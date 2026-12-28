---
title: "Auto scaling and load testing"
course: cloud-computing
topic: running-at-scale
order: 1
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/prosit 3/week10_lab_Students.docx (Lab 10, Parts A and C, troubleshooting, homework stress test)
  - School/Cloud Computing/lectures/week05_lecture.pptx (slide 11, auto scaling behind a load balancer)
  - docs.aws.amazon.com/autoscaling/ec2/userguide (target tracking, step and scheduled scaling, instance warm-up, cooldowns)
  - grafana.com/docs/k6/latest (test types, stages, thresholds)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (loadtest/README.md, loadtest/results/before/report.md, deploy/terraform/autoscaling.tf, variables.tf)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (README.md results table, Makefile stress target)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (evidence/lab10/4-autoscaling-evidence.md, evidence/lab10/6-loadtest-report.md)
---


# Auto scaling and load testing

## What you'll learn

How to tell the cloud when to add and remove servers, why new servers always arrive late, how to test your system with fake users before real ones come, and how to read the results to find the part that breaks first.

## Before you start

Read [scalability, elasticity and fault tolerance](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) first: it explains auto scaling groups and why servers should keep nothing about users between requests. [Load balancers and CDNs](../05-networking/02-load-balancers-and-cdns.md) explains the load balancer that shares requests between servers.

## Half-time in Wa

A small team in Wa runs a fan app for the town's football club. It shows live scores, and at half-time fans have fifteen minutes to predict the final score. The best guess wins airtime.

Two servers are plenty for ordinary matches, but the team set up auto scaling anyway: "add a server when average CPU goes above 70%, up to six". Then came the derby. At half-time thousands of fans opened the app at once. Predictions took four or five seconds to save, and some failed. The team opened their dashboard expecting six servers. There were two, and CPU on both sat at about 25%.

Why did auto scaling do nothing? And how could they have found out on a quiet Tuesday instead?

## Three numbers for every group

An **auto scaling group** is a set of identical servers that the cloud grows and shrinks for you. Every group has three numbers:

- the **minimum**: never fewer servers than this, even at 3am;
- the **maximum**: never more than this, however busy it gets (this caps your bill);
- the **desired** count: how many servers the group should run right now.

Your scaling rules change the desired count, and the group starts or stops servers to match it. If a server dies, the group starts a replacement.

The Wa team had minimum 2 (so one dead server doesn't take the app down), maximum 6 and desired 2.

## Three kinds of rule

There are three common ways to change the desired count. These are AWS's names; Azure and Google Cloud have the same ideas.

### Target tracking

You pick a metric (a number the cloud measures every minute or every few minutes, such as CPU) and a target value, and the cloud works out how many servers keep the metric near the target, like a thermostat. "Keep average CPU at 70%" is one. It adds servers when the metric is above target and removes them, more slowly, when it falls well below. Most teams should start here.

### Step scaling

You write the steps out yourself: when CPU is between 70% and 85%, add one server; above 85%, add three.

### Scheduled scaling

You change the numbers at a set time, because you know a rush is coming. Fixtures are published weeks ahead, so the Wa team can say: on match days, from 30 minutes before kick-off, run at least four servers. In [Terraform](../08-devops-and-automation/02-infrastructure-as-code.md) (illustrative, not a complete setup):

```hcl
resource "aws_autoscaling_schedule" "match_day" {
  scheduled_action_name  = "match-day"
  autoscaling_group_name = aws_autoscaling_group.app.name
  recurrence             = "30 14 * * 6" # Saturdays at 14:30, kick-off is 15:00
  time_zone              = "Africa/Accra"
  min_size               = 4
  max_size               = 6
  desired_capacity       = 4
}
# A second schedule at 18:00 sets min_size and desired_capacity back to 2.
```

The schedule has servers ready; target tracking handles anything bigger.

## New servers arrive late

Real servers don't appear the moment fans pile in. Count the delays:

1. The metric has to be collected. AWS reports server CPU every 5 minutes by default, or every minute if you turn on detailed monitoring.
2. The rule waits to be sure. With one-minute data, the alarm AWS sets up for target tracking waits for three readings above target in a row, so one busy minute doesn't buy servers you don't need. With 5-minute data it reacts even later.
3. The server boots, installs or pulls your app, and starts passing health checks.

Add those up and a new server often starts helping ten minutes or more after the rush began. Half-time lasts fifteen.

**Warm-up** is how long a new server gets before its numbers count towards the group's average. During warm-up it already counts towards the desired number, so the group doesn't keep adding servers for the same rush while the first ones boot, and its near-zero CPU doesn't drag the average down. On AWS, target tracking and step scaling use warm-up. **Cooldown** is the older idea, used by simple scaling rules: a fixed pause after any scaling action before the group may scale again.

Neither makes servers start faster. For short rushes, have them running already (a schedule, or a higher minimum).

## Scale on the number that runs out

Back to the derby. A prediction is a few lines of work and then a long wait for the database to save it. A server that is waiting does almost nothing with its CPU, so the servers sat at 25% while fans stared at a spinning wheel, and "add servers above 70% CPU" never came close to firing.

Ask which number goes up when fans start to suffer, and scale on that one:

- CPU, if the servers really compute: resizing photos, running a model.
- Requests per server, for most web APIs. If one server comfortably handles 600 requests a minute, target 600 and the group adds a server for every extra 600. On AWS this is the `ALBRequestCountPerTarget` metric.
- Queue length, for background workers: if 5,000 messages are waiting, add workers.

The team can only know a server handles 600 a minute by testing it.

## Load testing: fake users before real ones

A **load test** sends traffic from fake users at your system and records what happens. A tool such as k6, Locust or Artillery plays hundreds of users, each following a short script: read the score, send a prediction, pause, repeat.

Run it against a copy of your system (staging), not the live one, unless the test only reads: fake predictions are hard to clean out of a live database.

Each shape of test answers a different question:

- A **ramp test** climbs slowly to your expected peak and holds there. Does auto scaling kick in on the way up?
- A **spike test** jumps from quiet to very busy in seconds. What happens before new servers arrive? Half-time is a spike.
- A **soak test** holds an ordinary load for hours. It finds slow problems, such as memory that leaks a little on every request.
- A **stress test** (k6 calls this a breakpoint test) keeps climbing until something breaks. Where is the limit, and what fails first?

Here's a spike test for the fan app in k6, which uses JavaScript. It's illustrative; the address is a placeholder.

```javascript
import http from 'k6/http';
import { sleep } from 'k6';

export const options = {
  stages: [
    { duration: '2m', target: 50 },    // first half: a few fans checking the score
    { duration: '30s', target: 800 },  // the whistle goes
    { duration: '10m', target: 800 },  // half-time predictions
    { duration: '1m', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<1000'], // 95% of requests answered within 1 second
    http_req_failed: ['rate<0.01'],    // fewer than 1% of requests fail
  },
};

const API = 'https://staging.example.com/api';

export default function () {
  http.get(`${API}/score`);
  http.post(`${API}/predictions`, JSON.stringify({ home: 2, away: 1 }), {
    headers: { 'Content-Type': 'application/json' },
  });
  sleep(1 + Math.random() * 3); // a fan pauses 1 to 4 seconds
}
```

`stages` sets how many fake users (k6 calls them virtual users) run at each point. `thresholds` are the pass marks; if one fails, k6 exits with an error, so a [pipeline](../08-devops-and-automation/01-devops-and-ci-cd.md) can stop on it. Choose them before you run it.

## Reading the results: p95 and error rate

The average response time is what everyone looks at first, and it's the least useful. Here are 200 requests from the fan app's first spike test:

```python
import math

def percentile(values, p):
    # Nearest rank: the smallest value with at least p% of the values at or below it
    ordered = sorted(values)
    rank = math.ceil(p / 100 * len(ordered))
    return ordered[rank - 1]

# 200 requests from a spike test: (milliseconds, HTTP status)
results = ([(150 + (i * 37) % 120, 200) for i in range(180)]  # most are quick
           + [(2400 + i * 200, 200) for i in range(14)]       # these waited for the database
           + [(5000, 503)] * 6)                               # these gave up after 5 seconds

times = [ms for ms, status in results]
errors = sum(1 for ms, status in results if status >= 500)

print(f"average: {sum(times) / len(times):.0f} ms")
print(f"median:  {percentile(times, 50)} ms")
print(f"p95:     {percentile(times, 95)} ms")
print(f"p99:     {percentile(times, 99)} ms")
print(f"errors:  {errors} of {len(results)} ({errors / len(results):.1%})")

# average: 597 ms
# median:  216 ms
# p95:     4200 ms
# p99:     5000 ms
# errors:  6 of 200 (3.0%)
```

An average of 597 ms sounds fine, but it describes nobody: most fans got about 200 ms, and one in ten waited between 2.4 and 5 seconds. The **p95** (95th percentile) is the time within which 95% of requests finish. Here it's 4.2 seconds, so one fan in twenty waited at least that long. The p99 is the same idea for 99%: the slowest one request in a hundred took 5 seconds or more. Set pass marks on p95 and p99; on a busy day the unlucky 5% is a lot of people.

The **error rate** is the share of requests that failed: 3% here. Read it next to latency: fast answers mean little if more of them are errors.

Against the k6 pass marks, this run fails both.

## Finding the bottleneck

A **bottleneck** is the part of the system that runs out first and holds everything else back. A request to the fan app passes through a chain:

```mermaid
flowchart LR
    F[Fans' phones] --> LB[Load balancer]
    LB --> A1[App server 1]
    LB --> A2[App server 2]
    A1 --> P1[Pool: 20 connections]
    A2 --> P2[Pool: 20 connections]
    P1 --> DB[(One database)]
    P2 --> DB
```

App servers can multiply. The database usually can't: one main copy takes every write. So for a web app the bottleneck is often the database.

Each app server keeps a **connection pool**: a few open database connections that requests take turns using, because opening a new one for every request is slow. If all 20 are busy, the next request waits. If it waits too long, it fails.

To find the bottleneck, run the test while watching every link on one screen, minute by minute: app server CPU, p95 at the load balancer, and the database's CPU and open connections. Look for the link that's full while the others aren't.

Running the spike test again with every link on screen, the Wa team saw app CPU at 25%, database CPU at about 40%, and database connections flat at exactly 40 for all of half-time: two servers, 20 each, every one in use. The database had room to spare, but the pools were full. Requests queued for a connection, the slowest gave up after 5 seconds, and those were the errors.

More app servers would have helped, since each brings 20 more connections, but the group never added any because CPU stayed low. Raising the pool gets the same connections without paying for more servers. So the team raised the pool to a size the database could take, made each request hold a connection for less time (the score page now reads from a cache refreshed every 5 seconds), scaled on requests per server and added the match-day schedule. Then they ran the same spike test again.

## In the course

We learnt this in a lab, not a lecture: Lab 10, at the start of the third prosit (a smart-city system for Accra). Each team set a target tracking rule, ran a k6 ramp test and checked whether its group scaled out during the test. The lab's notes said to try requests per server if CPU stays low and scaling never fires. The optional homework pushed the test harder to find what broke first: the app, the database or the load balancer.

- In this prosit, Group 1 ramped k6 to 200 users against their single production server: 87,598 requests in 13 minutes, 17 failed (0.02%), API p95 216 ms. CPU peaked at 27%, so their group, which adds a server above 50% average CPU, would have stayed at one. Their report says where one server starts to slow down hasn't been measured yet. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2 load-tested this prosit's sensor pipeline rather than a web page, with fake sensors: 5,000 readings a minute, none lost, slowest 235 ms. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3's servers arrived after the rush in this prosit. Their k6 ramp to 100 users lasted four and a half minutes, with no failures and a p95 of 903.5 ms, while the database's highest CPU sample hit 98.4%. Their group (minimum 1, maximum 4, starting at 2, scaling on requests per server) did grow from 2 to 4, but the decision came about 2 minutes after the test ended and the new servers were ready about 7 minutes after it. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- Target tracking holds a metric near a target; step scaling follows steps you write; scheduled scaling changes the numbers ahead of rushes you can predict.
- New servers help minutes after a rush starts. For short spikes, have them running already.
- Scale on a number that rises when users suffer. CPU stays low on servers that mostly wait for a database.
- Ramp, spike, soak and stress tests answer different questions. Set pass marks before you run them, on p95 and error rate, not the average.
- The bottleneck is the link that's full while the rest aren't. For web apps it's often the database or its connection pool.

**Definitions**

- **Auto scaling group**: a set of identical servers that the cloud adds to and removes from, between a minimum and a maximum.
- **Target tracking**: a scaling rule that adds or removes servers to keep a metric near a target value.
- **Warm-up**: the time a new server gets before its metrics count towards the group's average.
- **Cooldown**: a pause after a scaling action before the group may scale again.
- **p95 latency**: the time within which 95% of requests finish.
- **Bottleneck**: the part of a system that runs out first and holds the rest back.
- **Connection pool**: a set of open database connections that an app server's requests take turns using.

**Practice questions**

1. An online shop in Koforidua texts all its customers at 09:00 every Friday with the week's discount. Traffic jumps tenfold within two minutes and dies down by 10:00. The shop uses target tracking on CPU at 60%, minimum 2, maximum 10. Every Friday the site is slow, and new servers appear around 09:08. What would you change?

    ??? note "Answer"
        The rule works but reacts too late for a rush that builds in two minutes. The shop knows exactly when it comes, so add scheduled scaling: raise the minimum (say to 8) at 08:50 on Fridays and drop it back at 10:15. Keep target tracking for anything bigger.

2. A load test reports an average of 300 ms, a p95 of 3.8 seconds and a 0.2% error rate. The pass marks were p95 under 1 second and errors under 1%. Did it pass, and what does the gap between average and p95 tell you?

    ??? note "Answer"
        It failed on p95, though errors are fine. Most requests are fast, but at least 1 in 20 takes 3.8 seconds or more. Something makes some requests wait, and the average hides it.

3. During a stress test, a team's group grows from 2 to 8 app servers. App CPU stays below 30%. Database connections climb from 40 to 160, then requests fail with "too many connections". What's the bottleneck, and why did scaling out make it worse?

    ??? note "Answer"
        The database's connection limit. Each app server opens its own pool (20 here), so 8 servers ask for 160. Fixes: a connection pooler or proxy in front of the database, caching reads, and smaller pools or a lower group maximum.

## Further reading

- [Target tracking scaling policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html), AWS's guide, including how it decides when to scale
- [Scheduled scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-scheduled-scaling.html), AWS's guide to scaling at set times
- [Set the default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html), AWS on warm-up and why it matters
- [Load test types](https://grafana.com/docs/k6/latest/testing-guides/test-types/), k6's short guide to smoke, average-load, stress, soak, spike and breakpoint tests
- [Handling overload](https://sre.google/sre-book/handling-overload/), a chapter of Google's free SRE book on what servers should do with too much work
