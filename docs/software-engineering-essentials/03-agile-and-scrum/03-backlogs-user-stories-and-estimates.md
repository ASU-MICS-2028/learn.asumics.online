---
title: Backlogs, user stories, sprint goals and estimating
course: software-engineering-essentials
topic: agile-and-scrum
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 9.md (00:32 to 01:47, 05:22 to 05:48, 16:20 to 19:34, 28:59 to 31:44, 57:19 to 65:53, 68:10 to 70:53)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 5.md (66:55 to 67:45)
  - KB/ashesi/notes/Software Engineering Essentials/Agile Methodologies/Terms (Burndown Chart, Scrum)
  - School/Software Engineering Essentials/Quiz 1 rubric (Question 7, topic only) and Midsem Interview Question 1 (topic only)
  - github.com/ASU-MICS-2028/se-company-a-capstone (README.md line 222, burndown alt text)
  - github.com/ASU-MICS-2028/se-company-b-capstone (.github/ISSUE_TEMPLATE/user_story.md)
  - Scrum Guide 2020 (Product Backlog, Sprint Goal, Sprint Planning, Sprint sections)
  - Bill Wake, INVEST in good stories (2003); Ron Jeffries, Card, Conversation, Confirmation (2001); Martin Fowler, GivenWhenThen
---

# Backlogs, user stories, sprint goals and estimating

## What you'll learn

How to turn a pile of wishes into a backlog a team can work from: stories small enough to finish, acceptance criteria that say when a story is done, a sprint goal that gives each sprint one purpose, and estimates that help you plan without becoming promises. You'll also read a burndown chart.

## Before you start

Read [Scrum: the team, the events and the artefacts](02-scrum-roles-events-and-artefacts.md), which introduces the product backlog, the sprint backlog, the Sprint Goal and sprint planning. This lesson builds on the "As a ..., I want ..., so that ..." sentence from [Personas and scenarios](../02-user-experience-design/03-personas-and-scenarios.md) and on MoSCoW from [Requirements](../01-software-engineering-basics/02-requirements.md).

## Nyameke's first sprint

Nyameke Ackah leads a group of fish smokers in Axim. Traders in Kumasi and Accra buy their fish by the carton, and every order is a phone call, a mobile money transfer checked by hand, and a carton put on a bus. She asked two former students of the town's technical school to build an ordering app.

They wrote the backlog in one evening: Ordering, Payments, Stock, Admin, Reports. They spent a two-week sprint on Ordering and Payments, then told Nyameke that ordering was "about 70% done" and payments "nearly there". She couldn't try either, because nothing worked from start to finish, and nobody could say what "70%" meant.

Each line on that backlog was a whole area of work: too big to finish in a sprint, and too vague to know when it was finished. How do you write a backlog that doesn't end like that?

## What goes in a product backlog

The [Scrum lesson](02-scrum-roles-events-and-artefacts.md) covered what the product backlog is: a list that keeps changing, kept in order by the Product Owner, with refinement to break items down. This lesson is about the items themselves.

Many teams write the items near the top as user stories. Those get refined until each fits in one sprint. Items at the bottom stay rough, because they may vanish before anyone builds them.

MoSCoW gives a first pass at the order. Nyameke's Musts: traders can see what's in stock, reserve a carton and pay for it. Seeing the waybill number in the app is a Should. A monthly sales report is a Could. Delivery to the trader's door is a Won't for now.

## User stories: the sentence is only the start

A **user story** describes something a user wants, from their side. Here's one of Nyameke's:

> As a trader in Kumasi who resells smoked fish, I want to see each carton's weight and smoking date before I pay, so that I don't pay for fish too old to sell on.

Ron Jeffries, one of the people behind [Extreme Programming](04-xp-kanban-and-other-agile-methods.md) (an agile method built around short cycles and close work with the customer), described a story in three parts in 2001. The card is the sentence, a reminder to talk. The conversation fills in what the card leaves out: how old is too old? The confirmation is the tests that say when the story is done: its acceptance criteria.

## Acceptance criteria

