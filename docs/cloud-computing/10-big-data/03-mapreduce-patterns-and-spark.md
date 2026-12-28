---
title: "MapReduce design patterns, and when to use Spark"
course: cloud-computing
topic: big-data
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 14.md (72:33 to 76:51 MapReduce vs Spark; 80:09 to 88:53 design patterns, filtering, summarisation, structural join, top-K)
  - School/Cloud Computing/lectures/MapReduce_PROSITs_Ashesi.pdf (patterns 1 to 8, MapReduce vs Spark, when MapReduce is and isn't the right tool; checked only)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (deploy/terraform/emr.tf, docs/evidence/emr/README.md, analytics/mapreduce/waste_traffic_join.py)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (mapreduce/README.md, mapreduce/sca_mr/spark.py)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (db/schema.sql, db/README.md)
  - Miner and Shook, MapReduce Design Patterns (O'Reilly, 2012), for the pattern names
  - Lin and Dyer, Data-Intensive Text Processing with MapReduce (2010), joins and inverted indexes
  - spark.apache.org RDD programming guide (lazy transformations, actions, persist)
  - Zaharia et al., Resilient Distributed Datasets, NSDI 2012
---

# MapReduce design patterns, and when to use Spark

## What you'll learn

The few shapes most MapReduce jobs take (filtering, summarising, top-N, joins, the inverted index), why jobs that loop are slow in MapReduce, how Spark fixes that by keeping data in memory, and when you need neither.

## Before you start

Read [How MapReduce works](02-how-mapreduce-works.md) first: this lesson takes map, shuffle, reduce and combiners as known.

## Fuseini's list

Fuseini looks after a mobile money app used by traders at the Salaga market. Every sale paid through it is saved as one line: trader ID, date, section (yam, shea butter, guinea fowl and so on) and the amount in cedis. The traders' association wants six things:

1. every sale over GH₵ 10,000, for their auditor;
2. total sales per section per day;
3. the five traders who sold the most last month;
4. each sale with the trader's name and stall row, which live in a separate traders table;
5. a way to search the complaints traders send by SMS, by word;
6. the traders grouped into five price bands, using a method that takes about 20 rounds to settle.

Is MapReduce even the right tool for all six?

Fuseini has just learnt MapReduce, and he doesn't need six programs from scratch. Most jobs take one of a few shapes, called **design patterns**, and once you name the shape you know roughly what map and reduce must do. The book *MapReduce Design Patterns* by Donald Miner and Adam Shook catalogues them.

## Filtering: map only

Job 1 is the simplest. The map function emits a sale only if it is over GH₵ 10,000. There is nothing to group, so you set zero reducers and each mapper writes straight to storage.

```text
map(sale):
    if sale.cedis > 10000:
        emit(sale)
```

With no reducers there is no shuffle, so a filter is about as cheap as a job gets. Filters often come first in a pipeline, to throw away what later jobs don't need.

## Summarising: group by a key, then count

Job 2 is the pattern behind word count, and most jobs you'll write. Map picks a key and a number; reduce adds up the numbers for each key.

```text
map(sale):
    emit((sale.date, sale.section), sale.cedis)

reduce((date, section), amounts):
    emit((date, section), sum(amounts))
```

Change the key and you get a different report. `max`, `min` and `count` work the same way. For an average, the mappers send a sum and a count, not an average, so the reducer can combine them correctly (the [previous lesson](02-how-mapreduce-works.md) shows why with combiners).

## Top-N: keep a short list in each mapper

Job 3 needs each trader's total for the month first, which is Job 2 with the trader ID as the key. Say that gives totals for 1,800 traders, spread over 40 map tasks in the next job.

The slow way is to sort all 1,800 totals and take the first five. The quick way: each mapper keeps only the five biggest totals it has seen, and at the end sends just those five. One reducer gets 40 × 5 = 200 records instead of 1,800, and picks the top five from them.

```mermaid
flowchart LR
    M1["Mapper 1: 45 totals"] -->|"its top 5"| R["One reducer: 200 records"]
    M2["Mapper 2: 45 totals"] -->|"its top 5"| R
    M3["... Mapper 40"] -->|"its top 5"| R
    R --> O["Top 5 traders"]
```

This is right because each of the overall top five must be in the top five of whichever mapper saw it. It only works while N is small.

Running jobs in a row like this, each reading what the last one wrote, is called **chaining**.

## Joins: two tables that share a key

Job 4 combines the sales with the traders table on the trader ID. There are two ways to do it.

### Reduce-side join

Both inputs go through the mappers. Each mapper emits the trader ID as the key and tags the value with where it came from, "trader" or "sale". The shuffle brings every record for one trader ID to the same reducer, which pairs the trader's details with each of their sales.

This works however big both sides are, but every record from both tables crosses the network in the shuffle.

### Map-side join

If one table is small enough to fit in each machine's memory, skip the shuffle. Copy the small table to every mapper (Hadoop has a feature called the distributed cache for this), load it into a lookup table, and join each sale as it passes through. There is no reduce step. This is also called a **broadcast join**, because the small table is broadcast to every machine.

Fuseini's traders table has 1,800 rows, so a map-side join is the right call.

Here are both in plain Python, with sorting standing in for the shuffle and a dictionary for the copied small table. T5 has a sale but no trader row, and T4 has a row but no sales.

```python
from itertools import groupby
from operator import itemgetter

# Two inputs that share a key: the trader ID.
traders = [("T1", "Abiba", "yam"), ("T2", "Kwesi", "yam"),
           ("T3", "Mariama", "shea butter"), ("T4", "Yakubu", "guinea fowl")]
sales = [("T1", 450), ("T3", 120), ("T1", 300), ("T2", 600), ("T5", 80)]

# Reduce-side join: tag each record with where it came from
def map_trader(row):
    trader_id, name, section = row
    yield trader_id, ("trader", (name, section))

def map_sale(row):
    trader_id, cedis = row
    yield trader_id, ("sale", cedis)

def reduce_join(trader_id, tagged):
    people = [v for tag, v in tagged if tag == "trader"]
    amounts = [v for tag, v in tagged if tag == "sale"]
    for name, section in people:      # an inner join: both sides must be there
        for cedis in amounts:
            yield section, name, cedis

mapped = [kv for r in traders for kv in map_trader(r)]
mapped += [kv for r in sales for kv in map_sale(r)]
print("reduce-side, records through the shuffle:", len(mapped))

mapped.sort(key=itemgetter(0))      # the shuffle: sort and group by key
reduce_side = []
for trader_id, group in groupby(mapped, key=itemgetter(0)):
    reduce_side += reduce_join(trader_id, [v for _, v in group])

# Map-side join: the small table goes to every mapper as a lookup
lookup = {t[0]: (t[1], t[2]) for t in traders}

def map_with_lookup(row):
    trader_id, cedis = row
    if trader_id in lookup:
        name, section = lookup[trader_id]
        yield section, name, cedis

map_side = [out for r in sales for out in map_with_lookup(r)]
print("map-side: no shuffle step at all")

for row in sorted(reduce_side):
    print(row)
print("same answer both ways:", sorted(reduce_side) == sorted(map_side))

# reduce-side, records through the shuffle: 9
# map-side: no shuffle step at all
# ('shea butter', 'Mariama', 120)
# ('yam', 'Abiba', 300)
# ('yam', 'Abiba', 450)
# ('yam', 'Kwesi', 600)
# same answer both ways: True
```

T5's GH₵ 80 sale and T4 drop out, because an inner join keeps only keys found on both sides. The reduce-side join moved all nine records through the shuffle; the map-side join had no shuffle. With millions of sales that matters, because the shuffle is often the slowest part of the job.

## Inverted index: from word to documents

Job 5 is searching complaint messages by word. An **inverted index** lists, for each word, the IDs of the messages that contain it. Building one for the whole web was one of the jobs Google wrote MapReduce for.

```text
map(message):
    for word in set(words(message.text)):
        emit(word, message.id)

reduce(word, message_ids):
    emit(word, sorted(message_ids))
```

If message 17 says "scale weighing short" and message 42 says "short of change", the index holds `short → [17, 42]`, so a search reads one line instead of every message.

## Iterative jobs: where MapReduce struggles

Job 6 is different. Grouping traders into five price bands with a method called k-means works in rounds:

1. guess five band centres;
2. put each trader in the band whose centre is nearest;
3. move each centre to the average of its band;
4. repeat steps 2 and 3 until the centres stop moving.

Each round is a fine MapReduce job: map assigns traders to bands, reduce averages each band. The problem is the loop. Each round is a separate job that reads its input from the distributed file system (HDFS, or S3 in the cloud) and writes its output back there (HDFS keeps three copies). Every job also waits tens of seconds while the cluster schedules its tasks.

So 20 rounds means reading the same data from disk 20 times, writing 20 results to replicated storage and waiting through 20 start-ups, for sums that take a fraction of that time.

## Spark: keep the data in memory

Apache Spark began at UC Berkeley in 2009 for exactly these jobs. It runs on the same kind of cluster as Hadoop and reads from HDFS or S3, but it changes three things.

### It is lazy

Spark's basic unit is the **RDD** (resilient distributed dataset): a collection split into pieces called partitions, spread over the cluster's machines. It has two kinds of operations. **Transformations** such as `filter`, `map`, `groupBy` and `join` describe a new dataset but don't compute anything yet. **Actions** such as `count`, `collect` or writing to a file ask for a result, and only then does Spark run anything. This is **lazy evaluation**.

Waiting lets Spark see the whole chain of steps as a graph (a **DAG**, directed acyclic graph: steps with arrows that never loop back). It runs steps that need no shuffle together in one pass, and never writes a half-way result to replicated storage, where a MapReduce chain writes one after every job.

```mermaid
flowchart LR
    subgraph MapReduce
        A1["Read"] --> B1["Job: filter"] --> D1[("Disk")] --> C1["Job: total per trader"] --> D2[("Disk")] --> E1["Job: top 5"]
    end
    subgraph Spark
        A2["Read"] --> B2["filter, total, top 5: one plan, run when you ask for the result"]
    end
```

### It keeps data in memory between steps

If you ask Spark to keep an RDD (`cache()`), its partitions stay in the machines' memory after first use. For k-means, Fuseini loads the trader data once, caches it, and each of the 20 rounds reads it from memory instead of from disk. If memory runs short, Spark can drop cached partitions and rebuild them when they're needed.

### It recovers by replaying the recipe

If a machine dies, its in-memory partitions are lost. Spark remembers how each RDD was made (its **lineage**: read this file, filter, group), so it reruns those steps for the lost partitions only. MapReduce instead reruns failed tasks from the copies on disk.

Spark still writes shuffle data to local disk, and if your data doesn't fit in the cluster's memory it spills to disk and slows down. For one pass over a huge dataset the gap is much smaller. Spark wins when the same data is used many times, and when you want answers in seconds.

## When you need neither

A year of Fuseini's sales comes to about 1.2 million lines, roughly 90 MB as a CSV file. That fits easily in a laptop's memory.

For data this size a cluster is the wrong tool: it takes minutes to start, and coordinating the machines costs more than the work. On one machine:

- PostgreSQL or SQLite answers Jobs 1 to 4 with one SQL query each;
- PostgreSQL's built-in full-text search covers Job 5;
- pandas with scikit-learn's k-means does Job 6 in seconds, all in memory.

A rough rule: if the data fits in one machine's memory with room to spare, use one machine. Splitting work adds overhead, and a small job has little to split (see the [Amdahl's law lesson](01-distributed-computing-and-amdahls-law.md)).

