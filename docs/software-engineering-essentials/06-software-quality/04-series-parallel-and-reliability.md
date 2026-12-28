---
title: "Series, parallel and block diagrams; reliability over time"
course: software-engineering-essentials
topic: software-quality
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 18.md (26:03 to 26:15 and 55:48 R = e^(-λt); 29:44 adding and multiplying only; 60:01 to 74:51 series and parallel; 69:42 to 70:29 parallel as redundancy; 70:59 to 71:22 block diagrams; 80:25 reliability in parallel; 89:41 to 97:49 mixed diagram, parallel group first)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 20.md (07:51 to 08:38 final interview, talk through a series and parallel calculation)
  - School/lessons/se-taught.md (Quiz 4 asked for R(t) from a failure rate and time, and a block diagram)
  - github.com/ASU-MICS-2028/se-company-a-capstone (docs/quality/availability-and-reliability.md, lines 28, 66, 95)
  - github.com/ASU-MICS-2028/se-company-b-capstone, branch dev (docs/test/05-availability-reliability.md, lines 27, 29, 36, 37, 39)
  - NIST/SEMATECH e-Handbook of Statistical Methods, sections 8.1.6.1 and 8.1.8.2
---

# Series, parallel and block diagrams; reliability over time

## What you'll learn

How to work out a system's availability from a block diagram with parts in a row and parts doubled, and how to spot the shared part that weakens a backup. Then the chance it runs a whole day with no failure, and why that differs from availability.

## Before you start

Read [Availability and the nines](02-availability-and-the-nines.md) and [MTBF and MTTR](03-mtbf-and-mttr.md). Cloud Computing's [The nines](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md) shows parts in a row multiply; this lesson adds copies that don't match, bigger diagrams, shared parts and time.

## Owusuaa's prepaid credit shop in Nsuta

Owusuaa Nkansah runs a shop in Nsuta that sells prepaid electricity credit. A customer gives her their meter number and pays, her vending PC asks the central vending server in Kumasi for a token, and a small printer prints the 20-digit code to type into the meter. If the PC can't reach the server, customers wait, or go home to a dark house.

Last year the shop had one of everything: one vending PC, power from the mains, one fibre internet line, and the server. Her logbook showed the shop was down about 54 hours a month. So she bought a solar battery for the power and a 4G router as a second internet line. The installer told her the shop would now be up nearly 99% of the time.

Then, one busy Monday morning in March, road works on the road out of town cut a cable. The fibre went off, and so did the 4G. The backup did nothing.

How do you work out a whole shop's availability from its parts, and why did a second internet line fail at the same moment as the first?

## Drawing the shop as blocks

A **reliability block diagram** is a drawing of what must work for the system to work. Each block is a part with its own availability, the share of time it is working. A path from left to right through working blocks means the system works.

Blocks in a row are in **series**: every one must work. Here is the shop last year, with the availabilities from Owusuaa's logbook:

```mermaid
flowchart LR
    PC[Vending PC 0.998] --> M[Mains power 0.96] --> F[Fibre 0.97] --> S[Vending server 0.996]
```

For blocks in series that fail separately, you multiply (the Cloud lesson shows why):

$$0.998 \times 0.96 \times 0.97 \times 0.996 = 0.9256$$

A month is 730 hours (8,760 hours a year divided by 12). Down time is what's left over times the month: \((1 - 0.9256) \times 730 = 54.3\) hours, which matches the logbook.

## Parallel blocks that aren't the same

Blocks side by side are in **parallel**: any one of them is enough. The system is down only when all of them are down at once.

So work with the chance of being down, the **unavailability**: \(1 - A\). [Availability and the nines](02-availability-and-the-nines.md) showed two independent 90% servers give 99%. The copies don't have to match. For blocks with availabilities \(A_1, A_2, \dots, A_n\):

$$A_{\text{parallel}} = 1 - (1 - A_1)(1 - A_2)\cdots(1 - A_n)$$

One minus the product of the unavailabilities. Owusuaa's new pairs:

- Power: mains at 0.96 or the solar battery at 0.92. Both down: \(0.04 \times 0.08 = 0.0032\). Pair: \(1 - 0.0032 = 0.9968\).
- Internet: fibre at 0.97 or 4G at 0.90. Both down: \(0.03 \times 0.10 = 0.003\). Pair: \(1 - 0.003 = 0.997\).

## A mixed diagram, step by step

Now the shop has both shapes at once:

