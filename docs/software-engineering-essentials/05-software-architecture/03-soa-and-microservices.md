---
title: "Services and microservices, with a streaming site as the example"
course: software-engineering-essentials
topic: software-architecture
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 15.md (19:51 to 25:28)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 16.md (00:42 to 10:53, 12:01 to 12:14)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 19.md (00:46, exam briefing)
  - School/Software Engineering Essentials/Architecture Styles.pdf (checking only)
  - martinfowler.com/articles/microservices.html (James Lewis and Martin Fowler, 25 March 2014)
  - martinfowler.com/bliki/MicroservicePremium.html and martinfowler.com/bliki/TolerantReader.html
  - github.com/Netflix/dgs docs/index.md and docs/federation.md (netflix.github.io/dgs)
  - github.com/Netflix/eureka README (lines 5 and 6)
  - github.com/Netflix/Hystrix README (status) and wiki Home.md (lines 17, 44 to 48)
  - netflixtechblog.com, Fault Tolerance in a High Volume, Distributed System (Ben Christensen, 29 Feb 2012), the 30 dependencies at 99.99% giving 99.7% and 2+ hours of downtime a month
  - github.com/ASU-MICS-2028/se-company-a-capstone decisions/2026-12-15-send-texts-through-the-shared-class-gateway.md (lines 14, 18, 19, 24, 28, 31)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/adr/001-modular-monolith.md (lines 7, 22)
---

# Services and microservices, with a streaming site as the example

## What you'll learn

What service-oriented architecture is, and how a contract lets many apps share one service. What makes microservices different, from James Lewis and Martin Fowler's list and what Netflix has published. Then the design costs of splitting, and when not to.

## Before you start

Read [Monoliths, modular monoliths and layered systems](02-monoliths-and-layers.md) first, since this lesson is about what happens when you split one. The Cloud Computing lesson [Microservices: when to split an app and where](../../cloud-computing/03-containers-and-microservices/03-microservices.md) covers the infrastructure side: containers, scaling one busy part, availability in a chain and where to cut. This lesson stays on the design side: what each service owns, and how services agree on what they send each other.

## Three apps, three customer lists

Etornam Klutse looks after the software for her family's three businesses in Nkonya: a guest house, a chop bar that takes takeaway orders, and a bicycle hire stand for visitors. Each has its own small app, written by a different person, with its own list of customers.

A guest who sleeps, eats and cycles with them is three customers, with three spellings of her name. When she changes her phone number at the guest house desk, the chop bar still texts her receipts to the old one. Each app writes receipts its own way, and a fix to one never reaches the others.

Etornam wants to pull the shared parts out. Then she wonders whether to go further, the way the big streaming sites split everything into small services. Where does pulling out a shared job stop being sensible?

## Service-oriented architecture: share the job, agree the contract

In **service-oriented architecture** (SOA), a job that several apps need is pulled out into one **service**: a program that runs on its own and does that job for anyone who asks over the network. Etornam has two shared jobs, knowing who a customer is and writing receipts, so she makes a customer service and a receipts service for the three apps to call.

```mermaid
flowchart LR
    G["Guest house app"] --> C["Customer service"]
    B["Chop bar app"] --> C
    H["Bicycle hire app"] --> C
    G --> R["Receipts service"]
    B --> R
    H --> R
    C --> CD[("Customers")]
    R --> RD[("Receipts")]
```

Now the guest has one record. Change her number once and all three businesses see it.

They talk through an **API** (application programming interface: the requests a program accepts and the answers it gives back). What makes this SOA is the **contract**: the written agreement between a service and the apps that call it. It says:

- where to send a request, and what it must contain;
- what comes back, field by field;
- what each error means, and what the caller should do about it;
- any limits, such as how many requests a day.

As long as the receipts service keeps its side of the contract, Etornam can rewrite its insides on a Sunday and no app notices. A [facade](../04-design-patterns/02-structural-patterns.md) makes the same promise inside one program.

Early SOA contracts were heavy. Many used SOAP, which wraps every message in XML (a tagged text format), and many firms put an **enterprise service bus** (a central program that routes and checks every message) in the middle. Later services moved to REST: plain web requests (GET to read, POST to create), usually carrying JSON, a lighter text format. Contracts got cheaper to write, but you still need one.

