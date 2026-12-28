---
title: "Structural patterns: adapter, decorator, facade, proxy and friends"
course: software-engineering-essentials
topic: design-patterns
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 11.md (05:32 to 06:29, 08:50 to 09:02, 13:13 to 14:37, 15:19 to 26:13, 27:53 to 36:46, 49:15 to 57:30)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 12.md (09:59 to 11:54, 103:30 to 116:21)
  - School/Software Engineering Essentials/Quiz 3_Design Patterns - Rubric.md (which patterns were asked, checking only)
  - School/Software Engineering Essentials/Final Interview prep.html (the list of ten patterns, checking only)
  - Gamma, Helm, Johnson and Vlissides, Design Patterns, 1994 (cited by name only)
  - refactoring.guru structural patterns pages, including each page's "Relations with other patterns" (intents checked)
  - github.com/ASU-MICS-2028/se-company-a-capstone backend/app/predictor.py (lines 1 to 4), backend/README.md (line 27)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/adr/005-design-patterns.md (lines 11 to 14, dev branch)
---

# Structural patterns: adapter, decorator, facade, proxy and friends

## What you'll learn

How Adapter, Decorator, Proxy and Facade fit pieces of code together without rewriting them, each in small runnable Python, and how to tell them apart when they look alike. Composite, Bridge and Flyweight come in short.

## Before you start

[What design patterns are](01-what-design-patterns-are.md) explains what a pattern is, the three families, interfaces and how to read a class diagram. This lesson assumes you can read a small Python class.

## A new charge controller on a Monday

Akpene Agbenyo rents out solar lanterns from her shop in Kadjebi. Customers take a charged lantern home for a few nights and bring it back to be charged again. A small app on a laptop keeps track, and it reads each lantern's charge from a charge controller, the box that manages charging the batteries.

One Monday the controller burns out, and the only replacement in town is a different make. Its software library (the code the maker gives you to talk to it) has no `charge_percent()` method like the old one. It has `status()`, which reports milliamp-hours (how much charge the battery holds) in a dictionary: `{"mah": 1640, "capacity_mah": 2000}`.

The app calls `charge_percent()` in eleven places, and nobody wants to touch them with customers waiting at the counter.

Over the next few weeks Akpene wants more: corrected readings, a day book of every reading, only her allowed to change what a customer owes, and one button for her assistant instead of four steps. How do you add all that without tearing up code that already works?

## What makes a pattern structural

The structural patterns are about how pieces of code are put together. Most are wrappers: you leave the original object alone, put a new object around it, and the program talks to the new object. refactoring.guru's "Relations with other patterns" notes compare them by the wrapper's job, which is the easiest way to keep them apart. Does the wrapper offer different methods, do an extra job, guard the object, or put one call in front of many objects?

## Adapter: making a part fit

An **adapter** is a small class that makes an object with the wrong interface look like the one your code expects. The app's eleven calls stay as they are, and so does the maker's library; only the new class knows both.

```python
class OldController:
    def charge_percent(self):
        return 72


class NewController:  # the maker's library: milliamp-hours, in a dictionary
    def status(self):
        return {"mah": 1640, "capacity_mah": 2000}


class NewControllerAdapter:
    def __init__(self, controller):
        self.controller = controller

    def charge_percent(self):
        s = self.controller.status()
        return round(100 * s["mah"] / s["capacity_mah"])


def check(controller):  # the shop's code: it only knows charge_percent()
    return f"Lantern is {controller.charge_percent()}% charged"


print(check(OldController()))                         # Lantern is 72% charged
print(check(NewControllerAdapter(NewController())))   # Lantern is 82% charged
```

Where the app creates its controller, one line becomes `NewControllerAdapter(NewController())`. That's the whole fix.

**Figure CD-1:** the adapter makes the new controller fit the interface the shop's code expects.

```mermaid
classDiagram
    class Controller {
        <<interface>>
        +charge_percent() int
    }
    class OldController {
        +charge_percent() int
    }
    class NewControllerAdapter {
        -controller
        +charge_percent() int
    }
    class NewController {
        +status() dict
    }
    Controller <|.. OldController
    Controller <|.. NewControllerAdapter
    NewControllerAdapter --> NewController : wraps
    ShopCode --> Controller : calls charge_percent()
```

Python doesn't make you write the `Controller` interface down: anything with a `charge_percent()` method will do.

