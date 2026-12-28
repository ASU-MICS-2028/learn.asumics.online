---
title: "What software architecture is, and how to choose a style"
course: software-engineering-essentials
topic: software-architecture
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 15.md (00:47 to 02:08, 08:04 to 09:26, 29:35, 32:10 to 33:58, 51:31 to 52:04)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 10.md (L330 to L333, no timestamps)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 3.md (13:16 to 14:54)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 13.md (86:14 to 86:48)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 19.md (00:01 to 01:33)
  - School/Software Engineering Essentials/Architecture Styles.pdf (slide 09, decision guide; checking only)
  - "Hasselbring 2018, Software Architecture - Past, Present, Future (The Essence of Software Engineering, Springer, open access), course reading list"
  - martinfowler.com/architecture/
  - martinfowler.com/bliki/MonolithFirst.html and martinfowler.com/bliki/MicroservicePremium.html
  - cognitect.com/blog/2011/11/15/documenting-architecture-decisions (Nygard 2011)
  - c4model.com/abstractions/container
  - github.com/ASU-MICS-2028/se-company-a-capstone docs/architecture/c4.md (lines 12, 67, 116)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/adr/README.md (lines 3 to 15, dev branch)
---

# What software architecture is, and how to choose a style

## What you'll learn

What software architecture is, how a style differs from a design pattern, why quality needs decide a system's shape more than features do, a map of the styles in this topic, how to pick one, and how to write the decision down.

## Before you start

It helps to have read [Drawing a system](../01-software-engineering-basics/03-modelling-a-system.md) (box-and-line diagrams), [Requirements](../01-software-engineering-basics/02-requirements.md) (what a system does versus how well) and [What design patterns are](../04-design-patterns/01-what-design-patterns-are.md).

## Two changes at the Yeji hire desk

Wumpini Bawah runs a tractor-hire service in Yeji. She has one tractor, and farmers book it for a day of ploughing. Last year a developer built her a booking app that runs on one laptop at her Yeji desk, with the booking calendar kept in a file on that laptop.

In one week, Wumpini asked for two changes. First, print the date in large type on every booking slip, because farmers kept turning up on the wrong day. The developer changed one line and it was done in an hour.

Second, open a second booking desk at Prang. Two agents must never give Thursday's ploughing slot to two farms, and Prang often has no mobile data for an hour at a time. This took five weeks: the calendar moved to a server both desks could reach, every screen that read the file changed, and the app needed a plan for a desk that goes offline mid-booking.

To Wumpini, both requests sounded about the same size. Why was one an hour and the other five weeks, and how could the developer have seen the second kind coming before writing any code?

## Architecture: the decisions that are hard to change

In class, software architecture was described as the way a system's **components** (the separate parts that do the work) and the **channels** between them (how those parts talk) are arranged into one structure that makes sense. That doesn't say which arrangements matter, though: the code that prints the booking slip is part of the arrangement too, and it was easy to change. Ralph Johnson, quoted by Martin Fowler, says architecture is closer to "the decisions you wish you could get right early in a project". In practice that means what's expensive to change once a lot of code depends on it. So test each design choice by asking: if we got this wrong, how much would we redo?

| Decision in Wumpini's app | Cost of getting it wrong | Architecture? |
|---|---|---|
| Where the booking calendar lives (one laptop, or a shared server) | Every screen that reads or writes bookings changes, and old data must move | Yes |
| What happens when a desk goes offline | A new way of saving, retrying and settling clashes, added everywhere | Yes |
| One program, or a separate program for payments | New channels, new failures, new deploys | Yes |
| The hire rates (per acre, with a market-day discount) | Change one rule | No |
| The wording on the booking slip | Change one line | No |

Wumpini's app had an architecture from day one ("everything on one laptop"), chosen without anyone noticing.

## Styles and patterns: two sizes of the same idea

A **design pattern** is a named fix for a problem that keeps coming back, at the size of a few classes. An **architecture style** is the same idea for a whole system: a known arrangement of components and channels, with known strengths and costs, that you adapt. "Layered" and "microservices" are styles. In Wumpini's app:

- "Put the calendar behind one server, and have both desks talk to it over the internet" is a style decision (client-server: many clients ask, one server answers). It sets the shape of everything.
- "Make each hire rate an object with a `price()` method, so the market-day discount can be swapped in" is a pattern decision (Strategy, from [Behavioural patterns](../04-design-patterns/03-behavioural-patterns.md)). It sits inside one part.

Real systems mix styles: Wumpini's could be client-server overall, with layers inside the server and a queue for text messages.

## Quality needs decide the shape

If you list only what Wumpini's app must do (book a day, show free days, cancel a booking), you can build it in any style: one laptop or twenty microservices can both book a tractor.

What rules styles in or out is how well it must do those things. These are **quality attributes**: measurable properties such as availability (is it up when needed?), performance (how fast does it answer?), security and cost to run. [Requirements](../01-software-engineering-basics/02-requirements.md) called them non-functional requirements. Here are Wumpini's:

| Quality need | Written so you can test it | What it pushes the design towards |
|---|---|---|
| The two desks never book the same day twice | Zero double-booked days in a season | One place that owns the calendar, and a rule for who wins a clash |
| A desk keeps booking with no data | Prang can book for 60 minutes offline | Each desk keeps a local copy and sends its bookings later |
| It's cheap to run | Under GH₵ 300 a month in hosting | One small server, no paid add-ons |
| One person can keep it running | The developer can fix it alone, at any hour | Few moving parts, one thing to deploy |

The first two pull against each other. "Never double-book" wants one owner of the calendar, always asked; "keep booking offline" wants each desk to decide alone. You can't fully have both, so the design picks: a block of days is held for each desk while it's offline, and the rest is settled when it reconnects.

Quality attributes get their own lesson in the next topic: [Quality attributes: availability, performance, reliability, and how to write them down](../06-software-quality/01-quality-attributes-and-scenarios.md).

## A short map of the styles

| Style | The shape in one line | Good at | Costs you | Lesson |
|---|---|---|---|---|
| Monolith | One program, deployed (put live) as one piece | Simple to build and run | Everything scales and ships together | [Monoliths and layers](02-monoliths-and-layers.md) |
| Modular monolith | One program, split inside into walled-off modules | Simple, with tidy boundaries | Walls hold only if the team keeps them | [Monoliths and layers](02-monoliths-and-layers.md) |
| Layered (N-tier) | Screens, then business rules, then data | Clear job per layer | A change can touch every layer | [Monoliths and layers](02-monoliths-and-layers.md) |
| Services and microservices | Separate programs talking over the network | Parts scale and ship on their own | Network failures, many deploys | [Services and microservices](03-soa-and-microservices.md) |
| Event-driven | Parts announce what happened; others react | Easy to add new reactions | Harder to trace what happened when | [Event-driven, serverless and hexagonal](04-event-driven-serverless-and-hexagonal.md) |
| Serverless | Small functions run only when called, on a provider's servers | Pay only for use | Cold starts (a slow first run), tied to one provider | [Event-driven, serverless and hexagonal](04-event-driven-serverless-and-hexagonal.md) |
| Hexagonal | Business rules in the middle; the rest plugs in through ports (openings the core defines) | Easy to swap databases and gateways | More code up front | [Event-driven, serverless and hexagonal](04-event-driven-serverless-and-hexagonal.md) |

Two more lessons cover building blocks most styles use: [CDNs, load balancers, proxies and caches](05-cdns-load-balancers-and-caches.md), and [Queues, where data lives, and two things happening at once](06-queues-storage-and-concurrency.md).

## How to choose

The wrong way first. The developer's first plan for Prang was microservices: calendar, rates, payment and messaging services, each with its own database, because that's what large companies are known for.

