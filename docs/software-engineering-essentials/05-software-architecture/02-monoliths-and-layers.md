---
title: "Monoliths, modular monoliths and layered systems"
course: software-engineering-essentials
topic: software-architecture
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 15.md (03:06 to 07:08, 11:39 to 16:47)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 16.md (12:14 to 20:57)
  - Brian Foote and Joseph Yoder, Big Ball of Mud (1997), laputan.org/mud
  - Microsoft Azure Architecture Center, N-tier architecture style (closed and open layers, strict and relaxed tiers)
  - Martin Fowler, Presentation Domain Data Layering (2015)
  - Shopify Engineering, Deconstructing the Monolith (21 Feb 2019)
  - Buschmann et al., Pattern-Oriented Software Architecture vol. 1 (1996), Layers pattern and its relaxed variant (cited by name only)
  - github.com/ASU-MICS-2028/se-company-a-capstone decisions/2026-11-24-architecture-modular-monolith-with-hexagonal-core.md (lines 16, 24, 41)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/adr/002-layered-modules.md (lines 11 to 19, 26, 32, dev branch)
---

# Monoliths, modular monoliths and layered systems

## What you'll learn

Why one app in one piece is a fine start, how it turns into a big ball of mud, and how modules with walls stop that. Then layers (presentation, business, data), strict and relaxed.

## Before you start

[What software architecture is](01-what-software-architecture-is.md) explains what a style is. The Cloud Computing lesson on [microservices](../../cloud-computing/03-containers-and-microservices/03-microservices.md) covers splitting a system into services; this lesson stays inside one app. The repository idea from [structural patterns](../04-design-patterns/02-structural-patterns.md) helps too.

## A receipt that stopped arriving

Mbalinbe Sumaila wrote the app that the yam wholesalers at Bimbilla market use. Farmers bring in tubers, and truck buyers from the south load up and often pay later. The app keeps the stock, the sales, what each buyer owes and the truck bookings, and sends an SMS receipt after every sale.

For two years it ran on one small server with one database. Then the wholesalers' association asked for one change: a buyer's debt should count only after the truck has left the market, not when the yams are counted. Mbalinbe changed the debt calculation on Tuesday. On Wednesday the SMS receipts started showing the wrong balance, and the truck bookings page showed a third figure.

A visiting developer looks at the code and says the app is "a monolith" and should be split into microservices (small apps that each run on their own and talk over the network). Is the monolith the problem? Or is it the way the code inside it has grown?

## One app, one deploy: the monolith

A **monolith** is a system built and deployed as one unit: the screens, the rules and the database code go out together, and you can't ship one part without shipping the rest. Mbalinbe's app is one: one codebase, one program on one server, one database.

The lecture made the point that the monolith isn't outdated, and the Cloud lesson lists what it makes easy. One more gain matters below: with one database, "record a sale and add it to the buyer's debt" can be one **transaction** (a group of database changes that either all happen or none do). It's a sensible default until one part needs far more servers than the rest, or teams keep blocking each other's releases, and Mbalinbe has neither problem.

## The big ball of mud

Here is what Mbalinbe found behind the receipts:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE sales (id, buyer, tubers, amount, paid)")
db.execute("INSERT INTO sales VALUES (1, 'B-07', 300, 6000, 0)")
db.execute("INSERT INTO sales VALUES (2, 'B-07', 200, 4000, 0)")


# receipts.py: builds the SMS after a sale, and works out the debt itself
def receipt_text(sale_id):
    buyer, tubers = db.execute(
        "SELECT buyer, tubers FROM sales WHERE id = ?", (sale_id,)).fetchone()
    (owed,) = db.execute(
        "SELECT SUM(amount) FROM sales WHERE buyer = ? AND paid = 0", (buyer,)).fetchone()
    return f"{tubers} tubers. You owe GHS {owed:,}."


