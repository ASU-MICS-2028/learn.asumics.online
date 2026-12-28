---
title: "Block, object and file storage; SQL or NoSQL"
course: cloud-computing
topic: storage-and-data
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 6.md (44:02 to 47:50 storage types; 84:16 to 84:31 fixed schema suits relational)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 5.md (89:38 to 90:23, preview of this topic)
  - School/Cloud Computing/lectures/week04_lecture.pptx (slides 4 to 9)
  - School/Cloud Computing/Complete/prosit 1/week04_lab_Students.docx (Lab 4 Parts A to C)
  - School/Cloud Computing/final exam/index.html (storage, databases and offline-first)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/adr/0008-photos-compressed-direct-to-s3.md, deploy/terraform/storage.tf)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (docs/AWS_DEPLOYMENT.md Step 1, backend/database.py)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (decisions/7-broker-and-tsdb.md, changes/29-aws-terraform-stack.md)
  - docs.aws.amazon.com/AmazonS3/latest/userguide/DataDurability.html
  - docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes.html
---

# Block, object and file storage; SQL or NoSQL

## What you'll learn

The three kinds of cloud storage (block, object and file), what each is good at, and why a photo and the record that describes it usually live in different places. Then how to choose between a SQL and a NoSQL database, and what a managed database does for you.

## Before you start

It helps to know what IaaS and PaaS mean, from [Service and deployment models](../01-cloud-foundations/02-service-and-deployment-models.md). The ACID and BASE ideas mentioned here are explained in [The CAP theorem, replication and consistency](../02-scale-and-failure/03-cap-theorem-and-replication.md).

## A photo of a sorghum leaf

A field agent near Bolgatanga visits Mr Ayamga, a sorghum farmer. She registers him in the app and takes a photo of a leaf with brown spots, so an expert in Accra can look at it later.

The first version of the app runs on one cloud server and saves the photo in a folder on that server's disk. It works for a month. Then the team adds a second server, and half the photos "disappear", because each one lives on whichever server received it. Later the first server is replaced during an update, and its photos go with it.

Where should the photo live, and what kind of database should hold Mr Ayamga's details?

## Three ways to store bytes

Cloud providers sell storage in three shapes.

### Block storage: a disk for one server

**Block storage** is a virtual hard disk, split into fixed-size blocks, that your server's operating system treats like a drive plugged into it. On AWS this is Elastic Block Store (EBS). Most cloud servers boot from one. It also suits anything that makes many small, fast reads and writes, such as the disk a database keeps its data files on.

A block volume (not the same as a Docker volume) normally belongs to one server at a time, like a notebook only one person writes in. By default an EBS volume also sits in a single availability zone (one or more separate data centres in a region, with their own power and network). That's why the photos "disappeared": the other server couldn't see the first server's disk.

### Object storage: a parcel office with tickets

**Object storage** keeps whole files, called objects, in a container called a **bucket**. Each object has a key (its name, like `photos/UE-0001/leaf-1.jpg`), its bytes and some metadata (facts about it, such as its type). You reach it with requests over HTTP, the way a browser fetches a web page: "put this object under this key", "give me the object with this key".

Think of a parcel office at a lorry station. You hand in a parcel and get a ticket. The ticket number tells the counter which parcel; the office still checks you may collect it.

On AWS this is Amazon S3. Any number of servers can read the same bucket, so the second server in the story would see every photo. AWS says standard S3 storage keeps each object on several devices across at least three availability zones, and is designed for "eleven nines" of durability: 99 per cent followed by nine more 9s after the decimal point. You pay for the gigabytes you keep and the requests you make.

