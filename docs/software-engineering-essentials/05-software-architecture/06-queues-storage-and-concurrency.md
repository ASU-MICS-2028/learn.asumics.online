---
title: "Queues, where data lives, and two things happening at once"
course: software-engineering-essentials
topic: software-architecture
order: 6
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 14.md, part b (19:06 to 20:41 queue before the message store; 22:36 to 25:18 mutual exclusion; 28:40 to 31:45 NoSQL by day, relational at day's end)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 16.md (05:39 to 09:39 media in object storage, the database keeps the link; 17:52 to 18:48 race conditions between services)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 10.md (L832 to L884, a group's design queues notifications so ordering doesn't wait)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 12.md (16:20 to 29:34 threads and cores; 19:36 mutex; 20:19 to 20:32 deadlock and livelock)
  - github.com/ASU-MICS-2028/se-company-a-capstone (decisions/2026-12-01-every-write-locks-the-clinic-first.md, line 24)
  - github.com/ASU-MICS-2028/se-company-b-capstone, branch dev (docs/adr/003-sqlite-behind-repositories.md, lines 11, 16, 19)
  - Python documentation (threading, free-threading HOWTO); SQLite "Appropriate uses for SQLite"; PostgreSQL "Explicit locking"
---

# Queues, where data lives, and two things happening at once

## What you'll learn

Three design choices: when to put a queue between two parts, where each kind of data should live, and what goes wrong when two pieces of code change the same thing at once. You'll run a small Python program that loses a count, then fix it with a lock.

## Before you start

Read [What software architecture is](01-what-software-architecture-is.md). A queue as a data structure inside one program is in [Choosing data structures](../04-design-patterns/04-choosing-data-structures.md); here it's a separate program that parts of a system talk through.

## Friday at Afrakoma's print shop

Afrakoma Gyamfua runs a printing press on the main road in Drobo. Funerals in town are mostly on Saturdays, so Friday afternoon is her busy time: families send photos and wording for posters, programmes and thank-you cards, and want them printed by evening.

Last year a student from the secondary school built her a small website. When a customer presses "Order", the site saves the design file, sends the job to whichever of her three printers is free and waits for it to finish, all while the customer's phone waits.

One Friday at four the power went off for twenty minutes. Every order placed in that time failed with an error, because the printer couldn't answer. When the power came back, the site tried to print the jobs again, and one family's 300 programmes came out twice. At closing time the app said she had 6,000 sheets of A4 left; the shelf held fewer than 5,000.

How do you take orders while the printer is off, without printing twice or losing count of the paper?

## A queue between taking the order and doing the work

A **message queue** is a program that holds messages (small pieces of data, such as "print order 2207") until another program is ready to take them. The website is the producer and the print worker the consumer, the roles from [Event-driven, serverless and hexagonal designs](04-event-driven-serverless-and-hexagonal.md). RabbitMQ, Amazon SQS and Redis Streams are common choices.

```mermaid
flowchart LR
    C[Customer's phone] --> W[Website]
    W -->|"print order 2207"| Q[(Print queue)]
    Q --> P[Print workers, one per printer]
    P --> PR[Printers]
    Q -.->|"failed 5 times"| D[(Dead-letter queue)]
```

Now the website saves the order, adds a message to the queue and answers "order received" at once. Each print worker, one per printer, takes jobs at its printer's pace. If the power goes, messages wait and the worker carries on when it comes back. Two parts that can fail or run at different speeds without breaking each other are **decoupled**. The queue also absorbs a spike: thirty orders at 4 pm need a queue long enough to hold them, not thirty printers.

The cost: the customer gets "received" instead of a finished answer, so you need a "ready" message later, and one more program to run and watch. A queue fits when the caller doesn't need the result to carry on. It doesn't fit a login, where the person is waiting on the answer.

## Retries, and the message that arrives twice

A queue keeps a message until the worker says "done" and hands it out again if that never comes, so retries come free and a message can arrive twice. Cloud Computing's [event-driven design](../../cloud-computing/07-serverless-and-events/02-event-driven-design.md) covers this at-least-once delivery, the idempotency keys that make a repeat harmless, and dead-letter queues for messages that keep failing. At the print shop the key is the order number. Say the worker prints 2207, writes "2207 done" in its own records, then the power goes before it tells the queue. When 2207 comes round again, the worker finds its record and skips it. The old site kept no such record, so its retry reprinted a job that had already come out.

One gap remains. If the power goes after the paper comes out but before the worker writes "2207 done", no record can know. For actions that can't be undone, mark the job "printing" first, and ask a person about any job found stuck at "printing" after a restart. A design file that won't open fails every time, so after a few tries it goes to the dead-letter queue in the diagram for a person to look at.

## Where data lives

The old site kept everything, order details and the 15 MB photo of the deceased alike, in one database table. Nobody chose that on purpose, but it's still a design choice. A better habit is to ask, for each kind of data, what shape it is, who reads it and what a mistake costs.

| Data at the print shop | Where it lives | Why |
|---|---|---|
| Customers, orders, prices, payments | A relational (SQL) database | Fixed shape, records point at each other, and a half-saved payment is a real problem |
| Design files and photos | Object storage (a bucket) | Big files; the order row keeps the key |
| "Which job is printing now" for the screen at the counter | A cache, or just memory | Cheap to lose, rebuilt in seconds |

The storage types and how SQL and NoSQL differ are taught in Cloud Computing's [storage types and databases](../../cloud-computing/04-storage-and-data/01-storage-types-and-databases.md), and keeping copies in several places in [the CAP theorem and replication](../../cloud-computing/02-scale-and-failure/03-cap-theorem-and-replication.md). The design side adds two habits.

Don't build every store on day one. Afrakoma's orders would fit in SQLite, the small database from that Cloud lesson, for years. Big files are worth moving out early, because shifting thousands of photos out of a database later can take a long time.

Keep the choice cheap to change. If all reads and writes go through one layer of your own code, switching databases means changing that layer, not the whole program. Company B, below, did this.

## Two things at once: threads, processes and cores

Back to the paper count. Afrakoma's site runs three print workers in one program, one per printer, and each takes sheets off one shared count when it finishes a job.

A **process** is a running program with its own memory. A **thread** is a line of work inside a process; a process can have several, and they share its memory. A **core** is the part of a processor that runs one thread at a time, so eight cores can run eight at once, and the operating system switches threads in and out many times a second. Running pieces of work in overlapping time, on one core or many, is **concurrency**. Most code students write runs on one thread, one step after another. Threads help when work spends its time waiting, as print workers wait on printers.

In standard Python a lock inside the interpreter (the global interpreter lock, or GIL) lets only one thread run Python code at a time; Python 3.13 added an experimental build without it. With or without the GIL, you don't choose when each thread runs or pauses, and that's enough to lose an update (next section).

## A race condition you can watch

Each worker reads the count, does the slow part of its job, then writes the new count back. Three workers each finish a 200-sheet job:

```python
import threading
import time

sheets = 5000          # A4 sheets on the shelf this morning
lock = threading.Lock()


def finish_job_unsafe(used):
    global sheets
    seen = sheets              # 1. read the count
    time.sleep(0.1)            # the printer driver is slow; another thread runs now
    sheets = seen - used       # 2. write it back


def finish_job_safe(used):
    global sheets
    with lock:                 # only one thread inside at a time
        seen = sheets
        time.sleep(0.1)
        sheets = seen - used


def run(job):
    global sheets
    sheets = 5000
    workers = [threading.Thread(target=job, args=(200,)) for _ in range(3)]
    for w in workers:
        w.start()
    for w in workers:
        w.join()               # wait for all three to finish
    return sheets


print("without a lock:", run(finish_job_unsafe), "sheets left")
print("with a lock:   ", run(finish_job_safe), "sheets left")
print("should be:     ", 5000 - 3 * 200)
```

```text
without a lock: 4800 sheets left
with a lock:    4400 sheets left
should be:      4400
```

All three workers read 5,000 before any of them wrote. Each then wrote "5,000 minus my 200", so the last write wins and two jobs vanish from the count. This is a **race condition**: the result depends on which thread happens to get there first. Losing a write this way is called a **lost update**.

```mermaid
sequenceDiagram
    participant A as Worker 1
    participant S as Sheet count
    participant B as Worker 2
    A->>S: read 5000
    B->>S: read 5000
    A->>S: write 4800
    B->>S: write 4800
    Note over S: should be 4600
```

The `time.sleep(0.1)` makes the race show every time. Take it out and the unlocked version will almost always print 4400, because the gap between read and write becomes tiny. The bug is still there, waiting for a busy Friday, which is why races are hard to catch in testing.

## Locks, and the trouble they bring

A **lock** (also called a **mutex**, short for mutual exclusion) lets only one thread at a time into a stretch of code. That stretch is the **critical section**. In `finish_job_safe`, `with lock:` makes each worker wait until the one before has read and written. Workers now take turns there, so keep critical sections short and don't hold a lock while waiting on something slow.

Locks bring their own failure. Say one job needs the paper count and the ink record. Worker 1 locks paper and then asks for ink; worker 2 locks ink and then asks for paper. Each holds what the other needs, and both wait for ever: a **deadlock**. The usual cure is for all code to take the locks in one agreed order, paper first, then ink. Whoever gets paper first gets both, and the other waits its turn. In a **livelock**, both workers notice the clash, let go and retry at the same moment, over and over: busy, but getting nothing done. A small random wait before retrying usually breaks it.

A Python lock only works inside one process. Two servers share no memory, so the database has to do it: either make the change in one step (`UPDATE paper SET sheets = sheets - 200`) instead of reading the number into your code and writing it back, or lock the row while you work on it (in PostgreSQL, `SELECT ... FOR UPDATE`). A queue with a single consumer also works: if only one worker ever touches the count, nothing can race.

## In the course

These ideas came up inside other sessions, not in a lecture of their own. In the WhatsApp-style design walkthrough (Lecture 14, part b) the class discussed why messages pass through a queue before the message store: order, retries and a dead-letter queue (19:06 to 20:41). The lecturer used two people drawing from one shared account at the same moment to show why you need mutual exclusion (22:36 to 25:18), and suggested a NoSQL store for fast daytime writes, batched into a relational database each evening as the final record (28:40 to 31:45). That's one option for very busy systems; plenty write straight to a relational database. Earlier, in Lecture 10, a group's design put order notifications in a queue, so placing an order didn't wait for the notification to go out (L832 to L884). In Lecture 16 the lecturer asked why videos go in object storage while the database keeps a link (05:39 to 09:39), and a student asked whether services writing to one database at once could race: yes, unless someone decides who gets access first (17:52 to 18:48). Lecture 12 (16:20 to 29:34) touched on threads, mutexes, deadlock and livelock.

In the final project, both companies wrote these choices down.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. Two nurses can tap at once, so the backend locks database rows before changing them. Their decision record `decisions/2026-12-01-every-write-locks-the-clinic-first.md` (line 24) uses the same-order cure for deadlock: "The lock order is the same for every write: the `Idempotency-Key` row, the clinic, the day's ticket counter, then the ticket. So two writes can't deadlock."
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their `docs/adr/003-sqlite-behind-repositories.md` chose SQLite for the first version, with all queries going through module repositories (line 11; the pattern is in [Structural patterns](../04-design-patterns/02-structural-patterns.md)). They wrote down the limit, "SQLite has one writer at a time. That's fine for a demo, but not for real concurrent traffic" (line 16), and the way out: "Moving to Postgres means changing `DATABASE_URL`, adding a driver and adding migrations (Alembic). Repositories and engines don't change." (line 19).

## Revision

**Key points**

- Put a queue between two parts when the caller doesn't need the result straight away. Messages wait out a failure, and the consumer works at its own pace.
- A queued message can arrive twice, so record each job's key before telling the queue "done", and have a person check physical jobs left half-done.
- Decide where each kind of data lives by its shape, who reads it and what a mistake costs. Keep big files in object storage early, and keep database access in one layer so changing later is cheap.
- A race condition happens when threads read and write shared data and the result depends on timing, so it can hide in testing.
- A lock makes threads take turns. Take locks in one agreed order to avoid deadlock, and across servers let the database or a single consumer do the locking.

**Definitions**

- **Message queue**: a program that holds messages from producers until a consumer is ready to handle them.
- **Idempotency key**: an ID, such as an order number, that lets a worker recognise a job it has already done.
- **Dead-letter queue**: a side queue for messages that have failed too many times.
- **Thread**: a line of work inside a process; threads in one process share its memory.
- **Race condition**: a bug where the result depends on which thread or request gets there first.
- **Lock (mutex)**: a guard that lets only one thread at a time into a critical section.
- **Deadlock**: two or more workers each holding something another needs, so all wait for ever.
- **Livelock**: workers that keep stepping aside for each other, so they stay busy and get nothing done.

**Practice questions**

1. A district assembly's permit system emails each applicant a signed PDF when an officer approves their building permit. Approving a batch of 300 takes four minutes, and the officer's browser often times out halfway. What would you change, and what new problem must you then guard against?

    ??? note "Answer"
        Put a queue between approving and emailing: "Approve" saves the decisions, adds 300 messages and answers at once, and a worker sends the emails at its own pace. The new problem is that a message can arrive twice. Use the permit number as the key: the worker records "permit 1187 sent" before telling the queue "done", and skips permits it has already recorded. A crash between sending and recording can still send one email twice, but that's rare, and a duplicate email is cheap.

2. A fuel station's app adds each pump's litres to the day's total with `total = read_total(); write_total(total + litres)`, on four threads, one per pump. The pumps' own meters add up to 8,240 litres, but the app says 7,915. Name the bug and give two fixes: one if the app runs as one process, and one if it runs as several processes or servers.

    ??? note "Answer"
        A race condition with lost updates: two threads read the same total before either writes, so one sale overwrites the other. In one process, put the read and the write inside one `threading.Lock`. Across several processes or servers a Python lock can't help, because they share no memory, so let the database add the litres in one step (`UPDATE days SET litres = litres + ? WHERE day = ?`) or lock the row with `SELECT ... FOR UPDATE`.

3. A mobile money agent's app moves money between the cash drawer record and the float record. One routine locks the drawer, then the float. Another locks the float, then the drawer. Once a week the app freezes until someone restarts it. What's happening, and what's the cheapest fix?

    ??? note "Answer"
        A deadlock: each routine holds one lock and waits for the other's. The cheapest fix is one lock order for every routine, say drawer first, then float, so the second routine waits at the first lock instead of grabbing the other.

## Further reading

- [threading](https://docs.python.org/3/library/threading.html), the Python documentation for threads and locks
- [Queue-based load leveling](https://learn.microsoft.com/en-us/azure/architecture/patterns/queue-based-load-leveling), Microsoft's short write-up of a queue absorbing spikes
- [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/), from the Amazon Builders' Library
- [Appropriate uses for SQLite](https://www.sqlite.org/whentouse.html), including its one-writer limit
- [Explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html), PostgreSQL's guide to row locks and deadlocks
