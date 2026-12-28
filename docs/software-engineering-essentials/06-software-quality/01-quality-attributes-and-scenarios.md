---
title: "Quality attributes: availability, performance, reliability, and how to write them down"
course: software-engineering-essentials
topic: software-quality
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 10.md (L117 to L215, no timestamps)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 17.md (04:48 to 07:59, 08:10 to 11:54, 13:05 to 24:38, 55:53 to 56:28, 57:17 to 57:57)
  - School/Software Engineering Essentials/Ashesi_Quality_Attributes_PBL_Slide_Deck.pptx (slides 3 and 5; checking only, no examples or numbers reused)
  - School/lessons/se-outline.md (row 06-01, ruling 6) and se-taught.md (A1, B, C1, C2)
  - SEI, Quality Attribute Workshops (QAWs), Third Edition (CMU/SEI-2003-TR-016)
  - sre.google/sre-book/service-level-objectives/
  - Bass, Clements and Kazman, Software Architecture in Practice (cited by name only)
  - Dean and Barroso, The Tail at Scale (Communications of the ACM, 2013)
  - Little, Little's Law as Viewed on Its 50th Anniversary (Operations Research, 2011), doi.org/10.1287/opre.1110.0940
  - github.com/ASU-MICS-2028/se-company-a-capstone docs/performance/2026-12-06-integrated-load-test.md (lines 47 to 53, 71; main)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/test/10-performance-results.md (lines 3, 7) and docs/requirements/ux-and-requirements.md (line 132), dev branch
---

# Quality attributes: availability, performance, reliability, and how to write them down

## What you'll learn

The main quality attributes and the order to look at them in, how to write each one as a six-part scenario that someone can test, and the performance basics behind a good scenario: latency, throughput, slow tails and Little's Law.

## Before you start

Read [Requirements](../01-software-engineering-basics/02-requirements.md) first: it explains functional and non-functional requirements. [What software architecture is](../05-software-architecture/01-what-software-architecture-is.md) shows why quality needs decide a system's shape. Percentiles (p50, p95, p99) are taught in Cloud Computing's [auto scaling and load testing](../../cloud-computing/09-running-at-scale/01-auto-scaling-and-load-testing.md), and [monitoring and SLOs](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md) shows how teams watch a target over time. This lesson builds on both.

## "Fast" on market morning

Adoma Ofosuhene looks after the app for a traders' credit union in Goaso. Members use it on their phones to check their savings balance and to pay suppliers by mobile money. When the app was built, her requirements list had one line about quality: "The app must be fast and always available."

On market mornings the complaints start. A cloth seller says the balance screen "just spins". Adoma calls the developer, who opens his dashboard and says the app is fast: the average response time this morning was about one second.

Both think they're right. What should Adoma have written instead of "fast", so that the developer, the traders and she could all check the same thing?

## The main quality attributes

A **quality attribute** says how well a system does its job, rather than what the job is. [Requirements](../01-software-engineering-basics/02-requirements.md) called these non-functional requirements. "A member can check their balance" is functional; how quickly, and who else can see that balance, are quality attributes.

In this course, the order to look at them was: availability first, then performance, then reliability. If the app isn't there, nothing else matters yet. If it's there, it must answer well right now, and then keep answering well, day after day.

| Attribute | The question it asks | In Adoma's app |
|---|---|---|
| Availability | Can people open it and use it when they need to? | The app opens and answers at 7 am on market day |
| Performance | How quickly does it answer, and how much can it handle at once? | A balance check comes back in about a second, even with the whole market checking |
| Reliability | Does it keep doing the right thing over time, without failing? | The balance shown is today's, every time, for months |
| Security | Can it keep out people who shouldn't get in? | Nobody can see a member's balance without their PIN |
| Usability | Can the people it's for use it without help? | A trader who reads little English can pay a supplier |
| Modifiability | How much work is a change? | Adding a second mobile-money partner touches one part of the code |

Availability and reliability sound alike. But an app can open every time (available) and still show yesterday's balance after a nightly sync quietly fails (unreliable). The next three lessons do the maths for both: [Availability and the nines](02-availability-and-the-nines.md), [MTBF and MTTR](03-mtbf-and-mttr.md), and [Series, parallel and block diagrams](04-series-parallel-and-reliability.md).