So the leaf photos belong here, and so do the nightly backup files a team makes with `pg_dump` (PostgreSQL's tool for copying a whole database into one file).

### File storage: a shared folder

**File storage** is a shared folder that many servers mount at once, like a shared drive on an office network, where any server can open a file, change a few lines and save it. On AWS this is Elastic File System (EFS). It costs more per gigabyte than object storage, so use it only when several servers must edit one folder, or an older app can only read and write files in a folder and can't be changed to talk to a bucket.

| | Block | Object | File |
|---|---|---|---|
| What you get | A disk | A bucket of whole files, each with a key | A shared folder |
| How you reach it | Through the server's OS | HTTP requests | Mounted as a folder |
| Who can use it at once | Usually one server | Any number of servers and phones | Many servers |
| Change part of a file? | Yes | No, replace the object | Yes |
| AWS example | EBS | S3 | EFS |

## Photos in the bucket, the key in the database

So Mr Ayamga's details go in a database, the photo goes in a bucket, and the visit's database row keeps only the photo's key.

Don't make the bucket public to make uploads easy; that's how a lot of private data ends up on the internet. Keep it private and use a **presigned URL**, a web address the API creates that allows one action on one object (upload it, or download it) and stops working after a time you choose, say 15 minutes. The phone never sees the cloud credentials.

```mermaid
sequenceDiagram
    participant P as Agent's phone
    participant A as API
    participant B as Private bucket
    participant D as Database
    P->>A: I want to upload a leaf photo
    A->>P: presigned URL for photos/UE-0001/leaf-1.jpg (15 minutes)
    P->>B: upload the photo to that URL
    P->>A: done, save the visit
    A->>D: visit row with photo_key
```

The API only hands out a presigned URL and saves a short line of text, so a small server can serve many agents.

## SQL or NoSQL

Databases come in two broad families.

A **relational database**, also called a SQL database after the language you query it with, keeps data in tables with fixed columns and refuses any row that breaks the table's rules (its **schema**). It can **join** tables (combine rows from two tables that point at each other), and it gives you transactions: a group of changes that happens completely or not at all, so a mobile money transfer can't take the money from one wallet and stop before adding it to the other. PostgreSQL and MySQL are examples.

A **NoSQL database** is any database that doesn't use fixed tables. A key-value store such as Redis keeps a value under a key and hands it back, very fast, when you ask for that key. A document store keeps each record as a bundle of fields, like a JSON file. NoSQL databases spread easily across many machines, but you design them around the questions you already know you'll ask, and many settle for eventual consistency (copies of the data may disagree for a short while before they catch up).

### The wrong way to choose

A team says: "NoSQL scales better, and we might have millions of users," and they choose a key-value store such as DynamoDB, with one value per farmer. The app launches with 20,000 farmers, which one small PostgreSQL server would hold easily. Six months later the district office asks which Upper East farmers had a sorghum visit in December, and the team finds there's no easy way to ask.

### Seeing the difference

Here are three farmers and their visits stored both ways: in SQLite (a small SQL database that comes with Python), then the way a key-value store would hold them, one value per farmer code.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE farmers (id INTEGER PRIMARY KEY, code TEXT UNIQUE NOT NULL,
                      name TEXT NOT NULL, region TEXT NOT NULL);
CREATE TABLE visits (id INTEGER PRIMARY KEY, farmer_id INTEGER NOT NULL REFERENCES farmers(id),
                     day TEXT NOT NULL, crop TEXT NOT NULL);
""")
db.executemany("INSERT INTO farmers (code, name, region) VALUES (?, ?, ?)", [
    ("UE-0001", "Mr Ayamga", "Upper East"),
    ("UE-0002", "Madam Atule", "Upper East"),
    ("AS-0001", "Mr Boateng", "Ashanti"),
])
db.executemany("INSERT INTO visits (farmer_id, day, crop) VALUES (?, ?, ?)", [
    (1, "2026-12-03", "sorghum"), (1, "2026-12-17", "sorghum"),
    (2, "2026-11-20", "millet"), (3, "2026-12-05", "cocoa"),
])

# Which Upper East farmers had a sorghum visit in December?
rows = db.execute("""
    SELECT DISTINCT f.name FROM farmers f JOIN visits v ON v.farmer_id = f.id
    WHERE f.region = 'Upper East' AND v.crop = 'sorghum' AND v.day LIKE '2026-12-%'
""").fetchall()
print("SQL answer:", [r[0] for r in rows])

# The schema refuses a second farmer with the same code.
try:
    db.execute("INSERT INTO farmers (code, name, region) VALUES ('UE-0001', 'Someone else', 'Upper East')")
except sqlite3.IntegrityError as e:
    print("refused:", e)

# The same data in a key-value store: one value per farmer code.
store = {
    "UE-0001": {"name": "Mr Ayamga", "region": "Upper East",
                "visits": [("2026-12-03", "sorghum"), ("2026-12-17", "sorghum")]},
    "UE-0002": {"name": "Madam Atule", "region": "Upper East", "visits": [("2026-11-20", "millet")]},
    "AS-0001": {"name": "Mr Boateng", "region": "Ashanti", "visits": [("2026-12-05", "cocoa")]},
}
print("one farmer's page:", len(store["UE-0001"]["visits"]), "visits, one lookup")

# The cross-farmer question means opening every value yourself.
answer = [v["name"] for v in store.values() if v["region"] == "Upper East"
          and any(crop == "sorghum" and day.startswith("2026-12") for day, crop in v["visits"])]
print("key-value answer:", answer, "after reading", len(store), "values")

# SQL answer: ['Mr Ayamga']
# refused: UNIQUE constraint failed: farmers.code
# one farmer's page: 2 visits, one lookup
# key-value answer: ['Mr Ayamga'] after reading 3 values
```

Real key-value stores let you add indexes, but only for questions you plan ahead.

### When each one fits

Relational fits when the data has a clear shape, records point at each other, you'll want reports across them, and a half-finished change would hurt. That's most business apps.

NoSQL fits when you always fetch data by one key at very high volume, such as logged-in sessions for millions of users or the latest reading from each of 50,000 meters. Phones can also keep a small NoSQL-style store for working offline; that's in the [next lesson](02-offline-first-and-sync.md).

One habit helps any relational design: store each fact once. Say every visit row also carries the extension officer's name and phone number. When an officer changes number, every one of their visit rows must change, and one missed row leaves the data saying two things. Putting officers in their own table and having each visit point to it with an `officer_id` is called **normalisation**.

## Managed or run it yourself

You can run PostgreSQL yourself on a virtual machine with its files on a block volume, and do the patching and backups yourself. Or you can use a **managed database** such as Amazon RDS or Google Cloud SQL: the provider patches the software, takes backups and can keep a [standby copy in a second zone](../02-scale-and-failure/03-cap-theorem-and-replication.md), while you still design the tables and decide who may connect. It costs a little more, and you only get the extensions (add-ons) the provider offers.

## In the course

We learnt this in week 4, from the slides and a lab session where the lecturer went through the three storage types and pointed teams to a relational database for farmer profiles, whose schema is fairly fixed. Lab 4 asked each team to create a managed PostgreSQL database and a private bucket, move its farmer service off in-memory storage, and prove it by restarting the container and fetching the same farmer again.

The three prosits were a platform for smallholder farmers, a telehealth system for rural health workers and a smart-city system for Accra.

- Group 1's farmer app sends crop photos straight to a private S3 bucket. Phone photos are 3 to 5 MB and farmers pay for data, so the phone compresses each one to about 150 KB first, then uploads it with a presigned URL so it never passes through the API's small server (1 GiB of memory). They put the saving at roughly 95% less data per photo. [Group 1's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's work on the farmer platform isn't public. Their telehealth app was first written for SQLite on one laptop; for the cloud they moved it to PostgreSQL on Amazon RDS, because every server needs to share one database. The same code still uses SQLite on a laptop when no database address is set, and their 36 backend tests pass on both. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3's smart-city system uses TimescaleDB, which is PostgreSQL with extra features for readings stamped with a time, so one database holds both the sensor readings and ordinary tables such as alerts. RDS doesn't offer the TimescaleDB extension, so they run it on a virtual machine and handle its backups themselves, including daily snapshots of its EBS volume. [Group 3's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- Block storage is one server's disk, object storage is a bucket of whole files reached over HTTP, and file storage is a folder many servers share.
- Keep big files in a private bucket and their keys in the database, and let phones upload with presigned URLs.
- A SQL database can answer a question nobody planned for, like the district office's sorghum query, with one join. A key-value store answers its planned lookup fast but has to be read in full for anything else.
- Choose by the shape of the data and the questions you'll ask, not by how big you hope to get, and store each fact once (normalisation).
- A managed database takes over installing, patching and backups; you keep the design and the access rules.

**Definitions**

- **Block storage**: a virtual disk, split into fixed-size blocks, that a server uses like a plugged-in drive.
- **Object storage**: storage that keeps whole files as objects, each with a key and metadata, reached over HTTP.
- **File storage**: a shared folder that many servers can mount and edit at once.
- **Presigned URL**: a web address that allows one action on one object and expires after a set time.
- **Relational database**: a database of tables with fixed columns, queried with SQL.
- **Join**: combining rows from two tables that point at each other.
- **NoSQL database**: a database that doesn't use fixed tables, such as a key-value or document store.
- **Normalisation**: splitting repeated details into their own table so each fact is stored once.
- **Managed database**: a database service where the provider installs, patches and backs up the software.

**Practice questions**

1. A clinic app runs on two servers behind a load balancer (a service that shares incoming requests between them). Nurses upload scanned referral letters, and the app saves each one in an `uploads/` folder on the server's disk. Some letters can't be opened later. Why, and what would you change?

    ??? note "Answer"
        Each letter sits on the disk of whichever server got the upload, so the other server can't find it, and it's lost if that server is replaced. Store the letters in a private bucket, keep each key in the referral's database row, and use presigned URLs to upload and view them.

2. A mobile money start-up records, for each of 3 million phones, when the app was last opened and on which screen. It reads and writes this by phone number thousands of times a second and never joins it to anything. SQL or NoSQL for this data? Would you choose the same for account balances?

    ??? note "Answer"
        NoSQL, such as a key-value store: every read and write is by one key, at high volume, with no joins. Balances need transactions that happen fully or not at all, enforced rules and reports across accounts, so a relational database fits them better.

3. A farmer app stores the extension officer's name and phone number on every visit row. An officer with 40 visits changes her number, and a week later some of her visits still show the old one. What went wrong, and what is the fix called?

    ??? note "Answer"
        The same fact was stored 40 times and not every copy was updated. The fix is normalisation: keep officer details once in an `officers` table and have each visit row point to it with an `officer_id`,.

## Further reading

- [The difference between block, file and object storage](https://aws.amazon.com/compare/the-difference-between-block-file-object-storage/), AWS's free comparison
- [What is object storage?](https://cloud.google.com/learn/what-is-object-storage), Google Cloud's plain introduction
- [Sharing objects with presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html), AWS's guide for S3
- [What is NoSQL?](https://aws.amazon.com/nosql/), AWS's overview of key-value, document and other NoSQL databases
- [The PostgreSQL tutorial](https://www.postgresql.org/docs/current/tutorial.html), a free first walk through tables, queries and joins