**Acceptance criteria** are the conditions one story must meet before the Product Owner accepts it. Each should give a yes or no, in plain words, with a number wherever "fast" or "old" would hide a decision.

The wrong way first: "carton details should be clear", "the page should load quickly", "old fish should be handled properly". Clear to whom? Quickly on what connection? None of these can be tested.

After talking with Nyameke, the team rewrites them:

- Each carton shows its weight in kilograms, the date it was smoked, the price in cedis and one photo.
- Cartons smoked more than 21 days ago don't appear in the list.
- On a phone with a slow mobile connection, the list appears within 5 seconds.

Many teams write criteria as **Given / When / Then** scenarios, a shape that comes from a practice called behaviour-driven development. Given sets the situation, When is what the user does, and Then is what should happen. Write at least one normal case (the happy path) and at least one where something goes wrong:

```text
Scenario: trader views a carton before paying
  Given a carton of 12 kg smoked on 3 March, priced at GH₵ 650
  When a trader opens that carton
  Then they see "12 kg", "Smoked 3 March", "GH₵ 650" and a photo

Scenario: carton sold while the trader is looking
  Given a carton is open on a trader's phone
  And another trader has just paid for it
  When the first trader taps Pay
  Then they see "Sorry, this carton has just been sold"
  And no money is taken from their wallet
```

The second scenario saves a real argument. Without it, two traders could pay for one carton and Nyameke would be refunding someone by hand.

Acceptance criteria belong to one story; the Definition of Done (see the [Scrum lesson](02-scrum-roles-events-and-artefacts.md)) applies to every story. A story is finished when it meets both.

## INVEST: is this a good story?

In 2003 Bill Wake suggested six checks that spell INVEST:

- Independent: it doesn't depend on another story, so stories can be built in any order.
- Negotiable: the details are still open to discussion.
- Valuable: it gives the user or customer something they value.
- Estimable: the team understands it well enough to guess its size.
- Small: it fits in one sprint with room for others.
- Testable: it has acceptance criteria you can check.

"Ordering" from Nyameke's first backlog fails small, estimable and testable. The carton details story passes all six.

## Splitting stories

When a story is too big, split it so each smaller story still does something a user can see.

The wrong way is to split by layer: "build the database tables", "build the API" (the code on the server that the app talks to), "build the screens". None can be shown to Nyameke alone, and the pieces first meet on the last day. That's how you get "70% done".

Cut thin slices that each go through every layer instead, like cutting a slice of cake rather than taking off the icing. Common ways to split:

- By steps in the user's workflow: see stock, reserve a carton, pay, get the waybill number.
- Happy path first, then the problems: pay when mobile money works, then a separate story for when it fails.
- By rules or options: one mobile money network first, the others later.
- By hand first: Nyameke types in the waybill number herself; reading it from the bus company's system comes later, if ever.

## Sprint goals

Before choosing stories, the team agrees the Sprint Goal, which the [Scrum lesson](02-scrum-roles-events-and-artefacts.md) introduced. The hard part is writing one.

The wrong way is a list: "Do the carton details, reserve, payment and waybill stories." If one turns out harder than expected, a list gives no way to decide what to drop. A better goal for Nyameke's second sprint names the change she'll feel:

> Nyameke stops checking mobile money transfers by hand: every paid order reaches her phone with the trader's name and carton number.

On day six, the screen showing waybill numbers proves slow to get right. It doesn't touch the goal, so the team agrees with Nyameke to move it to the next sprint. The payment check can't move, because without it the goal fails.

## Estimating: how big is this story?

To fill a sprint, the team needs some idea of each story's size. The Scrum Guide leaves the method open, saying only that "the Developers who will be doing the work are responsible for the sizing".

### Story points and planning poker

People are poor at guessing hours for work they haven't done before, but fair at comparing: "this is about twice that one". **Story points** use comparison. Pick a small, well-understood story and call it 2; size everything else against it. Many teams only allow 1, 2, 3, 5, 8 and 13 (part of the Fibonacci sequence, where each number is the sum of the two before). The gaps widen because big stories can't be sized precisely, and anything above 13 should be split. Points mix effort, difficulty and doubt. They aren't hours, and one team's 5 means nothing to another.