## Keeping a contract when a service changes

The hard part comes later, when the service needs to change. Say Etornam adds a `paid_by` field to every receipt, to see who paid with mobile money. Nothing old was removed or renamed, so it should break nothing. Whether it does depends on how each app reads the answer.

```python
import json

# What the receipts service sent last month
old = '{"receipt_no": 2071, "customer_id": 318, "total_ghs": 85.0}'
# What it sends after adding a field this month
new = '{"receipt_no": 2072, "customer_id": 318, "total_ghs": 40.0, "paid_by": "momo"}'

EXPECTED = {"receipt_no", "customer_id", "total_ghs"}


def strict_reader(text):
    data = json.loads(text)
    if set(data) != EXPECTED:
        raise ValueError(f"unexpected fields: {sorted(set(data) - EXPECTED)}")
    return f"Receipt {data['receipt_no']}: GHS {data['total_ghs']:.2f}"


def tolerant_reader(text):
    data = json.loads(text)
    # take only the fields this app needs, ignore the rest
    return f"Receipt {data['receipt_no']}: GHS {data['total_ghs']:.2f}"


for reader in (strict_reader, tolerant_reader):
    for text in (old, new):
        try:
            print(reader.__name__, "->", reader(text))
        except ValueError as e:
            print(reader.__name__, "-> broke:", e)

# strict_reader -> Receipt 2071: GHS 85.00
# strict_reader -> broke: unexpected fields: ['paid_by']
# tolerant_reader -> Receipt 2071: GHS 85.00
# tolerant_reader -> Receipt 2072: GHS 40.00
```

The strict app wants exactly the fields it knows, so one new field stops it printing receipts. The tolerant app takes what it needs and ignores the rest. Martin Fowler calls this second style a **Tolerant Reader**, and Lewis and Fowler's article counts it among the lessons from joining up services in large organisations. It lets a service grow without every caller changing on the same day.

Additions are the easy case. To remove or rename a field, Etornam runs a second version of the contract (say `/v2/receipts`) next to the first, moves the apps over one at a time, and switches the old one off when nobody calls it.

## Microservices: SOA cut small, each part owning its data

SOA usually shares jobs across many apps in an organisation. **Microservices** take the idea inside one application. James Lewis and Martin Fowler's 2014 article calls it "an approach to developing a single application as a suite of small services, each running in its own process" (a process is a running program), talking through light means such as plain web requests.

The article lists nine characteristics, from "Componentization via services" to "Evolutionary design"; the Cloud lesson covers the infrastructure ones, and two change how you design.

The article sets "smart endpoints and dumb pipes" against older SOA. It warns about "the tendency to hide complexity away in ESB's". As we read it, rules piled up in the bus, away from the teams that owned each service, and microservices put them back in the services.

Decentralised data is the hardest row to live with. Microservices prefer "letting each service manage its own database". Etornam's services already work this way: the receipts service stores a `customer_id`, never a copy of the customer table.

## The streaming site: who owns which part of a show

Netflix is the usual example for microservices, so here is what Netflix itself has published. It maintains an open-source framework called DGS (Domain Graph Service), and its documentation says: "At Netflix we build our GraphQL architecture on the DGS framework." **GraphQL** is a way of asking an API for exactly the fields you want, from a published list of types and fields called a **schema**. The schema is the contract.

The documentation's example app splits one streaming idea, a show, across two services:

- the Shows DGS "defines and owns the `Show` type", with the fields `id`, `title` and `releaseYear`, and marks `id` as the key;
- the Reviews DGS "adds a `reviews` field to the `Show` type", listing only `id` and the field it adds.

A **federated gateway** (one front door that knows which service owns which fields) sits in front of both. Asked for every show's title and reviews, it gets the shows, with `id` and `title`, from the Shows service, then hands those ids to the Reviews service. Federation "makes sure the fields provided by all DGSs are combined into a single type". (The example's gateway is built with Apollo's federation libraries, from another company.)

