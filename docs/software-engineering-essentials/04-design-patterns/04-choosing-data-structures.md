---
title: "Choosing data structures: queues, priority queues and hash maps"
course: software-engineering-essentials
topic: design-patterns
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 3.md (17:54 to 18:28, 20:03 to 20:22)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 10.md (summary lines 19 to 26; group exercise L913 to L1094 and L1246 to L1286, for how it was taught only)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 12.md (118:18 to 121:25, session promised; 118:40 Redis)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 15.md (53:07, 54:39)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 19.md (01:33)
  - github.com/ASU-MICS-2028/se-company-a-capstone (backend/app/predictor.py lines 76, 195, 205)
  - github.com/ASU-MICS-2028/se-company-b-capstone, branch dev (backend/app/modules/mechanics/matching.py lines 22, 138)
  - Python documentation (collections.deque, heapq, functools.lru_cache, dict and set); Python docs time-complexity page
---

# Choosing data structures: queues, priority queues and hash maps

## What you'll learn

How to pick the container that fits a job: a list, a queue, a priority queue, a hash map or a set. You'll read Big-O in plain words, to say how much slower each gets as the data grows, and finish with a guide to which one to use when.

## Before you start

Read [What design patterns are](01-what-design-patterns-are.md). Patterns shape how objects work together; this lesson is about the containers inside them. It helps to know a little Python: lists, loops and functions.

## Mawuena's Saturday

Mawuena Kpodo fixes phones at a kiosk by the lorry station in Tsito. Customers drop off a phone, get a slip with a job code such as TS-071, and come back later. A student from the technical school, who rents the stall next door, wrote her a small Python script that keeps every job in one list.

On a weekday she gets about 30 jobs; on market Saturdays, 140. Finding a job from a slip means reading down the list from the top, and serving "the next job" takes the first item off the front. Neither is slow yet, but both get slower as the list grows. The real complaint is different: a trader whose bus to Accra leaves at three has to wait behind phones that nobody will collect until Monday.

One list was doing three different jobs: finding a job by its code, serving people in turn, and serving the most urgent first. Each of those wants a different container. Which one, and how do you tell?

## Big-O in plain words

A **data structure** is a way of storing data so that some operations are cheap. None makes everything cheap, so you choose by the operations your program does most.

**Big-O** describes how the work grows as the data grows. The question it asks: if the pile doubles, what happens to the work? Here, \(n\) means the number of items.

| Big-O | In plain words | 1,000 items | 1,000,000 items |
|---|---|---|---|
| \(O(1)\) | same work, however big the pile | 1 step | 1 step |
| \(O(\log n)\) | double the pile, one more step | about 10 steps | about 20 steps |
| \(O(n)\) | double the pile, double the work | 1,000 steps | 1,000,000 steps |
| \(O(n \log n)\) | a bit worse than \(O(n)\); good sorting is this | about 10,000 steps | about 20,000,000 steps |

The steps are rough, and Big-O usually means the worst case unless someone says "on average".

## Lists: good at the end, slow at the front

A Python list keeps items side by side in memory, in order. Reading `jobs[5]` is \(O(1)\), and so is adding to the end with `append` (averaged over many appends: now and then the list has to grow and copy itself). Finding a job by its code means checking items one by one, which is \(O(n)\). Here's the script's search, with a counter added:

```python
# Saturday at Mawuena's kiosk: 140 jobs kept in one list
jobs = [f"TS-{n:03}" for n in range(1, 141)]


def find(code):
    looked_at = 0
    for job in jobs:
        looked_at += 1
        if job == code:
            return looked_at
    return looked_at


print("TS-002 found after", find("TS-002"), "checks")
print("TS-139 found after", find("TS-139"), "checks")
print("TS-999 missing after", find("TS-999"), "checks")
```

```text
TS-002 found after 2 checks
TS-139 found after 139 checks
TS-999 missing after 140 checks
```

A missing code is the worst case. Writing `"TS-999" in jobs` hides the loop, but Python still runs it.

Taking "the next job" is similar. `jobs.pop(0)` takes the first item, then every other item shifts one place left to close the gap. With 140 jobs that's 139 moves, every time. Taking from the end with `jobs.pop()` is \(O(1)\), because nothing has to move.

## Queues: first come, first served

