---
title: "MTBF and MTTR: reading failures off a timeline"
course: software-engineering-essentials
topic: software-quality
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 18.md (04:59 to 16:16 reading a graph of up and down segments, with argument over what MTBF covers; 20:26 to 27:57 state your assumptions first, repairable or not; 24:06 to 29:40 acknowledging and diagnosing; summary line 27, round only at the end)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 17.md (52:05 to 55:16 MTBF runs between failures, repair inside it)
  - School/Software Engineering Essentials/Quiz 4_Software Quality Estimations - Rubric.md (the two rulings only; no quiz numbers used)
  - ~/Projects/School/lessons/se-outline.md ruling 7; se-taught.md D3
  - github.com/ASU-MICS-2028/se-company-a-capstone docs/quality/availability-and-reliability.md (lines 120 to 129)
  - github.com/ASU-MICS-2028/se-company-b-capstone, branch dev, docs/test/09-availability-results.md (lines 56, 79)
  - atlassian.com/incident-management/kpis/common-metrics (MTBF as operational time over failures; MTTR's several meanings)
  - sre.google/sre-book/introduction/ (MTTF and MTTR, playbooks)
---

# MTBF and MTTR: reading failures off a timeline

## What you'll learn

How to read the failure numbers MTTF, MTTR and MTBF off a timeline of up and down stretches, and how they give availability. Then the rule this course used for MTBF, why it gives a different answer from the same timeline, and why you should say which rule you're using before you start.

## Before you start

Read [Quality attributes and scenarios](01-quality-attributes-and-scenarios.md) for what availability and reliability mean, and [Availability and the nines](02-availability-and-the-nines.md) for availability as a percentage; Cloud Computing's [availability maths lesson](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md) covers the nines. Adding, dividing and percentages are all the maths you need.

## Two answers from one log

Ewurabena Asmah runs a cyber café in Enchi: eight computers, a printer, a binding machine and one internet link. A small program on the counter computer checks the link every minute and logs when it drops and returns.

The district office of a timber company wants to rent two of her computers every afternoon to upload its haulage records, and the manager asks: "How often does your internet break, and how long does it stay broken?" From last Tuesday's log, her two attendants each work out the "mean time between failures": one says 150 minutes, the other 125. Their availability figures are 90% and 89.29%.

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

## The standard definitions

**Mean time to repair (MTTR)** is the average length of a down stretch: from the moment the system fails to the moment it works normally again.

$$\text{MTTR} = \frac{\text{total down time}}{\text{number of failures}} = \frac{15 + 20 + 10 + 15}{4} = \frac{60}{4} = 15 \text{ minutes}$$

For a repairable system, MTTF becomes the average up stretch: total up time divided by the number of failures.

$$\text{MTTF} = \frac{\text{total up time}}{\text{number of failures}} = \frac{540}{4} = 135 \text{ minutes}$$

(The last up stretch, from 15:05, hadn't ended in a failure when the café closed. The usual way is to count its minutes but not a failure.)

**Mean time between failures (MTBF)** has two standard meanings, and both are common.

1. Up time per failure. Many guides, Atlassian's incident metrics page among them, define MTBF as total operational time over the number of failures: 135 minutes here, the MTTF's number.
2. One whole cycle. Reliability texts that keep MTTF separate count MTBF from one failure to the next, a repair plus an up stretch: \(\text{MTBF} = \text{MTTF} + \text{MTTR} = 135 + 15 = 150\) minutes, or the whole window shared over the failures, \(600 / 4\). This is the first attendant's 150.

## Availability from the same numbers

**Availability** is the share of time the system was up. Straight off the timeline:

$$A = \frac{\text{total up time}}{\text{total time}} = \frac{540}{600} = 0.9 = 90\%$$

From the averages, each meaning of MTBF has its own formula, and both give the same answer:

$$\text{Meaning 1: } A = \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}} = \frac{135}{135 + 15} = 0.9 \qquad \text{Meaning 2: } A = \frac{\text{MTTF}}{\text{MTBF}} = \frac{135}{150} = 0.9$$

Either way the number on top is the average up stretch, with no repair inside it. The common formula \(A = \text{MTBF} / (\text{MTBF} + \text{MTTR})\) is only right with meaning 1.

## What MTTR is made of

Take failure 2, at 10:50:

1. 10:50: the link drops. Nobody notices, because the customers are typing CVs and letters, which don't need the internet.
2. 11:02: a customer tells the attendant his email won't send. That gap is the **time to detect**.
3. 11:04: Ewurabena finishes binding a document and comes over. That's the **time to acknowledge** (someone accepts the problem is theirs).
4. 11:06: she sees the router's internet light is red. That's the **time to diagnose**.
5. 11:08: she restarts the router; two minutes later the link is back.

Of the 20 minutes down, 12 went on nobody knowing, and the fix took two. That's common: most of MTTR is the time before anyone acts. MTTR is also read as recover, resolve or respond; say which.

For Ewurabena, the cheapest gain is to make her checking program beep at the counter, or send her an SMS, when the link drops. Cloud Computing's [monitoring and SLOs lesson](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md) covers alerts like this.

