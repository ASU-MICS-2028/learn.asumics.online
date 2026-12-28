---
title: "Availability and the nines"
course: software-engineering-essentials
topic: software-quality
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 17.md (27:36 to 29:47 the nines and yearly downtime; 30:22 to 31:36 extra servers add nines, two-server figure wrong per ruling 13; 32:25 to 37:36 uptime over total time; 45:00 to 48:21 strict vs lenient, an SLA should say which)
  - School/lessons/se-outline.md ruling 13 (99.9% a year is 8 h 45 min 36 s; two independent 90% servers give 99%)
  - github.com/ASU-MICS-2028/se-company-a-capstone (docs/quality/availability-and-reliability.md, line 89, draft targets met by the offline-board figure 0.9989 and every patient channel, board target not met in the correlated case)
  - github.com/ASU-MICS-2028/se-company-b-capstone, branch dev (docs/test/09-availability-results.md, lines 3, 7, 9 to 13, 15, 17)
  - sre.google/sre-book/availability-table (time-based availability table); sre.google/sre-book/service-level-objectives
---

# Availability and the nines

## What you'll learn

How to work out availability from a log, how many minutes each extra nine allows in a year, a month and a day, and why the same month can honestly come out as 99.92% or 98.41% depending on what you count as "down". You'll also see roughly why a second server adds a nine.

## Before you start

Read [Quality attributes and scenarios](01-quality-attributes-and-scenarios.md) first, and skim Cloud Computing's [The nines](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md) and [Monitoring, golden signals, SLOs and error budgets](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md), which this lesson builds on without repeating.

## A 99.9% month in Juaben

Asantewaa Boakye is the only IT person at a small water company in Juaben. Most homes on its pipes have prepaid meters. A family pays for water credit by mobile money, the company's top-up service sends back a 20-digit token, and they type it into the meter. When the credit runs out, the meter shuts the tap.

Asantewaa set up a free uptime monitor that pings the server once a minute (a ping is a tiny "are you there?" message), and she pauses it during announced maintenance. At the end of November it emailed its monthly report: 99.9% up. The same week, the complaints book at the office had 23 entries saying the top-up "never works in the evening". One woman had waited until nine at night for a token so she could bath her children.

Which one is right? And when the board asks Asantewaa to promise a number for next year, what should she write down, and how should she check it?

## Availability is uptime over total time

**Availability** is the share of time a system is working:

$$A = \frac{\text{uptime}}{\text{uptime} + \text{downtime}} = \frac{\text{uptime}}{\text{total time}}$$

**Uptime** is the time it's working and **downtime** the time it isn't. Put both in the same unit before you divide; minutes are usually easiest.

November has 30 days, so \(30 \times 24 \times 60 = 43{,}200\) minutes. If the service was down for 36 of them:

$$A = \frac{43{,}200 - 36}{43{,}200} = \frac{43{,}164}{43{,}200} \approx 0.99917 = 99.917\%$$

The hard part is deciding which minutes go on top and which go underneath.

## Measured, promised and predicted

A measured figure comes from a log of what happened: a program checked the service every minute and wrote down "up" or "down". The monitor's 99.9% is measured. In site reliability engineering (SRE), Google's name for running live services, a measured number like this is an SLI (service level indicator).

A promised figure is a target written down in advance: "at least 99.5% of each month". Inside a team it's an SLO (service level objective), a goal you choose. Written into a contract, with money back if it's missed, it's an SLA (service level agreement). A promise that doesn't say how it will be measured can't be checked.

A predicted figure is worked out from the parts (see [Series, parallel and block diagrams](04-series-parallel-and-reliability.md)). It tells you whether a design can meet a promise; only a measurement tells you whether it did.

What gets checked matters too. The monitor only asks whether the server answers. The woman in Juaben needs the server, the database and the mobile money provider all at once. So Asantewaa added a script on an office laptop that buys a little credit for a test meter every minute (the company refunds it each day) and records what comes back: a black-box check, testing from outside as a user would.

## The nines, per year, month and day

People quote availability as a number of nines: 99.9% is "three nines", 99.99% "four nines". To turn a percentage into allowed downtime, multiply what's left over by the period:

$$\text{downtime} = (1 - A) \times \text{period}$$

The year length changes the answer, so say which one you use. This lesson uses 365 days, which is \(365 \times 24 \times 60 = 525{,}600\) minutes. For three nines:

$$0.001 \times 525{,}600 = 525.6 \text{ minutes} = 8 \text{ h } 45 \text{ min } 36 \text{ s}$$

The 0.6 of a minute is 36 seconds, which is why sources say "8 h 45 min" or "8 h 46 min". With a 365.25-day year (allowing for leap years) the same 99.9% gives 8 h 45 min 57.6 s. Months here are 30 days.

Cloud's table stops at the month. This one adds a day column and the in-between targets people really write (99.5%, 99.95%). Change the list or the periods to try your own:

```python
YEAR = 365 * 24 * 60 * 60     # seconds in a 365-day year
MONTH = 30 * 24 * 60 * 60     # a 30-day month
DAY = 24 * 60 * 60


def downtime(percent, period):
    """Seconds of downtime allowed: (1 - A) x period."""
    return round((100 - percent) / 100 * period, 2)


def readable(seconds):
    days, rest = divmod(seconds, DAY)
    hours, rest = divmod(rest, 3600)
    minutes, secs = divmod(rest, 60)
    words = [f"{int(n)} {unit}" for n, unit in
             [(days, "d"), (hours, "h"), (minutes, "min")] if n >= 1]
    if round(secs, 1) > 0:
        words.append(f"{round(secs, 1):g} s")
    return " ".join(words)


for a in [90, 99, 99.5, 99.9, 99.95, 99.99, 99.999]:
    row = [readable(downtime(a, p)) for p in (YEAR, MONTH, DAY)]
    print(f"{a:g}%".ljust(8) + " | ".join(row))

# 90%     36 d 12 h | 3 d | 2 h 24 min
# 99%     3 d 15 h 36 min | 7 h 12 min | 14 min 24 s
# 99.5%   1 d 19 h 48 min | 3 h 36 min | 7 min 12 s
# 99.9%   8 h 45 min 36 s | 43 min 12 s | 1 min 26.4 s
# 99.95%  4 h 22 min 48 s | 21 min 36 s | 43.2 s
# 99.99%  52 min 33.6 s | 4 min 19.2 s | 8.6 s
# 99.999% 5 min 15.4 s | 25.9 s | 0.9 s
```

Restarting Asantewaa's server after an update takes about 2 minutes. At three nines that one restart uses more than a day's share (1 min 26.4 s), but little of a month's 43 min 12 s. So the period matters almost as much as the nines: a monthly promise lets quiet days pay for a bad hour.

Four nines allows 4 min 19.2 s a month, less than it takes most people to notice a problem and log in, so only automatic recovery keeps up.

## What counts as down

Back to November. Asantewaa's test top-up script sorted every minute of the month into one of five kinds:

- 120 minutes of planned maintenance, one Sunday, 01:00 to 03:00, announced a week before;
- 36 minutes when the server didn't answer at all;
- 140 minutes when the page loaded but no token came back (the mobile money step timed out);
- 390 minutes when a token came, but after more than 5 seconds;
- everything else, when a token came back within 5 seconds.

Which of those are "down"? Each rule below is one someone could defend:

| Rule | Down minutes | Out of | Availability |
|---|---|---|---|
| Only "no answer" counts, planned work left out (the monitor's way) | 36 | 43,080 | 99.92% |
| Planned maintenance counts too | 156 | 43,200 | 99.64% |
| A failed top-up counts too | 296 | 43,200 | 99.31% |
| A slow token counts too | 686 | 43,200 | 98.41% |

Same month, same log. At 99.92% the service lost 36 minutes. At 98.41% it lost 686 minutes (11 h 26 min), most of them in the hours families top up.

The lecture called the two ends strict and lenient counting. Strict counting calls a minute up only when everything worked properly. Lenient counting also calls degraded minutes up, when the system was slow or partly broken. Neither rule is wrong, but they give different numbers for the same month, so a promise has to name its rule.

```mermaid
flowchart TD
    M[One minute of the month] --> P{Planned and announced?}
    P -->|"yes"| X[Count it or leave it out: the promise must say which]
    P -->|"no"| A{Did the server answer?}
    A -->|"no"| D[Down]
    A -->|"yes"| T{Did a token come back?}
    T -->|"no"| D
    T -->|"yes"| S{Within 5 seconds?}
    S -->|"no"| D
    S -->|"yes"| U[Up]
```

That's Asantewaa's rule, the strictest in the table. A promise she can check names the action ("a test top-up returns a token", not "the server"), the time limit that turns slow into down, where the check runs from, how often it runs (an outage shorter than the gap between checks is never seen), the period, and whether planned work counts.

## Planned and unplanned downtime

**Unplanned downtime** is anything you didn't choose: a crash, a power cut, a provider timing out. **Planned downtime** is time you take the service off on purpose to update it, move it or fix hardware, usually in a **maintenance window**, a slot agreed and announced in advance.

Many SLAs leave planned downtime out, as the monitor did while paused. That's fair for a short, announced window at a quiet hour, and unfair when "planned" hides outages: a provider with a four-hour window every Sunday can claim 99.99% while being off 16 to 20 hours a month. If you leave planned work out, cap it ("at most 2 hours a month, announced 3 days ahead").

A neater answer is to count only the hours that matter. Families in Juaben top up between about 06:00 and 22:00, so Asantewaa could promise availability over those 16 hours and do maintenance at 01:00, outside them. That changes the bottom of the fraction too: a 30-day month of 16-hour days is \(30 \times 16 \times 60 = 28{,}800\) minutes. In November all 566 unplanned bad minutes (36 + 140 + 390) fell inside those hours:

$$A = \frac{28{,}800 - 566}{28{,}800} = \frac{28{,}234}{28{,}800} \approx 98.03\%$$

That's lower than the 98.41% for the whole day, because the quiet night hours no longer pad the score.

## Two servers instead of one

Say a server is up 90% of the time. Add a second that can do the whole job, and the service is down only when both are down at once: 10% of 10%, or 1%. So two servers give 99%, cutting 36 d 12 h a year to 3 d 15 h 36 min. That holds only if they fail **independently**, not on one power line in one Juaben room; [Series, parallel and block diagrams](04-series-parallel-and-reliability.md) does the sums and the catches. A second server also does nothing for the 140 minutes when mobile money timed out, because both copies call the same provider.

## In the course

This was taught in Lecture 17: the nines and their yearly downtime (27:36 to 29:47, quoting about 8 hours 45 minutes for 99.9%), availability as uptime over total time with a short class exercise (32:25 to 37:36), and strict against lenient counting, with the point that an SLA should say which it uses (45:00 to 48:21). The lecture also showed extra servers adding nines (30:22 to 31:36), but its figure for two servers doesn't match the sum: two independent 90% servers give 99%. Quiz 4 then tested availability sums.

In the final project, both companies wrote availability targets.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. Their `docs/quality/availability-and-reliability.md` (line 89) notes two draft targets from a requirements matrix still being written: "Staff board: at least 99.8 % of clinic hours. Cloud path: at least 96 %." The file says both are met by the model's offline-board figure (0.9989) and by every patient channel, though the board target is not met if outages coincide: a prediction checked against a promise. "Of clinic hours" does the job of Asantewaa's 06:00 to 22:00, saying which minutes count.
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their `docs/test/09-availability-results.md` (dev branch) is a measured result: a script (their probe) checked their test server (staging) every minute for 72 hours, 4,320 slots (line 3). "NFR-09 is met." (line 7), NFR-09 being their availability requirement: health 99.93%, reminder 99.72% and mechanic search 99.54%, against at least 99.0%, with 100% probe coverage, so no slot went unrecorded (lines 9 to 13). Their rule for down is strict, with a 2-second limit: "They are the conservative figures: every slow answer counts as down." (line 15). Mechanic search came out lowest and the simple health check highest.

## Revision

**Key points**

- Availability is uptime over total time, in one unit. Keep measured, promised (SLO or SLA) and predicted figures apart.
- Downtime allowed is \((1 - A) \times \text{period}\). With a 365-day year, 99.9% allows 8 h 45 min 36 s a year, 43 min 12 s a 30-day month and 1 min 26.4 s a day. Say which year length you used.
- What counts as down decides the number: the same month was 99.92% or 98.41%. A promise should name the action checked, the time limit, where and how often the check runs, the period and how planned work is treated.
- Planned downtime is often left out of SLAs; cap it, or count only the hours that matter.
- Two independent 90% servers give 99%, because both must be down at once; copies that share power or a provider don't count as independent.

**Definitions**

- **Availability**: the share of a period a system is working, uptime divided by total time.
- **The nines**: shorthand for availability levels; three nines is 99.9%, four nines 99.99%.
- **Strict and lenient counting**: strict counts a minute as up only when everything worked properly; lenient also counts slow or partly broken minutes as up.
- **Planned downtime**: time the service is taken off on purpose, usually in an announced slot called a maintenance window.
- **Unplanned downtime**: downtime nobody chose, such as a crash or a power cut.
- **Independent failures**: failures with unrelated causes, so one copy failing says nothing about the other.

**Practice questions**

1. A district hospital's lab-results portal promises 99.9% of its 08:00 to 18:00 opening hours over a 30-day month. This month it had a 25-minute outage at 10:00 and a 12-minute one at 02:00. Did it keep the promise? Would it have kept a promise of 99.9% over the whole 24-hour day?

    ??? note "Answer"
        Opening hours in the month: \(30 \times 10 \times 60 = 18{,}000\) minutes, so 99.9% allows \(0.001 \times 18{,}000 = 18\) minutes. Only the 10:00 outage falls in opening hours, and 25 is more than 18, so the promise was broken. Over the whole day the month has 43,200 minutes and allows 43.2, and both outages together are 37 minutes, so a 24-hour promise would have been kept.

2. A courier firm in Bekwai has a parcel-tracking page for the online shops it delivers for. One week (7 days, 10,080 minutes) the page gave no answer for 45 minutes, loaded but showed no parcel locations for 200 minutes, and was off for 120 minutes of announced work. Work out availability the monitor's way (only "no answer" counts, planned work left out) and Asantewaa's way (everything counts). Which should it put in its contract with the shops?

    ??? note "Answer"
        The monitor's way: \(\frac{10{,}080 - 120 - 45}{10{,}080 - 120} = \frac{9{,}915}{9{,}960} \approx 99.55\%\). Asantewaa's way: \(45 + 200 + 120 = 365\) down minutes, so \(\frac{10{,}080 - 365}{10{,}080} = \frac{9{,}715}{10{,}080} \approx 96.38\%\). The shops want to know where their parcels are, and a page with no locations doesn't tell them, so a figure that counts those 200 minutes is the honest one. Whichever they show, they should say which rule made it.

3. A savings and loans company's app checks itself: a script on the app's own server loads the home page every minute, and it reported 99.97% for March. On the last Friday of March, customers couldn't see their balances for two hours because the database had stopped answering. Why did the check miss it, and how would you change the check?

    ??? note "Answer"
        The home page doesn't need the database, so it kept loading while balances failed. And a script on the same server can't see what customers see: a broken network link or an expired certificate would leave it reporting "up". Run the check from outside, on another network such as a phone line, and have it log in with a test account and open a balance within a time limit, so a missing or slow balance counts as down.

## Further reading

- [Availability table](https://sre.google/sre-book/availability-table/), Appendix A of Google's free Site Reliability Engineering book, with downtime per year, quarter, month, week, day and hour
- [Service level objectives](https://sre.google/sre-book/service-level-objectives/), the SRE book chapter on choosing what to measure and writing targets
- [Implementing SLOs](https://sre.google/workbook/implementing-slos/), from the free SRE workbook, on counting good events over all events and where to measure
- [Embracing risk](https://sre.google/sre-book/embracing-risk/), on why 100% is the wrong target and how a team decides what to do with the downtime it's allowed