**Planning poker** is a common way to agree on points:

1. The Product Owner reads the story and answers questions.
2. Each developer picks a card in secret, and everyone shows at once.
3. If the numbers differ, the highest and lowest explain their thinking.
4. Everyone votes again until the numbers are close.

Showing at once stops the most senior person's number pulling everyone along, and step 3 matters more than the number. When one of Nyameke's developers showed 2 for the payment story and another showed 13, it came out that the first had assumed a test account already existed. It didn't.

Early on, pointing every item wastes time, so many teams first sort the whole backlog into **t-shirt sizes** (XS, S, M, L, XL), split the XLs, and point only the stories near the top.

### Velocity

After a few sprints, a team knows roughly how many points it fully finishes per sprint, usually called **velocity**. It's widely used but isn't a Scrum Guide term. Half-built stories count as zero, so Nyameke's first sprint scored 0. Use velocity to decide how much to take into the next sprint, and to forecast the rest of the backlog as a range. If the team finished 17, 24 and 23 points in sprints two to four and 90 points are left, that's 90 / 24 to 90 / 17, or about four to six more sprints. The guide's warning fits: "Only what has already happened may be used for forward-looking decision making." Pushing a team to raise its velocity just teaches people to give bigger numbers.

## Burndown charts

A **burndown chart** shows the points left in a sprint, day by day. The ideal line falls by the same amount each day and reaches zero on the last one. The actual line only drops when a story is fully done. The Scrum Guide mentions burn-downs once, as one way to forecast, and doesn't say how to draw one; most team boards can draw it for you.

Here's the fourth sprint of Nyameke's team, 26 points over 10 working days:

```python
# Nyameke's team: 26 points planned for a 10-day sprint
planned = 26
days = 10
# Points still not done at the end of each day (day 0 is the start)
actual = [26, 26, 26, 26, 21, 18, 18, 13, 8, 5, 3]

for day, left in enumerate(actual):
    ideal = planned - planned * day / days
    note = "  flat" if day > 0 and left == actual[day - 1] else ""
    print(f"day {day:2}: ideal {ideal:4.1f}  actual {left:2}{note}")
```

```text
day  0: ideal 26.0  actual 26
day  1: ideal 23.4  actual 26  flat
day  2: ideal 20.8  actual 26  flat
day  3: ideal 18.2  actual 26  flat
day  4: ideal 15.6  actual 21
day  5: ideal 13.0  actual 18
day  6: ideal 10.4  actual 18  flat
day  7: ideal  7.8  actual 13
day  8: ideal  5.2  actual  8
day  9: ideal  2.6  actual  5
day 10: ideal  0.0  actual  3
```

Nothing reached done for the first three days, which is worth raising at the daily scrum. Here, two stories were waiting on the bus company to send the format of its waybill numbers. One 3-point story wasn't done at the end, so it goes back to the product backlog and this sprint's velocity is 23, not 26.

## In the course

These ideas were taught mainly in one Scrum workshop (Lecture 9) on the inclusive ordering system for a campus cafeteria, for students with visual impairment or ADHD. It covered measurable acceptance criteria (00:32 to 01:47), backlog items as user stories (05:22 to 05:48) and the sprint goal (16:20 to 19:34). Teams wrote a sprint goal, broke stories into smaller items and estimated them, and one team described planning poker with Fibonacci points (28:59 to 31:44, 57:19 to 65:53). The lecturer suggested pointing the smaller items and adding them up to a total for the story (68:10 to 70:53). Lecture 5 named burndown and burnup charts among the agile practices that matter (66:55 to 67:45). Quiz 1 and the midsemester interview both asked about the product backlog. Given/When/Then, INVEST, splitting, t-shirt sizes and velocity had no lecture.

In the final project, both companies planned their work in sprints.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. Their README gives points done per sprint: Sprint 2, 21 of 41; Sprint 3, 74 of 83; Sprint 4, 23 of 38; Sprint 5, 34 of 47 by 17 Dec. Sprint 1 had no estimates.
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their template for a story issue has an "As a / I want / so that" line and acceptance criteria written as Given/When/Then scenarios: one happy path and one edge or error case.

