---
title: "Behavioural patterns: observer, strategy, state and friends"
course: software-engineering-essentials
topic: design-patterns
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 10.md (L832 to L884, L913 to L1001)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 11.md (01:45 to 13:09, 31:06 to 33:25, 40:33 to 51:25, 58:28 to 67:55)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 12.md (41:01 to 46:49, 54:16 to 79:25, 83:13 to 84:03, 93:47 to 101:38, 111:05 to 116:21)
  - School/Software Engineering Essentials/Final Interview prep (list of ten patterns, Template Method not presented; topic only)
  - School/Software Engineering Essentials/Quiz 3 rubric (riddle topics only)
  - github.com/ASU-MICS-2028/se-company-b-capstone (docs/adr/005-design-patterns.md lines 16 to 19)
  - github.com/ASU-MICS-2028/se-company-a-capstone (decisions/2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md lines 30, 31, 45, 64)
  - Gamma, Helm, Johnson and Vlissides, Design Patterns (1994), behavioural patterns chapter; refactoring.guru behavioural patterns (intents and cons checked)
---

# Behavioural patterns: observer, strategy, state and friends

## What you'll learn

Observer, Strategy, State and Template Method in depth, each with a small Python program, then six more in a paragraph each.

## Before you start

Read [What design patterns are, and the creational ones](01-what-design-patterns-are.md) first: it explains what a pattern is and where the Gang of Four's three families come from. You need a little Python: classes, methods, inheritance (a subclass taking over a parent class's methods and changing some) and passing a function as a value.

## Enyonam's library

Enyonam Dzokoto retired from teaching and turned two rooms of her house in Peki into a lending library for pupils from the junior high schools (JHS) nearby. She learnt enough Python on a weekend course to write its app herself.

Her first app had one class, `Library`, and everything went inside it. When a book came back, `return_book` checked the waiting list, sent an SMS, added to the month's count and changed the copy's status. Every method began with `if status == "on shelf": ... elif status == "on loan": ...`.

Then she wanted small changes: tell the parents' WhatsApp group about returns, let pupils sitting exams jump the waiting list, stop lending books that are at the binder. Each change meant opening the same big methods. Which parts of this code should have been split apart, and how?

The Gang of Four called patterns for this kind of problem behavioural: they decide who does what, and how objects tell each other something happened. Most pull one piece of behaviour out of a big class into its own small object.

## Observer: tell everyone who asked

**Observer** lets one object (the subject) keep a list of observers, also called subscribers, and tell all of them when something happens. The subject doesn't know what they'll do, only that they asked to hear.

Here the returns desk is the subject, and the SMS sender and the monthly count are observers. The WhatsApp message becomes one more function to subscribe; `book_returned` never changes.

```python
class ReturnsDesk:
    """The subject: it keeps a list of who wants to hear about returns."""

    def __init__(self):
        self._subscribers = []

    def subscribe(self, notify):
        self._subscribers.append(notify)

    def unsubscribe(self, notify):
        self._subscribers.remove(notify)

    def book_returned(self, title):
        for notify in self._subscribers:
            notify(title)


waiting_lists = {"Things Fall Apart": ["Edinam", "Elikem"]}
returns_this_month = []


def text_next_pupil(title):
    names = waiting_lists.get(title)
    if names:
        print(f"SMS to {names[0]}: '{title}' is back. Collect it by Friday.")


def count_return(title):
    returns_this_month.append(title)
    print(f"Returns so far this month: {len(returns_this_month)}")


desk = ReturnsDesk()
desk.subscribe(text_next_pupil)
desk.subscribe(count_return)
desk.book_returned("Things Fall Apart")
# SMS to Edinam: 'Things Fall Apart' is back. Collect it by Friday.
# Returns so far this month: 1

desk.unsubscribe(text_next_pupil)  # the SMS bundle has run out
desk.book_returned("Anowa")
# Returns so far this month: 2
```

Two things go wrong in practice. First, the subject calls each observer in turn while the caller waits. If the monthly count went to a shared online spreadsheet over a weak signal, Enyonam would stand at the desk for half a minute per return. Give a slow observer a queue and let a separate worker empty it: publish-subscribe, covered in the Cloud Computing lesson on [event-driven design](../../cloud-computing/07-serverless-and-events/02-event-driven-design.md).

Second, the subject holds on to every subscriber, so a screen that never unsubscribes stays in memory after it closes.

## Strategy: swap the rule, keep the code

