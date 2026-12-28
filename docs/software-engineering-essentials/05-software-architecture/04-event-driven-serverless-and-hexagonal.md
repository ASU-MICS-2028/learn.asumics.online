---
title: "Event-driven, serverless and hexagonal designs"
course: software-engineering-essentials
topic: software-architecture
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 15.md (26:05 to 34:38, 35:31 to 49:45, 49:50 to 51:26)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 16.md (24:09 to 25:23, 29:50 to 31:57)
  - School/Software Engineering Essentials/Architecture Styles.pdf (slides 7 to 9, checking only)
  - alistair.cockburn.us/hexagonal-architecture/ (HaT Technical Report 2005.02; intent, why six doesn't matter, primary and secondary actors, test adapters)
  - martinfowler.com/articles/201701-event-driven.html (event notification, hidden flow, events used as commands)
  - blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html (dependencies point inward)
  - bloclibrary.dev (what BLoC is)
  - github.com/ASU-MICS-2028/se-company-a-capstone decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md (lines 2, 16, 30, 37)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/adr/006-flutter-clean-architecture-bloc.md (lines 15, 26 to 27, 32, 40, dev branch)
---

# Event-driven, serverless and hexagonal designs

## What you'll learn

Three styles that often turn up together: event-driven design, serverless, and hexagonal architecture (ports and adapters). For each one, what it is, what it costs and when to pick it.

## Before you start

Read [What software architecture is](01-what-software-architecture-is.md) and [Monoliths, modular monoliths and layered systems](02-monoliths-and-layers.md) first, and know Adapter from [Structural patterns](../04-design-patterns/02-structural-patterns.md) and Observer and Mediator from [Behavioural patterns](../04-design-patterns/03-behavioural-patterns.md). Cloud Computing's [Serverless and functions as a service](../../cloud-computing/07-serverless-and-events/01-serverless.md) and [Event-driven design](../../cloud-computing/07-serverless-and-events/02-event-driven-design.md) teach how these run on a cloud. This lesson stays on design: why you'd choose each shape and how it changes the way code is organised.

## One tap, a 20-second wait

Sedem Akorli coordinates a kente weavers' co-op in Tafi Abuipe. Customers order cloth by phone, often for a wedding, and each order is a number of strips (narrow woven bands that are later sewn together). A volunteer wrote a small app for them, and each weaver's phone has one button: "strip finished".

The tap adds the strip to the order, and also does three other things: it adds the strip to the weaver's pay for the month, asks the yarn dealer's online ordering system whether the co-op should reorder, and texts the customer if that was the last strip.

One December afternoon the dealer's system is slow, and each answer takes 20 seconds. The app waits for it before it shows "done", so every tap hangs. A weaver who thinks the tap failed taps again, and the strip is counted twice.

How do you build the app so that one slow outside system can't hold up every weaver, and so its rules survive when the outside systems change?

## Events and commands

In an **event-driven** design the tap code records the strip and announces a fact, `StripFinished` for order K-031, and other parts of the system react to it in their own time. The code that announces is the **producer**; the parts that react are **consumers**.

An **event** is a record that something has already happened; the producer doesn't care who listens. A **command** is a request for one receiver to do something, such as `ReorderYarn` sent to the yarn dealer, and the receiver can say no (it may be out of that colour).

| | Event | Command |
|---|---|---|
| Name | Past tense: `StripFinished` | An instruction: `ReorderYarn` |
| Who decides what happens next | Each consumer | The sender |
| Receivers | Any number, maybe none | Exactly one |
| Can it be refused? | No, it already happened | Yes |

Martin Fowler warns about an event used as a "passive-aggressive command": the sender publishes `StockLow` but really needs one particular consumer to reorder yarn, and breaks if nobody does. If the sender needs a job done and needs to know it was done, send a command (or make a direct call) and say so in the name.

## A broker in the middle

A **broker** sits between producers and consumers and delivers each event to everyone who subscribed (publish-subscribe).

**Figure ED-1:** the tap publishes one event; three consumers react to it separately.

```mermaid
flowchart LR
    Tap["Weaver's phone: strip finished"] --> Orders["Order book: add the strip"]
    Orders -->|StripFinished| Broker[(Broker)]
    Broker --> Pay["Pay: add to the weaver's month"]
    Broker --> Yarn["Yarn: ask the dealer about reordering"]
    Broker --> Sms["Customer: text if it's the last strip"]
```

Now the tap only waits for the order book, and a slow dealer system delays one yarn check, not every button. A new monthly report is one more subscriber; the tap code doesn't change.

The price is in Fowler's phrase: the flow after a tap is "not explicit in any program text". To learn what a tap sets off, you read every consumer. The broker is also one more thing to run.

Lecture 15 left open whether a broker is more Observer or Mediator; Company A's answer is below.

### How big a broker?

From smallest to biggest, the usual choices are:

1. No broker: direct calls. Fine while every job is quick.
2. A table in your own database, plus a separate worker program that reads new rows and acts on them. Nothing new to run.
3. A managed queue or topic from a cloud provider.
4. A log such as Apache Kafka, which keeps events so a new consumer can read the history from the start. It usually runs as a cluster of machines.

Pick the smallest that carries your volume; a few dozen strips a day doesn't need option 4. Most brokers deliver each event at least once, so a consumer can see one twice (like the double tap). Give each event an ID and have consumers skip ones they've handled; the Cloud lesson shows how.

## Eventual consistency

Events take time to travel. For a few seconds after the last strip of K-031, the order book says 3 of 3 but the pay screen still shows the old total.

That is **eventual consistency**: if no new changes arrive, every part ends up agreeing, but not at the same moment. [CAP and replication](../../cloud-computing/02-scale-and-failure/03-cap-theorem-and-replication.md) in Cloud Computing shows databases making the same trade.

The design question is what must agree at once and what can lag:

- An order's strip count and its "complete" mark must agree at once, so save them together.
- Pay can lag by minutes; weavers are paid at the end of the month.
- If two orders could both be promised the last bundle of one colour, that promise must be checked where the stock is kept.

So keep data that must agree in the same service and the same save, and use events for the rest. While it catches up, say so: a pay screen that says "updating" beats a stale number shown as final.

## Serverless as an architectural choice

**Serverless** means you write functions and the provider starts a copy each time an event arrives (a web request, a file landing in storage, a message in a queue), then puts it away. Here the question is what that does to the shape of your system.

Lecture 15 pointed out that a rented cloud machine is managed by the provider too, so that alone isn't serverless. What matters is that functions are **stateless**: each run remembers nothing from the last, so every request carries what it needs (who's asking, which order) and anything worth keeping goes into a database.

