---
title: "Requirements: what a system does, how well, and what it won't do"
course: software-engineering-essentials
topic: software-engineering-basics
order: 2
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 1.md (30:48 to 31:42, 56:51 to 66:45)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 2.md (84:45 to 85:56, 97:14 to 101:30)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 5.md (09:17)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 7.md (05:55 to 06:41)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 9.md (00:32 to 01:47)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 17.md (04:48 to 07:59)
  - github.com/ASU-MICS-2028/se-company-a-capstone (docs/ux/research/findings.md line 11, docs/ux/research/survey.md)
  - github.com/ASU-MICS-2028/se-company-b-capstone (dev branch, docs/requirements/ux-and-requirements.md)
  - SWEBOK v4, Software Requirements chapter
  - https://en.wikipedia.org/wiki/MoSCoW_method
  - https://www.agilebusiness.org/dsdm-project-framework/moscow-prioritisation.html
---

# Requirements: what a system does, how well, and what it won't do

## What you'll learn

How to find, write, rank and trace what a system must do, how well, and what it won't do, so that the person paying, the builder and the tester all read it the same way.

## Before you start

It helps to have read [How software gets built](01-how-software-gets-built.md), which places requirements in the life cycle.

## Adjeley's Saturday

Adjeley Asante bakes bread in Akropong. Her nephew offered to build her a simple ordering page so customers could order on Friday night and collect on Saturday morning. She told him what she wanted in one sentence: "People should be able to order bread easily, and it should be fast."

He built exactly that. On the first Saturday, things went wrong in ways neither of them had talked about:

- The page took orders for sugar bread after the last batch had sold out.
- Eleven people chose to pay on collection and never came, so Adjeley baked loaves nobody paid for.
- Three customers asked for delivery to Larteh, because nothing said the bakery didn't deliver.
- A boy came to collect his mother's order, and the shop had no way to know which order was hers.

The code had no bugs. It did what the nephew thought it should, and nobody had written down the facts that would have told him otherwise.

**Requirements** are short statements of what a system must do and the conditions it must meet. Written down, they stop anyone having to guess.

## Three kinds of statement

Most requirements fall into one of three kinds, and each kind is found and tested differently.

### What it does: functional requirements

A **functional requirement** describes something the system does: an action, a calculation, a rule it follows. If you can picture a person pressing a button and something happening, it's probably functional.

For Adjeley's bakery:

- A customer can order loaves for collection on a chosen day.
- The order page shows how many of each kind of loaf are left.
- After payment, the customer gets a text with a four-digit collection code.
- Orders for Saturday close at 8 p.m. on Friday.

### How well it does it: non-functional requirements

A **non-functional requirement** says how well the system does its job. It adds no new action. It sets a standard for the ones you have: how fast, how often it's up, how safe, how easy to use. These are also called **quality attributes**.

For the bakery:

- The confirmation text arrives within 30 seconds of payment.
- The page is readable on a small Android phone with the text size turned up.
- Only Adjeley's account can change prices.

### What it won't do: constraints and out of scope

The third kind is the one people forget, and it's the one that bit Adjeley.

A **constraint** is a limit you must work within. Some limits are on how you build it ("payment by mobile money only, through the provider Adjeley already uses"). Some are on budget or time ("ready before Christmas, for under GH₵ 2,000"). Some come from law (Ghana's Data Protection Act, 2012 (Act 843) says what you may do with customers' phone numbers).

**Out of scope** is the list of things the system will not do, written down on purpose. For the bakery: no delivery, no custom cake orders, no orders more than a week ahead.

Every item on that list is a conversation you no longer have to have on a busy Saturday. If the order page had said "Collection only. We don't deliver", the three Larteh customers would have known before they paid.

Our course counted out-of-scope items as constraints; some books list them separately.

## Where requirements come from

Adjeley could have predicted most of that Saturday. Nobody asked her the right questions. Finding requirements is called **elicitation** (drawing information out of people), and there are four common ways to do it. Most projects use more than one, because each misses things the others catch.

### Interviews

You sit with one person and ask open questions: "Walk me through a busy Saturday morning." "What happens when a customer doesn't turn up?" Interviews are good for finding out why people do things.

But you only hear what people remember and choose to say. Adjeley might not mention unpaid orders because she's stopped thinking of them as a problem. Asking about the last time something happened, rather than what usually happens, gets you closer to the truth.

### Surveys

A survey is a fixed set of questions sent to many people, often as a form on WhatsApp. Adjeley could ask her customers: "How would you prefer to pay? Would you use a collection code?"

Surveys reach more people than interviews, but every answer is limited to the questions you thought of. And the people who answer may not be the ones who matter most: an online form only reaches people who are online. If few people reply, or the wrong people reply, say so when you use the answers.

### Observation