print(receipt_text(2))  # 200 tubers. You owe GHS 10,000.
```

Buyer B-07's first truck has left; the second is still loading. Under the new rule the buyer owes GHS 6,000, and Mbalinbe's new debt calculation says so. The receipt says GHS 10,000, because it works out the debt itself, straight from the sales table, with its own old copy of the rule. The truck bookings page has a third copy. Mbalinbe's change reached none of them.

Brian Foote and Joseph Yoder named this shape in 1997: a **big ball of mud**, a "haphazardly structured, sprawling, sloppy" system. Nobody designs one. It grows one quick fix at a time. The signs:

- The same rule is written in several places, a little differently each time.
- Any file can read or write any table.
- A small change breaks a part of the app you didn't touch.

Nothing stopped one part reaching into another part's data; that, not the single deploy, made the mud. Cut into services as it stands, the app would become a distributed monolith, so the fix comes first, inside the app.

## The modular monolith

A **modular monolith** is still one app with one deploy, but inside it the code is split into **modules** by what the business does, and each module has a clear wall around it.

Mbalinbe splits her app into five modules: `stock`, `sales`, `credit`, `trucks` and `messages`, with three rules:

- Each module owns its tables. Only `credit` touches the debt tables.
- Each has a small public face, a file called `api.py`, with the few functions others may call, such as `credit.api.balance(buyer)`.
- Other modules use only that face, never the tables or inner files.

```mermaid
flowchart LR
    subgraph app["One app, one deploy"]
        S["sales"] -->|"credit.api.add_debt()"| C["credit"]
        M["messages"] -->|"credit.api.balance()"| C
        T["trucks"] -->|"credit.api.balance()"| C
        S -->|"stock.api.take()"| K["stock"]
        C --- CD[("debt tables")]
        S --- SD[("sales tables")]
        K --- KD[("stock tables")]
    end
```

The receipt now asks `credit.api.balance(buyer)`, so the debt rule lives in one place. Next time the association changes it, Mbalinbe changes `credit` and nothing else.

All the tables still sit in one database. The lecture stressed this: with the data kept together, queries cost about the same and stay cheap, while databases spread across services make some queries cost much more.

Walls only help if something checks them; a rule in a README gets broken on the first busy day. A short script can list which file uses which and complain when a module reaches past another's `api.py`. Here it is with the imports written out by hand:

```python
uses = [
    ("sales/service.py", "credit/api.py"),
    ("messages/receipt.py", "credit/api.py"),
    ("trucks/booking.py", "credit/tables.py"),
    ("sales/service.py", "stock/api.py"),
    ("credit/service.py", "credit/tables.py"),
]


def module(path):
    return path.split("/")[0]


for user, used in uses:
    if module(user) != module(used) and not used.endswith("/api.py"):
        print(f"{user} reaches into {used}")
# trucks/booking.py reaches into credit/tables.py
```

`credit/service.py` using `credit/tables.py` is fine: a module may use its own insides. In practice the script reads the actual imports and runs in CI (the automatic checks on every push), so a pull request (a proposed change waiting for review) that breaks a wall fails.

Shopify did this at a much bigger size. Their engineering blog (2019) calls their code one of the largest Ruby on Rails (a web framework) codebases there is, worked on by more than a thousand developers. They kept one codebase with boundaries "defined and respected" between components, starting by labelling every Ruby class, around 6,000, by hand in a spreadsheet.

## Layered architecture

Modules split the app by business job. **Layered architecture** splits it by kind of work, stacked from the user down to the data:

- presentation: the screens, or the API (the addresses other programs call), which take a request and show a result;
- business (also called the domain or logic layer): the rules, such as when a debt counts;
- data: the code that reads and writes the database.

Each layer uses layers below it and knows nothing about the ones above. The business layer can't tell a web page from a USSD menu (the `*123#` menus on basic phones).

Mbalinbe lays out her `credit` module this way:

```mermaid
flowchart TB
    P["Presentation<br/>credit/routes.py: GET /buyers/{id}/balance"] --> B
    B["Business<br/>credit/rules.py: a debt counts once the truck has left"] --> D
    D["Data<br/>credit/tables.py: reads and writes the debt tables"] --> DB[("Database")]
```

You'll also hear **N-tier**. A layer is a split in the code; a tier is a split in where the code runs, on separate machines. Mbalinbe's three layers all run on one server, so her app is layered but single-tier. A phone app talking to a server talking to a database server is three tiers, and there every request passing down through the layers and back is a network hop, which the lecture listed as the first cost.