**Strategy** puts each way of doing one job behind the same shape, so the code that needs the job (the context) can be handed any of them.

Enyonam's job is "who gets this book next?". Most of the year it's first come, first served. Before the BECE (the exam that ends junior high), she wants JHS 3 pupils first. The wrong way is an `if rule == "first come": ... elif ...` chain that grows a branch with every new rule. The fix:

```python
from dataclasses import dataclass


@dataclass
class Request:
    pupil: str
    form: str       # "JHS 1", "JHS 2" or "JHS 3"
    day_asked: int  # day of the month they joined the list


def first_come(request):
    return request.day_asked


def exam_class_first(request):
    # False sorts before True, so JHS 3 pupils come first
    return (request.form != "JHS 3", request.day_asked)


def next_pupil(requests, rule):
    return min(requests, key=rule).pupil


waiting = [
    Request("Edinam", "JHS 1", 3),
    Request("Senyo", "JHS 2", 5),
    Request("Elikem", "JHS 3", 9),
]
print(next_pupil(waiting, first_come))        # Edinam
print(next_pupil(waiting, exam_class_first))  # Elikem
```

Each rule turns a request into a sort key (the value `min` compares). When Enyonam wants pupils who have never borrowed to go first, that's a new function with its own test, and `next_pupil` isn't opened: the open-closed principle, adding behaviour without editing code that works.

The Gang of Four's book writes each strategy as a class; in Python, `first_come` as a plain function does the work, the way `sorted(..., key=...)` takes its rule. If Enyonam only ever used first come, first served, one `min` call would do.

## State: let the copy decide what it can do

**State** gives an object one state object per situation it can be in, and hands every action to the current one. The object seems to change its behaviour, because its state object changed.

A copy can be on the shelf, on loan or at the binder. In the first app, adding "at the binder" meant editing every `if` chain and hoping none was missed. Here each state is a class; the base class refuses everything, and each state writes only the actions it allows:

```python
class CopyState:
    """What a copy does in a state. By default, every action is refused."""

    name = "?"

    def lend(self, copy, pupil):
        return f"Can't lend: the copy is {self.name}"

    def check_in(self, copy):
        return f"Can't check in: the copy is {self.name}"

    def send_for_repair(self, copy):
        return f"Can't send for repair: the copy is {self.name}"


class OnShelf(CopyState):
    name = "on the shelf"

    def lend(self, copy, pupil):
        copy.borrower, copy.state = pupil, OnLoan()
        return f"Lent to {pupil}"

    def send_for_repair(self, copy):
        copy.state = BeingRepaired()
        return "Sent to the binder"


class OnLoan(CopyState):
    name = "on loan"

    def check_in(self, copy):
        copy.borrower, copy.state = None, OnShelf()
        return "Back on the shelf"


class BeingRepaired(CopyState):
    name = "being repaired"

    def check_in(self, copy):
        copy.state = OnShelf()
        return "Back from the binder"


class Copy:
    def __init__(self, title):
        self.title, self.borrower, self.state = title, None, OnShelf()

    def lend(self, pupil):
        print(self.state.lend(self, pupil))

    def check_in(self):
        print(self.state.check_in(self))

    def send_for_repair(self):
        print(self.state.send_for_repair(self))


anowa = Copy("Anowa")
anowa.lend("Edinam")      # Lent to Edinam
anowa.lend("Elikem")      # Can't lend: the copy is on loan
anowa.send_for_repair()   # Can't send for repair: the copy is on loan
anowa.check_in()          # Back on the shelf
anowa.send_for_repair()   # Sent to the binder
anowa.lend("Elikem")      # Can't lend: the copy is being repaired
```

In the class diagram, hollow arrows point from subclasses to their parent, and the plain arrow means `Copy` holds a `CopyState`.

```mermaid
classDiagram
    class Copy {
        title
        borrower
        state
        lend(pupil)
        check_in()
        send_for_repair()
    }
    class CopyState {
        lend(copy, pupil)
        check_in(copy)
        send_for_repair(copy)
    }
    Copy --> CopyState : state
    CopyState <|-- OnShelf
    CopyState <|-- OnLoan
    CopyState <|-- BeingRepaired
```

Three states and three actions make nine cases. Decide each one in a table before you code, refusals included; the base class's default "can't" makes a forgotten case a refusal, the safer mistake. If states differ only in which moves they allow, a dictionary of allowed moves is shorter.