The last three rows are taught elsewhere: security in Cloud Computing, starting with [security goals](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md), usability in [checking a design with users](../02-user-experience-design/04-double-diamond-and-testing-with-users.md), and modifiability through [design patterns](../04-design-patterns/01-what-design-patterns-are.md) and architecture styles.

## Why "fast" can't be tested

[Requirements](../01-software-engineering-basics/02-requirements.md) turned "fast" into a number. A scenario adds who sends the request, when, and which part of the system answers. Adoma's line doesn't say fast for what (a balance check and a payment do different amounts of work), or when (3 pm on a quiet Tuesday is easy; 7 am on market day is the real test), or how fast. So the developer's "one second on average" and the cloth seller's spinning screen can both claim to meet it.

## The six-part quality attribute scenario

A **quality attribute scenario** is a short story about one event and how the system must respond, ending in a number. This six-part form comes from the Software Engineering Institute (SEI) at Carnegie Mellon University. It's used in the SEI's Quality Attribute Workshop and in Bass, Clements and Kazman's book *Software Architecture in Practice*, written at the SEI (which spells it "artifact"):

1. Source: who or what causes the event (members' phones, a failing disk, an attacker, a developer).
2. Stimulus: the event that arrives (a balance request, a server crash, a request to change the code).
3. Environment: the conditions when it arrives (a normal day, a peak hour, one server already down, at design time).
4. Artefact: the part of the system the event hits (the whole app, the server program, the database, the payment code).
5. Response: what the system does about it.
6. Response measure: the number that says whether the response was good enough.

```mermaid
flowchart LR
    S["Source<br/>members' phones"] --> St["Stimulus<br/>balance checks,<br/>12 a second"]
    St --> A
    subgraph E ["Environment: market morning, 7 to 8 am"]
        A["Artefact<br/>credit union server<br/>and database"]
    end
    A --> R["Response<br/>correct balance,<br/>or a clear error"]
    R --> M["Response measure<br/>95% within 1 s,<br/>timed at the server"]
```

Here is Adoma's "fast" rewritten as one performance scenario:

| Part | Adoma's scenario |
|---|---|
| Source | Members on their phones |
| Stimulus | Balance checks arriving at about 12 a second |
| Environment | Market morning, 7 to 8 am, all servers up |
| Artefact | The credit union's server program and its database |
| Response | Each check returns the member's correct balance, or a clear "try again" message |
| Response measure | 95% of checks answered within 1 second, timed at the server, over the hour; at most 1 in 200 fail |

Every line can now be argued with: a trader can say 12 a second is too low, and the developer can say timing at the server leaves out the mobile network.

The other attributes fit the same six boxes:

| Attribute | Source and stimulus | Environment and artefact | Response and measure |
|---|---|---|---|
| Availability | The main server's disk fails | Working hours; the server | A standby copy takes over; members are back within 5 minutes, and no payment is lost |
| Security | Someone outside tries many PINs on one account | Normal use; the sign-in step | Locks after 5 wrong tries; the member gets an SMS within 1 minute |
| Modifiability | The developer must add a second mobile-money partner | At design time; the payment code | The change is made and tested; within 3 days of work, without touching the balance code |

Give each scenario an ID, like the NFR-03 labels in [Requirements](../01-software-engineering-basics/02-requirements.md), so a test can say which one it checks.

## Performance basics

### Latency and throughput

**Latency** is how long one request takes, from arriving to being answered. **Throughput** is how many requests the system finishes per second (or per minute, or per hour).

A trotro from Goaso to Kumasi carries many people per trip (high throughput) but takes a while (high latency); a motorbike is quicker for one person and carries far fewer. In a scenario, the stimulus usually carries the rate ("12 a second") and the response measure the latency ("within 1 second").

### Slow tails

An average hides the slow requests: a few nine-second balance checks vanish into a one-second average, which is how the developer and the cloth seller both felt right. [Auto scaling and load testing](../../cloud-computing/09-running-at-scale/01-auto-scaling-and-load-testing.md) shows how to report percentiles instead.

One thing catches teams out. Adoma's home screen makes four calls at once (balance, recent payments, loan status, notices) and can't show until the slowest one answers. If each call is slow one time in twenty, and the four are independent, the chance that at least one is slow is

$$
1 - 0.95^4 \approx 0.185
$$

Nearly one home screen in five is slow, though each call is slow only 5% of the time. Google's Jeff Dean and Luiz André Barroso call this "the tail at scale": the more calls a page waits on, the more the rare slow ones matter. Real slow calls often come together (a busy database slows all four), so treat 18.5% as a rough guide.

### Little's Law

Think of the credit union's banking hall. About 30 members walk in each hour (0.5 a minute), and each spends 20 minutes inside on average. At a typical moment, then, about \(0.5 \times 20 = 10\) people are in the hall.

That's **Little's Law**, named after John Little, who proved it in 1961:

$$
L = \lambda W
$$

- \(L\) is the average number of items inside the system (members in the hall, requests in the server).
- \(\lambda\) (the Greek letter lambda) is the average arrival rate (members per minute, requests per second).
- \(W\) is the average time each item spends inside, waiting plus being served.

It holds for anything you draw a boundary around (the whole app, one server, one queue) as long as it's stable: over a long enough time, things leave as fast as they arrive. If arrivals keep outrunning departures, the queue just grows and there's no settled \(L\) to find. So check that first.

Now the server. Requests arrive at about 12 a second, and the server has 8 workers: it can work on 8 requests at once, and a ninth waits in a queue.

```python
arrivals = 12      # λ: requests arriving per second on market morning
workers = 8        # requests the server can work on at once

for wait in (0.5, 1.5):            # W: seconds each request holds a worker
    capacity = workers / wait      # the most the workers can finish per second
    print(f"W = {wait} s: the most the workers can finish is {capacity:.1f} a second")
    if capacity > arrivals:
        print(f"  stable: L = {arrivals * wait:g} requests inside")
    else:
        print(f"  not stable: the queue grows by {arrivals - capacity:.1f} a second")

# W = 0.5 s: the most the workers can finish is 16.0 a second
#   stable: L = 6 requests inside
# W = 1.5 s: the most the workers can finish is 5.3 a second
#   not stable: the queue grows by 6.7 a second
```

On a normal market morning each request holds a worker for about 0.5 s, so 8 workers can finish at most \(8 / 0.5 = 16\) a second. That's more than the 12 arriving, so the system is stable and \(L = 12 \times 0.5 = 6\): six requests inside, eight workers, room to spare.

Then the mobile-money partner slows down, and each request now holds a worker for 1.5 s. The most 8 workers can finish is \(8 / 1.5 \approx 5.3\) a second, well under the 12 arriving. The system isn't stable, so \(12 \times 1.5 = 18\) is never a level it settles at. The queue grows by about \(12 - 5.3 = 6.7\) requests every second until members give up and close the app. That's the cloth seller's spinning screen, though nothing on Adoma's server broke.

Little's Law works with averages. Use it, with the capacity check, to size workers and queues, and use percentiles for what members feel: her stimulus line gives \(\lambda\), and her measure is a 95% figure.

## In the course

Lecture 10 (no timestamps; lines 117 to 215 of the notes) set the order used above: availability first, then performance at a single moment, then reliability as performance over time. Lecture 17 came back to functional against quality requirements (04:48 to 07:59), restated that order (08:10 to 11:54), and then broke a quality requirement into a stimulus, its source, the context it happens in, a response and a measure, first for availability and then starting on performance (13:05 to 24:38). The six-part template, with the artefact as well, is on the quality attributes slide deck. Throughput, Little's Law and latency percentiles were left as reading near the end of Lecture 17 (55:53 to 56:28), with the slides pointed to at 57:17 to 57:57. Quiz 4 didn't ask about them.

In the final project, both companies measured speed:

- Company A load-tested Twɛn, their outpatient queue, in a burst of 100 users on one server process. Their write-up's conclusion: "In a burst of 100 users on one process, nothing failed, but staff actions reached the 500 ms target." The target was on the 95th percentile, and the three staff actions came in at 510, 490 and 510 ms: "nothing failed" and "fast enough" are separate checks. [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B's requirement NFR-01, for Nkenten AutoCare, asks for "95% of API responses under 500 ms with the demo data, under stated test conditions" (the API is the server program the app calls). As a scenario, with the source and stimulus filled in here: a bench tool standing in for the drivers' app sends search and reminder requests to the API on a staging server, and at least 95% of responses must be under 500 ms, timed on the server. Their results page reports: "On the server side, **99.8%** of the 922 responses took under 500 ms, against a target of at least 95%." [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- Quality attributes say how well a system does its job. In this course, look at availability, then performance, then reliability.
- "Fast" and "always available" can't be tested. Write each quality need as a six-part scenario: source, stimulus, environment, artefact, response, response measure.
- Latency is how long one request takes; throughput is how many finish per second.
- Averages hide slow requests, so write measures as percentiles. A screen waiting on several calls is slow more often than any one call.
- Little's Law, \(L = \lambda W\), links arrival rate, time inside and how many are inside. Check first that the workers can finish more than arrive.

**Definitions**

- **Quality attribute**: a measurable property of how well a system does its job, such as availability, performance or security.
- **Quality attribute scenario**: a six-part statement (source, stimulus, environment, artefact, response, response measure) that makes a quality need testable.
- **Response measure**: the number in a scenario that says whether the response was good enough.
- **Latency**: the time one request takes, from arriving to being answered.
- **Throughput**: how many requests the system finishes per second, minute or hour.
- **Tail at scale**: the effect where a page that waits on many calls is slow far more often than any single call.
- **Little's Law**: in a stable system, the average number inside equals the arrival rate times the average time inside, \(L = \lambda W\).

**Practice questions**

1. A community water board's billing app has this requirement: "The system should be reliable and quick when collectors look up a household's bill." Rewrite it as one six-part performance scenario, with numbers you choose.

    ??? note "Answer"
        One possible answer. Source: bill collectors on their phones. Stimulus: bill lookups at about 3 a second. Environment: the first week of the month, 8 to 10 am. Artefact: the billing service and its database. Response: the household's current bill, or a clear error. Response measure: 95% of lookups answered within 800 ms, timed at the server, at most 1 in 500 failing. "Reliable" needs its own scenario (such as days between failures).

2. A farm-supply shop's order page waits on 3 calls (stock, price, delivery slots) before it shows. Each call is slow 2% of the time, independently. What share of page loads are slow? What if a redesign makes the page wait on 10 such calls?

    ??? note "Answer"
        With 3 calls: \(1 - 0.98^3 = 1 - 0.9412 \approx 5.9\%\), so about 1 page load in 17. With 10 calls: \(1 - 0.98^{10} \approx 1 - 0.8171 \approx 18.3\%\), nearly 1 in 5, though no single call got slower. If the calls tend to be slow together, the real figure would be lower.

3. A district library's catalogue search gets 6 requests a second, and each holds one of 3 workers for 0.4 s. (a) What's the most the workers can finish per second, and how many requests are inside at a typical moment? (b) During exam week, arrivals rise to 9 a second. What happens?

    ??? note "Answer"
        (a) \(3 / 0.4 = 7.5\) a second, more than the 6 arriving, so it's stable and \(L = 6 \times 0.4 = 2.4\) requests inside. (b) 9 a second is more than the 7.5 the workers can finish, so the system isn't stable: the queue grows by about \(9 - 7.5 = 1.5\) requests a second and waits keep rising. It needs a fourth worker (\(4 / 0.4 = 10\) a second) or faster searches before exam week.

## Further reading

- [SEI: Quality Attribute Workshops (QAWs), Third Edition](https://insights.sei.cmu.edu/library/quality-attribute-workshops-qaws-third-edition/), the free report that uses the six-part scenario form.
- [Google SRE book: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/), on choosing measures and why percentiles beat averages.
- [Jeff Dean and Luiz André Barroso: The Tail at Scale](https://research.google/pubs/the-tail-at-scale/), on why rare slow requests matter more as pages make more calls.
- [John Little: Little's Law as Viewed on Its 50th Anniversary](https://people.cs.umass.edu/~emery/classes/cmpsci691st/readings/OS/Littles-Law-50-Years-Later.pdf), the law explained by the man it's named after (a free copy of his 2011 paper in Operations Research).
