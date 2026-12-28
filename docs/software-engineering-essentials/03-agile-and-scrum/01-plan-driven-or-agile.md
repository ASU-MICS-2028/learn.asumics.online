---
title: "Plan-driven or agile: picking how to run a project"
course: software-engineering-essentials
topic: agile-and-scrum
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 1.md (05:11 to 06:23)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 5.md (05:54 to 19:30, 65:21 to 70:05)
  - School/Software Engineering Essentials/reading/complete/Agile Software Development SCRUM.pdf (plan-driven vs adaptive slide, checking only)
  - Ghimire and Charters, The Impact of Agile Development Practices on Project Outcomes, Software 1(3), 2022 (sections 4, 6 and 7)
  - Royce, Managing the Development of Large Software Systems, 1970
  - agilemanifesto.org (values, principles, history page)
  - Scrum Guide 2020 (scrumguides.org), The Sprint
  - Fowler, The New Methodology (martinfowler.com/articles/newMethodology.html), section on fixed-price contracts
  - Boehm and Turner, Balancing Agility and Discipline, 2003 (cited by name only)
  - School/lessons/se-outline.md, se-taught.md (ruling 2, C1, C2)
  - github.com/ASU-MICS-2028/se-company-a-capstone README.md line 225
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/scrum/sprint-1-retro.md to sprint-4-retro.md (line 3 of each, sprint dates)
---

# Plan-driven or agile: picking how to run a project

## What you'll learn

