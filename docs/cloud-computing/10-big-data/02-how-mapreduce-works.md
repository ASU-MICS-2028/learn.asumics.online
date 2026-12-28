---
title: "How MapReduce works (with GFS and HDFS)"
course: cloud-computing
topic: big-data
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 14.md (08:09 to 78:05; move code not data 26:01 to 26:37; heartbeats and reruns 65:19 to 67:01; speculative execution 67:32; HDFS 68:49 to 71:22)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 5.md (81:05 to 83:05, GFS chunks and the light master)
  - School/Cloud Computing/lectures/MapReduce_PROSITs_Ashesi.pdf (checked, not copied)
  - Dean and Ghemawat (2004), MapReduce, OSDI '04 (sections 3.3 fault tolerance and semantics, 3.4 locality, 3.6 backup tasks, 4.3 combiner)
  - Ghemawat, Gobioff and Leung (2003), The Google File System, SOSP '03
  - hadoop.apache.org HDFS Architecture guide (128 MB blocks, replica placement, heartbeats)
  - hadoop.apache.org MapReduce Tutorial (combiner, spills)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (mapreduce/README.md, mapreduce/sca_mr/engine.py)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (analytics/mapreduce/traffic_hotspots.py, combiner over sum, count, min, max)
---

# How MapReduce works (with GFS and HDFS)

## What you'll learn

How MapReduce runs one huge job as many small tasks, using two functions you write (map and reduce) and a shuffle the framework does for you.
You'll also see how GFS and HDFS store big files in copied blocks, why the code goes to the data, and what happens when a machine dies.

## Before you start

