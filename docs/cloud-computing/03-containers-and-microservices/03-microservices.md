---
title: "Microservices: when to split an app and where"
course: cloud-computing
topic: containers-and-microservices
order: 3
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 4.md (47:20 to 58:10)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 1.md (13:04)
  - School/Cloud Computing/lectures/week03_lecture.pptx (slides 12 to 14)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/phase-1-overview.md section 10, docs/adr/0020-backend-service-structure.md)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (README sections 3 and 7, docker-compose.yml)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-2 (docs/decisions.md D-035)
  - martinfowler.com/articles/microservices.html and martinfowler.com/bliki/MonolithFirst.html
---

# Microservices: when to split an app and where

## What you'll learn

What a monolith and a microservice are, what you gain by splitting one app into several services, and what it costs you. Then how to decide where to cut, and why most small teams in our class chose not to cut at all, yet.

## Before you start

Read [Virtual machines, containers and Docker](01-virtual-machines-and-containers.md) first, since each service usually ships as its own container. It also helps to know [scaling out](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) and [why parts in a row multiply their availability](../02-scale-and-failure/02-availability-and-disaster-recovery.md).

## Planting season

Picture a farmer app with one backend. Extension officers use it to register farmers and their farms. Farmers with basic phones dial a USSD code (the short `*123#` menus that work on any phone, with no data) to get market prices and advice, and they pay for seed with mobile money.

For most of the year the app is quiet. Then farmers have planted, and thousands try to register in the same few weeks. You add servers, but each one runs the whole app.

In the middle of that rush, someone fixes a spelling mistake in the maize advice and ships it, along with a typo in a settings file. The backend won't start. Registration, prices and payments all go down, in the busiest week of the year, because there was only one thing to deploy.

Would this be better as several small apps instead of one big one? And if so, where exactly do you draw the lines?

## One app or many

A **monolith** is an app built and deployed as one piece. All the features live in one codebase and run in one process (one running program on a machine), and they usually share one database. When you change anything, you redeploy everything.

"Monolith" isn't an insult. Most apps start this way and many good ones stay this way: one thing to build, test, start and watch.

A **microservice** is one small app that does one job for the business, runs on its own, and talks to the others over the network. Split into services, the farmer app might look like this:

```mermaid
flowchart LR
    P["Basic phones"] --> U["SMS and USSD service<br/>(the front door)"]
    W["Officers' web app"] --> F
    U -- "asks over the network" --> F["Farmer and farm records"]
    U --> M["Market prices"]
    U --> Y["Mobile money payments"]
    F --> FD[("Farmer data")]
    M --> MD[("Prices")]
    Y --> YD[("Payments")]
```

Three things change. First, each service is deployed on its own: you can fix the prices service without touching registration.

Second, each service keeps its own data. The farmer records service owns the farmer table, and if the USSD service needs a farmer's name, it asks the records service rather than reading the table itself.

Third, the services talk over the network, through an API (a set of addresses one program can send requests to and get answers from). A function call becomes a message that can be slow, or get lost.

The SMS and USSD service is a front door for basic phones: it holds no records itself, but turns menu choices into requests to the other services and sends the answers back as text. A front door like this is often called an **API gateway**.

## What you get for splitting

### Scale only the part that's busy

In the monolith, if the USSD menu needs four times the capacity, you run four copies of everything, each carrying idle features that use memory you pay for. With services, you grow only what's busy. Made-up numbers for one season:

| Part | Copies in a quiet week | Copies in planting season |
|---|---|---|
| SMS and USSD front door | 1 | 4 |
| Farmer and farm records | 1 | 2 |
| Market prices | 1 | 1 |
| Mobile money payments | 1 | 1 |

This was the example used in class: the SMS and USSD gateway and the farmer registration API get busy at different times and by different amounts, so they shouldn't have to grow together.

### A failure stays in its own box

