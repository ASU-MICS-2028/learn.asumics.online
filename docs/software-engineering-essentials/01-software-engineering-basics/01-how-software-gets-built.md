---
title: "How software gets built: the life cycle from idea to maintenance"
course: software-engineering-essentials
topic: software-engineering-basics
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 1.md (00:00 to 52:24)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 5.md (05:54 to 19:30)
  - School/Software Engineering Essentials course outline (topic list)
  - School/lessons/se-outline.md, se-taught.md (rulings 11 and 12, C2)
  - github.com/ASU-MICS-2028/se-company-a-capstone README (line 37, status)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/scrum/sprint-1-retro.md (Sprint 1 goal)
  - Glass, "Frequently Forgotten Fundamental Facts about Software Engineering", IEEE Software 18(3), 2001 (facts M2, M3, M5)
  - SWEBOK v3 Chapter 5, Software Maintenance (swebok.wikiworks.com)
  - Winters, Manshreck and Wright, Software Engineering at Google, chapter 1 (abseil.io)
---

# How software gets built: the life cycle from idea to maintenance

## What you'll learn

What software engineering is and how it differs from just writing code, the stages most software passes through from idea to retirement, the two broad ways teams move through those stages, and why looking after software once it's live usually costs more than building it.

## Before you start

Nothing, this is a good place to start. It helps if you've written a small program before, but you don't need to have.

## A program that worked on Saturday

Afua Dufie runs a small pharmacy in Abetifi. Her phone rings all day with the same question: "Do you have this medicine?" Most calls end with her walking to the shelf, checking, and walking back.

Her nephew, home from university, offers to fix it. Over one weekend he writes a program: a customer sends an SMS with a medicine's name, the program looks it up in a spreadsheet of stock, and it texts back "yes" or "no". On Saturday evening he tests it from his own phone. It works. He goes back to campus on Sunday.

By Wednesday Afua has questions he never thought about. Who updates the spreadsheet when a delivery arrives? A customer typed "paracetamol" with one "l" missing and got "no" while the shelf was full. The program runs on his laptop, which is now in Accra. A woman asked whether the medicine was safe for her child, and the program had no answer for that at all.

The code was fine. Everything around the code was missing. This lesson is about everything around the code.

## Programming and software engineering

**Programming** is writing instructions a computer can run. The nephew did that well.

**Software engineering** is the work of building software that the right people can use, that other people can change, and that keeps working as the world around it changes. It includes programming, plus finding out what's needed, planning, testing, putting the software where people can reach it, and looking after it afterwards.

People at Google sometimes say that software engineering is programming integrated over time (the phrase opens the first chapter of the free book *Software Engineering at Google*). A script you run once and throw away only needs to work today. Software a pharmacy depends on needs to work next year, after the stock list has doubled, the phone network has changed its rules and the person who wrote it has moved on.

The book names three differences: time, scale (more people and more code) and the trade-offs you have to make. More people touching the code means it has to be readable. A trade-off might be shipping something simple now, or spending another week so it's easier to change later.

## The stages

Most textbooks split the life of a piece of software into stages. Names differ from book to book, and in class we built our own list on the board, starting with planning, research and ideas before any requirements were written. The six below are the ones you'll meet most often.

```mermaid
flowchart LR
    R["Requirements<br/>what must it do?"] --> D["Design<br/>how will it fit together?"]
    D --> B["Build<br/>write the code"]
    B --> T["Test<br/>does it work, and is it right?"]
    T --> P["Deploy<br/>put it where people can use it"]
    P --> M["Maintain<br/>watch it, fix it, change it"]
    M -.->|"new needs and problems"| R
```

The dotted arrow matters most. Maintenance keeps feeding new work back to the start, for as long as anyone uses the software.

### Requirements: what must it do?

A **requirement** is something the software must do, or a rule about how well it must do it. You find requirements by talking to the people who'll use the software, watching how they work now and writing down what you learn.

If the nephew had spent an hour in the pharmacy, he would have found that customers misspell drug names, that Afua's assistant (not Afua) receives deliveries, and that some callers want advice the program shouldn't try to give. The last one is a requirement too: a clear line saying what the software will *not* do.