### Strategy or State?

`next_pupil` and `Copy` both hand their work to another object. Look at who changes it. Enyonam picks `exam_class_first` herself when exam term starts. She never picks a copy's state: `OnShelf.lend` puts `OnLoan` in its place when a pupil borrows. The waiting-list rules don't know each other, while `OnShelf` has to know `OnLoan` and `BeingRepaired`, as states usually do.

## Template Method: fix the steps, let subclasses fill some in

**Template Method** puts the outline of a job in one method of a parent class, which calls the steps in a fixed order. Subclasses fill in some steps but can't change the order.

Every donation Enyonam gets has a number, a label, a cover if it needs one, and a place. A paperback gets a spine sticker and a plastic cover; a newspaper gets a date stamp and goes on the rack.

```python
class Donation:
    """Every donated item goes through the same steps, in the same order."""

    next_number = 101

    def take_in(self, title):  # the template method
        number = Donation.next_number
        Donation.next_number += 1
        steps = [f"{number}: {title}", self.label()]
        if self.needs_cover():
            steps.append("cover in plastic")
        steps.append(self.shelve())
        print(", ".join(steps))

    def label(self):
        raise NotImplementedError  # every kind of item must say how

    def shelve(self):
        raise NotImplementedError

    def needs_cover(self):  # a hook
        return False


class Paperback(Donation):
    def label(self):
        return "spine sticker"

    def shelve(self):
        return "fiction shelf"

    def needs_cover(self):
        return True


class Newspaper(Donation):
    def label(self):
        return "date stamp on the front page"

    def shelve(self):
        return "newspaper rack (kept 3 months)"


Paperback().take_in("The Beautyful Ones Are Not Yet Born")
Newspaper().take_in("Daily Graphic, 2 March")
# 101: The Beautyful Ones Are Not Yet Born, spine sticker, cover in plastic, fiction shelf
# 102: Daily Graphic, 2 March, date stamp on the front page, newspaper rack (kept 3 months)
```

`Newspaper` must write `label` and `shelve` but says nothing about covers: `needs_cover` is a **hook**, a step that already works in `Donation`, which `Paperback` changes and `Newspaper` leaves alone. Numbering lives only in `take_in`, so no donation can skip it, unless a subclass overrides `take_in` itself.

`Paperback` is fixed when Enyonam writes it; a waiting-list rule is handed to `next_pupil` while the app runs. The more steps `take_in` has, the harder it is to keep every kind of donation in line with it, and an item that needs the steps in another order doesn't fit.

## Six more, in a paragraph each

The family also has **Iterator**, which walks through a collection without showing how it's stored (every Python `for` loop uses one). The other six:

The **Command** pattern turns a request into an object holding everything needed to carry it out, so you can queue it, log it, send it later or reverse it. With no data on Enyonam's phone, each tap could be saved as `Lend(copy=17, pupil="Edinam", at="16:05")` and sent when the signal returns. The price is an extra layer between the button and the code that does the work.

**Chain of Responsibility** passes a request along a line of handlers, each of which deals with it or passes it on. A request for a title could try Enyonam's shelves, then the JHS library down the road, then the district's book box. Nothing promises a request is handled, so put something at the end.

The **Mediator** pattern makes a group of objects talk through one object in the middle instead of to each other. On book-swap day, the drop-off, sorting and pick-up tables each report to one coordinator object, which tells the others what changed. Over time the coordinator can collect every rule of the day and become the hardest object to change.

The **Memento** pattern saves a snapshot of an object's insides to restore later, without the rest of the program seeing inside. Before Enyonam reorders the waiting lists for exam term, the app could keep a memento and restore it if parents complain; only the lists can read it. Taken before every small change, mementos eat memory, and something has to decide when old ones can go.

The **Visitor** pattern moves an operation out of a group of classes into its own class, so you can add operations without editing them. A condition check that flags torn pages, and a printed shelf list, could each be a visitor that goes to every book, newspaper and recording, through one `accept` method on each item. New operations are easy. A new kind of item means a new method in every visitor.

The **Interpreter** pattern turns a small language into classes: one class for each rule of its grammar, so a sentence becomes a tree of objects that can work out its own meaning. If pupils could text `HOLD ANOWA` or `WHERE ANOWA`, each keyword could be a class. Every grammar rule is another class, so a growing language gets hard to maintain.

## In the course