```mermaid
flowchart LR
    PC[Vending PC 0.998] --> M[Mains 0.96]
    PC --> B[Solar battery 0.92]
    M --> F[Fibre 0.97]
    M --> G[4G router 0.90]
    B --> F
    B --> G
    F --> S[Vending server 0.996]
    G --> S
```

That's the PC, a power group, an internet group and the server. Take it in two passes.

1. Replace each parallel group with one block. Power becomes 0.9968 and internet 0.997, as above.
2. Now everything is in series. Multiply along the line: \(0.998 \times 0.9968 \times 0.997 \times 0.996 = 0.98785\), about 0.9879.
3. Turn it into time: \((1 - 0.98785) \times 730 = 8.9\) hours down a month.

From 54.3 hours to 8.9. Bigger diagrams work the same way: collapse any group that is all series or all parallel to one number, innermost first, and repeat until one block is left.

## A small block-diagram calculator

In Python, `series` and `parallel` each return one number, so you can nest them the way the diagram nests:

```python
from math import exp, prod

HOURS_A_MONTH = 730          # 8,760 hours a year / 12


def series(*blocks):         # all blocks needed: multiply
    return prod(blocks)


def parallel(*blocks):       # one working block is enough
    return 1 - prod(1 - b for b in blocks)


def hours_down(a):
    return (1 - a) * HOURS_A_MONTH


# Before: one of everything (vending PC, mains, fibre, server)
before = series(0.998, 0.96, 0.97, 0.996)
print(round(before, 4), round(hours_down(before), 1))    # 0.9256 54.3

# After: solve each parallel group, then multiply along the line
power = parallel(0.96, 0.92)          # mains or solar battery
internet = parallel(0.97, 0.90)       # fibre or 4G
after = series(0.998, power, internet, 0.996)
print([round(power, 4), round(internet, 4)])             # [0.9968, 0.997]
print(round(after, 4), round(hours_down(after), 1))      # 0.9879 8.9

# The shared cable out of town, drawn as its own block
links = series(0.995, parallel(0.975, 0.905))
honest = series(0.998, power, links, 0.996)
print([round(links, 4), round(honest, 4)], round(hours_down(honest), 1))
# [0.9926, 0.9835] 12.0


# Reliability over time, with failure rates adding along a chain
mttf = {"vending PC": 5000, "mains": 100, "fibre": 400, "server": 1000}
rate = sum(1 / m for m in mttf.values())                 # failures per hour
print(round(rate, 4), round(1 / rate, 1))                # 0.0137 73.0
print(round(exp(-rate * 8), 3), round(exp(-rate * 40), 3))  # 0.896 0.578
```

The last two blocks of code are explained in the next two sections.

## When copies fail together

Every formula so far assumes the parts fail separately. That's the **independence assumption**: knowing one block is down tells you nothing about whether another is. Multiplying \(0.03 \times 0.10\) for the internet pair is only right if a fibre outage doesn't make a 4G outage more likely.

On that Monday it did: the fibre and the 4G mast both reach the outside world over the same cable along the road out of town. One cut, two lines gone. A single cause that takes out several "independent" copies at once is a **common-cause failure**.

On paper, draw the shared part as its own block, in series with the pair. Say the shared cable is up 0.995 of the time. Take it out of each link's figure and the parts that really are separate are 0.975 for the fibre's own line and 0.905 for the 4G's.

```mermaid
flowchart LR
    PC[Vending PC] --> PW[Power pair 0.9968]
    PW --> F[Fibre line 0.975]
    PW --> G[4G link 0.905]
    F --> C[Shared cable 0.995]
    G --> C
    C --> S[Vending server 0.996]
```

The internet group becomes \(0.995 \times (1 - 0.025 \times 0.095) = 0.9926\), and the shop \(0.9835\): 12.0 hours down a month, not 8.9. The shared cable alone is down 0.5% of the time, which is more than the 0.3% the pair was meant to be down.

If you can't tell how much two copies share, work out both ends. With full independence you get the parallel formula. With the worst case, where every fibre outage falls inside a 4G outage, the pair is only as good as its better copy: here 0.97. The truth is somewhere between.

Shared causes hide well: one bad update installed on both copies, or one network switch both go through. Even the power pair shares something, because a long mains cut is just when the solar battery runs flat. When you draw a parallel group, ask what both copies need, and draw that as a block in series.

## Reliability over time

Availability is the share of time the shop is working. **Reliability** is the chance that, starting from working, it runs for a time \(t\) with no failure at all.