Then he counted: four programs to deploy, four databases to back up, and network calls that can each fail, all looked after by him, part-time. The plan solved problems Wumpini doesn't have (hundreds of developers, millions of users). Martin Fowler makes the same point in two short articles. In "Microservice Premium" he says microservices carry a cost of their own, so "don't even consider microservices unless you have a system that's too complex to manage as a monolith"; in "Monolith First" he argues new projects should usually start as a monolith.

A better way is to let Wumpini's quality table ask the questions, in order of what hurts most.

### Who will look after it at 2 am?

The last row of the table says one person, at any hour, and every extra program is one more thing for that person to deploy and restart. Microservices help ten teams ship without waiting for each other; for one developer, one program is the right size, as the [Cloud Computing lesson on microservices](../../cloud-computing/03-containers-and-microservices/03-microservices.md) also argues.

### What will change, and how often?

Hire rates change every season, and the market-day discount may change sooner; the shape of the calendar hasn't changed in years. Put the parts that change often behind a clear boundary (a module with its own interface, or an adapter) so changes don't ripple.

### How big will it get?

A few dozen bookings a week is easy for one small server. Splitting so parts can grow on their own pays only when one part is much busier than the rest. [Scalability, elasticity and fault tolerance](../../cloud-computing/02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) covers how systems grow.

### What will it cost each month?

Under GH₵ 300 in hosting, plus people's time: deploys, backups, being woken at night. One server with one program fits; four services with four databases may not.

Put the answers together and Wumpini's choice mostly makes itself: a modular monolith on one server, with desks that keep a local copy. When two options look close, prefer the one that's easier to undo.

Here is that design as a box-and-line diagram:

```mermaid
flowchart LR
    yeji["Yeji desk app<br/>(local copy of calendar)"]
    prang["Prang desk app<br/>(local copy of calendar)"]
    subgraph server ["One server"]
        api["Booking program<br/>modules: calendar, rates, cancellations"]
        db[("Database<br/>calendar, bookings")]
    end
    sms["SMS gateway"]
    yeji -- "bookings, sent now or<br/>when back online" --> api
    prang -- "bookings, sent now or<br/>when back online" --> api
    api --> db
    api -- "reminder texts<br/>the day before" --> sms
```

## Writing the decision down

Six months on, a new developer will wonder why each desk keeps a copy, and may "fix" a choice made on purpose.

An **architecture decision record (ADR)** is a short note about one decision and why it was made. A common format comes from a 2011 post by Michael Nygard. Each record has:

- a title and a number, given in order and never reused;
- a status, such as proposed (not agreed yet) or accepted (agreed);
- the context: the situation and the forces at play;
- the decision, written as "We will ...";
- the consequences: what gets easier, what gets harder.

Many teams add the alternatives they turned down. Nygard keeps each record to one or two pages. Here's the desk decision:

```markdown
# ADR-003: Desks keep a local copy and send bookings later

Status: Accepted, 12 March

## Context
Prang has no mobile data for up to an hour at a time. The two desks
must never book the tractor twice on one day. One developer looks
after the system.

## Decision
We will keep a copy of the booking calendar at each desk.
While offline, a desk books only from the block of days held for it.
It sends its bookings to the server when the connection comes back.

## Consequences
- Prang keeps booking during an outage.
- A desk's block can fill up while the other desk has days free.

## Alternatives considered
- Always ask the server: no bookings during outages.
```

Never rewrite an old ADR's decision. The only change you make to it is its status: superseded, with the number of the ADR that replaces it. ADRs usually live in the code repository, in a folder such as `docs/adr/`, and get reviewed like the code.

## In the course

The architecture styles lecture (Lecture 15) opened by describing architecture as components, communication channels and design patterns brought together into one coherent structure (00:47 to 02:08). It called styles adjustable templates and trade-offs (08:04 to 09:26, 29:35) that one system can mix, with patterns much smaller (32:10 to 33:58). It closed with a list of decision criteria on its slides (start from your constraints rather than fashion, plan for the change you expect, keep a way out) and a simple table of what each style optimises for (51:31 to 52:04). Earlier lectures had called styles more abstract than patterns (Lecture 10) and introduced box-and-line diagrams (Lecture 3, 13:16 to 14:54). The exam briefing promised a question asking students to design an architecture and justify it (Lecture 19, 00:01 to 01:33). ADRs weren't taught: they came up once, when a student described writing one per feature before building and the lecturer called that a workable approach (Lecture 13, 86:14 to 86:48).