Requirements have their own lesson: [Requirements: what a system does, how well, and what it won't do](02-requirements.md).

### Design: how will it fit together?

**Design** means deciding the parts of the system and how they talk to each other, before you write much code. For the pharmacy that might be: an SMS gateway (a service that passes text messages between phones and a program), a small database of stock, a screen where the assistant records deliveries, and a rule that sends anything that looks like a medical question to a human.

Teams draw these decisions as diagrams, because changing a drawing is cheap. You might also build a **prototype** here: a rough, quick version (even paper sketches) to try an idea before committing to it. [Drawing a system](03-modelling-a-system.md) covers the main kinds of diagram.

### Build: write the code

This is the stage most people picture when they hear "software". The code follows the design and the requirements. On a team it also means agreeing how code gets shared, reviewed and merged (combined into the team's main copy of the code), so five people can work on one system without wiping out each other's changes.

### Test: does it work, and is it right?

Testing asks two different questions, and it's worth keeping them apart. **Verification** asks "did we build it right?" (does it do what the requirements say?). **Validation** asks "did we build the right thing?" (does it actually help the people it's for?).

The nephew's program passed his own verification: it answered "yes" for medicines in the spreadsheet. It failed validation the first day a real customer misspelt a name. Testing has its own lesson later in this course: [Testing: checking you built it right, and built the right thing](../07-testing-data-and-ethics/01-testing-and-quality-assurance.md).

### Deploy: put it where people can use it

**Deployment** means moving the software from the developer's machine to wherever it will run for real: a server, a phone app store, a computer in the shop. It also means doing that again, safely, every time there's a new version.

A program on one student's laptop isn't deployed: if the laptop travels, the pharmacy's SMS line goes silent. Many teams deploy first to a **staging** copy (a practice copy of the live system, used to check a release) and only then to the live system.

### Maintain: watch it, fix it, change it

**Maintenance** is everything done to the software after people start using it. That includes **monitoring**: watching the live system so you notice problems before customers ring to complain. It also includes fixing bugs, keeping up with changes around it and adding the features users ask for once they've tried it.

For Afua, maintenance will look like this: a new brand of malaria medicine arrives with a name the program doesn't know; the SMS provider changes how its service works; customers ask for prices as well as stock; the shop opens a second branch.

## Two ways to move through the stages

The stages say *what* has to happen. They don't say *in what order* or *how often*. Broadly there are two approaches.

In a **plan-driven** approach (the best-known version is called **waterfall**), you finish each stage before starting the next. All the requirements are gathered and signed off, then the whole design is done, then all the code is written, and so on down the page. The benefit is a full set of documents and a clear plan from the start. The cost shows up when you find a mistake late: if testing reveals a misunderstood requirement, going back up means redoing the design and code that were built on it.

In an **iterative** approach (agile methods are the common examples, such as Scrum, where the team works in fixed cycles of a few weeks called **sprints**), you go round all the stages many times in short cycles. Each cycle takes a small slice of the requirements, designs it, builds it, tests it and, ideally, gets it in front of users. The next cycle uses what you learned.

```mermaid
flowchart TB
    subgraph W["Plan-driven: once, in order"]
        direction LR
        w1[Requirements] --> w2[Design] --> w3[Build] --> w4[Test] --> w5[Deploy]
    end
    subgraph I["Iterative: many short cycles"]
        direction LR
        i1["Cycle 1<br/>stock check only"] --> i2["Cycle 2<br/>spelling help"] --> i3["Cycle 3<br/>prices"] --> i4["..."]
    end
```

Done iteratively, the nephew might have built only the stock check in the first week, put it in front of five real customers, and learned about misspellings on day two, while he was still at home, instead of from campus.

Neither approach is always right. Plan-driven work suits projects whose requirements are stable and which need full documents up front. Iterative work suits projects where nobody knows the full requirements yet, which is common for new products. Many real teams mix the two. The agile topic goes into how to choose, in [Plan-driven or agile: picking how to run a project](../03-agile-and-scrum/01-plan-driven-or-agile.md).

## Why maintenance costs the most

People usually budget for building software. Most of the money goes on what comes after.

Robert Glass, in a 2001 *IEEE Software* column listing facts he felt the industry kept forgetting, put maintenance at about 40 to 80 percent of software costs, 60 percent on average. Glass gave no sources in the column; they are his own summary, and they vary a lot between projects. But the sources in this lesson agree on the direction: over a system's life, looking after it usually costs more than building it in the first place.

Why? Mostly because successful software keeps being asked to do new things. Glass's column says enhancements (new features and improvements) make up roughly 60 percent of maintenance costs, and fixing errors only about 17 percent. The Software Engineering Body of Knowledge (SWEBOK, a free reference guide to the field published by the IEEE Computer Society) agrees: studies it cites found that over 80 percent of maintenance is about something other than fixing bugs.

SWEBOK sorts maintenance into four kinds. Here they are for the pharmacy:

| Kind | What it means | At Afua's pharmacy |
|---|---|---|
| Corrective | Fixing faults found after release | Misspelt names returning "no" |
| Adaptive | Keeping it working when its surroundings change | The SMS provider changes how its service works |
| Perfective | Adding features or improving it for users | Customers want prices, then a second branch |
| Preventive | Fixing hidden problems before they cause failures | Noticing the stock count can go below zero and guarding against it |

There's one more cost that surprises people. Before you can change code, you have to understand it. SWEBOK says research puts about half of all maintenance effort into understanding the software being changed; Glass's figure is lower, roughly 30 percent of maintenance time. Either way it's a big share.

## In the course

The life cycle was taught in the first lecture of Software Engineering Essentials (about the first 52 minutes, 00:00 to 52:24). The class built the stages up together on the board: planning, research and ideas first, then requirements, design with prototyping moved down next to it, then building, testing, deployment, and finally monitoring and maintenance. We used a toy idea of a drone that drops a parcel to walk through them. The same lecture touched briefly on verification and validation, and on waterfall versus agile or iterative ways of working. Plan-driven and agile approaches were covered properly a few weeks later, in the Scrum lecture (05:54 to 19:30). As far as the lecture notes show, the course didn't put numbers on the cost of maintenance; the figures above come from the sources named with them.

The course then practised the stages in two ways: an inclusive ordering system for a campus cafeteria, for students with visual impairment or ADHD, designed in the first two prosits (problem-based group exercises), and a final project in which two student "companies" built and deployed a real product in Scrum sprints. Each company's records show a different part of the life cycle:

- Company A built Twɛn, a virtual queue for hospital outpatient departments that keeps working when the network drops. Their README (the front page of their code repository) says they submitted on 18 Dec 2026, and since 19 Dec the live copy has run on the class's shared server: the product kept running after hand-in, which is where maintenance begins. [Company A's capstone](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare: service reminders and checked mechanics for drivers in Accra. Their process was iterative, but their first sprint (9 to 23 November 2026) went on the early stages, with the goal "discovery and specs (UX, reminder rules, mechanic matching, test plan, risks, repo scaffold)". Requirements, design and a test plan came before the main build. [Company B's capstone](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- Programming is writing code; software engineering is building software that keeps working and keeps changing over time, with a team.
- The usual stages are requirements, design, build, test, deploy and maintain. Maintenance feeds new work back to the start.
- Verification asks "did we build it right?"; validation asks "did we build the right thing?"
- Plan-driven (waterfall) work finishes each stage before the next. Iterative work goes round all the stages in short cycles. Many teams mix them.
- Maintenance usually costs more than the first build, mostly because of new features and the time spent understanding existing code.

**Definitions**

- **Software engineering**: building and looking after software so the right people can use it and others can change it over time.
- **Requirement**: something the software must do, or a rule about how well it must do it.
- **Prototype**: a rough, quick version of an idea, built to test it before committing.
- **Verification**: checking the software does what its requirements say.
- **Validation**: checking the software meets the real needs of the people it's for.
- **Deployment**: moving software to where it runs for real users, and doing so again for each new version.
- **Staging**: a practice copy of the live system, used to check a release before it goes live.
- **Maintenance**: all the work done on software after people start using it, including monitoring, fixes and new features.
- **Waterfall**: a plan-driven approach where each stage is finished before the next begins.
- **Iterative development**: building software in short cycles, each going through all the stages for a small slice of the work.

**Practice questions**

1. A school in Wenchi pays a developer to build a fees app. It passes every test in the contract, but parents keep paying in person because the app needs an email address and most of them don't use email. Is this a verification problem or a validation problem? What stage should have caught it?

    ??? note "Answer"
        Validation. The app was built right (it passed the tests written from the requirements) but it wasn't the right thing for the parents. The requirements stage should have caught it: watching or talking to a few parents would have shown that most don't use email, and the requirement would have said phone numbers instead.

2. A new start-up wants an app that links tailors with customers. The founders aren't sure yet whether customers mainly want to book fittings, buy fabric or both. Would you lean plan-driven or iterative, and why?

    ??? note "Answer"
        Lean iterative. Nobody knows the full requirements yet, so signing them all off at the start would likely lock in wrong guesses, and finding that out in testing would mean redoing design and code. Short cycles let the team build one small slice (say, booking a fitting), put it in front of real customers, and let what they learn shape the next cycle.

3. A manager says: "The app is built and tested, so the money's spent. Maintenance is just the odd bug fix." Using the figures in this lesson, explain why that's likely wrong.

    ??? note "Answer"
        Glass's figures put maintenance at roughly 40 to 80 percent of software costs (60 percent on average), so the first build is likely the smaller share. Bug fixing is also the smaller part of maintenance: Glass puts error correction at about 17 percent of maintenance costs and enhancements at about 60 percent, and SWEBOK cites studies finding over 80 percent of maintenance isn't bug fixing. Most of the money goes on new features, keeping up with changes around the app, and time spent understanding the code before changing it.

## Further reading

- [What is software engineering?](https://abseil.io/resources/swe-book/html/ch01.html), chapter 1 of *Software Engineering at Google*, free online, on time, scale and trade-offs
- [Software maintenance](https://swebok.wikiworks.com/Chapter_5:_Software_Maintenance), the SWEBOK chapter on the kinds of maintenance and why it costs what it does
- [Is high quality software worth the cost?](https://martinfowler.com/articles/is-quality-worth-cost.html), Martin Fowler on why messy code makes every later change slower
