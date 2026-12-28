---
title: "Scrum: the team, the events and the artefacts"
course: software-engineering-essentials
topic: agile-and-scrum
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 5.md (19:36 to 38:01, 57:22, 64:59)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 9.md (80:45 to 87:41, 92:43 to 95:08, 119:43 to 125:23)
  - School/Software Engineering Essentials/Quiz 2_SCRUM - Rubric.md (topics only)
  - KB/ashesi/notes/Software Engineering Essentials/Agile Methodologies/Terms/Scrum.md (Scrum Guide 2020 text)
  - School/lessons/se-outline.md, se-taught.md (rulings 2 and 11, C2, D10)
  - https://scrumguides.org/scrum-guide.html
  - https://scrumguides.org/revisions.html
  - github.com/ASU-MICS-2028/se-company-a-capstone (README.md line 225; decisions/2026-11-23-product-owner-is-the-instructor.md)
  - github.com/ASU-MICS-2028/se-company-b-capstone (dev branch, docs/scrum/sprint-3-retro.md lines 3, 9, 11 to 24, 60, 62, 69, 71)
---

# Scrum: the team, the events and the artefacts

## What you'll learn

Who does what in a Scrum team, the five events that give every sprint the same shape, and the three artefacts (two lists and the working product) that let everyone see where the work stands. You'll also see what a sprint review and a retrospective are for, using a real sprint from our class that missed its goal.

## Before you start

Read [Plan-driven or agile: picking how to run a project](01-plan-driven-or-agile.md) first. It explains why a team might work in short cycles at all. This lesson shows how Scrum organises those cycles. Scrum isn't the only agile method; [XP, Kanban and other agile methods](04-xp-kanban-and-other-agile-methods.md) gives a short map of the others.

## Six weeks and nothing to show

Kekeli Agbeko is a developer in Kpandu. A group of potters there asks her and two friends to build an app: traders in Accra should be able to see the week's pots, order them and pay by mobile money before the lorry leaves on Thursday.

Three people in the group give Kekeli instructions. The chairwoman wants a price list first. The treasurer wants mobile money first, because traders keep promising to pay and then don't. A younger potter wants a photo of every pot. Each time one of them calls, the team drops what it was doing and starts on the new request.

After six weeks there's half a payment screen, a photo upload that crashes on large pictures, and a price list nobody in the group has checked. Nobody outside the team has seen anything running. The treasurer asks what the money has been spent on.

Nobody was lazy. But no one person decided what came first, the group never saw progress on a fixed day, and the team never stopped to ask why it kept going in circles. By the end of this lesson you should be able to say which part of Scrum would have caught each of these problems.

## What Scrum is

The Scrum Guide, written by Scrum's creators Ken Schwaber and Jeff Sutherland, calls Scrum "a lightweight framework that helps people, teams and organizations generate value through adaptive solutions for complex problems". A **framework** here is a small set of rules you fill in with your own practices: Scrum says who is accountable for what and which meetings happen when, but not how to write or test code.

Scrum rests on **empiricism**: deciding from what you can see, not from a plan made before anyone knew much. The Guide names three pillars. Transparency means the work and its progress are visible to everyone involved. Inspection means looking at them often. Adaptation means changing the plan as soon as what you see is off course. Kekeli's project missed all three: the group couldn't see the work, nobody looked at it on a schedule, and the plan changed only when someone phoned.

Scrum's rules come in three groups:

| Group | What's in it |
|---|---|
| The Scrum Team | Product Owner, Scrum Master, Developers |
| Events | The Sprint, Sprint Planning, Daily Scrum, Sprint Review, Sprint Retrospective |
| Artefacts | Product Backlog, Sprint Backlog, Increment |

## The Scrum Team

A **Scrum Team** is one Product Owner, one Scrum Master and the Developers, "typically 10 or fewer people", according to the Guide. Inside it "there are no sub-teams or hierarchies": nobody is anybody else's boss. The 2020 Guide calls the three parts **accountabilities** and drops the old separate "Development Team", so there's one team, not a team inside a team.