## Revision

**Key points**

- Refine items near the top of the backlog until each fits in one sprint; leave the rest rough.
- A story is a card, a conversation and a confirmation. Its acceptance criteria are what you build and test against, and Given/When/Then scenarios should cover the happy path and at least one failure.
- Check stories with INVEST, and split big ones into thin slices a user can see, never by layer.
- Write the sprint goal as one change someone will notice, not a list of stories.
- Story points and t-shirt sizes compare work instead of counting hours. Velocity and burndown charts are common practice, not Scrum Guide rules: forecast from what's fully done, as a range.

**Definitions**

- **User story**: a short description of something a user wants, from their side, with acceptance criteria.
- **Acceptance criteria**: checkable conditions one story must meet before the Product Owner accepts it.
- **INVEST**: six checks for a story: independent, negotiable, valuable, estimable, small, testable.
- **Story points**: a relative size for a story, mixing effort, difficulty and doubt.
- **Planning poker**: agreeing points by showing estimates at once, then hearing from the highest and lowest.
- **Velocity**: the points a team fully finishes in a sprint.
- **Burndown chart**: points left in a sprint, day by day, against an ideal line that falls evenly to zero.

**Practice questions**

1. A team building an app for a community water board has this backlog item: "As a household, I want to pay my water bill and get a receipt and see my past use and set up reminders, so that it's easier." Use INVEST to say what's wrong, then split it.

    ??? note "Answer"
        It isn't small (four features joined by "and"), it's hard to estimate as one item, and "easier" can't be tested. One split by workflow step: (1) As a household, I want to see this month's bill, so that I know what I owe. (2) As a household, I want to pay the bill by mobile money, so that I don't queue at the water board's office. (3) As a household, I want a receipt by text after paying, so that I have proof in a dispute. (4) As a household, I want a reminder a week before the bill is due, so that I'm not cut off. Past use can come later.

2. Write two Given/When/Then scenarios for: "As a passenger, I want to book a seat on a bus from Axim to Accra, so that I'm sure of a place before I leave home." Make one the happy path and one a failure.

    ??? note "Answer"
        One answer. Happy path: Given the 6 a.m. Friday bus has 12 free seats, When a passenger books one seat and pays, Then they get a text with a seat number and booking code, And the bus shows 11 free seats. Failure: Given the 6 a.m. Friday bus has 0 free seats, When a passenger tries to book it, Then they see "This bus is full" and the next bus with seats, And no money is taken.

3. A team's last four sprints finished 30, 12, 28 and 26 points. The Product Owner wants 30 points in the next sprint "because they did 30 before". There are 120 points left. What would you advise, and what would you forecast?

    ??? note "Answer"
        Thirty is the team's best sprint, so planning for it every time means most sprints end with stories unfinished; 26 to 28 is safer, and the 12 is worth asking about at the retrospective. Forecast a range: 120 / 30 = 4 sprints at best, 120 / 12 = 10 at worst. If the 12 was a one-off, 120 / 26 is about 4.6, so about five. Update it after each sprint.

## Further reading

- [The Scrum Guide 2020](https://scrumguides.org/scrum-guide.html): read the Product Backlog, Sprint Goal and Sprint Planning sections
- [INVEST in good stories, and SMART tasks](https://xp123.com/articles/invest-in-good-stories-and-smart-tasks/), Bill Wake's original article
- [Card, Conversation, Confirmation](https://ronjeffries.com/xprog/articles/expcardconversationconfirmation/), Ron Jeffries on the three parts of a story
- [GivenWhenThen](https://martinfowler.com/bliki/GivenWhenThen.html), Martin Fowler's short note on writing scenarios
- [The Humanizing Work guide to splitting user stories](https://www.humanizingwork.com/the-humanizing-work-guide-to-splitting-user-stories/), many more ways to split, with examples
- [Planning poker](https://www.mountaingoatsoftware.com/agile/planning-poker), Mike Cohn on the technique