If a part fails at a steady average rate:

$$R(t) = e^{-\lambda t}, \qquad \lambda = \frac{1}{\text{MTTF}}$$

\(\lambda\) (lambda) is the **failure rate**, failures per hour, and MTTF is the mean time to failure in hours, from the [MTBF and MTTR](03-mtbf-and-mttr.md) lesson. \(e\) is about 2.718 (`exp` on a calculator). A part with an MTTF of 1,000 hours has \(\lambda = 0.001\) per hour, so \(R(8) = e^{-0.008} = 0.992\): a 99.2% chance of a full working day with no failure.

The steady rate is an assumption: new and worn-out parts fail more often (the "bathtub curve" in Further reading).

For blocks in series, reliabilities multiply just as availabilities do, and the exponents add: \(e^{-\lambda_1 t} \times e^{-\lambda_2 t} = e^{-(\lambda_1 + \lambda_2) t}\). So in series, **failure rates add**, and the chain's MTTF is one over the total. Here is last year's shop, with MTTFs from the logbook:

| Block | MTTF (h) | \(\lambda\) (per hour) |
|---|---:|---:|
| Vending PC | 5,000 | 0.0002 |
| Mains power | 100 | 0.0100 |
| Fibre | 400 | 0.0025 |
| Vending server | 1,000 | 0.0010 |
| Shop (series) | 73.0 | 0.0137 |

$$R(8) = e^{-0.0137 \times 8} = 0.896, \qquad R(40) = e^{-0.0137 \times 40} = 0.578$$

The shop gets through a day with no failure about 90% of the time, and a 40-hour week only 58% of the time. Mains power alone gives 0.0100 of the 0.0137.

For a parallel pair over time, put each block's \(R(t)\) into the parallel formula (this ignores repairs, so it's a floor).

## Availability and reliability are different questions

A system can be highly available and unreliable, or the other way round. Two parts from the shop show it:

| Part | MTTF | Time to fix | Availability | R(8 h) |
|---|---|---|---:|---:|
| Token printer | jams every 50 h | 2 minutes | 0.9993 | 0.852 |
| Solar inverter | fails every 2,000 h | 3 days for a new one | 0.9653 | 0.996 |

Availability is \(\text{MTTF} / (\text{MTTF} + \text{MTTR})\), with MTTR the mean time to repair: \(50 / (50 + 2/60) = 0.9993\) for the printer, \(2000 / 2072 = 0.9653\) for the inverter. Reliability is \(e^{-8/50}\) and \(e^{-8/2000}\). The printer is up 99.93% of the time, yet one working day in seven has a jam; each jam is cleared in two minutes. The inverter almost never fails in a day, but when it does, the shop runs on mains alone for three days while a new one comes from Kumasi.

If a failure halfway through a sale can lose a customer's money, you want fewer failures; if customers only care that the shop works when they walk in, faster repair is often the cheaper fix.

## In the course

This was taught in Lecture 18 by a second instructor, after the MTBF and MTTR timeline: series and parallel availability (60:01 to 74:51), parallel as redundancy (69:42 to 70:29), block diagrams (70:59 to 71:22), the reliability of a parallel pair (80:25), and a mixed diagram solved parallel group first (89:41 to 97:49). The formula \(R = e^{-\lambda t}\) was put on a slide (26:03 to 26:15, 55:48), but the maths was kept to adding and multiplying (29:44), so reliability over time wasn't worked through. Independence and common-cause failures weren't covered. Quiz 4 then asked for R(t) from a given failure rate and time, as well as a block diagram. The final interview briefing (Lecture 20, 07:51 to 08:38) asked students to talk through a series and parallel calculation as they solved it.

In the final project, both companies had to write down their reliability sums.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. In `docs/quality/availability-and-reliability.md`, the staff board can run from the cloud or from its own copy on the laptop: "The staff board is the two board paths in parallel: the paper's key figure." (line 28). Their table puts the naive figure at 0.9993, 30 minutes down a month (line 66), and then they find the shared block: "Both board paths run on one laptop, so it is a single point of failure … If the router has no power, the cloud path is down at the same moment the laptop's battery runs out, so the two paths fail together. In the worst case, where every local failure falls inside a clinic outage, the pair is only as good as its better path: 0.9795." (line 95). They put the real figure between 0.9795 and 0.9989 (their figure with the shared laptop counted).
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their `docs/test/05-availability-reliability.md` (branch `dev`) has a "Worked example using simulated data" (line 27), so these aren't measured results. A 72-hour window with "three complete outages of 4, 6 and 2 minutes" (line 29) gives a failure rate of 3 / 71.8 per hour (line 36), and then "30-minute reliability | exp(−(3 / 71.8) × 0.5) | 97.93%" (line 37) and "8-hour reliability | exp(−(3 / 71.8) × 8) | 71.59%" (line 39).