### Product Owner

The **Product Owner** is accountable for getting the most value out of what the team builds. In practice that means looking after the **Product Backlog** (the ordered list of work, covered below): setting the long-term goal, writing or approving the items, and deciding their order.

The Guide is blunt: "The Product Owner is one person, not a committee." Anyone who wants the order changed has to convince that one person. So the potters make the treasurer Product Owner. The chairwoman now takes her price list to the treasurer, who decides where it goes, and the team stops getting three sets of instructions a week.

### Scrum Master

The **Scrum Master** is accountable for the team using Scrum well and working effectively. The Guide calls Scrum Masters "true leaders who serve the Scrum Team and the larger organization". They coach the team, get obstacles (the Guide says **impediments**) cleared, and make sure the events happen and finish on time.

A Scrum Master doesn't hand out tasks; the Developers decide who does what. If the mobile money provider is slow to approve the potters' account, the Scrum Master chases it so the Developers can keep building.

### Developers

**Developers** are everyone in the team who builds any part of the product, testers and designers included. They plan the sprint's work, keep to the agreed quality standard and adjust their plan every day. Kekeli and her two friends are the Developers.

## The events

Scrum has five events. Each has a **timebox**, the most time it may take. The limits below (apart from the 15-minute Daily Scrum) are for a one-month sprint; shorter sprints usually get shorter events. One of them brings in the **stakeholders**: everyone with an interest in the product, here the potters and a couple of traders.

```mermaid
flowchart TB
    PB[("Product Backlog<br/>ordered by the Product Owner")] --> SP
    subgraph S["One sprint (one month or less)"]
        direction TB
        SP["Sprint Planning<br/>why, what and how"] --> SB[("Sprint Backlog<br/>goal, items, plan")]
        SB --> W["Developers build"]
        W --> DS["Daily Scrum<br/>15 minutes, every working day"]
        DS -->|"adjust the plan"| W
        W --> INC[("Increment<br/>meets the Definition of Done")]
        INC --> SR["Sprint Review<br/>team and stakeholders inspect the product"]
        SR --> RT["Sprint Retrospective<br/>team inspects how it worked"]
    end
    SR -->|"new or reordered items"| PB
    RT -->|"improvements"| NEXT["Next sprint starts at once"]
```

### The Sprint

A **sprint** is a fixed stretch of time, one month or less, in which the team turns some of the backlog into working product. The Guide calls sprints "the heartbeat of Scrum". The other four events happen inside it, and the next sprint starts as soon as one ends. Kekeli's team picks two weeks, so the potters see something new twice a month.

### Sprint Planning

**Sprint Planning** starts the sprint. The whole team answers three questions:

1. Why is this sprint valuable? The answer becomes the **Sprint Goal**, the single objective for the sprint.
2. What can be done? The Developers pick items from the Product Backlog with the Product Owner.
3. How will it get done? The Developers break the items into smaller pieces, often a day's work or less.

The timebox is eight hours. Kekeli's team keeps it to a morning. Their first Sprint Goal: "The treasurer can record a trader's order, and the trader gets an SMS confirming it." Photos and the price list wait. Writing goals and sizing items is in [Backlogs, user stories, sprint goals and estimating](03-backlogs-user-stories-and-estimates.md).

### Daily Scrum