So state moves into a database, which becomes the centre of the system, and the code splits into many small units, each with its own trigger, that are easy to scale and easy to lose track of. They are event-driven by nature, so the hidden flow and lag from above apply too.

Serverless fits short work that comes in bursts. Weavers photograph each finished cloth, and the customer needs a small copy. A function that wakes when a photo is uploaded, shrinks it and sleeps again runs a few dozen times a day and costs almost nothing in between.

The order book, busy all day and needing the count and order saved together, is a poor fit; the Cloud lesson's [when not to use it](../../cloud-computing/07-serverless-and-events/01-serverless.md#when-not-to-use-it) covers why.

## Hexagonal architecture: ports and adapters

The volunteer also put the texting code inside the order rules. If the co-op changes SMS provider, someone edits the rules, and testing "text on the last strip" needs a phone network.

Alistair Cockburn described the fix in 2005 as **hexagonal architecture**, or **ports and adapters**. His aim: "Create your application to work without either a UI or a database." The business rules sit in the **core** and know nothing about screens, SMS or SQL.

A **port** is an interface the core owns, saying what it needs in its own words. Cockburn says to design ports by purpose rather than technology; here we'll call the co-op's two "for keeping orders" and "for telling customers". An **adapter** connects one real technology, or a test fake, to a port (nothing to do with network port numbers like 8080). On the **driving** side (Cockburn also says primary), something outside calls in; on the **driven** side (secondary), the core calls out.

**Figure HX-1:** the co-op's rules in the core, with adapters on both sides.