## Revision

**Key points**

- Draw the system as blocks. In series, multiply availabilities. In parallel, multiply the unavailabilities and take the result from 1.
- For a mixed diagram, collapse each pure series or pure parallel group to one number, innermost first, then repeat.
- Every formula assumes the blocks fail independently. Draw what copies share as its own block in series. If you can't tell how much they share, work out both ends: independent, and only as good as the better copy.
- Reliability \(R(t) = e^{-\lambda t}\) with \(\lambda = 1/\text{MTTF}\) is the chance of no failure for a time \(t\), assuming a steady failure rate. In series, failure rates add.
- Availability counts the share of time working; reliability counts the chance of no failure. Fast repair raises the first, not the second.

**Definitions**

- **Reliability block diagram**: a drawing of the parts that must work for a system to work, with series and parallel paths.
- **Series**: blocks that must all work; their availabilities (and reliabilities) multiply.
- **Parallel**: blocks of which any one is enough; the system is down only when all are down.
- **Unavailability**: the share of time a block is down, \(1 - A\).
- **Independence assumption**: one block being down tells you nothing about whether another is.
- **Common-cause failure**: one cause that takes out several copies at once.
- **Failure rate (\(\lambda\))**: failures per unit of time, \(1/\text{MTTF}\) for a steady rate.
- **Reliability**: the chance a working system runs for a time \(t\) with no failure.

**Practice questions**

1. A pharmacy's card terminal holds two SIM cards on different networks (either one is enough, 0.97 each). A payment needs one SIM working, then the payment server (0.996), then the SMS gateway that texts the receipt (0.993). Draw it, work out its availability (ignore the terminal itself), and say how many hours a month it is down.

    ??? note "Answer"
        Collapse the pair first: \(1 - 0.03 \times 0.03 = 0.9991\). Then multiply along the line: \(0.9991 \times 0.996 \times 0.993 = 0.9881\). Down time: \((1 - 0.9881) \times 730 \approx 8.7\) hours a month.

2. You then find both SIMs in question 1 sit in one modem inside the terminal, which is up 0.992 of the time. Redraw the diagram, work out the new figure, and say which single change would help most.

    ??? note "Answer"
        The modem is a common cause, so it goes in series in front of the pair: \(0.992 \times 0.9991 \times 0.996 \times 0.993 = 0.9802\), about 14.4 hours down a month instead of 8.7. The modem is down 0.8% of the time, more than any other block (SIM pair 0.09%, payment server 0.4%, SMS gateway 0.7%), so give the second SIM its own modem, or keep a second terminal.

3. A solar water pump's controller has three parts in series with MTTFs of 600, 1,200 and 2,400 hours. Find the controller's failure rate and MTTF, and the chance it runs a 12-hour day without failing. Then the controller is restarted in under a minute after any failure. Does that change your answer?

    ??? note "Answer"
        Failure rates add: \(1/600 + 1/1200 + 1/2400 = 4/2400 + 2/2400 + 1/2400 = 7/2400 \approx 0.00292\) per hour. MTTF is \(2400/7 \approx 342.9\) hours. \(R(12) = e^{-0.00292 \times 12} = e^{-0.035} \approx 0.966\). The fast restart doesn't change that: reliability counts failures, not how long they last. It raises availability instead.

## Further reading

- [Exponential distribution](https://www.itl.nist.gov/div898/handbook/apr/section1/apr161.htm), NIST's e-Handbook on the steady-failure-rate model behind \(R(t) = e^{-\lambda t}\)
- [Series model](https://www.itl.nist.gov/div898/handbook/apr/section1/apr182.htm), the same handbook on why failure rates add in series
- [Reliability block diagram](https://en.wikipedia.org/wiki/Reliability_block_diagram), on Wikipedia, with series and parallel examples
- [Bathtub curve](https://en.wikipedia.org/wiki/Bathtub_curve), on Wikipedia, for why a steady failure rate is only true in a part's middle years
- [Embracing risk](https://sre.google/sre-book/embracing-risk/), from Google's Site Reliability Engineering book, on how much availability is worth paying for