If Akpene had written the controller code herself, she'd rename the method and be done. The adapter earns its place because the maker's library isn't hers to change.

## Decorator: an extra job, same shape

Two weeks later Akpene finds, with a meter, that the new controller reads 3 points high. She also wants every reading copied into a day book.

One way is a subclass (a class that inherits from another and changes some of its methods) for each mix: `CalibratedController`, `LoggedController`, `LoggedCalibratedController`, and all three again for the old make. Two extras on two makes is already six classes, and each new extra more than doubles the count.

A **decorator** wraps an object, keeps exactly the same interface, does its extra job and passes the call on. Because it looks the same as what it wraps, you can stack decorators in any order.

```python
class Controller:
    def __init__(self, reading):
        self.reading = reading

    def charge_percent(self):
        return self.reading


class Calibrated:  # this make reads 3 points high
    OFFSET = 3

    def __init__(self, inner):
        self.inner = inner

    def charge_percent(self):
        return self.inner.charge_percent() - self.OFFSET


class Logged:  # writes every reading in the day book
    def __init__(self, inner, book):
        self.inner = inner
        self.book = book

    def charge_percent(self):
        p = self.inner.charge_percent()
        self.book.append(p)
        return p


book = []
c = Logged(Calibrated(Controller(82)), book)
print(c.charge_percent(), book)    # 79 [79]

book = []
c = Calibrated(Logged(Controller(82), book))
print(c.charge_percent(), book)    # 79 [82]
```

Both stacks report 79%, but look at the day books. With `Logged` on the outside, it writes the corrected figure. With `Logged` inside, next to the controller, it writes the raw 82.

Neither order is wrong, but if Akpene wants to show the maker that the controller reads high, only the second day book proves it. So choose the order on purpose and test it.

## Proxy: same shape, but it decides who gets through

Then a customer's account drops from 5 nights unpaid to none overnight, and nobody can say how. Akpene decides that her assistant can add nights but only she can change a total.

A **proxy** stands in front of an object, with the same interface, and controls access to it: the caller thinks it's talking to the real object, and the proxy decides whether, when or how the call reaches it.

```python
class Ledger:
    def __init__(self):
        self.nights = {}

    def add(self, customer, nights):
        self.nights[customer] = self.nights.get(customer, 0) + nights

    def set(self, customer, nights):  # fix a mistake
        self.nights[customer] = nights


class GuardedLedger:  # same methods, but it checks who is asking
    def __init__(self, ledger, role):
        self.ledger = ledger
        self.role = role

    def add(self, customer, nights):
        self.ledger.add(customer, nights)

    def set(self, customer, nights):
        if self.role != "owner":
            raise PermissionError("only the owner can change a total")
        self.ledger.set(customer, nights)


ledger = Ledger()
helper = GuardedLedger(ledger, "assistant")
helper.add("C-017", 3)
helper.add("C-017", 2)
try:
    helper.set("C-017", 0)
except PermissionError as e:
    print(e)                # only the owner can change a total
print(ledger.nights)        # {'C-017': 5}
```

The assistant's screen only ever gets a `GuardedLedger`, and Akpene's gets one with the role `"owner"`. The ledger itself knows nothing about roles.

This is a protection proxy. refactoring.guru's proxy page lists other kinds: virtual (puts off making an expensive object until first use), remote (sends each call over the network) and caching (remembers answers). Network proxy servers, in the Cloud Computing lesson on [load balancers and CDNs](../../cloud-computing/05-networking/02-load-balancers-and-cdns.md), get their name from the same job of standing in front of something.

Side by side, the decorator and proxy code look alike: a class holding another object, with the same methods. A decorator adds a job the caller asked for. A proxy controls access to the real object (whether, when or how), and often creates or manages that object itself.

## Facade: one call for the assistant

By now the assistant's job for each rental is: check the lantern is charged enough, mark it as out, add the nights to the customer's account and tell them their total. New assistants get the order wrong.

A **facade** is one simple class in front of a group of objects (a subsystem) that does a common job in one call. The rules stay in the parts; the facade knows which parts to call, and in which order.