In the final project:

- Company A drew Twɛn, their offline-friendly outpatient queue, with the C4 model, which can draw a system at four zoom levels. Level 2, the container view, shows "each part that runs on its own" (a container here is an application or a data store, not a Docker container). Their figure shows "The five parts of Twɛn that run separately": a patient web page, a staff board, an API (the server program the apps call), an outbox worker that sends texts, and a PostgreSQL database. The key calls the API "The only place the queue rules live". [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B kept a numbered list of ADRs for Nkenten AutoCare. Its index names Nygard's format and sets the rule "To change a decision, add a new ADR that supersedes the old one. Don't rewrite history." It lists eight records, ADR-001 "Modular monolith" to ADR-008 "English and French in the app and the admin console". Seven are Accepted; ADR-007, on offline saving and USSD (dial-a-code menus on basic phones), is still Proposed. [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- Architecture is the decisions about a system's main parts and how they talk that would be expensive to change later: where data lives, how parts connect, what happens on failure.
- A style is a known arrangement for a whole system; a pattern is the same idea for a few classes. Real systems mix styles.
- Quality attributes, not features, decide the style. Write them so they can be tested.
- Let the quality needs ask the questions: who looks after it, what changes, how big it gets, what it costs. Prefer choices that are easy to undo.
- Record each big decision in a short, numbered ADR. Never rewrite an old one's decision; only change its status to superseded.

**Definitions**

- **Software architecture**: a system's main parts, how they connect, and the decisions behind them that are hard to change.
- **Architecture style**: a known way of arranging a whole system, with known strengths and costs.
- **Quality attribute**: a measurable property of how well a system works, such as availability, performance or cost to run.
- **Container (C4)**: an application or a data store that must be running for the system to work, such as a server program or a database. Not a Docker container.
- **Architecture decision record (ADR)**: a short, numbered note of one decision, with its status, context and consequences.
- **Superseded**: the status of an ADR a later one has replaced; it stays, pointing to its replacement.

**Practice questions**

1. A school app lets parents see marks. Which are architecture decisions, and why? (a) marks stored on each teacher's phone or on one server; (b) the colour of the "Pass" badge; (c) whether it must work without data.

    ??? note "Answer"
        (a) and (c): getting either wrong means moving data and changing how every part saves and syncs. (b) is a one-line change nothing else depends on.

2. A team of three is building a billing app for one town's water committee. One developer proposes microservices "so it can scale". Using the questions in this lesson, argue for a different starting point.

    ??? note "Answer"
        Three people would deploy and watch many services; nothing says one part changes much faster than the rest; one town's water bills don't need parts that grow separately; more services cost more hosting and time. A modular monolith fits, and its modules could become services later.

3. A hardware shop's stock app has ADR-004, "Keep stock counts in a spreadsheet on the shop laptop". A year later the team moves to a small database, and a developer edits ADR-004 to say "database". What's wrong with that, and what should they do?

    ??? note "Answer"
        It hides the history: nobody can see the spreadsheet was chosen first, or why it changed. Leave ADR-004's decision as it was and change only its status to superseded, pointing to a new numbered ADR for the database with the new context.

## Further reading

- [Martin Fowler: Software Architecture Guide](https://martinfowler.com/architecture/), on what architecture is.
- [Martin Fowler: Microservice Premium](https://martinfowler.com/bliki/MicroservicePremium.html), the short case for not starting with microservices.
- [Michael Nygard: Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions), the 2011 post behind the format above.
- [The C4 model: containers](https://c4model.com/abstractions/container), on the zoom level Company A used.
- [Wilhelm Hasselbring: Software Architecture: Past, Present, Future (2018)](https://doi.org/10.1007/978-3-319-73897-0_10) (open access), the chapter on the course reading list.