Go back to the bad settings file. If advice ran as a service of its own (it isn't in the diagram, but it could be), the typo would stop only that service. Farmers can't read advice for an hour, but registration, prices and payments carry on.

That only holds if the other services don't hang waiting for the broken one. The [circuit breaker](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md#when-the-failure-is-someone-elses-service) in the fault tolerance lesson is how you stop that.

### Teams can work without waiting for each other

When 20 people share one codebase, one team's half-finished change can hold up everyone's release. With services, each team releases on its own schedule.

## What it costs you

The costs land on day one; the benefits arrive later, if at all.

### Every call can fail now

Over a network, calls sometimes fail and are always slower. Failures also add up. Say a USSD request for a farmer's account goes to the front door, which asks the records service, which asks the payments service. If each one is up 99.9% of the time, the request only works when all three are up:

$$0.999 \times 0.999 \times 0.999 \approx 0.997$$

That's 99.7%. The [availability lesson](../02-scale-and-failure/02-availability-and-disaster-recovery.md) explains why parts in series multiply like this.

### More of everything to run

Each service needs its own build pipeline (the automatic steps that test, package and release code), container image, health check, logs and alerts. Four services means four of each.

### Data that used to agree can drift

With one database, saving a farmer and queueing the welcome SMS can be one transaction: both happen or neither does. Split them across two services and the farmer can be saved while the SMS service is down. Now you need retries, and retries bring the problem the offline-first lesson covers in [sending twice must do no harm](../04-storage-and-data/02-offline-first-and-sync.md#sending-twice-must-do-no-harm).

For four people with four weeks, these costs can eat most of the time you'd spend building the app.

## Where to cut

### The wrong way: cut by technical layer

A common first try splits the app the way the code is layered: a "frontend service", a "business logic service" and a "database service".

It looks tidy, but adding one new field, say the farmer's preferred language, means changing all three and releasing them together, in the right order. That's a monolith with network calls in the middle.

### The better way: cut by what the business does

Cut around jobs the business would recognise: keeping farmer records, publishing prices, taking payments, talking to basic phones. Most changes then land inside one service. Adding the farmer's language touches the records service only.

In our first lecture, the point came up that payments should run in their own backend. The part that moves money has the strictest rules and the worst failures, so you want it small, changed rarely and easy to check. Often the best move is to hand it to a payment provider altogether, as the [service models lesson](../01-cloud-foundations/02-service-and-deployment-models.md) suggests.

### Testing a line before you draw it

Here is a test you can run on paper. Write down the next three changes you expect to make. If most of them land inside one proposed service, the line is in a good place. If each one needs two services changed and released together, it isn't.

Then ask: could this part be down for an hour while the rest carries on? Prices could be an hour stale and farmers would still register. If not, the split buys you a network call and little else.

Try it on USSD and farmer records. Menu changes land in USSD; changes to what a farmer record holds land in records. The line holds.

### Give each service its own data

A split where every service still reads and writes the same tables isn't really a split: change a column and three services break.

Cutting too small is the opposite mistake. If two services change together almost every time, or call each other on almost every request, they probably belong together.

## The middle road: a well-organised monolith

You don't have to choose between a tangle and twenty services. A **modular monolith** is one app, deployed once, but built inside as separate modules with firm walls between them. Each module owns its own tables and doesn't reach into another module's code.

You get the easy deploy and easy testing of a monolith now. If one module later needs to scale on its own, or a new team takes it over, you lift it out into a service along a line that already exists. Doing that one module at a time, while the rest of the app keeps running, is often called the **strangler fig** approach, after a tree that grows around another one bit by bit until it replaces it.

You usually can't see the right cuts until the app has run for a while. Moving a line between two services is much harder than moving code between two folders, so it pays to wait.

## How we learnt this

Microservices came up in the third week's lecture, after Docker and health checks. Asked why the farmer app might move to services, the class said avoiding a single point of failure and having redundancy, and scaling parts on their own came up next. The slides said boundaries should follow teams and the need to scale or deploy separately. The guidance was three to five services per team at most, partly so we wouldn't use up our cloud credit in one go.

In teams, we then argued whether the USSD gateway and farmer profiles should be one service or two, for four people in four weeks or 20 people in a year. One classmate said team size might not matter, because USSD would handle more than registration. The lecturer pointed out that USSD is text only, so the farm photo and location step can't go through it. Another classmate suggested USSD as a front door to the other services, the shape in the diagram above.

## In the course

The first prosit asked us to build a platform for smallholder farmers, the second a rural telehealth system, and the third a system that turns city sensor readings into warnings for Accra. Each time, a team had to decide how many pieces its backend should be.

- Group 1 built their farmer app as one backend on purpose: four people, four days, and no proof yet of where the cuts belonged. Inside, each service is its own class library (a separately built package of code), services never reference each other, and each only uses its own tables. Their plan lifts services out one at a time (sign-in, then sync, content and USSD) once load, team size or the law needs it. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's city sensor system splits by how each part runs rather than by feature. An ingest service (the part that takes in sensor readings) is always on, the API answers requests from the web app, and an ML worker runs every 15 minutes. Different schedules are a fair reason to run them as separate containers. All three share one PostgreSQL database, so they're closer to one app with three processes: a fair trade for one team. They chose their own ingest over Kinesis or Kafka (services for streaming large numbers of messages) because, in their words, thousands of readings a minute fit one service, and Kinesis bills even when idle. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 had 16 new backend features to add to their telehealth system, and one week to do it. They made them route modules (groups of API addresses kept in their own files) inside their patient record service, sharing its database, sign-in and deployment, because sixteen services would need sixteen pipelines, images and health checks for no gain at their traffic. They wrote down what they gave up: scaling and deploying each feature on its own, and isolation. Each module can still be split out later, and their report describes that split as the target design. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-2)

## Revision

**Key points**

- A monolith is built and deployed as one piece: a fine place to start, and for small teams often a fine place to stay.
- Microservices let you scale one busy part alone, keep a failure in one part from taking down the rest, and let teams release on their own.
- They cost you network calls that can fail, a pipeline and set of logs per service, and data that can drift apart across databases.
- Services in a chain multiply their availability, so three 99.9% services in a row give about 99.7%.
- Cut around what the business does, not around technical layers. A good line keeps most expected changes inside one service, and lets one side be down while the other carries on.
- Each service owns its own data. Services sharing the same tables are still one app underneath.
- A modular monolith gives you firm walls now and lets you lift out services later, one at a time.

**Definitions**

- **Monolith**: an app built and deployed as one piece, usually with one database.
- **Microservice**: a small app that does one business job, is deployed on its own, owns its data and talks to others over the network.
- **API gateway**: one front-door address that passes each request on to the right service.
- **Modular monolith**: one deployed app built from separate modules with firm boundaries, each owning its own data.
- **Strangler fig approach**: replacing a monolith gradually by lifting out one part at a time into its own service while the rest keeps running.

**Practice questions**

1. A farmer app runs as a modular monolith. In planting season its modules get these requests a minute: USSD menus 1,200, farmer records 300, market prices 150, payments 40. Outside the season, USSD drops to 100. If the team lifts out one module first, which should it be, and why?

    ??? note "Answer"
        The USSD module. In season it gets four times the traffic of the next busiest module, and its load swings twelvefold between seasons, so it's the part that needs to scale on its own. Menu changes land inside it, and it can call the others as a front door without sharing their tables. Payments needs the most care, but at 40 requests a minute nothing about its load calls for a split.

2. A team splits its clinic booking app into a "UI service", a "logic service" and a "database service". Every new feature needs changes in all three, released together. What went wrong, and how would you cut it instead?

    ??? note "Answer"
        They cut by technical layer, so almost every change crosses all three services, which can never be released on their own: the costs of microservices with none of the benefits. Cutting by what the business does (say bookings, patient records and reminders) would put most changes inside one service, each owning its own data.

3. A booking request passes through three services in a row: a gateway at 99.95%, a booking service at 99.9% and a patient service at 99.9%. What's the availability of the request? The team wants to split the booking service into three services, all in the same chain, each at 99.9%. What happens to the number?

    ??? note "Answer"
        \(0.9995 \times 0.999 \times 0.999 \approx 0.9975\), so about 99.75%. With the booking service replaced by three services in a row, the chain has five parts: \(0.9995 \times 0.999^4 \approx 0.9955\), or about 99.55%. That's worth it only if the split solves a real problem, such as one part needing to scale or be released on its own. Otherwise it makes the request less reliable for no gain.

## Further reading

- [Microservices](https://martinfowler.com/articles/microservices.html), the long article by James Lewis and Martin Fowler that gave the style its common definition
- [Monolith First](https://martinfowler.com/bliki/MonolithFirst.html), Martin Fowler's short case for starting with one app and splitting later
- [Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html), on replacing a system one piece at a time
- [Microservice architecture style](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices), Microsoft's free guide, with an honest list of the challenges