## The course's rule: state your assumption first

Now the second attendant's 125. She read MTBF the way the course ruled after Quiz 4: from the start of one failure to the start of the next, with the repair inside the gap. The failures started at 08:35, 10:50, 12:40 and 14:50, so the gaps are:

| From | To | Gap | Inside it |
|---|---|---|---|
| 08:35 | 10:50 | 135 min | 15 down, then 120 up |
| 10:50 | 12:40 | 110 min | 20 down, then 90 up |
| 12:40 | 14:50 | 130 min | 10 down, then 120 up |

$$\text{MTBF}_{\text{course}} = \frac{135 + 110 + 130}{3} = \frac{375}{3} = 125 \text{ minutes}$$

MTTR is still 15 minutes. As the course marked it, that MTBF goes into the availability formula:

$$A_{\text{course}} = \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}} = \frac{125}{125 + 15} = \frac{125}{140} \approx 0.892857 \approx 89.29\%$$

The 150 against 125 isn't a difference in meaning: over the same three gaps, meaning 2 also gives 125. The MTBF numbers differ because of the edges of the window: the course reading drops the 95 minutes before the first failure and the 130 minutes after the last. Side by side:

| | Meaning 2, whole window | Course rule |
|---|---|---|
| MTBF | 150 min (600 over 4 failures) | 125 min (08:35 to 14:50 over 3 gaps) |
| On top of the fraction | MTTF, 135 (up time only) | MTBF, 125 (repair included) |
| Availability | 90% | 89.29% |

The real difference is what goes on top of the fraction. Each gap already holds a repair, so putting it on top and adding MTTR underneath counts that repair as up time and as down time, which pulls the figure down. To get availability from a failure-to-failure MTBF, take the repair out first: \((125 - 15)/125 = 0.88\), the up share of the 375 minutes between 08:35 and 14:50 (330 up, 45 down).

The edges can push either way. Here the dropped minutes were mostly up time (210 of 225), so they pulled the course figure down further. But the last outage always falls outside the gaps, so if it's a long one the course figure can come out higher than the true share, as in practice question 2.

The course's second rule: keep times in the unit you're given. A log in seconds is worked in seconds, not turned into minutes. Lecture 18 added a habit worth keeping: round only at the last step.

Ewurabena should give the manager the 90%, because it covers the whole day, and say how it was worked out: "total up time over total time, Tuesday's 600-minute log, four failures". In the course, use the course rule, since that's how it was marked, and write the assumption down before the first sum: "MTBF taken from one failure to the next, repair included; times in minutes as given".

## Checking it in Python

Both readings, so you can change the log and see what moves:

```python
# Each outage: (minute the link went, minute it was back), counted from 07:00
outages = [(95, 110), (230, 250), (340, 350), (470, 485)]
window = 600  # 07:00 to 17:00, in minutes, the unit the log uses

down = sum(back - went for went, back in outages)
up = window - down
n = len(outages)

# Standard definitions
mttr = down / n
mttf = up / n                 # average up stretch (also MTBF, meaning 1)
mtbf = mttf + mttr            # MTBF, meaning 2: one whole cycle
print("down", down, "up", up)
print("MTTR", mttr, "MTTF", mttf, "MTBF", mtbf)
print("A = MTTF/(MTTF+MTTR) =", mttf / (mttf + mttr))
print("A = up/window        =", up / window)

# Course rule: MTBF from one failure to the next, repair included
starts = [went for went, _ in outages]
gaps = [b - a for a, b in zip(starts, starts[1:])]
mtbf_course = sum(gaps) / len(gaps)
print("gaps", gaps, "MTBF", round(mtbf_course, 4))
print("A = MTBF/(MTBF+MTTR) =", round(mtbf_course / (mtbf_course + mttr), 4))
print("A = (MTBF-MTTR)/MTBF =", round((mtbf_course - mttr) / mtbf_course, 4))
```

```text
down 60 up 540
MTTR 15.0 MTTF 135.0 MTBF 150.0
A = MTTF/(MTTF+MTTR) = 0.9
A = up/window        = 0.9
gaps [135, 110, 130] MTBF 125.0
A = MTBF/(MTBF+MTTR) = 0.8929
A = (MTBF-MTTR)/MTBF = 0.88
```

## What counts as a failure

Every number above depends on what counts as "down". A strict rule that calls a slow link down as well as a dead one finds more failures, so a shorter MTBF; [Availability and the nines](02-availability-and-the-nines.md) covers strict and lenient counting.

## In the course

MTBF and MTTR were taught in Lecture 18 (about 3 December) by a second instructor. The class read MTBF and MTTR off a graph and argued over whether the stretch before the first failure and the repair time belong in it (04:59 to 16:16). He split systems into repairable and non-repairable, with MTTF for non-repairable ones, and told the class to give their assumptions first because people count MTBF differently (20:26 to 27:57). He also named the time to acknowledge and to diagnose (24:06 to 29:40). A few days earlier, in Lecture 17, the lecturer had described MTBF as running from one failure to the next, repair inside it (52:05 to 55:16).

