---
title: "Applied data programming: pipelines and big data, a short map"
course: software-engineering-essentials
topic: testing-data-and-ethics
order: 3
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - School/Software Engineering Essentials course outline (Applied Data Programming as a course topic; weeks 12 and 13, Nov 24 to Dec 05, set for it, with the reading Belcastro et al. 2022)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 13.md (01:26 the course would end with applied data programming (data pipelines, data models, analytics, APIs); 10:46 data-driven analytics among the intelligent approaches for the final project)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 16.md (04:03 to 04:48 a streaming site's flow reaches a streaming pipeline built on Kafka)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 14.md, part b (28:40 to 31:45 NoSQL for fast writes, batched into a relational database at day's end)
  - "Belcastro, Cantini, Marozzo, Orsino, Talia and Trunfio, Programming big data analysis: principles and solutions, Journal of Big Data 9, 4 (2022), doi.org/10.1186/s40537-021-00555-2, CC BY 4.0 (abstract checked via Crossref)"
  - https://sre.google/sre-book/data-processing-pipelines/
---

# Applied data programming: pipelines and big data, a short map

## What it is

Tiwaa Darkwa keeps the records for a group of poultry farms in Dormaa. Each evening every farm's attendant sends her the day's crates of eggs and the birds that died. She wants a weekly report for the feed supplier, and to know the same day if a farm starts losing birds. Applied data programming is writing the software that carries numbers like hers to where someone can use them.

### A pipeline: ingest, clean, store, serve

A **data pipeline** is a chain of steps, each taking the output of the one before. Most have four stages.

```mermaid
flowchart LR
    A["Attendants' phones<br/>(daily counts)"] --> I["Ingest<br/>(collect and record)"]
    I --> C["Clean<br/>(fix or flag bad rows)"]
    C --> S["Store<br/>(database)"]
    S --> R["Serve<br/>(report, alert, API)"]
```

- Ingest means collecting the data (from phones, sensors or another system) and saving it first, so nothing is lost if a later step fails.
- Clean means finding the rows that are wrong. One attendant types 400 crates instead of 40; another sends the same day twice; a third farm sends nothing on Sunday. Cleaning fixes, drops or flags them.
- Store means putting the clean data where it can be read back quickly.
- Serve means getting it to whoever needs it: a report, an alert, a chart, or another program.

### Batch or streaming

A **batch** job runs on a schedule over everything that arrived since the last run. Tiwaa's weekly report is a batch job: on Sunday night, add up each farm's week and send the totals.

**Streaming** handles each record as it comes in. The alert needs a check that runs on each farm's message as it arrives: streaming, or close to it. If Farm 3 reports 30 deaths when it usually reports 2, she wants to know that evening, not on Sunday. It is harder to run: the program never finishes, and records arrive late or twice.

### Data models

A **data model** is a decision about what one record is and how records relate. Tiwaa could store one row per farm per week, but then she can't see which day the deaths started. One row per farm per day, with the farm's name kept once in a separate farms table, answers both of her questions. Model the data around the questions people will ask, and keep the detail: you can add days up later, but you can't split a weekly total back into days.

### Analytics

**Analytics** is turning stored data into answers. Some of it is plain counting: crates per farm per day, compared with last month. Some of it is spotting the odd one out, like the death alert. When the questions get harder ("how many crates will Farm 3 give in March?"), analytics turns into machine learning, covered in Cloud Computing's [MLOps](../../cloud-computing/11-iot-edge-and-ml/03-mlops.md) lesson.

### APIs for data

An **API** (application programming interface) is a fixed way for one program to ask another for something. If the feed supplier wants to plan deliveries from Tiwaa's numbers, a small web API that returns each farm's weekly totals is safer than handing over the database: she decides what they see, and can change her tables without breaking their program.

### When the data gets big

Tiwaa's records would fit on a phone for years. Big data means data too large or too fast for one machine, so the work is split across many. Cloud Computing covers this: [distributed computing and Amdahl's law](../../cloud-computing/10-big-data/01-distributed-computing-and-amdahls-law.md), [how MapReduce works](../../cloud-computing/10-big-data/02-how-mapreduce-works.md), and [MapReduce patterns and Spark](../../cloud-computing/10-big-data/03-mapreduce-patterns-and-spark.md). For a streaming pipeline from sensors to a dashboard, see [IoT data pipelines and MQTT](../../cloud-computing/11-iot-edge-and-ml/01-iot-pipelines-and-mqtt.md).

Where each kind of data should live (SQL, NoSQL, object storage) is in [queues, where data lives, and two things happening at once](../05-software-architecture/06-queues-storage-and-concurrency.md). Brokers and event logs (stores that keep every event in order so a new reader can replay them, such as Kafka), which streaming pipelines are often built on, are in [event-driven, serverless and hexagonal designs](../05-software-architecture/04-event-driven-serverless-and-hexagonal.md).

## In the course

This session was promised and never held. In the final project lecture, the lecturer said the course would wrap up with applied data programming: data pipelines, data models, analytics and APIs (Lecture 13, 01:26). The course outline set weeks 12 and 13 aside for it, with Prosits 10 and 11, but no lecture on it ran, and only Prosits 1 and 2 were ever set. None of the quizzes on record asked about it. The exam briefing asked for an architecture design and a calculation, and the final interview drew calculations, architecture questions and pattern riddles; data programming didn't come up in either.

A few pieces appeared inside other sessions. In the streaming site walkthrough, the lecturer pointed to a streaming pipeline built on Kafka, the event log above (Lecture 16, 04:03; see [05-03](../05-software-architecture/03-soa-and-microservices.md)). In the messaging app design he suggested NoSQL by day (a database without fixed tables, quick to write to), batched into a relational database (one with fixed tables that point at each other) each evening (Lecture 14, part b, 28:40 to 31:45; see [05-06](../05-software-architecture/06-queues-storage-and-concurrency.md)). The final project also listed data-driven analytics among the intelligent approaches a team could use (Lecture 13, 10:46).

## Further reading

- [Programming big data analysis: principles and solutions](https://doi.org/10.1186/s40537-021-00555-2) by Belcastro, Cantini, Marozzo, Orsino, Talia and Trunfio (Journal of Big Data, 2022), the reading set on the course outline. It is open access and covers the analysis end, comparing the main ways of programming analysis across many machines (MapReduce; workflows, which chain tasks one after another; message passing, where machines send each other data directly; query languages that look like SQL; and others), with examples in the main tools (Hadoop, Spark and Storm; the Cloud lessons cover Hadoop and Spark).
- [Data processing pipelines](https://sre.google/sre-book/data-processing-pipelines/), a chapter of Google's free Site Reliability Engineering book, on pipelines that run on a schedule or never stop, what goes wrong when many share the same machines, and the design Google moved to instead.