A group design exercise in Lecture 10, on the inclusive ordering system for a campus cafeteria (for students with visual impairment or ADHD), moved a plain Observer's notifications out of the request onto a queue (L832 to L884) and kept order states in an enum with a hash map of allowed moves (L913 to L1001). The rest came from student presentations with the lecturer's comments: in Lecture 11, Strategy (01:45 to 08:32, with a contrast against State), Chain of Responsibility, Command, Visitor (44:44 to 51:25) and Memento; in Lecture 12, Strategy again, Interpreter, Mediator, State (93:47 to 101:38, with the advice to cover every state) and Observer (111:05 to 116:21, with the warning about forgotten unsubscribes). Quiz 3's riddles were all creational or structural, none behavioural. Template Method was on the final list of ten patterns for the interview, but nobody presented it (nor Iterator), so that section comes from public sources.

- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their design-patterns decision record uses Strategy twice. Each reminder rule's condition "selects an applicability check", and "New conditions are added as new strategies, without changing the evaluator." For mechanics, "the sort key (distance rounded to 0.1 km, then newest valid report, then stable ID) is a single function passed to the matcher, so the team can swap it if user research changes priorities": the same shape as `next_pupil`.
- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. On their offline staff board, every staff action (check in, call next, mark done and the rest) is "saved as a command (the command pattern) with its own idempotency key and the time it happened". The commands wait in an outbox (a list on the device of actions waiting to be sent), and "A sender posts the outbox to the API in order whenever it can", the API being the server's interface the board talks to. They rejected replaying "call next" as it stood, since it "could call someone else", and added a "call this ticket" request instead.

## Revision

**Key points**

- Behavioural patterns decide who does what. Most pull one piece of behaviour out of a big class into its own small object.
- Observer tells subscribers something happened; Strategy is a rule someone outside hands in; State replaces itself as things happen; Template Method fixes the order of steps and lets subclasses fill some in.

**Definitions**

- **Observer**: a subject keeps a list of subscribers and tells each of them when something happens.
- **Strategy**: interchangeable ways of doing one job, chosen and handed in from outside.
- **State**: an object hands each action to its current state object, and the states switch it between them.
- **Template Method**: a parent method fixes the steps of a job; subclasses fill in some steps.
- **Hook**: a step in a template method that already works in the parent, which a subclass can change or leave alone.
- **Command**: a request turned into an object, so it can be queued, logged, sent later or undone.
- **Idempotency key**: a unique label on a request so that sending it twice only has an effect once.

**Practice questions**

1. A school garden app picks which bed to water next: sometimes the driest first, sometimes a fixed rota, in the dry season the most valuable crops first. Today it's one function full of `if` branches. Which pattern fits, and what would the code look like?

    ??? note "Answer"
        Strategy. Each rule becomes a function that turns a bed into a sort key, such as `def driest_first(bed): return bed.soil_moisture`, and `next_bed(beds, rule)` returns `min(beds, key=rule)`. A new rule is a new function; `next_bed` stays the same.

2. A borehole pump controller can be off, pumping or tripped (stopped by a fault). The commands are start, stop and reset. Draw the table of every state and command, then say which pattern you'd use and why.

    ??? note "Answer"
        One answer. Off: start goes to pumping; stop and reset do nothing. Pumping: stop goes to off; start does nothing; reset is refused; a fault moves it to tripped. Tripped: reset goes to off; start is refused; stop does nothing. State fits, with a base class that refuses by default, so a forgotten case can't start a faulty pump.

3. A mobile vaccination team works where there's no signal. The nurse's app records each dose as she taps it and sends them when the phone reconnects. Which pattern is this? Name two things each saved dose must hold, and what goes wrong if the server gets the same dose twice.

    ??? note "Answer"
        Command. Each dose must hold the real values (the child's record number, the vaccine, the dose number, the time), not "the next child in the line", and an idempotency key. Without the key, a dose resent because the reply was lost is recorded twice, and the record shows a dose never given.

## Further reading

- [Behavioural design patterns on refactoring.guru](https://refactoring.guru/design-patterns/behavioral-patterns), every pattern here except Interpreter
- [Python Design Patterns](https://python-patterns.guide/), Brandon Rhodes on patterns Python builds in
- [Event-driven design](../../cloud-computing/07-serverless-and-events/02-event-driven-design.md), the Cloud Computing lesson on publish-subscribe and queues
- [Mermaid: class diagram syntax](https://mermaid.js.org/syntax/classDiagram.html)