```python
class Charger:
    MIN_CHARGE = 80

    def ready(self, lantern):
        return lantern["charge"] >= self.MIN_CHARGE


class Stock:
    def __init__(self):
        self.out = set()

    def take(self, lantern):
        self.out.add(lantern["id"])


class Ledger:
    def __init__(self):
        self.nights = {}

    def add(self, customer, nights):
        self.nights[customer] = self.nights.get(customer, 0) + nights


class Shop:  # the facade: one call for the assistant
    def __init__(self):
        self.charger = Charger()
        self.stock = Stock()
        self.ledger = Ledger()

    def rent_lantern(self, customer, lantern, nights):
        if not self.charger.ready(lantern):
            return f"{lantern['id']}: needs charging first"
        self.stock.take(lantern)
        self.ledger.add(customer, nights)
        return f"{customer}: {lantern['id']}, {self.ledger.nights[customer]} nights unpaid"


shop = Shop()
print(shop.rent_lantern("C-017", {"id": "L-04", "charge": 91}, 3))
print(shop.rent_lantern("C-017", {"id": "L-09", "charge": 64}, 2))
print(shop.rent_lantern("C-017", {"id": "L-11", "charge": 88}, 2))
# C-017: L-04, 3 nights unpaid
# L-09: needs charging first
# C-017: L-11, 5 nights unpaid
```

The assistant's screen knows one method, `rent_lantern`. The 80% rule (made up for the example) lives in `Charger`, so changing it touches neither the facade nor the screen. Her month-end report can still read the `Ledger` directly.

A facade that collects every new job because it's handy ends up hard to change and hard to test, so give each job its own small facade.

## Three more, in short

### Composite: treat one and many the same

Akpene's lanterns charge on a rack of shelves. She wants to know how much energy is stored in one lantern, one shelf or the whole rack, with the same call.

**Composite** builds objects into a tree and treats a single item and a group the same way. A `Lantern` has a `stored_wh()` (watt-hours). A `Shelf` holds lanterns and a `Rack` holds shelves, and each adds up its children's `stored_wh()`. The calling code needs no loop or type check for each level. It only makes sense when your data really nests.

### Bridge: two things that change separately

Akpene's app has two kinds of charge check: the morning check before lanterns go out, and the check when one comes back. It has three makes of controller. A class for every mix gives 2 × 3 = 6 classes, and a fourth make takes it to 8.

**Bridge** splits the class into two families, the abstraction (the kinds of check) and the implementation (the controller makes), so each can grow on its own. Each check holds a controller and calls it through one interface: 2 + 3 = 5 classes, and a fourth make adds one.

On paper Bridge and Adapter look alike. refactoring.guru's comparison puts the difference in timing: you design a Bridge in before the two families exist, so they can grow apart, while an Adapter is something you add later to make parts that already exist work together.

### Flyweight: share what many objects have in common

**Flyweight** saves memory by keeping the data many objects share in one place, while each object keeps only what is its own. It came up in the course only as a contrast with Prototype.

## Telling them apart

| Pattern | What it wraps | Interface the caller sees | What it's for |
|---|---|---|---|
| Adapter | One object | A different one: the one your code expects | Fitting a part that doesn't match |
| Decorator | One object | The same one | Extra jobs, in any mix and order |
| Proxy | One object | The same one | Controlling access: whether, when, how |
| Facade | Many objects | A new, smaller one | One easy call for a common job |
| Composite | A tree of objects | The same one for a leaf and a group | Treating one and many alike |
| Bridge | Two families of classes | One interface between them | Two things that change separately |

## In the course

Structural patterns were taught mostly through student presentations, with the lecturer commenting after each. In Lecture 11, a student presented Proxy (05:32) and summed up: Adapter changes the interface, Decorator adds behaviour, Proxy guards access (08:50). The lecturer asked why Proxy is structural and answered himself (14:06). After the Adapter talk (15:19 to 26:13) he said students should be able to justify why it's structural too. After the Composite talk he asked whether it makes sense for an object with no children; it doesn't (33:53). Bridge was the second half of a talk on Abstract Factory and Bridge (54:48 to 56:59), with nothing added by the lecturer. In Lecture 12 the lecturer took Facade (09:59): simpler code for the caller, and subsystems that can change without breaking it. Flyweight came up only as a contrast with Prototype (103:30), and a student presented Decorator (106:59 to 110:59). Quiz 3 had riddles for Adapter and Decorator, and all four main patterns here were on the lecturer's list of ten for the final interview.

In the final project, both companies used a structural idea in their own code:

- Company A built Twɛn, a virtual queue for outpatient departments that keeps working offline. For a patient's wait, the queue asks one method, `predict(snapshot)` (the state of the queue at that moment), and never knows which adapter answered: a naive rule, M/M/c (a queueing formula for one queue served by several staff) or a learned model. If the adapter fails or gives a bad range, the naive rule answers instead. "Port" and "adapter" are the words of the [hexagonal architecture style](../05-software-architecture/04-event-driven-serverless-and-hexagonal.md). In the book's sense only the learned-model adapter is an Adapter, since it wraps a scikit-learn model; the naive rule and M/M/c are other ways of filling the same port. The gain is the same as Akpene's: the caller doesn't change when a part does. [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare, service reminders and checked mechanics for drivers in Accra. Their design record on patterns says each module's `repository.py` wraps SQLAlchemy queries (SQLAlchemy is a Python library for talking to databases) behind methods such as `get_vehicle(owner_id, vehicle_id)`, and services never build queries. That keeps SQL in one place and lets tests swap in fake data. The team calls it the Repository pattern. It isn't one of the Gang of Four's 23 (it's in Martin Fowler's 2002 catalogue for business software), but it works a lot like a facade: a few simple methods in front of a complicated subsystem, here the database. [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- The structural patterns are mostly wrappers; ask what job the wrapper does.
- Use Adapter for parts you can't change; for your own code, rename the method instead.
- Stacked decorators give different results in different orders.
- A facade keeps the rules in its parts and leaves the parts reachable; split it before it collects every job.
- Composite only pays off when the data really nests. Bridge is designed in before the two families grow.

**Definitions**

- **Structural pattern**: a pattern about how objects are combined into larger pieces.
- **Adapter**: a class that wraps an object and makes its interface match the one the caller expects.
- **Decorator**: a wrapper with the same interface as the object it wraps, which does an extra job and passes each call on.
- **Proxy**: a stand-in with the same interface as the real object, which controls whether, when or how calls reach it.
- **Facade**: one simple class that does a common job by calling a group of other objects in the right order.
- **Composite**: a tree of objects where a single item and a group answer the same methods.
- **Bridge**: a design that splits a class into two families, abstraction and implementation, so each can grow on its own.
- **Flyweight**: a design that keeps data shared by many objects in one place to save memory.

**Practice questions**

1. Akpene buys a third make of controller. Its library has one method, `volts()`, and the maker's sheet says 3.0 volts means empty and 4.2 volts means full, rising evenly in between. Write an adapter so the shop's code can keep calling `charge_percent()`.

    ??? note "Answer"
        ```python
        class VoltsAdapter:
            def __init__(self, controller):
                self.controller = controller

            def charge_percent(self):
                v = self.controller.volts()
                return round(100 * (v - 3.0) / (4.2 - 3.0))
        ```
        A reading of 3.6 volts gives 50. The shop's eleven calls don't change, and neither does the maker's library.

2. A classmate wraps the controller in a class called `CheckedController` with the same `charge_percent()` method. It refuses to give a reading at all unless the controller was tested against a known battery that morning. Is that a decorator or a proxy? Explain your choice.

    ??? note "Answer"
        A proxy, and a protection proxy in particular. It has the same shape as a decorator, but it doesn't add a job to the reading. It controls whether the call reaches the real controller at all. A decorator would let every call through and do its extra job, such as taking 3 points off.

3. A year on, `Shop` has methods for renting, returns, repairs, staff passwords and the month-end report, and it's 900 lines long. What has gone wrong, and what would you do?

    ??? note "Answer"
        It has become the place every new job lands, so one change to repairs means reading and retesting code about rentals and passwords too. Split it by job: keep `Shop.rent_lantern` for the assistant, and give repairs and staff accounts small facades of their own. The parts behind them don't need to change.

## Further reading

- [refactoring.guru: structural patterns](https://refactoring.guru/design-patterns/structural-patterns), with a page, diagrams and a "Relations with other patterns" section for each one.
- [refactoring.guru: Proxy](https://refactoring.guru/design-patterns/proxy), with the kinds of proxy.
- [Martin Fowler: Repository](https://martinfowler.com/eaaCatalog/repository.html), the short catalogue entry for the pattern Company B used.
- [Alistair Cockburn: Hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/), the original write-up of ports and adapters.
- [Mermaid: class diagram syntax](https://mermaid.js.org/syntax/classDiagram.html), for drawing your own.