Sometimes you learn most by watching. Spend one Saturday morning in Adjeley's shop and you'd see things nobody would think to tell you: children sent to collect for their parents, customers asking "Is the sugar bread finished?" before they even greet her. That second one is a requirement (show what's left) that came from watching, not asking.

It's slow, and people act a little differently when watched, but it catches habits people no longer notice in themselves.

### Documents

Existing paperwork is evidence. Adjeley's order notebook and her mobile money statements show what really happens, in numbers. If the notebook shows most Saturday orders are for sugar bread, that's where the "how many are left" feature matters most.

Whatever method you use, write down where each requirement came from. When someone later asks "why does the system do this?", you can point to the interview, survey answer or notebook page instead of saying "I think Adjeley wanted it".

## Writing requirements you can test

Adjeley's "it should be fast" sounds clear until you try to build it, because nobody knows what counts as fast. A good requirement is **testable**: someone who wasn't in the room can check whether the finished system meets it, and get a clear yes or no.

Some vague requirements made testable:

| Vague | Testable |
|---|---|
| It should be fast. | For at least 95 of every 100 orders, the confirmation text arrives within 30 seconds of payment. |
| It should be easy to use. | At least 8 of 10 first-time customers, given only a phone, place an order without help in under 3 minutes. |
| It should be secure. | Only Adjeley's account can change prices, and every price change is recorded with who changed it and when. |
| It shouldn't lose orders. | If the customer's connection drops after they press Pay, the customer either gets a confirmation text or sees "Payment not completed". The order is never left half-saved. |

The right-hand column has:

- A number with a unit (30 seconds, 3 minutes, 8 of 10).
- The conditions it's measured under ("first-time customers, given only a phone").
- One idea per statement. If a requirement has "and" in it, check whether it's really two.
- No soft words such as "fast", "user-friendly", "flexible", "where possible" or "etc.". Each one hides a decision someone hasn't made.

A number is also a decision about cost. "Within 30 seconds for 95 of 100 orders" is cheaper to build than "within 5 seconds, every time", so Adjeley, who's paying, should agree it.

### Checking one in code

A testable requirement is one you can turn into a check. Say the bakery logged how many seconds each confirmation text took on one Saturday. This checks the first requirement in the table:

```python
# Seconds from payment to confirmation text, for 20 Saturday orders
delays = [4, 7, 12, 3, 41, 9, 6, 15, 8, 5, 22, 11, 7, 6, 33, 10, 9, 4, 8, 13]

LIMIT = 30          # seconds
TARGET = 0.95       # share of orders that must meet the limit

on_time = sum(1 for d in delays if d <= LIMIT)
share = on_time / len(delays)

print(f"{on_time} of {len(delays)} on time ({share:.0%})")   # 18 of 20 on time (90%)
print("PASS" if share >= TARGET else "FAIL")                  # FAIL
```

Two slow texts out of twenty are enough to fail.

## Labels and priorities

### Give each requirement an ID

Give each requirement a short ID, with a prefix for its kind: FR-01 for the first functional requirement, NFR-03 for the third non-functional one, CON-02 for a constraint. IDs let people say "FR-04 is broken" instead of retyping the sentence, and tracing (below) depends on them.

### Rank them with MoSCoW

You'll almost always find more requirements than you have time to build. **MoSCoW** ranks them into four groups (the o's just make it a word):

- Must have: without it the system is useless or illegal. Adjeley's Musts: order for collection, pay by mobile money, get a collection code.
- Should have: important, and painful to leave out, but the system still works without it. Showing how many loaves are left.
- Could have: nice if there's time. Reordering last week's order in one tap.
- Won't have this time: agreed and written down as not in this version, so it can come back later. Delivery. This is where the priorities meet the out-of-scope list.

The test for a Must is blunt: if you launched without it, would the system still be worth using? If the answer is yes, it's a Should.

MoSCoW was devised by Dai Clegg in 1994 and spread through a project method called DSDM (the Dynamic Systems Development Method). The later lesson on [backlogs, user stories and estimates](../03-agile-and-scrum/03-backlogs-user-stories-and-estimates.md) uses it on a backlog.

## Tracing a requirement

**Traceability** means you can follow each requirement backwards to where it came from, and forwards to the design, code and tests that deal with it. It's usually kept as a table, one row per requirement ID.

```mermaid
flowchart LR
    S["Source<br/>Saturday observation:<br/>children collect orders"] --> R["FR-03<br/>Text a four-digit<br/>collection code"]
    R --> D["Design<br/>order confirmation screen"]
    D --> T["Test T-07<br/>a code is sent and<br/>matches the order"]
```

Going forwards, a requirement with no test is one nobody has checked. Going backwards, code with no requirement behind it is either missing a requirement or is work nobody asked for. A spreadsheet is enough for a small project.

## When requirements change

They will. After a month, a competitor starts delivering, and Adjeley decides she wants delivery within Akropong after all. Users often only know what they want once they've tried something.

What causes trouble is a change that only lives in someone's head or a WhatsApp chat. A sensible way to handle it:

1. Write the change down as a requirement with an ID, the same as the others, with its source ("Adjeley, 14 March, competitor now delivers").
2. Use the traceability table to see what it touches. Delivery affects the order page, payment (a delivery fee), the confirmation text and several tests.
3. Rank it with MoSCoW against everything else. If it becomes a Must, something else usually has to drop to make room.
4. Agree the change with the person paying, then update the requirements, the design and the tests together.

How formal this is depends on whether the project is plan-driven or agile, which the later lesson on [plan-driven and agile projects](../03-agile-and-scrum/01-plan-driven-or-agile.md) compares.

## In the course

The first lecture taught the three kinds, IDs by type and must, should or could grades. After that, requirements came back mostly as feedback. The first prosit's feedback asked for a table classifying each requirement, with evidence, traced to the design. The second prosit's feedback told one team to state what its system does not do. The Scrum workshop added that acceptance criteria must be specific and measurable, and a later lecture revisited functional versus non-functional before quality attributes. Gathering methods and handling change had no session of their own. In the notes, surveys came up only as feedback on the first prosit, and changing requirements only as the reason for agile methods.

In the prosits, teams wrote requirements for an inclusive ordering system for a campus cafeteria, for students with visual impairment or ADHD (in Figma and diagrams, with no repos). In the final project, two companies each built a working system.

- Company A built Twɛn, a virtual queue for outpatient departments that keeps working offline. To gather requirements they ran surveys alongside interviews. The patient survey aimed for 20 or more patients, but the surveys got 9 responses in all: 3 patients, 5 staff and 1 administrator. The team wrote that this was too small and too skewed to report percentages from. [Company A's capstone](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find mechanics whose skills were checked in person. Their requirements document opens with scope, and lists payments, live dispatch, guaranteed arrival times and national coverage as out of scope. [Company B's capstone](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- Requirements come in three kinds: what the system does (functional), how well it does it (non-functional), and its limits and what it won't do (constraints and out of scope).
- Gather requirements in more than one way: interviews, surveys, observation and documents each catch things the others miss.
- A testable requirement has a number, a unit and conditions, and holds one idea.
- Give each requirement an ID, rank them with MoSCoW, and keep a traceability table from source to test.
- When a requirement changes, record it, see what it touches, re-rank, and agree it before building.

**Definitions**

- **Requirement**: a short statement of what a system must do or a condition it must meet.
- **Functional requirement**: something the system does, such as an action, calculation or rule.
- **Non-functional requirement (quality attribute)**: how well the system does its job, such as speed, uptime, security or ease of use.
- **Constraint**: a limit the system must be built within, such as a budget, a technology, a deadline or a law.
- **Out of scope**: things the system deliberately won't do, written down and agreed.
- **Elicitation**: finding requirements by talking to, asking, watching and reading about the people and work involved.
- **Testable requirement**: one that anyone can check the finished system against and get a clear yes or no.
- **MoSCoW**: ranking requirements as Must have, Should have, Could have or Won't have this time.
- **Traceability**: being able to follow each requirement back to its source and forward to the design and tests for it.

**Practice questions**

1. Sort these requirements for a lorry-park booking system into functional, non-functional, or constraint and out of scope: (a) "Drivers can book a parking space for a given night." (b) "Booking confirmations reach the driver within one minute." (c) "The system will not handle fuel sales." (d) "The system must run on the park's existing Windows laptop."

    ??? note "Answer"
        (a) Functional: it's an action the system performs. (b) Non-functional: it sets a standard for how fast an existing action happens. (c) Out of scope: it says what the system won't do. (d) Constraint: it limits how the system can be built. Putting (c) and (d) together as constraints is also fine.

2. Rewrite "The school fees app should be reliable" as a testable requirement. Say what you added.

    ??? note "Answer"
        One answer: "Between 7 a.m. and 9 p.m. during the first two weeks of each term, the payment page is up for at least 99.5% of those hours each day (about 4 minutes down), measured every minute." It adds a number and a unit (99.5% of those hours), the conditions (which hours and which weeks), and how it's measured (checked every minute). Other numbers are fine as long as someone could check them and get a yes or no.

3. A team building a market stall-rental system marks 23 of its 25 requirements as Must have. What's wrong, and how would you fix it?

    ??? note "Answer"
        If nearly everything is a Must, the ranking tells you nothing about what to drop when time runs short, and it always does. Go through each Must and ask: if we launched without this, would the system still be worth using? Anything that passes becomes a Should or Could. Then agree a Won't-have-this-time list with the client, so it's written down what this version leaves out.

## Further reading

- [SWEBOK](https://www.computer.org/education/bodies-of-knowledge/software-engineering), the free IEEE guide to software engineering; its Software Requirements chapter covers everything here in more depth
- [EARS: Easy Approach to Requirements Syntax](https://alistairmavin.com/ears/), a few simple sentence patterns for writing clear requirements
- [User interviews](https://www.nngroup.com/articles/user-interviews/), Nielsen Norman Group on running interviews that find out what people need
- [Field studies](https://www.nngroup.com/articles/field-studies/), Nielsen Norman Group on watching people where they work