A **queue** is a line: items join at the back and leave from the front. This is called **FIFO**, first in, first out.

Python's `collections.deque` (said "deck", short for double-ended queue) is built for this. Adding or removing at either end is \(O(1)\), because it doesn't store items in one solid block that has to shift.

```python
from collections import deque

waiting = deque()
for code in ["TS-001", "TS-002", "TS-003"]:
    waiting.append(code)          # join at the back

print("next up:", waiting.popleft())   # serve from the front
waiting.append("TS-004")
print("next up:", waiting.popleft())
print("still waiting:", list(waiting))
```

```text
next up: TS-001
next up: TS-002
still waiting: ['TS-003', 'TS-004']
```

Swapping `pop(0)` for `popleft()` is a one-line change, and serving stays just as fast however long the line gets. A deque is slow only in the middle: `waiting[70]` has to walk there, so it's \(O(n)\).

## Priority queues: most urgent first

A phone due in one hour should jump ahead of one due on Monday. A **priority queue** is a container where you always take out the item with the smallest (or largest) priority next, whatever order they went in.

A sorted list would need \(O(n)\) shifting for every new job. The usual answer is a **heap**: a tree packed into a list, where each parent is no larger than its children. The smallest item is always at the top. Adding an item or removing the smallest is \(O(\log n)\), because an item only moves up or down one branch, and the tree is about \(\log_2 n\) levels tall (8 for 140 jobs).

Python's `heapq` module turns a plain list into a heap. It's a min-heap: the smallest value comes out first.

```python
import heapq
from itertools import count

arrival = count(1)   # 1, 2, 3, ... breaks ties: first come, first served
bench = []


def add(code, hours_left):
    heapq.heappush(bench, (hours_left, next(arrival), code))


add("TS-010", 48)   # dropped off, no hurry
add("TS-011", 3)    # customer catches the Accra bus at 3 pm
add("TS-012", 48)
add("TS-013", 1)    # trader going to Ho market in an hour

while bench:
    hours, n, code = heapq.heappop(bench)
    print(f"{code}  due in {hours:2} h  (arrived {n})")
```

```text
TS-013  due in  1 h  (arrived 4)
TS-011  due in  3 h  (arrived 2)
TS-010  due in 48 h  (arrived 1)
TS-012  due in 48 h  (arrived 3)
```

A **tuple** is a fixed group of values in brackets, such as `(1, 4, "TS-013")`. Python compares tuples item by item, so hours left decide first. The arrival number breaks ties: TS-010 and TS-012 are both due in 48 hours, and the one that came first goes first. Without it, Python would fall through to comparing job codes (or crash, if the last item were a dictionary).

One thing to watch: if urgent jobs keep arriving, a Monday job can sit at the bottom for ever. This is called **starvation**. A common fix is **ageing**: the longer a job waits, the more its priority goes up, so it gets served in the end.

## Hash maps: find by key in one step

Back to finding a job from a slip: the script should go straight to it. A **hash map** (in Python, a `dict`) stores pairs of key and value. A **hash function** turns the key into a number that picks a slot; to find the key later, Python hashes it again and looks in that one slot. That's \(O(1)\) on average, whether there are 140 jobs or 140,000.

```python
jobs = {}   # job code -> details
jobs["TS-071"] = {"phone": "Tecno Spark 10", "fault": "screen"}
jobs["TS-072"] = {"phone": "itel A70", "fault": "charging port"}
jobs["TS-073"] = {"phone": "Samsung A05", "fault": "screen"}

print(jobs["TS-072"]["fault"])
print(jobs.get("TS-999", "no such job"))
```

```text
charging port
no such job
```

`jobs.get` gives back a default instead of crashing when the code isn't there.

Two cautions. If many keys land in the same slot (a **collision**), each must be checked, so the worst case is \(O(n)\); Python's `dict` makes this rare with ordinary keys. And keys must be **hashable**: their value can't change. Strings, numbers and tuples of those work; a list can't be a key.

## Sets: is it in there?

A **set** is a hash map with keys and no values. It answers "is this in here?" quickly and ignores duplicates. When a job is marked ready, the customer should get one text, not two:

