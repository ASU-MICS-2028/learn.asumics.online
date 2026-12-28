---
title: "What design patterns are, and the creational ones"
course: software-engineering-essentials
topic: design-patterns
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 10.md (L333 to L436, L1336 to L1346)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 11.md (19:56 to 26:17, 49:15 to 66:40)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 12.md (02:11 to 09:04, 31:15 to 38:13, 54:16 to 57:02)
  - School/Software Engineering Essentials/Quiz 3_Design Patterns - Rubric.md (patterns asked only)
  - School/Software Engineering Essentials/Final Interview prep.html (the list of 10 patterns)
  - Gamma, Helm, Johnson and Vlissides, Design Patterns (1994), cited only
  - github.com/ASU-MICS-2028/se-company-a-capstone backend/app/predictor.py (lines 134 to 135)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/adr/005-design-patterns.md (dev branch)
---

# What design patterns are, and the creational ones

## What you'll learn

What a design pattern is, how the 23 classic patterns fall into three families, and the five for creating objects: Singleton, Factory Method and Builder in detail, Abstract Factory and Prototype briefly.

## Before you start

You should be able to read a little Python. A **class** is a template for making objects, and each object made from it is an **instance**. [Drawing a system](../01-software-engineering-basics/03-modelling-a-system.md) introduced UML diagrams; this lesson adds the class diagram.

## Three problems Obenewaa keeps solving

Obenewaa Nsiah is the purchasing clerk at a cocoa buying shed in Worawora. Farmers bring sacks of dried beans; she weighs each sack, checks how wet the beans are, and prints a receipt. By the end of last season, the small Python app she wrote for this had three sore spots:

- Five parts of the code each loaded the farmer register from a file, so the app held five copies, and a farmer added on one screen was missing from the other four.
- The main shed has a digital scale on a cable. The roadside buying point uses a hanging spring balance, and the clerk types the reading in. So `if scale_type == "digital": ... else: ...` was copied into every function that weighs anything.
- Her receipt was made with `Receipt("F-0412", 3, 192.1, 7.1, "", None, True)`. Nobody, Obenewaa included, could remember which number was which.

Programmers everywhere hit these same three problems, and each has a known fix with a name. So what is a "known fix with a name", and how do you tell which one you need?

## A design pattern: a named fix for a problem that keeps coming back

A **design pattern** is a description of a design problem that keeps turning up, and of a way of arranging classes and objects that solves it. It's a blueprint, not code. You learn the idea and write your own version for your own problem.

The book that made patterns popular is *Design Patterns* (1994) by Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, known as the Gang of Four, or GoF. They described 23 patterns and said every pattern has four essential elements: a name, the problem, the solution and the consequences.

- The name lets a team talk about a design in a word: "make the register a Singleton" is a whole design discussion.
- The problem says when you'd reach for the pattern, and what goes wrong without it.
- The solution says which classes and objects take part, what each is responsible for, and how they work together.
- The consequences are what you gain and what it costs. Every pattern costs something, often more classes or a less direct path through the code.