Read [Distributed and parallel computing, big data and Amdahl's law](01-distributed-computing-and-amdahls-law.md) first. [Scalability, elasticity and fault tolerance](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) explains why many cheap machines beat one big one.

## Eight and a half hours to count some words

A three-person team in Navrongo is building a phone keyboard that guesses your next word. To rank its guesses it needs to know how often each word turns up in what people in Ghana really type. So they've gathered 300 GB of public posts and comments from Ghanaian websites: "no water at the dam", "road to Paga is bad", "light off again".

Ayaaba, the team's developer, writes a Python script that reads every post and adds up the words in a dictionary. On their one server it gets through about 10 MB a second, so:

$$
\frac{300 \times 1024 \text{ MB}}{10 \text{ MB/s}} = 30{,}720 \text{ s} \approx 8.5 \text{ hours}
$$

A bigger server has a ceiling, and it's still one machine that can fail at hour seven.

Ayaaba could rent 50 machines for an hour. Then each one reads about 6 GB, which takes about 10 minutes. But which machine reads which part? How do 50 partial counts become one? What if machine 31 crashes halfway?

How do you split a job like this across many machines without writing all that plumbing yourself?

## Two functions and a framework

In 2004 two Google engineers, Jeffrey Dean and Sanjay Ghemawat, published how Google ran jobs like this over its copy of the web. Their idea, **MapReduce**, is that a lot of big data jobs fit one shape. You write two small functions:

- The map function takes one input record (here, one post) and gives out key-value pairs. For word count, the key is a word and the value is 1: `("water", 1)`.
- The reduce function takes one key and every value that was given out for it, and turns them into an answer: `("water", [1, 1, 1, 1])` becomes `("water", 4)`.

The framework does everything else: splitting the input, starting tasks on many machines, moving the pairs between them, and rerunning work when a machine fails. Hadoop is the free, open-source version most people meet, built from Google's papers.

```mermaid
flowchart LR
    B1[Block 1] --> M1[Map task 1]
    B2[Block 2] --> M2[Map task 2]
    B3[Block 3] --> M3[Map task 3]
    M1 --> S{Shuffle and sort<br/>by key}
    M2 --> S
    M3 --> S
    S --> R1[Reduce task 1<br/>again, at, water ...]
    S --> R2[Reduce task 2<br/>dam, light, road ...]
    R1 --> O1[Output file 1]
    R2 --> O2[Output file 2]
```

## Map, shuffle and sort, reduce

First the input is cut into pieces, usually one per storage block. Each piece becomes one **map task**. Ayaaba's 300 GB in 128 MB blocks gives:

$$
\frac{300 \times 1024 \text{ MB}}{128 \text{ MB}} = 2{,}400 \text{ map tasks}
$$

Fifty machines work through them, each picking up a new task when it finishes one.

Each map task runs your map function on every post in its piece. Block 1 might hold "no water at the dam" and "water please water", which give `("no", 1)`, `("water", 1)`, `("at", 1)` and so on, with `("water", 1)` three times.

Next comes the **partition** step. You choose how many reduce tasks to run, say 2. Each map task picks a reduce task for each pair: hash the word, divide by 2, keep the remainder. Every machine must get the same number for the same word, or the count for "water" splits in two. Each map task writes its pairs to its own disk, sorted into one pile per reduce task.

Then the **shuffle**: each reduce task fetches its pile from every map task over the network. It sorts what it collected by key, so all the `("water", 1)` pairs from every block sit together.

Last, each reduce task calls your reduce function once per key, with all that key's values, and writes the results to the output files.

Map tasks never talk to each other, and neither do reduce tasks. Data only moves between machines in the shuffle, so it's often the slowest part of a job.

## The whole thing in Python

This runs on one computer and only pretends to have machines: each block is a map task and each `inbox` is a reduce task.

```python
import zlib
from collections import Counter, defaultdict

# Three "blocks" of posts. In real life each block is 128 MB on a different machine.
blocks = [
    ["no water at the dam", "water please water"],
    ["road to paga is bad", "light off again no light"],
    ["water tanker came today", "fix the road please"],
]
REDUCERS = 2


def map_fn(message):
    for word in message.split():
        yield word, 1


def combine(pairs):
    # Add up counts on the mapper's own machine before anything crosses the network.
    totals = Counter()
    for word, n in pairs:
        totals[word] += n
    return list(totals.items())


def partition(word):
    # crc32 gives the same number on every machine and every run; Python's hash() does not.
    return zlib.crc32(word.encode()) % REDUCERS


def run(use_combiner):
    inboxes = [defaultdict(list) for _ in range(REDUCERS)]
    sent = 0
    for block in blocks:  # one map task per block
        pairs = [pair for message in block for pair in map_fn(message)]
        if use_combiner:
            pairs = combine(pairs)
        for word, n in pairs:  # shuffle: each pair goes to one reducer
            inboxes[partition(word)][word].append(n)
            sent += 1
    results = {}
    for inbox in inboxes:  # each reducer sorts its keys, then reduces
        for word in sorted(inbox):
            results[word] = sum(inbox[word])
    return results, sent, inboxes


results, sent, inboxes = run(use_combiner=False)
print("pairs sent without combiner:", sent)
print("reducer 0 got:", sorted(inboxes[0]))
print("water:", results["water"], "road:", results["road"], "light:", results["light"])

results2, sent2, _ = run(use_combiner=True)
print("pairs sent with combiner:", sent2)
print("same answer:", results == results2)

# pairs sent without combiner: 26
# reducer 0 got: ['again', 'at', 'fix', 'please', 'tanker', 'the', 'to', 'water']
# water: 4 road: 2 light: 2
# pairs sent with combiner: 23
# same answer: True
```

Python's own `hash()` of a string changes each time Python starts, so the toy uses `zlib.crc32`, which every machine agrees on.

## Combiners: add up before you send

Without the combiner, block 1 sends `("water", 1)` across the network three times. With it, the map task adds them up first and sends `("water", 3)` once. That's a **combiner**: a small reduce that runs on the map task's machine before the shuffle.

In the toy, 26 pairs drop to 23. Dean and Ghemawat point out that a few words like "the" make up a large share of all text, so each real map task gives out thousands of identical `("the", 1)` pairs, and a combiner turns them into one.

There's a rule. Hadoop doesn't promise how many times the combiner runs (its tutorial says a record may skip it, and it runs on each spill to disk), so the answer must come out the same either way. Adding counts is fine, and so are taking a maximum or a minimum. An average isn't. If block 1 averages 2 and 4 to get 3, and block 2 averages just 6, the reducer averages 3 and 6 and gets 4.5, but the true average of 2, 4 and 6 is 4. The fix is to send `(sum, count)` pairs and divide only at the very end.

## Where the data lives: GFS and HDFS

MapReduce needs somewhere to keep 300 GB so that 50 machines can read it at once. Google already had the **Google File System (GFS)**, described in a 2003 paper. Hadoop's copy is **HDFS**, the Hadoop Distributed File System.

Both work the same way:

- A file is cut into large **blocks** (GFS called them chunks). GFS used 64 MB. HDFS uses 128 MB by default.
- Each block is copied, normally three times, onto different machines.
- One server, the **master** in GFS and the **NameNode** in HDFS, keeps only the **metadata**: which file is made of which blocks, and which machines hold each block. It never holds the data itself, so it stays light and quick.
- The other machines (chunkservers in GFS, **DataNodes** in HDFS) hold the actual bytes.

Why such large blocks? Fewer blocks to track means the master's list fits in memory, Ayaaba's 300 GB is 2,400 blocks; in a laptop's 4 KB blocks it would be over 78 million.

HDFS puts one copy on the writer's machine if it's a DataNode (otherwise in the writer's rack) and two on different nodes in one other **rack** (a cabinet of servers sharing power and a network switch), so even a whole rack going down leaves a copy.

```mermaid
flowchart TB
    NN[NameNode<br/>metadata only:<br/>posts.txt = blocks 1, 2, 3 ...<br/>block 1 is on A, D, E]
    subgraph Rack 1
        A[DataNode A<br/>copy of block 1]
        B[DataNode B<br/>other blocks]
    end
    subgraph Rack 2
        D[DataNode D<br/>copy of block 1]
        E[DataNode E<br/>copy of block 1]
    end
    NN -.knows where.-> A
    NN -.knows where.-> D
```

Each DataNode also sends the NameNode a regular "I'm alive" message, a **heartbeat**. If one goes quiet, the NameNode has its blocks copied from the survivors until each is back to three.

## Move the code, not the data

Ayaaba's map function is a few kilobytes and her data is 300 GB, so sending the code to the data costs almost nothing by comparison.

When the job starts, Hadoop asks the NameNode where each block lives, and the scheduler tries to run each map task on one of the three machines holding its block. If they're all busy, it picks a machine in the same rack, so the data only crosses one switch. Dean and Ghemawat report that in large jobs at Google, most input was read from local disk and used no network at all.

## When a machine dies halfway

At Google's scale, with hundreds or thousands of machines per job, failures are normal. On Ayaaba's 50, if she runs the job every night, one will happen sooner or later. A **master** hands out tasks and checks on the workers (in Hadoop today, the ResourceManager hands out machines and each job's ApplicationMaster schedules and reruns its tasks). In the paper, the master pings each worker regularly. If a worker stops answering for long enough, the master marks it failed, and:

- any map or reduce task it was running goes back on the to-do list for another worker;
- any map task it had already finished is run again too, because that task's output was on the dead machine's disk and the reducers can't fetch it any more;
- finished reduce tasks are left alone, because their output was already written to GFS or HDFS, which keeps its own copies.

The paper says that if map and reduce are deterministic (the same input always gives the same output), a run with failures gives the same answer as a run with none. It reports a job where network maintenance cut off groups of 80 machines for several minutes at a time; the master reran their work elsewhere and the job finished. So a map function shouldn't send an SMS: a rerun would send it twice.

A machine that isn't dead, just slow (perhaps a failing disk), holds up the whole job. When a job is close to finishing, the master starts **backup** runs of the tasks still in progress, and marks each task done when either copy finishes. Hadoop calls this **speculative execution**. In the paper, a large sort took 44% longer with backup tasks switched off.

## In the course

We learnt this in two lectures. In Lecture 5, answering a question, the lecturer explained GFS: data stored chunk by chunk in 64 MB pieces with copies on several servers, and a light master that only knows where each chunk is. Lecture 14 covered map, shuffle and reduce, combiners and partitioners, heartbeats, speculative execution, and HDFS with 128 MB blocks copied three times onto different nodes and ideally different racks. Later in that lecture he applied the ideas to our three prosits: a platform for smallholder farmers, telehealth for rural health workers, and a smart-city system for Accra.

None of the public farmer-platform or telehealth repos has a MapReduce job, though the lecturer pitched it as the next step for all three prosits once their data outgrows one machine. Two smart-city teams wrote one.

- Group 1's traffic job counts vehicles per intersection and hour, and its combiner follows the averages rule above: it sends (sum, count, min, max) for each key, never an average, and the reducer divides at the end. [Group 1's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2 built a MapReduce engine of their own in standard Python for their smart-city sensor archive. Each map task picks a reduce task for each key with a CRC32 hash and writes one sorted file per reducer, and each reduce task merges its file from every map task. A gzip file is one compressed stream that can't be read from the middle, so, as in Hadoop, it can't be split; their tool cuts big files into splits that play the part of HDFS blocks. Group 2's work on the farmer platform isn't public. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 didn't build a MapReduce job for the smart-city system. [Group 3's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- You write map and reduce; the framework does the rest, with one map task per block.
- The partition step must send every copy of a key to the same reduce task, so it needs a hash that every machine agrees on.
- The shuffle is the only step where data moves between machines, so it's often the slowest. A combiner shrinks it by adding up on the map side, but only for operations like sum, count, max and min.
- GFS and HDFS store files as big blocks (64 MB and 128 MB) with three copies, and keep only metadata on one master or NameNode.
- Each map task runs where a copy of its block lives, so code moves, not data.
- A failed worker's tasks, including its finished map tasks, run again elsewhere. That's safe because map and reduce have no side effects. Backup copies of slow final tasks stop one bad machine holding up the job.

**Definitions**

- **MapReduce**: a way to run a big job on many machines by writing a map function and a reduce function, with the framework doing the rest.
- **Shuffle**: moving each map output pair to the reduce task responsible for its key, then sorting by key.
- **Combiner**: a mini reduce that runs on the map task's machine before the shuffle.
- **NameNode**: the HDFS server that holds the metadata: which blocks make up each file and where they are.
- **Speculative execution**: starting a backup copy of a slow task and using whichever copy finishes first.

**Practice questions**

1. Ayaaba changes her job to find the average length, in words, of posts on each website. She reuses her reduce function, which averages a list of numbers, as the combiner. The totals look wrong. Why, and what should she do?

    ??? note "Answer"
        An average of averages isn't the overall average when the groups are different sizes, and the framework may run the combiner any number of times. Map should give out `(site, (words, 1))`; the combiner adds the word totals and the post counts separately; the reducer adds them too and divides only at the end.

2. A worker that had finished 30 map tasks and was halfway through a reduce task loses power. Which of its work gets run again, and why are its finished map tasks included?

    ??? note "Answer"
        All 30 finished map tasks and the half-done reduce task run again on other workers. Map output sits on the worker's own disk, not in HDFS, so once the machine is gone the reducers can't fetch it.

3. A 1 GB file is stored in HDFS with the default settings. How many blocks does it have, how much disk space does it take across the cluster, and how many map tasks will a word count over it usually start?

    ??? note "Answer"
        1,024 MB divided by 128 MB is 8 blocks. With three copies, it takes about 3 GB of disk across the cluster. The job usually starts one map task per block, so 8.

## Further reading

- [MapReduce: Simplified Data Processing on Large Clusters](https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/), Dean and Ghemawat's 2004 paper (the [full PDF](https://www.usenix.org/legacy/events/osdi04/tech/full_papers/dean/dean.pdf) is free from USENIX). Sections 2 and 3 are the place to start.
- [The Google File System](https://research.google/pubs/the-google-file-system/), Ghemawat, Gobioff and Leung's 2003 paper on GFS
- [HDFS Architecture](https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html), blocks, the NameNode and where copies go
- [MapReduce Tutorial](https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html), Hadoop's word count, with a combiner