```python
sms_sent = set()
for code in ["TS-071", "TS-072", "TS-071"]:   # TS-071 marked ready twice
    if code in sms_sent:
        print(code, "already told, skip")
    else:
        sms_sent.add(code)
        print(code, "send 'your phone is ready'")
```

```text
TS-071 send 'your phone is ready'
TS-072 send 'your phone is ready'
TS-071 already told, skip
```

`x in some_set` is \(O(1)\) on average; `x in some_list` is \(O(n)\). A set has no order, so `sms_sent[0]` is an error. A **frozenset** is a set that can't be changed once made.

## A cache is a hash map that remembers answers

If working out a repair price is slow and the same questions come up all day, a **cache** keeps answers already worked out, keyed by the question, so the second time is a dict lookup. Python's `functools.lru_cache` does this for any function whose arguments are hashable. LRU stands for least recently used: when the cache is full (`maxsize`), it throws out the answer nobody has asked for in the longest time.

```python
from functools import lru_cache


@lru_cache(maxsize=128)
def repair_price(model, fault):
    print(f"  working out {model} {fault} ...")
    base = {"screen": 450, "charging port": 120, "battery": 200}[fault]
    return base + (50 if model.startswith("Infinix") else 0)


print(repair_price("Infinix Hot 30", "screen"))
print(repair_price("itel A70", "battery"))
print(repair_price("Infinix Hot 30", "screen"))
print(repair_price.cache_info())
```

```text
  working out Infinix Hot 30 screen ...
500
  working out itel A70 battery ...
200
500
CacheInfo(hits=1, misses=2, maxsize=128, currsize=2)
```

The `@lru_cache(maxsize=128)` line above the function wraps it, so every call checks the cache first. The third call printed no "working out" line: the answer came from the cache. This only works if the same inputs always give the same answer. If Mawuena changes her prices, the cache serves the old ones until `repair_price.cache_clear()`.

## Which one when

Start from the operation you'll do most, not from the data:

| You mostly need to... | Use | Python | Main costs |
|---|---|---|---|
| keep things in order, add at the end, read by position | list (array) | `list` | `append`, `x[i]`: \(O(1)\); search, `pop(0)`: \(O(n)\) |
| serve in arrival order | queue (FIFO) | `collections.deque` | `append`, `popleft`: \(O(1)\); middle: \(O(n)\) |
| always take the most urgent next | priority queue | `heapq` on a list | push, pop: \(O(\log n)\); peek at top: \(O(1)\) |
| find a record by its key | hash map | `dict` | get, add, delete: \(O(1)\) on average |
| ask "is it in there?" or drop duplicates | set | `set`, `frozenset` | `in`, add: \(O(1)\) on average |
| stop working out the same answer twice | cache (a hash map) | `functools.lru_cache` or a `dict` | lookup: \(O(1)\) on average |

```mermaid
flowchart TD
    A[What do you do most often?] --> B{Find by a key?}
    B -- yes --> C{Need a value with it?}
    C -- yes --> D[dict]
    C -- no --> E[set]
    B -- no --> F{Take items out one at a time?}
    F -- "in arrival order" --> G[deque]
    F -- "most urgent first" --> H[heapq]
    F -- no --> I[list]
```

Mawuena's script ends up with a dict of jobs keyed by code, a heap of codes for the bench and a set of codes already texted. With a handful of items, a plain list is often clearest.

## In the course

Data structures got little teaching time in Software Engineering Essentials. In Lecture 3, while drawing a box-and-line diagram of the inclusive ordering system for a campus cafeteria, for students with visual impairment or ADHD, the lecturer added a queue between the menu and ordering, mentioned priority queues (17:54 to 18:28) and called the queue first come, first served (20:03 to 20:22), saying data structures would come later. In Lecture 10, groups chose a pattern, a data structure and an algorithm for parts of a campus food-ordering system, and the class discussed hash maps, FIFO queues and \(O(1)\) lookups. The summary of that session also has a priority queue in which older low-priority orders are aged so they aren't starved, the lecturer's advice to look into memoization (remembering an earlier result) to get a check down to \(O(1)\), cache-aside for reads (look in the cache first, go to the database only on a miss), and why hash maps have collisions. Lecture 12 promised a session on data structures and algorithms (118:18 to 121:25), telling students to read about Redis, "one of the known technologies for caching" (118:40), and Lecture 15 promised a brief overview (53:07, 54:39), but that session never ran. In the exam briefing (Lecture 19, 01:33) the lecturer said of data structures, "We didn't detail into it", and told students to have an idea of the efficient options and how they're organised. The Big-O tables and the Python tools here (`deque`, `heapq`, sets and `lru_cache`) come from the Python documentation, not from a lecture.