What plan-driven and agile working ask of a team, what the Agile Manifesto says (and doesn't say), how the choice changes contracts and documents, and a handful of questions that help you pick one, or a mix, for a real project.

## Before you start

Read [How software gets built](../01-software-engineering-basics/01-how-software-gets-built.md) first. It introduces the stages of a project and the two broad ways of moving through them. [Requirements](../01-software-engineering-basics/02-requirements.md) helps too, since most of the difference between the two ways is about what happens to requirements.

## Two jobs in one week

Kafui Ametefe writes software in Dambai. In the same week he gets two calls.

The first is from the manager of the Dambai lorry station. He wants a booking system for the long-distance buses that stops selling once every seat on a bus is taken, records each passenger's name and a contact number, and prints the passenger list before the bus leaves. In this story the transport regulator must approve the system in writing before it is used, and it wants to see the full design first.

The second is from the organisers of a youth football league in Dambai. They want "something on the phone" for the league. Ask them what exactly, and you get five answers: fixtures, live scores, player registration, ticket sales, and one coach who just wants fewer calls asking what time kick-off is.

Kafui has always worked one way: write a full specification (a document that sets out everything the software must do), get it signed, build, test, hand over. Should he run both jobs like that?

## Plan-driven: decide first, then build

A **plan-driven** project (the waterfall from [How software gets built](../01-software-engineering-basics/01-how-software-gets-built.md) is the best-known kind) finishes each stage before the next, and each stage ends in a document that someone signs off at a **gate** before the next stage may start.

Documents carry the project, so people can leave or join and the knowledge stays. Once the requirements are signed, a change means a written request, a look at what it affects, a new estimate and a new signature (often called **change control**). Progress is measured against the plan: you know on day one what "finished" means.

The weak spot is feedback. Users usually see working software near the end, so a wrong guess about what they need is found late, after design and code have been built on top of it. Winston Royce described this risk in 1970, in the paper usually credited with drawing the waterfall (the word never appears in it). After drawing the one-pass sequence, he wrote: "I believe in this concept, but the implementation described above is risky and invites failure." Problems found in testing could force a redesign, with "up to a 100-percent overrun in schedule and/or costs". The rest of his paper adds steps to cut that risk, such as building the program twice.

## Agile: build a little, show it, adjust

An **agile** project works in short, fixed cycles. Each cycle takes a few of the most important things, builds them all the way to working software, shows the result to the people who'll use it, and lets what they say shape the next cycle. A fixed or maximum length of time for an activity is called a **timebox**: when the time is up, the cycle ends, finished or not, and the team looks at what it has.

The word "agile" comes from a short statement written in February 2001, when seventeen people who had been building lighter ways of working met at a ski resort in Utah. Their **Agile Manifesto** has four lines:

- "Individuals and interactions over processes and tools"
- "Working software over comprehensive documentation"
- "Customer collaboration over contract negotiation"
- "Responding to change over following a plan"

It ends: "while there is value in the items on the right, we value the items on the left more." People often skip that sentence. Documents, plans and contracts stay; when you have to choose, you lean left. An agile team still writes down its requirements and signs agreements, but keeps them lighter and expects them to change.

Three of its twelve principles show how different the day-to-day work feels:

- "Welcome changing requirements, even late in development."
- "Deliver working software frequently, from a couple of weeks to a couple of months, with a preference to the shorter timescale."
- "Working software is the primary measure of progress."

Agile covers a family of methods, of which **Scrum** (cycles of one month or less called sprints) is the most common: see [Scrum: the team, the events and the artefacts](02-scrum-roles-events-and-artefacts.md) and, for Extreme Programming (XP), Kanban and the rest, [XP, Kanban and other agile methods](04-xp-kanban-and-other-agile-methods.md).

## The league app, run both ways

Plan-driven, he spends two weeks with the organisers writing a specification that covers all five ideas, gets it signed, then builds for two months. By delivery day the season is half over. Parents mostly wanted fixtures and final results; matches are free to watch, so the ticket screens sit unused. Live scores need someone at every pitch typing in goals, and nobody volunteers. The organisers didn't know any of this until they saw it.

Agile, he starts with the one thing the organisers agree on most (this week's fixtures, on a page parents can open) and has it in their hands at the end of the first two-week cycle. By the end of the second, parents are asking for results, so results go next. The organisers decide registration can wait until next season. Nobody asks about tickets again, so they never get built.

| | Plan-driven | Agile |
|---|---|---|
| Requirements | Gathered and signed at the start | A ranked list that changes as people learn |
| When users first see something | Near the end | After the first cycle |
| Documents | Full, and they carry the project | Lighter, kept up to date as it goes |
| What's fixed | What gets built (scope) | The time and the team; scope moves |
| A change | A formal request and a new signature | Goes on the list and is ranked with the rest |
| Progress | How far through the plan | Working software in users' hands |

The row about what's fixed matters most. An agile project builds the most important things first, so if the money or time runs out, what's missing is the least important part.

## Contracts look different too

A plan-driven job fits a **fixed-price contract**: here is the specification, here is the price, here is the date. Martin Fowler, in his essay *The New Methodology*, points out the catch: "A fixed price contract requires stable requirements and hence a predictive process." If the requirements move, every change becomes an argument about whether it was "in the spec".

Agile teams still fix a budget. What they give up is fixing everything at once. In Fowler's words, "The usual agile approach is to fix time and price, and to allow the scope to vary."

Kafui could charge the league a fixed amount per two-week cycle and agree after each one whether to carry on. If they stop after three cycles, they've paid for three and have fixtures and results that work. Stopping halfway through a fixed-price job for all five features would leave half of everything and nothing finished.

## How to choose

No rule picks for you. Barry Boehm and Richard Turner, in their 2003 book *Balancing Agility and Discipline*, compared the two on a handful of factors, among them how much harm a failure causes, how fast requirements change and how big the team is. The questions below follow that idea in plain terms.

```mermaid
flowchart TD
    A["Do the requirements change<br/>or are they still unknown?"] -->|"Stable and well understood"| B["Must someone approve a full<br/>design before anything is used?"]
    A -->|"Unknown or changing"| C["Can you reach real users<br/>every week or two?"]
    B -->|Yes| P["Lean plan-driven"]
    B -->|No| D["Can it be released<br/>in small useful pieces?"]
    C -->|Yes| G["Lean agile"]
    C -->|No| H["Mix: plan the fixed parts,<br/>find a stand-in for users"]
    D -->|Yes| G
    D -->|No| P
```

How settled are the requirements? If the people asking can describe what they need and it won't move much, writing it down first saves rework. If they can't, like the league organisers, a full specification mostly records guesses.

Who has to approve it, and when? Some systems can harm people if they go wrong, and someone outside the team has to approve them against a written description first. Full documents give that person something to check.

Can it be used in small pieces? A fixtures page with no results is still useful. A booking system that sells seats but doesn't yet check how many are left is worse than none, because a bus could leave overloaded. When half a system is dangerous, you can still build it in cycles, but you shouldn't release it in cycles.

Can you reach users often? If the only person who can answer questions is a manager you see once a month, short cycles have nothing to learn from.

## Most teams mix the two

Most teams take parts of both, often called a **hybrid** approach. Kafui's bus job is a good case. The rules that keep people safe (one passenger per seat, a printed list before departure) are fixed and must be approved, so he writes those up front, gets them signed, and treats any change to them through a formal request. Nobody can describe the booking clerk's screens or the daily report well until they try them, so he builds those in two-week cycles and shows them to the clerk each time. Nothing goes live until the whole approved set works.

## Agile in name only

A team can call itself agile and do little of what that means: for example, two-week "sprints" with no one from the client ever looking at the work, no review at the end, and a fixed list of features signed at the start. That's a plan-driven project with agile words on it, and it loses the early feedback that was the point of working in cycles.

Dipendra Ghimire and Stuart Charters surveyed people working on agile teams in New Zealand and got 73 responses from 50 organisations. They asked which of twenty agile practices each team used (stand-up meetings, user stories, retrospectives and others) and what problems the project had. Teams that used more of the practices reported fewer problems with communication inside the team and fewer with the customer over requirements and priorities. They found no clear link between the number of practices and finishing on time or on budget. The authors suggest that an "Agile-lite" approach does not lead to good project outcomes.

This is a survey, so people reported on their own projects, and a correlation (two things tending to rise or fall together) doesn't show that adding practices caused the improvement: teams that adopt more practices may simply be more careful teams.

## In the course

In Software Engineering Essentials, the first lecture named the two ways briefly while building up the life cycle (Lecture 1, 05:11 to 06:23). The fuller treatment came in the Scrum lecture (Lecture 5, 05:54 to 19:30). It set plan-driven work against adaptive methods, said most companies now mix the two, and made the case for plan-driven work on safety-critical systems that need outside approval and full documents. We read the Agile Manifesto in class, with the point that it puts documents lower on the list without dropping them, and saw how contracts change when each sprint is its own light agreement (with the advice to have a lawyer either way). Near the end (65:21 to 70:05) the same lecture went through the practices from that week's reading, the Ghimire and Charters study above. As far as the quiz files show, the choice between the two wasn't examined on its own; most of the lecture went on Scrum, which the next lessons cover.

In the final project, two student "companies" each built and deployed a product in sprints. Their records show sprints of quite different lengths:

- Company A built Twɛn, a virtual queue for hospital outpatient departments that keeps working offline. Their README says: "We ran four sprints from 16 Nov to 10 Dec and a final one to 18 Dec." That's five sprints in about five weeks, so roughly a week each on average. [Company A's capstone](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare, service reminders and checked mechanics for drivers in Accra. Their first sprint lasted about two weeks. Sprints 2, 3 and 4 then ran for three days each: 24 to 26 November, 27 to 29 November, and 30 November to 2 December. The Scrum Guide says shorter sprints "can be employed to generate more learning cycles", though it also calls sprints "fixed length events", so changing the length partway through goes against the Guide. [Company B's capstone](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- Plan-driven work decides what to build first, moves through stages with sign-offs and handles change through formal requests. Users see the software late.
- Agile work builds a little at a time in short fixed cycles, shows each piece to users, and lets the scope move while the time stays fixed.
- The Agile Manifesto values the left of its four lines more than the right, while saying the right still has value; so agile contracts usually fix time and price and let the scope vary.
- Choose by asking how settled the requirements are, who must approve the system, whether it can be used in pieces, and how often you can reach users. Most teams mix the two.
- Calling a project agile without the practices (reviews with the customer, retrospectives, a changing list of work) loses the feedback.

**Definitions**

- **Plan-driven development**: working out what to build, and how, before most of the building starts, then following the plan stage by stage.
- **Gate**: a sign-off at the end of a stage, needed before the next stage starts.
- **Change control**: a formal process for approving changes to signed-off requirements.
- **Agile development**: building software in short, fixed cycles, each ending in working software users can try.
- **Agile Manifesto**: the 2001 statement of four values and twelve principles behind agile methods.
- **Timebox**: a fixed or maximum length of time for an activity (a sprint's length is fixed; other events have a maximum).
- **Fixed-price contract**: an agreement to deliver a set specification for a set price by a set date.

**Practice questions**

1. A shop owner in Kpandai wants an app but isn't sure which features she needs. She asks for one fixed price for "the whole thing". What deal would you offer, and what happens if she stops halfway?

    ??? note "Answer"
        Fix the price per cycle (say, two weeks) and let the features vary, building the most important first. If she stops halfway, she has paid only for the cycles done and has the most important features working, instead of half of every feature.

2. A developer says: "We're agile, so we don't write requirements or design documents." Using the Agile Manifesto, explain what's wrong with that.

    ??? note "Answer"
        The manifesto says that "while there is value in the items on the right, we value the items on the left more". Documentation still has value; agile teams keep it lighter and update it as they learn. A team with no written requirements has nothing to check its work against and nothing to hand a new member.

3. A company is building the software for a new market complex in Savelugu that sounds the fire alarm and unlocks the exit doors when smoke is detected. The fire engineers know exactly what it must do, and an inspector must approve it before the complex opens. The screens the security guards will use are new to everyone. How would you run this project?

    ??? note "Answer"
        A mix. The alarm and door rules are settled, a mistake could trap people, and an outside approver needs a full written description, so write those requirements and the design up front, get them signed, and change them only through a formal request. Build the guards' screens in short cycles and show them to guards each time. Nothing goes live until the whole approved system works, because an alarm that half works is dangerous.

## Further reading

- [Manifesto for Agile Software Development](https://agilemanifesto.org/) and its [twelve principles](https://agilemanifesto.org/principles.html), short enough to read in five minutes
- [The New Methodology](https://martinfowler.com/articles/newMethodology.html), Martin Fowler on why agile methods appeared and when they fit
- [Managing the Development of Large Software Systems](https://www.praxisframework.org/files/royce1970.pdf), Winston Royce's 1970 paper, the one usually cited for the waterfall
- [The Impact of Agile Development Practices on Project Outcomes](https://www.mdpi.com/2674-113X/1/3/12), Ghimire and Charters (2022), free to read
- [The Scrum Guide](https://scrumguides.org/scrum-guide.html), the official short definition of Scrum
