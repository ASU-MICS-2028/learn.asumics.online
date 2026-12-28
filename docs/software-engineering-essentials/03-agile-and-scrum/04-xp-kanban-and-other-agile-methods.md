---
title: "XP, Kanban and other agile methods: a short map"
course: software-engineering-essentials
topic: agile-and-scrum
order: 4
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - School/Software Engineering Essentials course outline (agile topic lists Scrum, then XP and Kanban)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 5.md (09:32 to 09:39 extreme programming named; 22:02 Kanban named; 34:03 Kanban, extreme programming and Crystal named)
  - KB/ashesi/notes/Software Engineering Essentials/Agile Methodologies/Terms/Extreme Programming (XP).md (ten XP practices, from the textbook)
  - KB/ashesi/notes/Software Engineering Essentials/Agile Methodologies/Other Agile Approaches.md (FDD, ASD, DSDM)
  - https://agilemanifesto.org/
  - https://martinfowler.com/bliki/ExtremeProgramming.html (developed primarily by Kent Beck, Smalltalk consulting in the late 80s and early 90s)
  - https://kanbanguides.org/english/ (definition, three practices, Definition of Workflow includes how WIP will be controlled, four flow measures, History of Kanban names the Toyota Production System, Taiichi Ohno, team at Corbis in 2006)
  - School/Software Engineering Essentials/Final Project/SEE Fall 2026 Final Project Description.pdf (Agile Project Management Artefacts lists Scrum board export or screenshots, sprint backlog and burndown charts, retrospective summaries, roles)
  - Kent Beck, Extreme Programming Explained (1999), cited by name only (twelve practices, including coding standards and metaphor)
  - https://www.agilebusiness.org/dsdm-project-framework/moscow-prioritisation.html
---

# XP, Kanban and other agile methods: a short map

## What it is

Scrum is the agile method most teams meet first, and it's the one this course spent its time on. But it's one of several. They all share the values of the [Agile Manifesto](https://agilemanifesto.org/) (working software, people talking to each other, the customer close by, changing plans when you learn something), and they differ in what they ask a team to do each day. Here are the two you're most likely to hear about, then three older ones in a line each.

### Extreme Programming (XP)

XP was worked out mainly by Kent Beck while consulting on Smalltalk projects in the late 1980s and early 1990s. The idea behind the name is to take practices already known to be good and push them as far as they go. If testing code is good, write the test before the code.

XP is mostly about how programmers write code. Its main practices, as one textbook lists them (Kent Beck's first book had twelve, adding coding standards and a shared "metaphor" for the system):

- Test-first development: write a small failing test, then the code that makes it pass.
- Pair programming: two people at one computer, one typing and one checking, swapping often.
- Refactoring: tidying the inside of the code without changing what it does, so it stays easy to change.
- Simple design: build only what today's stories need, nothing for a guessed future.
- Continuous integration: merge each tested change into the shared code as soon as it's ready, many times a day, so problems show up while they're small.
- Small releases: put a working version in front of users often.
- Incremental planning: plan a little at a time, from stories (one-line descriptions of something a user wants to do, covered in [backlogs, user stories and estimates](03-backlogs-user-stories-and-estimates.md)) that the customer writes and ranks.
- Collective ownership: anyone on the team may change any part of the code.
- On-site customer: someone who speaks for the users sits with the team and answers questions on the spot.
- Sustainable pace: no long run of late nights, because tired people write bugs.

Scrum says nothing about how to write code, and XP says a lot. That's why many teams run Scrum's sprints and meetings and borrow XP's coding practices inside them.

### Kanban

The name goes back to Toyota's factories, where a card (kanban is Japanese for signboard) signalled that more parts were needed. The practices for software teams grew from there, starting with a team at Corbis in 2006, according to the history section of the [Kanban Guide](https://kanbanguides.org/english/). The guide calls Kanban "a strategy for optimizing the flow of value through a process". It has no sprints and no fixed roles. Work flows through continuously, and the team watches the flow.

Picture Safura, who runs a two-person team in Bole building a small app for a shea butter co-operative. Their board has four columns: To do, Building, Checking, Done. Each piece of work is a card that moves left to right.

The guide's three practices map onto that board:

- Define the workflow and make it visible. Every piece of work is a card, and every step it goes through is a column. Part of defining the workflow is agreeing how to limit work in progress (WIP, the number of items started but not finished). Safura's team agrees on at most 2 cards in Building.
- Actively manage the work. When Building is full, nobody starts something new; they help finish what's there or clear the Checking column. Fewer things half-done means each one finishes sooner.
- Improve the flow. The guide asks for four measures: WIP itself, how many items finish each week (throughput), how long an item takes from start to finish (cycle time), and how long the items still in progress have been sitting there (work item age). If cards keep piling up in Checking, that's where to change something.

Kanban suits work that arrives unpredictably, such as bug fixes, where planning two weeks ahead makes little sense. Some teams keep Scrum's sprints and add WIP limits to their board.

### Three more, in a line each

- Feature-Driven Development (FDD) builds a model of the problem first, lists small features a client would value ("show what a co-op member is owed this month"), then designs and builds them one at a time, measuring progress by features finished.
- Adaptive Software Development (ASD) replaces the waterfall's single pass with a repeating loop of speculate, collaborate, learn, treating every plan as a best guess to revise after each cycle.
- Dynamic Systems Development Method (DSDM) fixes the deadline and budget and lets the feature list give way instead, using [MoSCoW](../01-software-engineering-basics/02-requirements.md#rank-them-with-moscow) to decide what gets dropped when time runs short.

## In the course

The course outline lists XP and Kanban after Scrum, but neither got a session. In the lecture on plan-driven and agile methods, extreme programming was named as an agile method where developers work right alongside the client (Lecture 5, 09:32 to 09:39). Later in the same lecture the class was asked whether they'd heard of Kanban (22:02), and Kanban, extreme programming and Crystal (another family of agile methods) were named as ones whose structure differs from Scrum's (34:03). No slides on them were shared, and neither came up in a quiz, the exam or the final interview. FDD, ASD and DSDM didn't come up in class.

The final project asked every team to run Scrum and hand in its board, sprint backlogs and burndown charts, so [Scrum's team, events and artefacts](02-scrum-roles-events-and-artefacts.md) is the lesson to read next.

## Further reading

- [Extreme Programming](https://martinfowler.com/bliki/ExtremeProgramming.html) by Martin Fowler, a short history of XP from someone who worked on its first project.
- [The Kanban Guide](https://kanbanguides.org/english/), free and short, with the three practices, the four flow measures and the history above.
- [MoSCoW prioritisation](https://www.agilebusiness.org/dsdm-project-framework/moscow-prioritisation.html) from the Agile Business Consortium, the group behind DSDM.
- [The Agile Manifesto](https://agilemanifesto.org/), the four values and twelve principles all these methods share.