Reach for MapReduce or Spark when the data is too big for one machine to store or read in time. In the cloud you rarely build the cluster yourself. AWS has EMR (Hadoop and Spark clusters), Glue (Spark jobs with no cluster to manage) and Athena (SQL straight over files in S3).

## In the course

We met filtering, summarising, the reduce-side join and top-K, and the comparison with Spark, in the second half of the MapReduce lecture near the end of the semester, which then worked through possible jobs for each prosit. The third prosit asked us to build a smart-city system for Accra that collects and uses sensor readings.

- Group 1 ran their jobs on AWS EMR, on a cluster that terminates itself when the last step finishes. One of their jobs is a reduce-side join of traffic speeds and waste bin fill levels on the key (zone, hour), to pick good times for refuse trucks. It took 38.1 s on three Graviton machines (AWS's ARM servers), pushing 2,740,190 map output records (17,492,305 bytes) through the shuffle to produce 192 rows. [Group 1's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2's MapReduce engine (see the previous lesson) also has a Spark runner that takes the same mapper, combiner and reducer unchanged, running the combiner once per partition. On Spark, in local mode (one computer), their first job gave exactly the same 35,064 records as their engine. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 did their summarising inside the database instead: TimescaleDB (PostgreSQL for time-stamped readings) keeps hourly views per sensor with the average, minimum, maximum and count, refreshed every 30 minutes for the last 3 days. Raw readings are deleted after 90 days while the hourly rows are kept. [Group 3's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- Filtering needs no reducer. Summarising groups by a key and adds up. Top-N keeps a short list in each mapper and merges them in one reducer.
- A reduce-side join tags records by source and pairs them in the reducer; it works at any size but shuffles everything. A map-side (broadcast) join copies a small table to every mapper and needs no shuffle.
- Iterative jobs are slow in MapReduce because each round is a new job that rereads and rewrites disk storage.
- Spark keeps reused data in memory, plans whole chains of steps lazily as a DAG, and rebuilds lost data from its lineage.
- If the data fits on one machine, a database or pandas is cheaper and simpler than either.

**Definitions**

- **Reduce-side join**: a join where mappers tag records with their source and the reducer pairs them by key.
- **Map-side join (broadcast join)**: a join where a small table is copied to every mapper and joined there, with no reduce step.
- **Inverted index**: for each word, the list of documents that contain it.
- **Chaining**: running jobs one after another, each reading the last one's output.
- **RDD**: Spark's resilient distributed dataset, a collection split into partitions across machines that can be rebuilt if lost.
- **Lazy evaluation**: transformations are only recorded; nothing runs until an action asks for a result.
- **DAG**: directed acyclic graph, the plan of steps Spark builds before running them.
- **Lineage**: the record of how a dataset was made, used to rebuild lost partitions.

**Practice questions**

1. A district education office has 2 GB of exam results, one line per pupil, and a list of 300 schools with each school's town. It wants results joined with towns. Which join would you use, and why?

    ??? note "Answer"
        A map-side (broadcast) join. The 300-school list is tiny, so copy it to every mapper as a lookup table and add the town to each result as it passes. There is no reduce step, so none of the 2 GB has to go through the shuffle.

2. A team trains a model that needs 30 passes over the same 500 GB of data. In MapReduce each pass is a separate job. Why is that slow, and what would Spark change?

    ??? note "Answer"
        Each of the 30 jobs reads the 500 GB from distributed storage, writes its result back to replicated storage and waits for its own start-up, so most of the time goes on disk and scheduling. Spark can load the data once, cache it in the cluster's memory and run all 30 passes there.

3. A colleague wants to start an EMR cluster with Spark to find the average daily takings of 40 shops from a 150 MB CSV file. What do you tell them?

    ??? note "Answer"
        It isn't worth it. 150 MB fits easily in one machine's memory, so a pandas `groupby` or one SQL query in SQLite or PostgreSQL gives the answer in seconds. A cluster takes minutes to start and costs money while it runs.

## Further reading

- [Data-Intensive Text Processing with MapReduce](https://lintool.github.io/MapReduceAlgorithms/), a free book by Jimmy Lin and Chris Dyer with chapters on joins, inverted indexes and iterative graph jobs
- [MapReduce: Simplified Data Processing on Large Clusters](https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/), the original paper by Jeffrey Dean and Sanjay Ghemawat
- [Resilient Distributed Datasets](https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/zaharia), the paper behind Spark's RDDs and lineage
- [Spark RDD programming guide](https://spark.apache.org/docs/latest/rdd-programming-guide.html), on transformations, actions and caching
- [What is Amazon Athena?](https://docs.aws.amazon.com/athena/latest/ug/what-is.html), SQL over files in S3 with no cluster