### What layers give you

The lecture started with ownership: each group in a team can own a layer. Martin Fowler warns against splitting teams that way, since if one team owns only screens and another only the database, nearly every feature needs both.

Testing is easier: right rows but a wrong balance points to `rules.py`, and you can test the rules with fake data, without a web server or a database. A layer can also change without the others noticing, as long as what it offers the layer above stays the same: in principle, a new database means rewriting `tables.py` only (Fowler says he rarely sees anyone do it).

Each layer can carry its own policy (a rule everyone in it follows), such as "every input is checked in presentation".

### What layers cost you

The same idea gets written once per layer: a buyer is a form, a `Buyer` class and a table row, and the three drift apart. Add "buyer's home town" and you touch all three, and they ship together, so the screen work waits for the table change. The lecture called this rigid releases, and said a layered system can still be tightly coupled (each part depends closely on how the others work).

## Strict or relaxed layering

The lectures didn't cover how far down a layer may reach, so this part comes from the standard sources.

In **strict layering** (Microsoft calls it a closed layer architecture), a layer may call only the layer directly below it. Presentation calls business; business calls data; presentation never touches data.

In **relaxed layering** (an open layer architecture; the Layers pattern in Buschmann and colleagues' 1996 book describes it as the relaxed variant), a layer may call any layer below it. Presentation may skip business and go straight to data.

```mermaid
flowchart LR
    subgraph strict["Strict"]
        direction TB
        P1["Presentation"] --> B1["Business"] --> D1["Data"]
    end
    subgraph relaxed["Relaxed"]
        direction TB
        P2["Presentation"] --> B2["Business"] --> D2["Data"]
        P2 -.->|"may skip"| D2
    end
```

The association wants a page listing every buyer's name and phone number. There is no rule to apply, so under strict layering Mbalinbe writes a business function in `rules.py` that only passes the call through: `def all_buyers(): return tables.all_buyers()`.

One such function is harmless; fifty is a business layer that mostly passes calls along. Microsoft's guide warns this adds network traffic for nothing when layers run on separate machines; on one server it's mostly clutter. Under relaxed layering the page calls `tables.all_buyers()` directly.

The price: presentation now depends on the data layer, so a renamed column breaks the page, and the next developer may copy the shortcut for a page that does need a rule, such as "buyers who owe more than GHS 5,000". That is the debt rule leaking out again. Microsoft's guide sums up the trade: closed layers limit the dependencies between layers. A fair middle path is strict by default, with skips allowed only for plain reads that apply no rule, written down and checked like the module walls.

## Putting the two together

Modules and layers answer different questions, so use both. Fowler's advice, once an app is more than small, is to split the top level by business area and layer inside each. Top-level `screens`, `rules` and `tables` folders put every change in three places. A top level of `stock`, `sales`, `credit`, `trucks` and `messages`, each with its own three layers, puts most changes in one.

That is where Mbalinbe ends up: one app, one server, one database, five modules with checked walls, and layers inside each. The receipt for buyer B-07 now says GHS 6,000.

## In the course

Lecture 15 opened its tour of styles with the monolith (03:06): not outdated, a fine start for a small organisation until scaling becomes a problem (03:47 to 04:31). "Big ball of mud" was named as a variant (04:55) but not explained further. The lecturer then pointed to the modular monolith as the variant large organisations still use (05:10). Layers followed, with every tiered architecture called layered (05:59 to 07:08). The benefits and costs came at 11:39 to 16:47. Lecture 16 came back to the modular monolith (12:14 to 20:57): modules with their own APIs, databases kept together in one cluster, and the advice that a startup, or anyone unsure, should start there for lower running cost and latency. Strict and relaxed layering were not taught.

In the final project, both companies recorded their structure:

- Company A built Twɛn, a virtual queue for outpatient departments that keeps working offline. Their architecture decision starts from "Six people have about two and a half weeks to the 10 Dec demo, for one clinic," and picks a modular monolith for deployment: "One FastAPI app and one PostgreSQL database, with modules for `queue`, `notify`, `predict` and `gateway`." (FastAPI is a Python web framework, PostgreSQL a database.) Their table of options says the choice optimises for "Simple deployment, one transaction across modules", the same gain Mbalinbe gets from one database. [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare, service reminders and checked mechanics for drivers in Accra. Their ADR-002 (an architecture decision record) says "Each module uses the same layers": `router.py` for HTTP only (reading the web request and sending the reply), `schemas.py` for the request and response models, `service.py` for the use cases, `repository.py` for data access and `models.py` for the tables. The rule is one line: "Dependencies point inward: router → service → (repository, engine)." (The engine is their pure-Python rules code.) As drawn, a router talks only to its service, never straight to the repository, which is strict layering at the top. The record admits the cost: "There's more files per module than a single `routes.py`." [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- A monolith is one deploy and usually one database: a sound place to start.
- A big ball of mud comes from parts reaching into each other's code and data. Splitting it into services gives you mud over a network.
- A modular monolith splits the app by business job into modules that own their tables behind a small public face. Check the walls with a script.
- Layered architecture stacks presentation, business and data, each using only layers below. Layers split code; tiers split machines.
- Strict layering allows calls only to the layer directly below; relaxed allows skipping. Strict fills up with pass-through functions; relaxed lets rules leak.
- For anything more than a small app, split by business module first and layer inside each module.

**Definitions**

- **Monolith**: a system built and deployed as one unit.
- **Transaction**: a group of database changes that either all happen or none do.
- **Big ball of mud**: a system with no clear structure, where any part can reach into any other and the same rules are copied around.
- **Modular monolith**: one deployed app split inside into modules by business job, each owning its data and offering a small public interface.
- **Layered architecture**: a style that stacks code by kind of work (usually presentation, business, data), with each layer using only layers below it.
- **Tier**: a layer, or group of layers, that runs on its own machine; N-tier means split across N of them.
- **Strict (closed) layering**: each layer may call only the layer directly below.
- **Relaxed (open) layering**: a layer may call any layer below it.

**Practice questions**

1. In Mbalinbe's `credit` module, say for each call whether strict layering allows it, relaxed layering allows it, or neither: (a) `routes.py` calls `rules.py`; (b) `routes.py` calls `tables.py`; (c) `tables.py` calls `rules.py`.

    ??? note "Answer"
        (a) Both: presentation calls the layer directly below. (b) Relaxed only: presentation skips the business layer. (c) Neither: a lower layer never calls a higher one, so the data layer must not know the rules exist.

2. The association wants a list of "buyers who owe more than GHS 5,000" on the `trucks` page. A teammate adds this to `trucks/booking.py`: `SELECT buyer FROM debts WHERE amount > 5000`. Which wall does it break, which module should own the list, and how should `trucks` get it?

    ??? note "Answer"
        It reaches into `credit`'s tables and applies a debt rule outside `credit`, so the next rule change misses it. `credit` should own the list, as a function in `credit/api.py` such as `buyers_owing_over(5000)`, built in `rules.py` from `tables.py`. `trucks` calls that function and nothing else. The wall-check script would flag the original line as `trucks/booking.py` reaching into credit's tables.

3. In a strictly layered app, a third of the business layer's functions look like `def get_x(): return data.get_x()`. A teammate wants relaxed layering everywhere. What do you gain, what do you risk, and is there a middle path?

    ??? note "Answer"
        You gain: no pass-through functions and one step fewer per request. You risk screens depending on the data layer, and people skipping the business layer where a rule applies. Middle path: allow skips only for plain reads with no rule, write that down, and send every write and every rule through the business layer.

## Further reading

- [Brian Foote and Joseph Yoder: Big Ball of Mud](http://www.laputan.org/mud/), the 1997 paper that named the shape, with the forces that produce it.
- [Microsoft Azure Architecture Center: N-tier architecture style](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier), on layers and tiers, closed and open layers.
- [Martin Fowler: Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html), on the three layers, and why to split by business area first in bigger apps.
- [Shopify Engineering: Deconstructing the Monolith](https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity), how one very large app became a modular monolith.
- [Martin Fowler: Monolith First](https://martinfowler.com/bliki/MonolithFirst.html), the short case for starting with one app.