```mermaid
sequenceDiagram
    participant App as Viewer's app
    participant GW as Federated gateway
    participant S as Shows service
    participant R as Reviews service
    App->>GW: 1. every show's title and reviews
    GW->>S: 2. shows with id and title
    S-->>GW: 3. shows, each with its id
    GW->>R: 4. reviews for these show ids
    R-->>GW: 5. star ratings, per id
    GW-->>App: 6. one answer, shows with reviews
```

Our reading of the example: the reviews side never writes to the shows data, and the shows side doesn't need to know reviews exist. Each holds what it owns and links to the other by one agreed key. This is the framework's teaching example, not a map of Netflix's real services, but it shows the ownership rule the framework is built for.

Netflix's open-source projects also show what splitting costs. Its Eureka project, a **service registry**, keeps a list where each running copy of a service records its address, so others can find it and move to another copy when one dies. The README says "It plays a critical role in Netflix mid-tier infra" (mid-tier: roughly, the services between the front door that apps call and the data). One program calling its own functions never needs a registry.

Netflix also built Hystrix, a library that stops one slow service dragging down the ones that call it. Its wiki says "tens of billions of thread-isolated" calls (each run on its own small pool of workers, so a slow one can't tie up the rest) went through it every day at Netflix, and gives the reason: an app that depends on 30 services, each up 99.99% of the time, is up only 99.7%, or "2+ hours downtime/month". Netflix's tech blog gave the same sum in 2012, in [the post that set out the approach](https://netflixtechblog.com/fault-tolerance-in-a-high-volume-distributed-system-91ab4faae74a). Hystrix is now in maintenance mode. The Cloud course explains [that sum](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md#parts-in-a-row-multiply) and [the fix, a circuit breaker](../../cloud-computing/02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md#when-the-failure-is-someone-elses-service).

## What splitting costs you on the design side

Calls cost more. Inside one program, fetching a customer and then her last five receipts is six cheap function calls. Across a network it's six round trips, each of which can be slow or fail. So you design fewer, bigger requests ("this customer, with her last five receipts"), and decide for every call what happens when no answer comes.

You lose joins across services. "Every customer who spent over GHS 500 last month" is one query on one database. With customers and receipts in different services, someone has to fetch from both and match them, or keep a copy built for reports.

You lose shared transactions. As Lewis and Fowler put it, "Distributed transactions are notoriously difficult to implement", so each service saves its own part and a later step corrects the other side if one fails. The [event-driven lesson](04-event-driven-serverless-and-hexagonal.md) and the [queues lesson](06-queues-storage-and-concurrency.md) show the tools, including what to do when two services change the same thing at once.

## When not to split

Martin Fowler has a name for everything in the last section: the **microservice premium**, the extra cost and risk that microservices add to a project on their own account. His main advice: "don't even consider microservices unless you have a system that's too complex to manage as a monolith."

Signs that a system should stay in one piece:

- the team is small enough to talk in one room, and one deploy a day is plenty;
- you can't yet say where the lines between parts belong, because the product is still changing shape;
- nothing needs to scale or be released on its own;
- nobody on the team wants to be woken up when one of ten services stops answering.

Etornam's three apps already exist and really do share the guest's data, so her two shared services earn their place. Splitting the chop bar app into orders, menu and kitchen services would earn nothing: the premium, on an app one person maintains.

If you're unsure, build a [modular monolith](02-monoliths-and-layers.md#the-modular-monolith) and split along its walls later.

## In the course

Lecture 15 taught SOA as contracts coordinating the enterprise through a central coordinator, with heavy SOAP giving way to lighter REST (19:51 to 23:21), and microservices as the practical form SOA took in the 2010s, deployed on their own and aligned to business capabilities (23:43 to 25:28). Lecture 16 walked through a Netflix-style diagram (00:42 to 10:53) and gave each microservice its own database (12:01). This lesson takes its Netflix facts from Netflix's own documentation instead. Lecture 19 said the exam would be mostly architecture (00:46).

In the final project, each company made one decision that fits this lesson:

- Company A built Twɛn, a virtual queue for outpatient departments that keeps working offline. To text patients, they dropped their own SMS provider key and moved to a gateway shared by the class and hosted by another group: an SOA-style shared service. Their decision record spells out the contract: it "posts `{"to", "message"}` to `/api/apps/<app_id>/sms` with the header `X-App-Secret`", and "The worker is unchanged: it still calls `sms.send()` and nothing else." It also lists what the contract doesn't promise: "At most 50 texts a day for the app, Ghana numbers only", and no delivery reports, since "the gateway offers none". [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare, service reminders and checked mechanics for drivers in Accra. With six students, six weeks and a first version of five screens, their first design record turned down microservices (one service per module): "independent deploys and scaling we don't need, at the cost of service discovery, distributed debugging and several pipelines. Too much operational load for the team and timeline." (A pipeline here is the automatic steps that test and release each service's code.) [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- SOA pulls a job several apps need into one service, which every caller uses through a contract.
- A contract says what to send, what comes back, what each error means and any limits. Add fields rather than change them; run a new version beside the old one when you must break it.
- Callers should read only the fields they need (Tolerant Reader), so a service can grow without breaking them.
- Microservices apply the idea inside one application: small services around business jobs, simple pipes, each owning its own data, which others ask for or link to by key.
- Splitting costs you cheap calls, joins, shared transactions and simple operations. Pay that only when a part really needs to scale, release or fail on its own.

**Definitions**

- **Service-oriented architecture (SOA)**: a design where jobs shared by several apps run as services, called over the network through agreed contracts.
- **Contract**: the written agreement between a service and its callers about requests, answers, errors and limits.
- **Tolerant Reader**: reading only the parts of an answer you need and ignoring the rest, so new fields don't break you.
- **Microservices**: one application built as small services, each deployed on its own, built around a business job and owning its data.
- **Federated gateway**: a front door that knows which service owns which fields and combines their answers.
- **Service registry**: a list where running copies of services record their addresses so others can find them.
- **Microservice premium**: the extra cost and risk that splitting into microservices adds to a project.

**Practice questions**

1. Etornam's receipts service has returned `total_ghs` for a year. She wants a whole-number `total_pesewas` instead, and to drop `total_ghs`, which all three apps read. How should she make the change?

    ??? note "Answer"
        Dropping a field breaks the contract, so not in one step. Add `total_pesewas` beside `total_ghs` (tolerant readers ignore it), move each app over, and remove `total_ghs` once nothing reads it. A `/v2/receipts` run beside the old version works too.

2. A school fees app is split into a pupils service and a payments service. To print a statement, payments reads pupils' names straight from the pupils service's tables. What's wrong, and what should it do instead?

    ??? note "Answer"
        The pupils service's tables aren't part of its contract, so its team can change them at any time, and statements break when they do. Payments should keep only a pupil id and ask for names through the pupils service's API, which is the part it promises to keep stable.

3. The Reviews service in the DGS example needs each show's title for a review card. It could keep its own copy of every title, read the Shows service's tables, or ask the Shows side for titles by id. Which would you choose, and why?

    ??? note "Answer"
        Ask by id, through the gateway or the Shows service's API. Titles are owned by the Shows service and are part of its schema, its contract, so they stay correct and stable. Reading the Shows tables ties Reviews to storage that isn't in the contract and can change without warning. A copy is only worth keeping if the card must still show when the Shows service is down, and then something has to keep the copy up to date when a title changes.

## Further reading

- [Microservices](https://martinfowler.com/articles/microservices.html), James Lewis and Martin Fowler's 2014 article with the nine characteristics
- [Microservice Premium](https://martinfowler.com/bliki/MicroservicePremium.html), Martin Fowler on when microservices are worth their cost
- [Tolerant Reader](https://martinfowler.com/bliki/TolerantReader.html), Martin Fowler on reading only what you need from a service
- [DGS federation](https://netflix.github.io/dgs/federation/), Netflix's documentation for the Shows and Reviews example
- [Hystrix wiki](https://github.com/Netflix/Hystrix/wiki), Netflix's page on why one slow service can take down the rest
- [Fault tolerance in a high volume, distributed system](https://netflixtechblog.com/fault-tolerance-in-a-high-volume-distributed-system-91ab4faae74a), the Netflix tech blog post (2012) that set out the approach behind Hystrix and the 30-service sum