In the final project, both companies made small data structure choices in their code.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. Its wait-time predictor (`backend/app/predictor.py`, line 195) puts a hash-map cache on the function that works out a wait-time percentile: `@lru_cache(maxsize=4096)`, with the comment "a queue list asks for the same few (shape, rate) pairs again and again". Each fresh answer takes 40 rounds of halving a range (line 205), so remembering repeat questions saves that work.
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their mechanic matching code (`backend/app/modules/mechanics/matching.py`, line 22) holds the allowed availability values as `frozenset({"available", "busy", "unavailable"})` and uses it for one membership check (line 138): any other value counts as "unknown". With three items speed hardly matters, so the frozenset probably says "only membership counts here, and this never changes".

## Revision

**Key points**

- Choose a data structure by the operations you do most, then check their Big-O.
- Big-O says how work grows with the data: \(O(1)\) stays flat, \(O(\log n)\) adds a step when the data doubles, \(O(n)\) doubles.
- A list is fast at the end and by position, slow at searching and at the front.
- Use `deque` for first come, first served, and `heapq` for most urgent first, with a tie-breaker and ageing so nothing starves.
- A `dict` finds by key and a `set` checks membership, both in \(O(1)\) on average; keys must be hashable. A cache is a hash map of answers you've already worked out.

**Definitions**

- **Data structure**: a way of storing data that makes some operations cheap.
- **Big-O**: how the work an operation needs grows as the number of items \(n\) grows.
- **Queue (FIFO)**: a line where items join at the back and leave from the front.
- **Priority queue**: a container that always gives back the item with the highest priority next.
- **Heap**: a tree stored in a list, each parent no larger than its children, used to build a priority queue.
- **Hash map**: a store of key and value pairs that uses a hash of the key to find its slot.
- **Starvation**: a low-priority item that never gets served because higher ones keep arriving.
- **Cache**: saved answers, keyed by the question, so repeat questions don't redo the work.

**Practice questions**

1. A school's sign-in app keeps the 2,400 student ID numbers in a list and runs `if student_id in allowed:` at the gate every morning. What is the cost of each check, and what would you change?

    ??? note "Answer"
        `in` on a list checks items one by one, so it's \(O(n)\): up to 2,400 comparisons per student. Turn the list into a set once at start-up (`allowed = set(allowed)`). Each check is then \(O(1)\) on average.

2. A district office pays school bursaries in the order applications arrive, but students whose fees are due this week must be paid first. Which structure would you use, and what would each entry hold?

    ??? note "Answer"
        A priority queue with `heapq`. Each entry could be `(priority, arrival_number, application_id)`, with priority 0 for fees due this week and 1 for everything else. The arrival number keeps first come, first served among equals. If urgent applications could keep arriving, add ageing so the others still get paid.

3. A colleague writes `queue = []`, adds with `queue.append(x)` and serves with `queue.pop(0)`. It works in testing with 20 items. What happens in production with 50,000 waiting, and what's the fix?

    ??? note "Answer"
        `pop(0)` shifts every remaining item one place, so each serve is \(O(n)\): about 50,000 moves at first, and serving the whole line is roughly \(O(n^2)\). Use `collections.deque`, with `append` to join and `popleft()` to serve, both \(O(1)\). The order is the same.

## Further reading

- [Python tutorial: data structures](https://docs.python.org/3/tutorial/datastructures.html): lists, using a list as a queue, sets and dicts
- [collections.deque](https://docs.python.org/3/library/collections.html), the Python documentation for deque
- [heapq](https://docs.python.org/3/library/heapq.html), including notes on priority queues and tie-breaking
- [functools.lru_cache](https://docs.python.org/3/library/functools.html), Python's built-in cache
- [Time complexity](https://docs.python.org/3/builtins/time-complexity.html), the Python docs' table of costs for list, dict and set
- [Open Data Structures](https://opendatastructures.org/), a free textbook by Pat Morin
