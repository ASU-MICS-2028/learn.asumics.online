---
title: "MTBF and MTTR: reading failures off a timeline"
course: software-engineering-essentials
topic: software-quality
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 18.md (04:59 to 16:16 reading a graph of up and down segments; 20:26 to 27:57 state your assumptions first, repairable or not; 24:06 to 29:40 acknowledging and diagnosing; summary line 27, round only at the end)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 17.md (52:05 to 55:16 MTBF runs between failures, repair inside it)
  - School/Software Engineering Essentials/Quiz 4_Software Quality Estimations - Rubric.md (the lecturer's confirmation after the quiz only; no quiz questions or numbers used)
  - School/lessons/se-outline.md ruling 7 (updated 28 Dec, the lesson works failure to failure as the class did) and se-taught.md D3
  - github.com/ASU-MICS-2028/se-company-a-capstone docs/quality/availability-and-reliability.md (lines 120 to 129)
  - github.com/ASU-MICS-2028/se-company-b-capstone, branch dev, docs/test/09-availability-results.md (lines 56, 79)
  - atlassian.com/incident-management/kpis/common-metrics (MTBF as operational time over failures; MTTR's several meanings)
  - sre.google/sre-book/introduction/ (MTTF and MTTR, playbooks)
---

# MTBF and MTTR: reading failures off a timeline

## What you'll learn

How to read MTBF and MTTR off a timeline of up and down stretches, counting MTBF from one failure to the next as this course did, and how they give availability. Then the other meanings of MTBF you'll meet elsewhere, and why you should say which one you're using before you start.

## Before you start

Read [Quality attributes and scenarios](01-quality-attributes-and-scenarios.md) for what availability and reliability mean, and [Availability and the nines](02-availability-and-the-nines.md) for availability as a percentage; Cloud Computing's [availability maths lesson](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md) covers the nines. Adding, dividing and percentages are all the maths you need.

## Two answers from one log

Ewurabena Asmah runs a cyber café in Enchi: eight computers, a printer, a binding machine and one internet link. A small program on the counter computer checks the link every minute and logs when it drops and returns.

The district office of a timber company wants to rent two of her computers every afternoon to upload its haulage records, and the manager asks: "How often does your internet break, and how long does it stay broken?" From last Tuesday's log, her two attendants each work out the "mean time between failures": one says 125 minutes, the other 150. Their availability figures don't match either.

Neither made an arithmetic slip. Which one should Ewurabena give the manager?

## Repairable or not

A fuse in the café's plug is **non-repairable**: when it blows, you throw it away. For a part like that, the useful number is how long it lasted, averaged over many fuses: the **mean time to failure (MTTF)**, from switching on to the first failure.

The internet link is **repairable**: someone restarts the router (the box that connects the café's computers to the internet) and the same link comes back. Almost all software is repairable too, so that's what this lesson is about.

## The timeline

Here is Tuesday's log, from 07:00 when the café opens to 17:00 when it closes. That's 600 minutes. The link failed four times:

| Failure | Went | Back | What happened |
|---|---|---|---|
| 1 | 08:35 | 08:50 | Power dipped and the router froze |
| 2 | 10:50 | 11:10 | Router dropped the connection and didn't reconnect by itself |
| 3 | 12:40 | 12:50 | Network provider's work on the mast |
| 4 | 14:50 | 15:05 | Router froze again |

Drawn as a timeline, with the down stretches in red:

```mermaid
gantt
    title Tuesday's internet link, 07:00 to 17:00
    dateFormat HH:mm
    axisFormat %H:%M
    section Link
    Up 95 min          :done, u1, 07:00, 08:35
    Down 15 min        :crit, d1, 08:35, 08:50
    Up 120 min         :done, u2, 08:50, 10:50
    Down 20 min        :crit, d2, 10:50, 11:10
    Up 90 min          :done, u3, 11:10, 12:40
    Down 10 min        :crit, d3, 12:40, 12:50
    Up 120 min         :done, u4, 12:50, 14:50
    Down 15 min        :crit, d4, 14:50, 15:05
    Up 115 min         :done, u5, 15:05, 17:00
```

Before any formula, read the stretches off and write them down. Times stay in minutes, the unit the log uses.

- Up stretches: 95, 120, 90, 120, 115. Total up time: 540 minutes.
- Down stretches: 15, 20, 10, 15. Total down time: 60 minutes.
- Check: \(540 + 60 = 600\), the whole window.

## MTTR and MTBF, failure to failure

**Mean time to repair (MTTR)** is the average length of a down stretch: from the moment the system fails to the moment it works normally again.

$$\text{MTTR} = \frac{\text{total down time}}{\text{number of failures}} = \frac{15 + 20 + 10 + 15}{4} = \frac{60}{4} = 15 \text{ minutes}$$

**Mean time between failures (MTBF)** is the average time from the start of one failure to the start of the next. Each gap holds one repair (its down part) and then one up stretch. This is how the course counted it, and how this lesson counts it. The failures started at 08:35, 10:50, 12:40 and 14:50, so there are three gaps:

| From | To | Gap | Inside it |
|---|---|---|---|
| 08:35 | 10:50 | 135 min | 15 down, then 120 up |
| 10:50 | 12:40 | 110 min | 20 down, then 90 up |
| 12:40 | 14:50 | 130 min | 10 down, then 120 up |

$$\text{MTBF} = \frac{135 + 110 + 130}{3} = \frac{375}{3} = 125 \text{ minutes}$$

That's the first attendant's 125. The down parts of the gaps average \((15 + 20 + 10)/3 = 15\) minutes, the same as the MTTR over all four failures, so each gap is, on average, 15 minutes of repair and \(125 - 15 = 110\) minutes up. (The fourth failure, at 14:50, starts no gap, because the next failure falls outside the window. Its 15 minutes still count in MTTR.)

## Availability from the same numbers

**Availability** is the share of time the system was up. With a failure-to-failure MTBF, take the repair out of the gap and see what's left:

$$A = \frac{\text{MTBF} - \text{MTTR}}{\text{MTBF}} = \frac{125 - 15}{125} = \frac{110}{125} = 0.88 = 88\%$$

That's the up share of the 375 minutes from 08:35 to 14:50: 330 up, 45 down, and \(330/375 = 0.88\).

Or skip the averages and read the whole day off the timeline:

$$A = \frac{\text{total up time}}{\text{total time}} = \frac{540}{600} = 0.9 = 90\%$$

The two differ because of the edges of the window. The gaps leave out the 95 minutes before 08:35 and the 130 minutes from 14:50 to 17:00, and those 225 minutes were mostly up (210 of them). So say which stretch your figure covers. The edges can push either way: the last outage always falls outside the gaps, so if it's a long one, the gap figure can come out higher than the whole day's.

One trap: the formula you'll see most often is \(A = \text{MTBF} / (\text{MTBF} + \text{MTTR})\). It only fits when MTBF means up time alone (next section). Put a failure-to-failure 125 into it and you get \(125/140 \approx 0.892857\), which counts each repair twice: once inside the 125 on top, and again when MTTR is added underneath.

Two habits from the course. Keep times in the unit you're given: this log is in minutes, so work in minutes, and a log in seconds stays in seconds. And round only at the last step, as Lecture 18 advised.

Ewurabena can give the manager this, with its assumption written first: "MTBF 125 minutes, counted from one failure to the next with repair included; MTTR 15 minutes; up 540 of 600 minutes on Tuesday (90%)".

## What MTTR is made of

Take failure 2, at 10:50:

1. 10:50: the link drops. Nobody notices, because the customers are typing CVs and letters, which don't need the internet.
2. 11:02: a customer tells the attendant his email won't send. That gap is the **time to detect**.
3. 11:04: Ewurabena finishes binding a document and comes over. That's the **time to acknowledge** (someone accepts the problem is theirs).
4. 11:06: she sees the router's internet light is red. That's the **time to diagnose**.
5. 11:08: she restarts the router; two minutes later the link is back.

Of the 20 minutes down, 12 went on nobody knowing, and the fix took two. That's common: most of MTTR is the time before anyone acts. MTTR is also read as recover, resolve or respond; say which.

For Ewurabena, the cheapest gain is to make her checking program beep at the counter, or send her an SMS, when the link drops. Cloud Computing's [monitoring and SLOs lesson](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md) covers alerts like this.

## Other meanings of MTBF: state your assumption first

Now the second attendant's 150. Outside this course you'll meet two other meanings of MTBF, and both are common.

1. Up time per failure. Many guides, Atlassian's incident metrics page among them, define MTBF as total operational time over the number of failures: \(540 / 4 = 135\) minutes. With this meaning the usual formula works: \(135/(135 + 15) = 0.9\).
2. A whole cycle, MTTF + MTTR. Reliability texts that keep MTTF as its own number use the whole window: MTTF \(= 540/4 = 135\), so MTBF \(= 135 + 15 = 150\), the same as \(600/4\). That's the second attendant's answer, and \(A = \text{MTTF}/\text{MTBF} = 135/150 = 0.9\).

The 150 and the 125 share an idea, a repair plus an up stretch. They differ only because 150 spreads the whole day, edges included, over the four failures, while 125 uses the three complete gaps. Up-time MTBF (135) is a different quantity: it has no repair in it at all.

| | MTBF | What it covers | Availability |
|---|---|---|---|
| Failure to failure (this course) | 125 min | three gaps, 08:35 to 14:50, repair included | \((125 - 15)/125 = 88\%\) of that stretch |
| Up time per failure (Atlassian) | 135 min | whole day, up time only | \(135/150 = 90\%\) |
| MTTF + MTTR | 150 min | whole day, repair included | \(135/150 = 90\%\) |

So before the first sum, write your assumption: "MTBF counted from one failure to the next, repair included; times in minutes as given".

## Checking it in Python

Change the log and see what moves:

```python
# Each outage: (minute the link went, minute it was back), counted from 07:00
outages = [(95, 110), (230, 250), (340, 350), (470, 485)]
window = 600  # 07:00 to 17:00, in minutes, the unit the log uses

down = sum(back - went for went, back in outages)
up = window - down
mttr = down / len(outages)

# Failure to failure: from each failure's start to the next, repair included
starts = [went for went, _ in outages]
gaps = [b - a for a, b in zip(starts, starts[1:])]
mtbf = sum(gaps) / len(gaps)
print("gaps", gaps, "MTBF", mtbf, "MTTR", mttr)
print("A = (MTBF-MTTR)/MTBF =", (mtbf - mttr) / mtbf)
print("A = up/window        =", up / window)
print("trap MTBF/(MTBF+MTTR) =", round(mtbf / (mtbf + mttr), 6))

# Other meanings, over the whole window
mtbf_uptime = up / len(outages)          # Atlassian: up time per failure
mtbf_cycle = mtbf_uptime + mttr          # MTTF + MTTR
print("up-time MTBF", mtbf_uptime, "cycle MTBF", mtbf_cycle)
```

```text
gaps [135, 110, 130] MTBF 125.0 MTTR 15.0
A = (MTBF-MTTR)/MTBF = 0.88
A = up/window        = 0.9
trap MTBF/(MTBF+MTTR) = 0.892857
up-time MTBF 135.0 cycle MTBF 150.0
```

## What counts as a failure

Every number above depends on what counts as "down". A strict rule that calls a slow link down as well as a dead one finds more failures, so a shorter MTBF; [Availability and the nines](02-availability-and-the-nines.md) covers strict and lenient counting.

## In the course

MTBF and MTTR were taught in Lecture 18 (about 3 December) by a second instructor, who had the class read them off a graph of up and down segments (04:59 to 16:16). He split systems into repairable and non-repairable, with MTTF for non-repairable ones, and told the class to give their assumptions first because people count MTBF differently (20:26 to 27:57). He also named the time to acknowledge and to diagnose (24:06 to 29:40). The class used failure to failure, which was the lecturer's preference: in Lecture 17 he had described MTBF as running from one failure to the next, repair inside it (52:05 to 55:16). After Quiz 4 (7 December) he confirmed it: MTBF runs from one failure to the next with the repair included, and times stay in the unit given.

In the final project, both companies measured these numbers.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. In `docs/quality/availability-and-reliability.md`, "Recovery time (measured MTTR for restarts)", they killed the API process (the server program the apps call) five times, mean 0.42 s back to healthy, and restarted the PostgreSQL database five times, mean 0.44 s. Line 129: "A restart takes under a second, so restarts are not what drives MTTR. Noticing the fault and acting on it is." So the MTTRs in their calculation are minutes, not seconds, and they wrote that the setup needs an automatic restart and a health check (a regular automatic test that the program still answers), "so nobody has to notice".
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their 72-hour probe (see [Availability and the nines](02-availability-and-the-nines.md)) counted any answer over 2 s as down. Their `docs/test/09-availability-results.md` (dev branch) says what that does to MTBF: "with the strict 2-second rule, each slow answer is a 'failure'. So MTBF (3.6–36 h) […] describe how often *one request is slower than 2 s*. They do not describe how often the service goes down. Every incident was repaired within one minute (MTTR 1.0 min)." (line 56). Their Limits section repeats it (line 79): "A correct answer in 2.1 s counts as down. That is right for a user-facing target, but it makes MTBF look short."

## Revision

**Key points**

- Read the stretches off the timeline first. MTTR is the average down stretch. MTBF, as this course counts it, runs from one failure to the next, with a repair inside each gap.
- With a failure-to-failure MTBF, availability is (MTBF − MTTR)/MTBF over the gaps, or total up time over total time for the whole window. The edges can make these differ.
- MTBF/(MTBF + MTTR) only fits an up-time-only MTBF; with failure to failure it counts repair twice. Write your assumption first, keep the unit given, and round at the end.
- Much of MTTR is usually the time before anyone acts, so faster detection is a cheap gain.
- A strict rule for "down" makes MTBF short; report the rule with the result.

**Definitions**

- **Repairable system**: one that can be fixed and put back into service after a failure, like most software.
- **MTTF (mean time to failure)**: the average time a system runs before it fails; for a repairable system, the average up stretch.
- **MTTR (mean time to repair)**: the average time from a failure until the system works normally again, including noticing, diagnosing and fixing.
- **MTBF (mean time between failures)**: in this course, the average time from the start of one failure to the start of the next, repair included. Elsewhere it can mean up time per failure, or MTTF + MTTR over a whole window; say which.
- **Availability**: the share of time a system is up, total up time over total time.

**Practice questions**

1. A maize mill in Dadieso takes orders through a small web page. It's watched from 08:00 to 17:00 (540 minutes) and is down from 09:10 to 09:30, from 12:00 to 12:10 and from 15:40 to 15:55. Counting MTBF from one failure to the next, find MTBF, MTTR and availability.

    ??? note "Answer"
        Down stretches: 20, 10 and 15 minutes, total 45, so MTTR \(= 45/3 = 15\) minutes. The failures start at 09:10, 12:00 and 15:40, so the gaps are 170 and 220 minutes and MTBF \(= (170 + 220)/2 = 195\) minutes. Availability \(= (195 - 15)/195 = 180/195 \approx 0.923077\), about 92.31%. Check: from 09:10 to 15:40 is 390 minutes with 30 down, and \(360/390 \approx 0.923077\).

2. For the same page, find availability for the whole 540 minutes, and MTBF in the two other meanings (up time per failure, and MTTF + MTTR). Why isn't the whole-day figure 92.31%? And what's wrong with \(195/(195 + 15)\)?

    ??? note "Answer"
        Up time is \(540 - 45 = 495\) minutes, so whole-day availability \(= 495/540 \approx 0.916667\), about 91.67%. Up-time MTBF \(= 495/3 = 165\) minutes; MTTF + MTTR \(= 165 + 15 = 180\) minutes (\(540/3\)), and \(165/180\) gives the same 91.67%. The gaps leave out 08:00 to 09:10 and 15:40 to 17:00. Those 150 minutes hold the 15-minute outage at 15:40, 10% down, against 30 of 390 (about 7.7%) inside the gaps, so the whole day comes out lower. \(195/210 \approx 0.928571\) counts each repair twice, because the 195 already includes it.

3. A furniture maker in Asankragwa takes orders through an online form. The form's server restarts in 3 seconds after a crash, yet its MTTR over three months is 2 hours. The owner wants a faster server. What would you check first, and what would you suggest instead?

    ??? note "Answer"
        Check where the 2 hours go: when each crash started, when someone noticed, when they acted. With a 3-second restart, almost all of MTTR is detecting and acknowledging (perhaps a customer phoning the workshop), which a faster server won't change. A health check that restarts the form by itself, and an alert to the owner's phone, would cut MTTR far more.

## Further reading

- [Introduction to the Google SRE book](https://sre.google/sre-book/introduction/), on why MTTR matters as much as how often things fail
- [Basic terms and models for reliability](https://www.itl.nist.gov/div898/handbook/apr/section1/apr12.htm), from the NIST/SEMATECH e-Handbook of Statistical Methods, including repairable and non-repairable systems
- [Common incident management metrics](https://www.atlassian.com/incident-management/kpis/common-metrics), Atlassian's plain guide to MTBF, MTTR, MTTA and MTTF, including the different meanings of the R