```mermaid
flowchart LR
    subgraph driving [Driving side]
        App[Weaver's phone app]
        Test[Automated tests]
        Script[End-of-month pay script]
    end
    subgraph core [Core: the co-op's rules]
        W[Weaving]
    end
    subgraph driven [Driven side]
        DB[(Order database adapter)]
        SMS[SMS provider adapter]
        Fake[Fake notifier for tests]
    end
    App --> W
    Test --> W
    Script --> W
    W -->|"port: for keeping orders"| DB
    W -->|"port: for telling customers"| SMS
    W -.->|same port, in tests| Fake
```

Cockburn writes that "the hexagon is not a hexagon because the number six is important": the shape just leaves room to draw a few ports.

### The co-op's core in Python

```python
from typing import Protocol  # Protocol: any class with these methods fits, no inheritance needed


class OrderBook(Protocol):  # port: for keeping orders
    def get(self, order_id: str) -> dict: ...
    def save(self, order: dict) -> None: ...


class Notifier(Protocol):  # port: for telling customers
    def tell(self, contact: str, text: str) -> None: ...


class Weaving:  # the core: the co-op's rules, and nothing about SMS or SQL
    def __init__(self, book: OrderBook, notifier: Notifier):
        self.book = book
        self.notifier = notifier

    def strip_finished(self, order_id: str) -> str:
        order = self.book.get(order_id)
        if order["done"] == order["strips"]:
            return f"{order_id}: already complete"
        order["done"] += 1
        self.book.save(order)
        if order["done"] == order["strips"]:
            self.notifier.tell(order["contact"], f"Your cloth {order_id} is ready")
        return f"{order_id}: {order['done']} of {order['strips']} strips"


# Adapters for tests: a dictionary for a database, a list for an SMS provider
class MemoryBook:
    def __init__(self, orders):
        self.orders = orders

    def get(self, order_id):
        return dict(self.orders[order_id])

    def save(self, order):
        self.orders[order["id"]] = order


class FakeNotifier:
    def __init__(self):
        self.sent = []

    def tell(self, contact, text):
        self.sent.append((contact, text))


# Adapter for the real thing: the provider's library has its own method names
class SmsAdapter:
    def __init__(self, client):
        self.client = client

    def tell(self, contact, text):
        self.client.send_message(recipient=contact, body=text)


book = MemoryBook({"K-031": {"id": "K-031", "strips": 3, "done": 1, "contact": "C-12"}})
fake = FakeNotifier()
co_op = Weaving(book, fake)
print(co_op.strip_finished("K-031"))  # K-031: 2 of 3 strips
print(co_op.strip_finished("K-031"))  # K-031: 3 of 3 strips
print(co_op.strip_finished("K-031"))  # K-031: already complete
print(fake.sent)  # [('C-12', 'Your cloth K-031 is ready')]
```

This run checked "text only on the last strip" with no network or database. Live, the same `Weaving` gets a database adapter and `SmsAdapter(provider_client)`, and a new provider means one new adapter.

`SmsAdapter` is the Adapter pattern from [Structural patterns](../04-design-patterns/02-structural-patterns.md), making `send_message` fit the core's `tell`. Hexagonal applies that pattern at every edge of the application.

### How it differs from layers

In a classic layered design the business layer calls down into a data layer, so the rules depend on the data code. In hexagonal the core declares the port and the database adapter is written to fit it, so the dependency points from the outside in. Robert C. Martin's **Clean Architecture** (2012) is a close relative built on that rule; Lecture 16 called hexagonal "AKA Clean".

### What it costs

Every outside thing gets an interface and an adapter, so there are more files to follow. The boundaries only hold if reviewers reject shortcuts, such as a screen that talks to the database directly. For a small app that will only ever talk to one database, that's work for little gain. It pays off when the outside things are likely to change, or when you want to test the rules without them.

## In the course

Lecture 15 taught all three in one session: event-driven (26:05 to 34:38), then serverless as a class discussion of AWS Lambda (35:31 to 49:45), then hexagonal in under two minutes (49:50 to 51:26), left for us to read up. Lecture 16 came back to hexagonal (24:09 to 25:23, 29:50 to 31:57) as a fit for systems that must plug into much older ones.

In the final project, each company used one of these ideas:

- Company A built Twɛn, a virtual queue for outpatient departments that keeps working offline. Its decision record "The SMS outbox worker is a separate process that polls PostgreSQL" sizes the broker to the load: "Volume is a few hundred messages a day for one clinic." It turned down Redis with Celery, or Kafka, as "a second service to host, secure and monitor, for a volume a table handles easily." That is option 2 from the broker list, chosen on volume. The record also says the worker "acts as a mediator rather than a plain observer", because it decides when to send. [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare, service reminders and checked mechanics for drivers in Accra. Their decision record for the phone app chose "Clean Architecture, organised by feature" with BLoC, a Dart and Flutter library in which screens send in actions and get back states. It says: "Domain is plain Dart (Flutter's language) and imports neither Flutter nor any storage or HTTP package." Repository interfaces live in the domain and their implementations (API and phone database) outside it: which is a port and its adapters in hexagonal terms. The payoff they wrote down is tests "with fakes", "without widgets, a server or a database". [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- An event says what already happened and any number of consumers may react; a command asks one receiver to do something and can be refused.
- A table in your own database and a worker is often all the broker you need.
- With events, parts agree eventually. Keep data that must agree at once in the same place and the same save.
- Serverless is about stateless functions started by events. It suits short, bursty work and pushes state into the database.
- Hexagonal keeps the rules in a core that owns its ports; adapters connect real technologies, and tests drive the same core.

**Definitions**

- **Event**: a record that something has already happened, with any number of receivers.
- **Command**: a request for one receiver to do something, which it may refuse.
- **Broker**: a program that takes events from producers and delivers them to subscribers.
- **Eventual consistency**: a promise that all parts will agree once changes stop, with no promise of when.
- **Serverless**: running code as stateless functions that the provider starts for each event and puts away afterwards.
- **Hexagonal architecture (ports and adapters)**: a style that keeps business rules in a core, talking to the outside only through interfaces it owns.
- **Port**: an interface the core owns, named for what it needs ("for telling customers").
- **Adapter**: code that connects one real technology, or a test fake, to a port.

**Practice questions**

1. Sort these into events and commands, and say which one is badly named: `ClothCollected`, `SendReceipt`, `YarnLow` (published by the stock code, which breaks if the supplier isn't asked for more), `WeaverJoined`.

    ??? note "Answer"
        `ClothCollected` and `WeaverJoined` are events: already true, and anyone may react. `SendReceipt` is a command. `YarnLow` is named as an event but used as a command, since the stock code breaks if one particular thing isn't done. Call it `ReorderYarn`, send it to the supplier code and check the answer.

2. A customer pays a deposit and the order book publishes `DepositPaid`, which feeds a separate "deposits received" total. Sedem sees the order marked paid but the total unchanged for a few seconds, and thinks the money is lost. What's happening, and what would you change?

    ??? note "Answer"
        Eventual consistency: the payment is saved and the total hasn't handled the event yet. If the total needn't be exact every second, show "updating" or the time of the last update beside it. If it must (she buys yarn from it there and then), keep it in the same place, and the same save, as the payment.

3. Someone suggests switching the co-op's order book to serverless functions "because it's cheaper". Give one reason for and two against, and say what you'd do.

    ??? note "Answer"
        For: the co-op is quiet at night and outside the wedding season, so paying per run could cost less. Against: every tap needs a quick answer with the count saved alongside the order, so each run must reach a database (and a copy that has to start from scratch adds delay); and the app would be spread over many small functions tied to one provider. Keep the order book as one small app and use functions for bursty side jobs like photos. With a hexagonal core, moving it later mostly means writing new adapters; the rules stay put.

## Further reading

- [Alistair Cockburn: Hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/), the 2005 write-up of ports and adapters.
- [Martin Fowler: What do you mean by "Event-Driven"?](https://martinfowler.com/articles/201701-event-driven.html), on the four things people mean by the phrase, and the hidden-flow problem.
- [Robert C. Martin: The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html), the short post on dependencies that point inward.
- [Bloc library documentation](https://bloclibrary.dev/), for what Company B's BLoC is.
- [Apache Kafka documentation](https://kafka.apache.org/documentation/), for when a log of events is the right broker.
