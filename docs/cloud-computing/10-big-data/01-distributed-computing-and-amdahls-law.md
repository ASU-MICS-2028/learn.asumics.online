---
title: "Distributed and parallel computing, big data and Amdahl's law"
course: cloud-computing
topic: big-data
order: 1
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 4.md (18:34 to 28:04)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 5.md (29:03 to 32:44, 61:20 to 72:34)
  - School/Cloud Computing/final exam/index.html (distributed computing notes, Amdahl's law formula)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (docs/MAPREDUCE_ABLATION_REPORT.md section 4, docs/figures/ablation_results.json, analytics/benchmarks/run_ablations.py)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (mapreduce/README.md, Scaling and Limits sections)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (docs/48-presentation.md, slide 8 notes)
---

# Distributed and parallel computing, big data and Amdahl's law

## What you'll learn

How parallel and distributed computing differ, what "big data" means, and how to work out how much faster extra machines will really make a job, and what splitting the work costs you.

## Before you start

It helps to know the difference between a bigger machine and more machines (vertical and horizontal scaling), which is in [Scalability, elasticity and fault tolerance](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md). The maths is one fraction; you only need to divide.

## Three years of radio in 25 days

A community radio station in Yendi has three years of recorded programmes: call-in shows, news in Dagbani and English, a weekly farming hour. That comes to 2,280 hours of audio sitting on one hard drive in the studio. The station wants every programme turned into text so listeners and researchers can search it ("which week did they talk about fall armyworm?").

They test a speech-to-text program on one rented cloud machine. It takes 15 minutes to transcribe one hour of audio. So 2,280 hours of audio needs 570 hours of machine time. On top of that, the recordings have to be uploaded through the studio's one internet line (about 20 hours), and at the end all the transcripts go into one search index (about 10 hours). Total: 600 hours, or 25 days.

The station manager does the obvious sum. "Rent 100 machines. 600 hours divided by 100 is 6 hours. Done by tomorrow morning."

It would actually take about 36 hours. By the end of this lesson you'll be able to work that out yourself, and see why no number of machines gets it under 30.

## Parallel and distributed: two related ideas

Most code runs **sequentially**: each step waits for the one before.

**Parallel computing** means doing several parts of one job at the same moment. A laptop with 8 cores (8 small processors on one chip) can transcribe 8 recordings at once. The cores share the machine's memory, so passing data between them is cheap.

**Distributed computing** means spreading one job across several separate machines that talk over a network. Each machine has its own memory and disk. One machine, often called the **coordinator** (older texts say master node), splits the job into pieces, hands them out, collects the results and puts them together.

```mermaid
flowchart LR
    C[Coordinator] -->|recordings 1 to 23| W1[Worker 1]
    C -->|recordings 24 to 46| W2[Worker 2]
    C -->|recordings 47 to 69| W3[Worker 3]
    W1 -->|transcripts| C
    W2 -->|transcripts| C
    W3 -->|transcripts| C
    C --> I[One search index]
```

The two overlap: a distributed job is also parallel, since the workers run at the same time. The difference that matters is the network. Machines in a cluster have to send everything to each other, and a network is slower than memory and can fail.

Both only help if the job can be split. Transcribing recording 47 doesn't depend on recording 12, so the station's main job splits well. Work where each step needs the answer from the step before (a rainfall model where each day starts from the day before, say) can't be shared out, however many machines you have.

## What people mean by big data

**Big data** is data that's too much for one ordinary machine to store or process in the time you have. People describe it with a list of words starting with V. We used four in class:

- **Volume**: how much there is.
- **Velocity**: how fast new data arrives. The station adds a few hours a day; a city's traffic sensors might send thousands of readings a second.
- **Variety**: how many shapes it comes in. The station has audio, listeners' text messages and typed running orders: some data sits in tidy tables (structured), some in loose formats like JSON (semi-structured), and some, like audio, has no fixed shape.
- **Veracity**: how far you can trust it. Some files are named with the wrong date, and some "English" news bulletins are half in Dagbani.

Some lists add more, such as value. The useful question is which V is hurting you. By volume alone the Yendi archive isn't big data: it fits on one ordinary hard drive. Its problem is processing time, and that's still reason enough to split the work.

## Why one machine runs out

A bigger machine has a size limit and is still one machine that can fail 20 days in, so the station spreads the work across many ordinary ones instead (see [Scalability, elasticity and fault tolerance](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md)).

## Amdahl's law: the part you can't split sets the limit

Go back to the station's 600 hours. Not all of it can be shared out:

- The upload (20 hours) goes through one internet line. Ten machines in the cloud can't make the studio's line faster.
- Building one search index (10 hours) is done by one machine at the end.
- Transcription (570 hours) splits cleanly across as many machines as you like.

So 30 hours are **serial** (only one machine can do them) and 570 hours are **parallel**. The parallel share is \( P = 570 \div 600 = 0.95 \).

With \( N \) machines, the serial part still takes 30 hours, and the parallel part takes \( 570 \div N \) hours. With 100 machines:

$$
30 + \frac{570}{100} = 30 + 5.7 = 35.7 \text{ hours}
$$

That's the 36 hours from the start, not 6. The manager divided all 600 hours by 100, including the 30 that don't divide.

**Speed-up** is how many times faster the job runs: the old time divided by the new time. Here, \( 600 \div 35.7 \approx 16.8 \) times. Gene Amdahl, a computer designer at IBM, made this argument at a conference in 1967, to show why one fast processor often beats many slower ones: the slow processors can share only the parallel part. Written with fractions instead of hours, it's known as **Amdahl's law**:

$$
\text{speed-up} = \frac{1}{(1 - P) + \dfrac{P}{N}}
$$

\( 1 - P \) is the serial share, which stays the same. \( P \div N \) is the parallel share, which shrinks as you add machines.

Try it by hand with 10 machines and \( P = 0.95 \):

$$
(1 - 0.95) + \frac{0.95}{10} = 0.05 + 0.095 = 0.145, \qquad \frac{1}{0.145} \approx 6.90
$$

Ten machines make the job about 6.9 times faster, not 10. Now let \( N \) grow without limit. \( P \div N \) shrinks towards zero, and you're left with \( 1 \div (1 - P) \). For the station that's \( 1 \div 0.05 = 20 \). No number of machines makes this job more than 20 times faster, because 30 of the 600 hours never get shorter.

## Speed-up and efficiency for many machines

**Efficiency** is speed-up divided by the number of machines. It tells you how much of what you're paying for is doing useful work. Ten machines giving 6.90 times speed-up is \( 6.90 \div 10 = 69\% \) efficient: on average, almost a third of each machine's time is wasted waiting for the serial part.

This short program works out both for the station at several sizes. It needs only plain Python:

```python
SERIAL_HOURS = 30     # upload through one link, then build one index
PARALLEL_HOURS = 570  # transcription, which splits evenly across machines
P = PARALLEL_HOURS / (SERIAL_HOURS + PARALLEL_HOURS)

print(f"Parallel share P = {P}")
for n in [1, 2, 5, 10, 20, 50, 100, 250, 500]:
    hours = SERIAL_HOURS + PARALLEL_HOURS / n
    speedup = 1 / ((1 - P) + P / n)
    print(f"N = {n:>3}: {hours:5.1f} h, {speedup:5.2f}x faster, efficiency {speedup / n:4.0%}")
print(f"Ceiling with endless machines: {1 / (1 - P):.0f}x")

# Parallel share P = 0.95
# N =   1: 600.0 h,  1.00x faster, efficiency 100%
# N =   2: 315.0 h,  1.90x faster, efficiency  95%
# N =   5: 144.0 h,  4.17x faster, efficiency  83%
# N =  10:  87.0 h,  6.90x faster, efficiency  69%
# N =  20:  58.5 h, 10.26x faster, efficiency  51%
# N =  50:  41.4 h, 14.49x faster, efficiency  29%
# N = 100:  35.7 h, 16.81x faster, efficiency  17%
# N = 250:  32.3 h, 18.59x faster, efficiency   7%
# N = 500:  31.1 h, 19.27x faster, efficiency   4%
# Ceiling with endless machines: 20x
```

Going from 1 machine to 20 saves over 540 hours. Going from 100 to 500 saves under 5 hours, for five times as many machines, and on a bill charged per machine-hour the 500-machine run wastes 96% of the money.

So the station's sensible choice is around 10 to 20 machines: 25 days drops to between two and four. To go faster than that, they have to shrink the serial 30 hours, for example by posting the hard drive to a data centre instead of uploading it, or building the search index in pieces.

### A second view: Gustafson's law

We didn't cover this in class, but you'll meet the name. In 1988 John Gustafson pointed out that people rarely use extra machines to do the *same* job faster; they use them to do a *bigger* job in the same time. If the serial part stays about the same size while the parallel part grows with the machines, speed-up climbs nearly in step with \( N \):

$$
\text{scaled speed-up} = (1 - P) + P \times N
$$

Here \( P \) is the parallel share of time *during the run on N machines*. With 5% serial and 10 machines, that's \( 0.05 + 0.95 \times 10 = 9.55 \).

## What splitting the work costs you

Amdahl's law assumes the parallel part splits for free. It doesn't. Three costs grow as you add machines.

### The network

Every recording has to travel to a worker, and every transcript has to come back. Inside one machine that's a copy in memory; between machines it's a network trip, far slower and sometimes lost or delayed. Jobs where workers swap data with each other often suffer most.

### Coordination

The coordinator has to start each worker, track which pieces are done and merge the results, and that work grows with the number of workers. The job is also only finished when the slowest worker is. A worker given the longest recordings, or running on a busy machine, holds everyone up; it's called a **straggler**.

Here's a rough model. Say the coordinator spends a quarter of an hour starting and tracking each machine:

```python
SERIAL_HOURS = 30
PARALLEL_HOURS = 570
SETUP_PER_MACHINE = 0.25  # hours of coordinator time to start and track each machine

for n in [10, 20, 30, 48, 60, 100]:
    hours = SERIAL_HOURS + PARALLEL_HOURS / n + SETUP_PER_MACHINE * n
    print(f"{n:>4} machines: {hours:5.1f} hours")

#   10 machines:  89.5 hours
#   20 machines:  63.5 hours
#   30 machines:  56.5 hours
#   48 machines:  53.9 hours
#   60 machines:  54.5 hours
#  100 machines:  60.7 hours
```

The quarter-hour is made up, but the shape is real. Past a point (about 48 machines here), each extra machine adds more coordination than it saves, and the job gets *slower*.

### Failure

The more machines you use, the more likely one breaks during the job. If each machine has a 1% chance of failing during the run, the chance that at least one of 100 fails is \( 1 - 0.99^{100} \approx 63\% \). So the coordinator must notice a dead worker and give its share to another, and workers should save finished transcripts as they go. [MapReduce](02-how-mapreduce-works.md), in the next lesson, is built around this.

## In the course

We learnt this in two lectures. Lecture 4 spent a few minutes on parallel versus distributed computing and a coordinating node, and first named Amdahl's law, ahead of MapReduce later in the semester. Lecture 5 covered the Vs of big data and worked through Amdahl's law with the formula at several core counts, to show the serial part sets a ceiling.

The third prosit was a smart-city system for Accra, with sensors producing years of readings to summarise. Two groups measured what happened when they split that work across worker processes on one computer.

- Group 1 timed one process against 4 workers. One process took 0.0091 s for 10,000 rows and 0.1522 s for 150,000; the 4 workers took 1.0051 s and 1.0173 s, because starting them cost about a second (and, by their estimate, 1 to 2 minutes on AWS EMR). At these sizes, splitting the work made it slower. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2 ran their daily-summary job over 2,630,292 sensor readings split into 8 pieces: 23.3 s with 1 worker and 11.7 s with 2 workers, 2.0 times faster on 2 cores. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 didn't split work across machines. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- Parallel computing runs parts of one job at the same time, often on the cores of one machine. Distributed computing spreads a job across separate machines on a network, with a coordinator handing out work and collecting results.
- Big data is data too much for one machine in the time you have. The Vs (volume, velocity, variety, veracity) help you name which part is the problem.
- Every job has a serial part that only one machine can do. Amdahl's law: speed-up \( = 1 \div ((1 - P) + P \div N) \), and it can never pass \( 1 \div (1 - P) \).
- Efficiency (speed-up divided by machines) falls as you add machines, so past a point you pay for idle time.
- Splitting work costs network traffic, coordination and more failures, and on small jobs these can make it slower than one machine.

**Definitions**

- **Parallel computing**: doing several parts of one job at the same moment, for example on several cores.
- **Distributed computing**: spreading one job across separate machines that communicate over a network.
- **Coordinator**: the machine that splits a job, hands pieces to workers and combines their results.
- **Big data**: data too large, too fast, too varied or too unreliable for one ordinary machine to handle in time.
- **Serial part**: the share of a job that only one machine can do, so it doesn't get faster with more machines.
- **Speed-up**: the time on one machine divided by the time on many.
- **Efficiency**: speed-up divided by the number of machines.
- **Amdahl's law**: the rule that the serial part of a job limits its speed-up, however many machines you add.
- **Straggler**: a worker that finishes far later than the rest and holds up the whole job.

**Practice questions**

1. A district health office runs a weekly report that takes 40 hours on one machine. 8 hours of it can't be split; the rest can. What is the speed-up on 4 machines, and the most it could ever be?

    ??? note "Answer"
        \( P = 32 \div 40 = 0.8 \). On 4 machines: \( (1 - 0.8) + 0.8 \div 4 = 0.2 + 0.2 = 0.4 \), and \( 1 \div 0.4 = 2.5 \) times faster (16 hours instead of 40). The ceiling is \( 1 \div 0.2 = 5 \) times: the 8 serial hours mean it can never take less than 8 hours.

2. A team says, "Our job is 99% parallel, so 200 machines will make it about 200 times faster." Work out the real speed-up and the efficiency.

    ??? note "Answer"
        \( (1 - 0.99) + 0.99 \div 200 = 0.01 + 0.00495 = 0.01495 \), and \( 1 \div 0.01495 \approx 66.9 \) times. Efficiency is \( 66.9 \div 200 \approx 33\% \). Even 1% of serial work caps speed-up at 100 times.

3. Group 1 in this lesson found their 4-worker version slower than a single process on 150,000 rows. Which cost of distribution explains it, and when would the 4-worker version start to win?

    ??? note "Answer"
        Coordination: starting the workers took about a second, while the whole job on one process took about 0.15 s. The workers win once the time they save on the parallel part is more than that start-up cost: many millions of rows, or much slower work per row.

## Further reading

- [Amdahl's law](https://en.wikipedia.org/wiki/Amdahl%27s_law) and [Gustafson's law](https://en.wikipedia.org/wiki/Gustafson%27s_law) on Wikipedia, with graphs of speed-up against processors
- [Distributed systems for fun and profit](https://book.mixu.net/distsys/), a short free book by Mikito Takada on why distributed systems are hard
- [Fallacies of distributed computing](https://en.wikipedia.org/wiki/Fallacies_of_distributed_computing), eight wrong assumptions people make about networks
- [What is big data?](https://aws.amazon.com/what-is/big-data/), AWS's free plain-language overview
- [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html), Python's built-in way to run work on several cores, which two groups used