Quiz 4 (7 December) asked students to read MTBF and MTTR off a graph. Afterwards the lecturer ruled that MTBF runs from one failure to the next with repair included, and that times stay in the unit given: the course rule above.

In the final project, both companies measured these numbers.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. In `docs/quality/availability-and-reliability.md`, "Recovery time (measured MTTR for restarts)", they killed the API process (the server program the apps call) five times, mean 0.42 s back to healthy, and restarted the PostgreSQL database five times, mean 0.44 s. Line 129: "A restart takes under a second, so restarts are not what drives MTTR. Noticing the fault and acting on it is." So the MTTRs in their calculation are minutes, not seconds, and they wrote that the setup needs an automatic restart and a health check (a regular automatic test that the program still answers), "so nobody has to notice".
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their 72-hour probe (see [Availability and the nines](02-availability-and-the-nines.md)) counted any answer over 2 s as down. Their `docs/test/09-availability-results.md` (dev branch) says what that does to MTBF: "with the strict 2-second rule, each slow answer is a 'failure'. So MTBF (3.6–36 h) […] describe how often *one request is slower than 2 s*. They do not describe how often the service goes down. Every incident was repaired within one minute (MTTR 1.0 min)." (line 56). Their Limits section repeats it (line 79): "A correct answer in 2.1 s counts as down. That is right for a user-facing target, but it makes MTBF look short."

## Revision

**Key points**

- Read the up and down stretches off the timeline first, and check they fill the window.
- MTTR is the average down stretch and MTTF the average up stretch. MTBF means either up time per failure (MTTF's number) or a whole cycle, MTTF + MTTR.
- Availability is total up time over total time. Whichever MTBF you use, the number on top of the fraction must be up time only.
- The course rule (failure to failure, repair included, units as given) counts repair twice and drops the window's edges. State your rule before you start.
- Much of MTTR is usually the time before anyone acts, so faster detection is a cheap gain.
- A strict rule for "down" makes MTBF short; report the rule with the result.

**Definitions**

- **Repairable system**: one that can be fixed and put back into service after a failure, like most software.
- **MTTF (mean time to failure)**: the average time a system runs before it fails; for a repairable system, the average up stretch.
- **MTTR (mean time to repair)**: the average time from a failure until the system works normally again, including noticing, diagnosing and fixing.
- **MTBF (mean time between failures)**: either the up time per failure or the average time from one failure to the next (MTTF + MTTR); say which.
- **Availability**: the share of time a system is up, total up time over total time.

**Practice questions**

1. A maize mill in Dadieso takes orders through a small web page. It's watched from 08:00 to 17:00 (540 minutes) and is down from 09:10 to 09:30, from 12:00 to 12:05 and from 15:40 to 16:15. Find MTTR, MTTF, MTBF in both standard meanings, and availability.

    ??? note "Answer"
        Down stretches: 20, 5 and 35 minutes, total 60. Up time is \(540 - 60 = 480\) minutes. With 3 failures, MTTR \(= 60/3 = 20\) minutes and MTTF \(= 480/3 = 160\) minutes. MTBF is 160 minutes as up time per failure, or \(160 + 20 = 180\) minutes as a whole cycle (\(540/3\)). Availability \(= 480/540 \approx 0.888889\), about 88.89%, the same as \(160/(160 + 20)\) and \(160/180\).

2. Take the same page and use the course rule: MTBF from one failure to the next, repair included, times in minutes. Find MTBF and the availability the course formula gives. Then explain why it differs from your answer to question 1.

    ??? note "Answer"
        The failures start at 09:10, 12:00 and 15:40, so the gaps are 170 and 220 minutes. MTBF \(= (170 + 220)/2 = 195\) minutes. MTTR is still 20, so \(A = 195/(195 + 20) = 195/215 \approx 0.906977\), about 90.70%, against 88.89%. Counting the repair twice pulls it down, but the gaps hold only 25 of the 60 down minutes (the 35-minute outage at 15:40 falls outside), so this time it comes out higher.

3. A furniture maker in Asankragwa takes orders through an online form. The form's server restarts in 3 seconds after a crash, yet its MTTR over three months is 2 hours. The owner wants a faster server. What would you check first, and what would you suggest instead?

    ??? note "Answer"
        Check where the 2 hours go: when each crash started, when someone noticed, when they acted. With a 3-second restart, almost all of MTTR is detecting and acknowledging (perhaps a customer phoning the workshop), which a faster server won't change. A health check that restarts the form by itself, and an alert to the owner's phone, would cut MTTR far more.

## Further reading

- [Introduction to the Google SRE book](https://sre.google/sre-book/introduction/), on why MTTR matters as much as how often things fail
- [Basic terms and models for reliability](https://www.itl.nist.gov/div898/handbook/apr/section1/apr12.htm), from the NIST/SEMATECH e-Handbook of Statistical Methods, including repairable and non-repairable systems
- [Common incident management metrics](https://www.atlassian.com/incident-management/kpis/common-metrics), Atlassian's plain guide to MTBF, MTTR, MTTA and MTTF, including the different meanings of the R