An **architecture style** (layered, microservices and so on) is the shape of a whole system, a level above patterns. An **algorithm** (a step-by-step method for one computing job) and a **data structure** (a way of storing data so it's quick to use, covered in [Choosing data structures](04-choosing-data-structures.md)) sit below.

## The three families

| Family | The question it answers | Patterns |
|---|---|---|
| Creational | How do objects get made, without the code that uses them depending on the exact class? | Singleton, Factory Method, Abstract Factory, Builder, Prototype |
| Structural | How do classes and objects fit together into bigger parts? | Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy |
| Behavioural | Which object does which job? | Chain of Responsibility, Command, Interpreter, Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, Visitor |

Obenewaa's three problems are all about making objects, so all three answers are creational, the family this lesson covers. [Structural patterns](02-structural-patterns.md) and [Behavioural patterns](03-behavioural-patterns.md) cover the other two.

## Singleton: exactly one, shared by everyone

The problem: some things should exist once. Obenewaa's farmer register is slow to load, and two copies can disagree, which is how a farmer went missing from four screens.

The solution: the class itself makes sure there is only ever one instance, and hands that same instance to anyone who asks. In Python you can do this in `__new__`, the method that runs before a new object is set up. Inside it, `super().__new__(cls)` asks Python's normal machinery for a new, empty object; the class only does that the first time.

```python
class FarmerRegister:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.farmers = {"F-0412": "Kwaku Gyekye", "F-0977": "Kumiwaa Amoakohene"}
        return cls._instance


a = FarmerRegister()
b = FarmerRegister()
print(a is b, len(b.farmers))
# True 2
```

`a is b` checks that both names point at the same object.

### What Singleton costs

Singleton is often called one of the most overused of the 23, and its consequences show why. It gives one instance, but any part of the program can also reach it without being handed it, which makes it a global variable in disguise.

A function's inputs don't show that it reads or changes the register, so when the register holds something wrong, you search the whole program for who wrote it.

Tests stop being independent. Here are two tests, each of which passes when run alone:

```python
# continues from the block above
def test_add_farmer():
    register = FarmerRegister()
    register.farmers["F-1203"] = "Test Farmer"
    assert len(register.farmers) == 3


def test_new_shed_has_two_farmers():
    assert len(FarmerRegister().farmers) == 2


for test in (test_add_farmer, test_new_shed_has_two_farmers):
    try:
        test()
        print(test.__name__, "passed")
    except AssertionError:
        print(test.__name__, "FAILED")
# True 2  (printed by the block above)
# test_add_farmer passed
# test_new_shed_has_two_farmers FAILED
```

The first test's farmer is still in the shared register when the second runs. Swap the order and both pass.

Two **threads** (parts of a program running at the same time) can both create an instance unless a lock guards the check.

The usual fix keeps the "one" and drops the "reach it from anywhere": make one register when the app starts and pass it to the parts that need it. A test can then pass in a fresh one.

## Factory Method: let a subclass choose what to make

The problem: code that uses an object shouldn't also have to know which exact class to build. With Obenewaa's `if scale_type` checks everywhere, a third kind of scale means editing every one.

A first step is to put the choice in one place. A dictionary maps a name to a class, and one function looks the name up:

```python
class DigitalScale:
    def read_kg(self):
        return 64.2  # in real life, read from the scale's cable


class SpringBalance:
    def __init__(self, typed):
        self.typed = typed  # what the clerk typed in

    def read_kg(self):
        return float(self.typed)


SCALES = {"digital": DigitalScale, "spring": SpringBalance}


def scale_by_name(name, *args):
    return SCALES[name](*args)  # an unknown name raises KeyError at once


print(scale_by_name("spring", "63.8").read_kg())
# 63.8
```

`*args` passes any extra values (here the typed reading) on to the class. This is usually called a **simple factory**: one place that picks and builds the right class. It isn't one of the Gang of Four's 23.

The Gang of Four's **Factory Method** goes a step further. A base class does the shared work and calls a method to get the object it needs. Each **subclass** (a class that inherits from the base class and can replace some of its methods) overrides that one method to decide what gets made. The base class has no scale of its own, so its version raises `NotImplementedError`, Python's way of saying "a subclass must fill this in".

```python
# continues from the block above
class BuyingPoint:
    def make_scale(self):
        raise NotImplementedError

    def weigh_sack(self):
        kg = self.make_scale().read_kg()
        return f"{type(self).__name__}: sack weighs {kg} kg"


class MainShed(BuyingPoint):
    def make_scale(self):
        return DigitalScale()


class Roadside(BuyingPoint):
    def __init__(self, typed):
        self.typed = typed

    def make_scale(self):
        return SpringBalance(self.typed)


for point in (MainShed(), Roadside("63.8")):
    print(point.weigh_sack())
# 63.8  (printed by the block above)
# MainShed: sack weighs 64.2 kg
# Roadside: sack weighs 63.8 kg
```

`weigh_sack` never names a kind of scale. A new buying point with a new scale is one new subclass; `BuyingPoint` doesn't change.

In a **class diagram**, each box is a class with its methods. A solid line with a hollow triangle means "inherits from", a dashed line with a hollow triangle means "fits this interface", and a dashed arrow means "creates". `Scale` isn't a Python class here; it stands for "anything with a `read_kg` method", which is called an **interface**.

```mermaid
classDiagram
    class BuyingPoint {
        +make_scale() Scale
        +weigh_sack() str
    }
    class MainShed {
        +make_scale() Scale
    }
    class Roadside {
        +make_scale() Scale
    }
    class Scale {
        <<interface>>
        +read_kg() float
    }
    BuyingPoint <|-- MainShed
    BuyingPoint <|-- Roadside
    Scale <|.. DigitalScale
    Scale <|.. SpringBalance
    MainShed ..> DigitalScale : creates
    Roadside ..> SpringBalance : creates
```

The cost is one subclass per kind of product, and a reader has to look in two places to see what `weigh_sack` really uses. With one kind of scale, a plain `DigitalScale()` is better.

## Builder: put a complicated object together step by step

The problem: some objects have many parts that arrive at different times. Obenewaa's receipt needs the farmer's ID, every sack's weight and a moisture reading (how wet the beans are, from a meter). Keyword arguments (`moisture=7.1`) fix "which number is which" for small objects. Builder helps when the parts come one at a time and the whole must be checked before use: the sacks come off the scale one by one, the moisture reading comes later, and a receipt with no moisture reading must never be printed.

The solution: a separate builder object collects the parts through small, named steps, then makes the finished object in one `build()` call that checks everything. `@dataclass` writes the `Receipt` class's set-up code from the listed fields, and `frozen=True` stops anyone changing them later.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Receipt:
    farmer_id: str
    sacks_kg: tuple
    moisture: float


class ReceiptBuilder:
    def __init__(self, farmer_id):
        self.farmer_id = farmer_id
        self.sacks_kg = []
        self.moisture = None

    def add_sack(self, kg):
        self.sacks_kg.append(kg)
        return self

    def set_moisture(self, percent):
        self.moisture = percent
        return self

    def build(self):
        if not self.sacks_kg:
            raise ValueError("no sacks weighed")
        if self.moisture is None:
            raise ValueError("moisture not measured")
        return Receipt(self.farmer_id, tuple(self.sacks_kg), self.moisture)


receipt = (ReceiptBuilder("F-0412")
           .add_sack(64.2).add_sack(63.9).add_sack(64.0)
           .set_moisture(7.1).build())
print(receipt.sacks_kg, round(sum(receipt.sacks_kg), 1))

try:
    ReceiptBuilder("F-0977").add_sack(62.5).build()
except ValueError as err:
    print("Refused:", err)
# (64.2, 63.9, 64.0) 192.1
# Refused: moisture not measured
```

Each step returns the builder (`return self`), so the calls can be chained. `build()` refuses an unfinished receipt, and because `Receipt` is frozen, nobody can change it once it's made.

The Gang of Four's version adds a **director**, a class that runs the steps in order. The director runs the same steps, and handing it a different builder gives a different result. Many real builders skip it, as this one does. The cost is a second class to keep in step with the first.

## Abstract Factory and Prototype, briefly

**Abstract Factory** makes a family of objects that must match. Say the app prints a receipt and plays a voice message, in English or in Twi. A Twi receipt with an English message would be wrong, so there's one factory per language, each with `make_receipt_text()` and `make_voice_message()`, picked once at start-up. The cost: a new kind of product means a new method on every factory.

**Prototype** makes a new object by copying a set-up one. When a farmer brings twelve sacks, every sack's record shares the farmer, the farmers' society the shed buys through, and the date, so you set up one record and copy it. The trap is how deep the copy goes. A **shallow copy** copies the outer object but shares anything inside it, like a list. A **deep copy** copies the inside too.

```python
import copy

template = {"farmer": "F-0412", "society": "Worawora North", "date": "2026-11-03", "deductions": []}

shallow = [copy.copy(template) for _ in range(3)]
shallow[2]["deductions"].append("wet sack")
print([s["deductions"] for s in shallow])

template["deductions"].clear()  # the shallow copies changed the template's list too, so empty it
deep = [copy.deepcopy(template) for _ in range(3)]
deep[2]["deductions"].append("wet sack")
print([d["deductions"] for d in deep])
# [['wet sack'], ['wet sack'], ['wet sack']]
# [[], [], ['wet sack']]
```

With shallow copies, one wet sack put a deduction on all three records, because they share one list.

## In the course

Lecture 10 (L333 to L436 in the notes, which have no timestamps) introduced a pattern as a reusable blueprint for a recurring design problem, below architecture styles. Later (L1336 to L1346) the Gang of Four's catalogue was listed as three families and 23 patterns, and Singleton was called "one of the most abused design patterns" (L1340 to L1341). The rest came through student presentations with the lecturer commenting. In Lecture 11 a student presented Singleton (19:56 to 26:17) and the lecturer came back to its overuse (23:12); Abstract Factory and Builder followed (49:15 to 66:40). In Lecture 12 the lecturer took Singleton again (02:11 to 09:04), warning that you lose track of which classes touch it, and students presented Prototype (31:15 to 38:13) and Factory Method (54:16 to 57:02). Quiz 3 on 16 November had five name-the-pattern riddles, three of them creational, and Singleton, Factory Method and Builder were on the list of 10 patterns for the final interview.

In the final project:

- Company A's Twɛn backend picks its wait-time estimator by name, a simple factory. Lines 134 to 135 of `backend/app/predictor.py` hold `ADAPTERS = {"naive": Naive, "mmc": MMc, "gbm": Learned}` (the name comes from a design in the next lesson) and build the one the `PREDICTOR` setting names when the app starts (`gbm` if it's missing). The comment says "an unknown name stops the app at start-up", like the `KeyError` in `scale_by_name`. [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B wrote ADR-005, "Design patterns in use", on 24 November 2026. An ADR (architecture decision record) is a short note of a design choice and why it was made. It says the team "needs a shared vocabulary for code review", sets the rule "We only document patterns the code actually uses", and says reviewers can point at a named pattern. It names three, including Repository and Strategy (the next two lessons). [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- A design pattern is a named fix for a design problem that keeps coming back, described by its name, problem, solution and consequences. The GoF's 23 fall into creational (5), structural (7) and behavioural (11).
- Singleton gives one shared instance and also hidden global access, which makes code hard to trace and tests depend on each other. Making one object at start-up and passing it in is often better.
- A simple factory picks a class by name; Factory Method lets subclasses choose; Builder collects parts and checks them in `build()`; Abstract Factory makes matching sets; Prototype copies, and a shallow copy shares what's inside.

**Definitions**

- **Design pattern**: a description of a recurring design problem and a way of arranging classes and objects to solve it.
- **Singleton**: a class that allows only one instance and gives everyone access to it.
- **Simple factory**: one function or class that picks and builds the right class, often from a name. Not one of the GoF 23.
- **Factory Method**: a base class calls a method to get an object, and subclasses override that method to choose which class is made.
- **Builder**: a separate object that collects another object's parts step by step, often checking them before it hands the object over.
- **Abstract Factory**: an object that makes a family of related products that must match.
- **Shallow copy**: a copy that shares the objects inside the original. A **deep copy** copies those too.

**Practice questions**

1. A school's `MarkSheet` has a score per subject and a head teacher's signature. Scores are entered one subject at a time over a week, and a sheet must never be printed without the signature. Which creational pattern fits, and why not Prototype?

    ??? note "Answer"
        Builder. The parts arrive over time, and `build()` can check that all scores and the signature are in before the sheet exists. Prototype copies a set-up object; it can't refuse an unfinished sheet.

2. A developer makes the app's settings a Singleton so any function can call `Settings()`. A month later, a test that changes the currency to "USD" makes three other tests fail, but only when it runs first. What happened, and what would you change?

    ??? note "Answer"
        The tests share one `Settings` instance, so the first test's currency is still there for the others. Make one `Settings` when the app starts and pass it in, so each test can pass its own.

3. A ride app has `if city == "Accra": AccraFares() elif city == "Kumasi": KumasiFares()` in four places. What is the smallest change that removes the repeats, and when would you go further to Factory Method?

    ??? note "Answer"
        A simple factory: `FARES = {"Accra": AccraFares, "Kumasi": KumasiFares}` and one function that looks the city up. Go to Factory Method when each city is already a subclass of a shared base class; each then overrides one `make_fares()` method.

## Further reading

- [Refactoring Guru: creational patterns](https://refactoring.guru/design-patterns/creational-patterns), with a page and diagrams for each of the five.
- [Python Patterns Guide: the Singleton pattern](https://python-patterns.guide/gang-of-four/singleton/), on why Python rarely needs it.
- [Python docs: the copy module](https://docs.python.org/3/library/copy.html), on shallow and deep copies.