The **Daily Scrum** is 15 minutes for the Developers, at the same time and place every working day, to check progress towards the Sprint Goal and plan the next day. The 2020 Guide dropped the old three questions (yesterday, today, what's in my way): any format works if it ends with a plan. Kekeli's team meets at 8 am by the workshop gate, standing up, before the potters fire the kiln.

### Sprint Review

The **Sprint Review** comes near the end. The team shows what it built to the stakeholders, and together they decide what to do next. Timebox: four hours.

The Guide says it's "a working session" and the team "should avoid limiting it to a presentation". At Kekeli's first review a trader places a real order on her own phone while the potters watch. She says she'd rather pay half on ordering and half on delivery. That becomes a new Product Backlog item, and the treasurer moves it near the top.

### Sprint Retrospective

The **Sprint Retrospective** ends the sprint. The Scrum Team on its own looks at how it worked (people, processes, tools, its quality standard) and picks the most helpful changes, sometimes putting them straight into the next sprint's plan. Timebox: three hours.

The review asks whether this is the right product. The retrospective asks how the team can work better. Kekeli's team notices that two of them each lost a day waiting for someone to check their code. Their change for the next sprint: whoever finishes something posts it in the team chat, and someone checks it the same day.

## The artefacts

An **artefact** in Scrum is something the team keeps visible so everyone inspects the same facts. Since 2020 each of the three has a **commitment**, a goal or standard to measure it against: the Product Backlog has the Product Goal, the Sprint Backlog has the Sprint Goal, and the Increment has the Definition of Done.

### Product Backlog and Product Goal

The Guide calls the **Product Backlog** "an emergent, ordered list of what is needed to improve the product". Emergent means it keeps changing as the team learns. Ordered means there's a first item, a second and so on. If something isn't on it, the team isn't doing it.

The **Product Goal** is the long-term target the list works towards. For the potters: "Traders outside Kpandu can order and pay for pots without phoning anyone." Breaking big items down and adding detail and sizes is called **refinement**, and it goes on all the time.

### Sprint Backlog and Sprint Goal

The **Sprint Backlog** is the Sprint Goal (why), the items chosen (what) and the Developers' plan (how). The Developers own it and update it as they learn.

The goal gives them room to move. When Kekeli's team finds the SMS account won't be ready in time, they agree with the treasurer to confirm orders by WhatsApp for now. The item changed; the goal held.

### Increment and Definition of Done

The Guide calls an **Increment** "a concrete stepping stone toward the Product Goal": a usable piece of the product that adds to everything built before and has been checked to work with it. A team can make more than one in a sprint, and can release one before the review.

The **Definition of Done** is the team's written quality standard: what must be true before work counts as part of an Increment. Kekeli's team writes theirs on day one:

- another Developer has read and approved the code;
- it works on the group's test phone over a slow connection;
- one potter has tried it without help;
- it's running on the server, not on someone's laptop.

Work that doesn't meet it can't be shown at the Sprint Review. It goes back to the Product Backlog. That rule stops "almost done" piling up, the way the half payment screen did.

Story points, velocity, burndown charts and Sprint 0 are common team practice, not Scrum Guide rules; the Guide mentions burn-downs only as one way to forecast, and says they don't replace empiricism. The [next lesson](03-backlogs-user-stories-and-estimates.md) covers them.

## In the course

Scrum was taught in two sessions. The Scrum lecture went through the cycle (from 19:36), timeboxing and the daily scrum (32:04), the three roles with no boss among them (34:18 to 38:01) and the Definition of Done (57:22, 64:59). It called the events "ceremonies", a word many teams use that the Guide doesn't. A later Scrum workshop on the cafeteria example returned to the Definition of Done (80:45), the daily scrum at about 15 minutes (92:43), the review with stakeholders (119:43) and the retrospective as a team-only meeting, with formats such as Start, Stop, Continue (124:04 to 125:23). The workshop still used the old three daily-scrum questions (94:22 to 95:08). Quiz 2, on 22 October 2026, asked about the roles, events and artefacts, and Quiz 1 had a couple of Scrum questions too.

In the final project both companies ran sprints and tracked their work in GitHub issues.

- Company A built Twɛn, a virtual queue for hospital outpatient departments that keeps working offline. Their README says "The Product Owner is the instructor". Their decision record of 23 November 2026 explains why: an earlier decision had given the role to a team member, which they reversed because the instructor had said in the Scrum lecture that he was Product Owner for the class, as he represents it. They rejected keeping a student Product Owner as well, since "Scrum has one Product Owner, not a committee". In the Guide the Product Owner is a member of the Scrum Team; here, as the record says, the role sat outside the team. [Company A's capstone](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare: service reminders and checked mechanics for drivers in Accra. Their Sprint 3 goal spanned both halves of the product: an authentication, vehicle and service-log API, high-fidelity wireframes and the first frontend screens. Their review and retrospective record says the goal was not met: 4 of 19 issues closed, the backend half delivered a day late, the frontend half not started. The record lists what was and wasn't delivered, then looks at why. The frontend fell behind while the backend moved ahead, and a mobile app was started "without a team decision, using time the web screens needed". The actions for the next sprint made frontend screens the top priority until the end-to-end check passes, and sent any scope change to a team decision before work starts. [Company B's capstone](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- Scrum is a lightweight framework built on empiricism: make the work visible, inspect it often, adapt when it's off course.
- A Scrum Team is one Product Owner, one Scrum Master and the Developers, usually 10 or fewer, with no hierarchy.
- The Product Owner is one person who orders the backlog; the Scrum Master helps the team work well; the Developers plan and build.
- The Sprint (one month or less) holds Sprint Planning, the 15-minute Daily Scrum, the Sprint Review and the Sprint Retrospective.
- Each artefact has a commitment: Product Backlog (Product Goal), Sprint Backlog (Sprint Goal), Increment (Definition of Done).
- Story points, velocity, burndowns and Sprint 0 are team practice, not Guide rules.

**Definitions**

- **Empiricism**: deciding from what you observe, through transparency, inspection and adaptation.
- **Product Owner**: the one person accountable for the product's value and for ordering the Product Backlog.
- **Scrum Master**: the person accountable for the team using Scrum well and working effectively.
- **Developers**: everyone in the Scrum Team who builds any part of the Increment.
- **Sprint**: a fixed period of one month or less in which the team creates at least one Increment.
- **Timebox**: the most time an event is allowed to take.
- **Sprint Goal**: the single objective for one sprint.
- **Increment**: a usable, checked piece of the product that adds to all earlier ones.
- **Definition of Done**: the team's written quality standard that work must meet to count as part of an Increment.

**Practice questions**

1. A school in Nkwanta runs Scrum to build its fees app. The head teacher, the bursar and the board chair each send the Developers their own priorities every week. Which part of Scrum is being broken, and what should change?

    ??? note "Answer"
        The Product Owner accountability: the Guide says it's one person, not a committee. The school should choose one person (the bursar, say) to order the Product Backlog. The others can still ask for changes, but they take them to that person, and the Developers work only from the backlog, in its order.

2. At the end of a sprint, a new booking screen works on the developer's laptop but hasn't been reviewed or tested on a phone. The team's Definition of Done requires both. Can they show it at the Sprint Review? What happens to it?

    ??? note "Answer"
        No. Work that doesn't meet the Definition of Done isn't part of the Increment, so it can't be released or presented at the review. It goes back to the Product Backlog for the Product Owner to order. The team can say it wasn't finished, but shouldn't demonstrate it as done.

3. A team missed its Sprint Goal because two Developers built the same feature without knowing it. A manager suggests skipping the retrospective "since the sprint failed anyway". What would you say?

    ??? note "Answer"
        A missed sprint is when the retrospective helps most. Its job is to look at how the team worked and pick changes. The thing to ask is why two people could take the same work unnoticed. One change, such as every item having one named owner before work starts, could stop it happening again.

## Further reading

- [The 2020 Scrum Guide](https://scrumguides.org/scrum-guide.html), Schwaber and Sutherland, the short official definition of Scrum
- [Changes between the 2017 and 2020 Scrum Guides](https://scrumguides.org/revisions.html), on accountabilities, the Product Goal and the dropped daily questions
- [Flaccid Scrum](https://martinfowler.com/bliki/FlaccidScrum.html), Martin Fowler on teams that adopt Scrum's events but neglect the technical practices that keep code easy to change
