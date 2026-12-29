---
title: "What an intelligent system is: more than a model"
course: foundations-of-intelligent-computing
topic: what-intelligent-systems-are
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Foundations of Intelligent Computing Systems/Foundations of Intelligent Computing Systems.md (agenda v2, Monday 31 August, programme overview in the first morning session, ProSit launch at 11.00)
  - KB/ashesi/notes/Foundations of Intelligent Computing Systems/Documents provided for the Foundations Seminar.md (Intro and Overview deck p3, the discussion slide on what intelligent computing systems are; nothing else from the deck used)
  - KB/ashesi/notes/Foundations of Intelligent Computing Systems/Details about the PROSIT for the Foundations Seminar.md (brief p1 first question and the 15-minute talk to two ministers, described in our own words; brief p2 reference 1, Hulten ch. 1 and 2; Hulten ch. 1 extract read for the five elements, the definition of an intelligent system, the summary on balancing the elements and the For Thought list; the toaster example is C1 and not used)
  - KB/ashesi/notes/Foundations of Intelligent Computing Systems/PROSIT Capacity Building Group Recording (Transcribed).md (L36 to L42 the group starts drafting answers to the first question; L139 to L154 more draft definitions; ideas only, no wording, no speakers; the reported self-driving car point at L40 is C1 and not used)
  - KB/ashesi/notes/Foundations of Intelligent Computing Systems/Group Work for Foundations Seminar.md (Seminar One p1, a first one-line definition; Research Findings p3, a write-up that follows Hulten but lists four parts and leaves out the objective, taught D6; the light bulb question on p2 is C1 and not used)
  - KB/ashesi/notes/Foundations of Intelligent Computing Systems/Post Seminar Feedback Forms.md (reflection form p1, outcome list only, the first outcome is articulating the concept of an intelligent system and its key elements)
  - ~/Projects/School/lessons/foundations-outline.md row 02-01, rulings 10 and 11; foundations-taught.md B, C1, C2, D6
  - Hulten, G. (2018), Building Intelligent Systems, a guide to machine learning engineering, Apress, doi 10.1007/978-1-4842-3432-7 (cite only, not linked; ch. 1 from the set-reading extract)
  - Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., Chaudhary, V., Young, M., Crespo, J.-F. and Dennison, D. (2015), Hidden technical debt in machine learning systems, NeurIPS 28 (abstract read on proceedings.neurips.cc, full paper not read)
  - Zinkevich, M., Rules of Machine Learning, Google for Developers (page checked, author and pipeline rules)
---

# What an intelligent system is: more than a model

## What you'll learn

What people mean by an intelligent system, and the five things Geoff Hulten says every successful one has to get right: the objective, the intelligence, the experience, the implementation and the orchestration.

## Before you start

Nothing is needed. It helps to know what a model is, from [What machine learning is](../../machine-learning-essentials/01-foundations/01-what-is-machine-learning.md). The next lesson, [When a problem needs an intelligent system](02-when-a-problem-needs-one.md), asks whether you should build one at all.

## A sorter that scored 91%

Philomena Agyemang runs the customer desk at a regional electricity distributor based in Mim. On a normal day about 300 complaints reach her: text messages, WhatsApp messages and notes the call-line staff type up. Each one has to go to the right team. The faults crew deals with no power. Metering deals with prepaid credit that won't load. Billing deals with wrong bills. The safety team deals with anything dangerous, such as a fallen wire or a sparking pole.

For years two clerks read every message and sorted it by hand. Last year a contractor offered something faster. He took 6,000 old complaints the clerks had already sorted, trained a model on 5,000 of them and tested it on the other 1,000, which it had never seen. It put 91% of those in the right team. The distributor paid, and the model went live in March.

By May, three things had gone wrong.

A customer wrote that the pole by the lorry station had been "making fire noise since morning". The model sent it to the faults crew, who work through their list in order. It waited five hours before anyone saw it was a safety case.

The clerks stopped trusting the sorting after the first few slips, so they read every message again anyway. When they moved a complaint to the right team, nothing recorded the move. Nobody could say how often the model was wrong in real use.

Then a new tariff came in. Messages like "my units finished two days after I bought" tripled in a week. Most went to billing, though they were metering problems. The model had never seen anything like them.

The contractor's test was honest. So what did Philomena not have?

## A model and a system

A **model** is a program that has learnt a pattern from examples, here from complaints already sorted by hand. Give it a new complaint and it makes a guess.

In his 2018 book *Building Intelligent Systems*, Geoff Hulten draws a line between intelligence, the part that makes predictions about the world, and an intelligent system, which puts that intelligence to work. In his description, an intelligent system connects people to artificial intelligence to reach an objective that matters, and its intelligence gets better over time, especially by watching how people use it.

He says every successful one has to handle five things, and Philomena bought one of them. The sections below take them in the order a complaint meets them.

## The objective

The objective is what the system is for. Hulten asks for one that matters to the people it serves, meets the organisation's goals, and can be reached by a system you can actually build and keep running.

Philomena's contract said: sort complaints by team, at least 90% correct. That measures the model. It says nothing about the customer standing under a sparking pole.

A better objective for her desk: every safety report reaches the safety team within 15 minutes, and every other complaint reaches the right team the same working day. A sorter that is 91% right overall but slow on the rare dangerous ones fails it. The new objective also tells her what to count.

It has to be reachable too, including at 2 a.m.

## The intelligence

The intelligence is the part that makes the guess. Hulten says it can come from anywhere between simple heuristics and complex machine learning, and the job is to put the right kind on the right part of the problem.

A **heuristic** is a rule of thumb a person writes down. "If the message mentions fire, spark, smoke or a wire on the ground, send it to safety" is one.

So Philomena splits the work. A short list of danger words runs first, because missing a safety case is costly and the words that signal one are few. The model handles everything else, where the wording varies too much for rules. Somebody owns the danger list and adds to it when a new phrasing slips through, such as "the transformer is crying".

## The experience

The experience is where people meet the intelligence's output. Hulten says it should make the most of a guess when it's right and keep the damage small when it's wrong. It should also draw out feedback, so the system can learn.

Feedback comes in two kinds. **Explicit feedback** is someone telling the system it was wrong, such as pressing a "wrong team" button. **Implicit feedback** is something people do anyway that shows it, such as a clerk dragging a complaint into another queue.

At Philomena's desk the people are the clerks and the customers. The model gives a score for how sure it is of each guess. In March the screen didn't show it, so a shaky guess looked the same as a sure one, and the clerks had to read everything. Now guesses the model is very sure of go straight to the team, and the rest land in a "check me" pile for a clerk. Each customer gets a text with a reference number and the name of the team that has their complaint, so a wrong one can be put right with a reply.

The lesson on [helping people understand and correct an intelligent system](03-helping-people-understand-it.md) goes further into this part.

## The implementation

The implementation is all the code and services that run the intelligence, deliver its guesses, and record what happens next.

**Telemetry** is the record a running system keeps about itself and the people using it. For the desk, that means each complaint, the guess, how sure the model was, which team finally dealt with it and how long that took.

This is where March broke. Nothing logged a clerk's move, so the desk's best feedback was thrown away every day.

Cloud Computing's [Monitoring, golden signals, SLOs and error budgets](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md) covers watching a live service.

## The orchestration

Orchestration is keeping the parts working together as things change: when to update the model, how much to trust it this week, what to spend, and what to do about mistakes and people gaming it.

The tariff change is an orchestration problem. With the moves now logged, Philomena can see live accuracy each week. When it drops, the clerks label a few hundred of the new messages, and the model is retrained and tested on last week's complaints before it goes live. The old version is kept in case the desk needs to switch back. While accuracy is down, the "check me" bar goes up, so more guesses pass through a clerk.

Then there is abuse. Once customers learn that danger words jump the queue, some will write "spark" about a wrong bill. The desk counts how often a "safety" complaint turns out to be about money, and adds a check if the number climbs.

Cloud Computing's [MLOps: putting a model into production](../../cloud-computing/11-iot-edge-and-ml/03-mlops.md) shows how retraining and switching versions work in practice.

## How the five pull on each other

Hulten's point is that the five trade off: weakness in one has to be paid for by the others.

Philomena hits this with messages written in a mix of English and Twi. Few of the 6,000 old complaints were written that way, so at first the model is weak on them. The experience pays for it: the "check me" bar for these messages is set high, so most of them pass through a clerk. The objective gives a little too. Until the model has a few months of such messages to learn from, non-safety complaints get two working days instead of one. Safety reports keep their 15 minutes.

The whole system runs as a loop, with the objective deciding what counts as working.

```mermaid
flowchart LR
    A["Complaint arrives<br/>by text, WhatsApp<br/>or call"] --> B["Intelligence:<br/>danger list,<br/>then model"]
    B --> C["Experience:<br/>sure guesses to the team,<br/>shaky ones to a clerk"]
    C --> D["Clerks and customers<br/>accept or correct"]
    D --> E["Implementation:<br/>log the guess<br/>and the correction"]
    E --> F["Orchestration:<br/>check weekly,<br/>retrain, test, switch"]
    F --> B
```

## In the course

The seminar ran as one ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)): a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems. Its first question was what an intelligent computing system is. On the first morning, the programme overview had already put that question to the room as a short discussion, before the problem was launched.

Hulten's first two chapters were set readings. At the launch meeting our group drafted its own definitions first, as guesses to test, and then checked them against the reading during self-study. One of our research write-ups followed Hulten but listed only four parts, leaving out the objective. This lesson teaches all five.

Groups presented their answers to the whole problem at the end of the week. The seminar's first stated learning outcome was being able to explain what an intelligent system is and its key elements.

The Mim distributor, Philomena and every number in her story are invented.

## Revision

**Key points**

- Intelligence makes predictions. An intelligent system puts it to work for people and improves over time, especially by watching how they use it.
- Hulten names five things every successful one has to handle: the objective, the intelligence, the experience, the implementation and the orchestration.
- A good test score measures the model. The objective should measure what people need, such as a safety report reaching the right team within 15 minutes.
- The experience decides what a wrong guess costs and whether people's corrections come back as feedback. The implementation has to record those corrections, or they are lost.
- The five trade off: weakness in one has to be paid for by the others.

**Definitions**

- **Intelligent system**: a system that connects people to artificial intelligence to reach an objective, and whose intelligence improves over time.
- **Objective**: what the system is for, stated so you can tell whether it is being met.
- **Intelligence**: the part that makes predictions, from hand-written rules to machine-learned models.
- **Heuristic**: a rule of thumb written by a person.
- **Intelligent experience**: how the intelligence's output is shown to people, and how their reactions are collected.
- **Implementation**: the code, services and tools that run the intelligence, deliver its output, and gather telemetry and feedback.
- **Orchestration**: keeping the system in balance over time, including changes, mistakes, spending and abuse.
- **Telemetry**: the record a running system keeps about itself and its users.
- **Explicit and implicit feedback**: a person saying the system was wrong, and something a person does anyway that shows it was wrong.

**Practice questions**

1. A team shows you a model that predicts which customers will stop paying, 94% accurate when tested on customers it hadn't seen, and says the intelligent system is finished. What would you ask before agreeing? Argue both sides.

    ??? note "Answer"
        Ask about the other four elements. What is the objective: fewer unpaid bills, or just a list? Who sees each prediction, and what do they do with it? Can staff mark a wrong call, and is that logged? Who retrains it? For the team: 94% is real progress, and some of the rest can come after launch. Against: without an objective and a way to act, nobody uses the list, and without logging nobody knows when it starts to fail.

2. A garment factory in Asawinso adds a camera that grades finished shirts as first quality or seconds. The owner wants the camera's grade to send each shirt straight to its pile. The floor supervisor wants a worker to see the grade first and confirm it. Which experience would you choose?

    ??? note "Answer"
        It depends on what a wrong grade costs. If a good shirt sold as a second loses only a little money, sending shirts straight to their piles is fine, with a worker checking a sample. If a second with a crooked seam goes out as first quality and brings a buyer's complaint or a lost order, the confirm step is worth its time, at least for shirts the camera is unsure of. A middle path is to send sure grades straight to their piles and the rest to a worker, which also gives corrections to learn from.

3. A developer proposes retraining the complaint sorter automatically every night on the day's corrections, with no person involved. Philomena prefers retraining once a month after a test on recent complaints. Weigh the two.

    ??? note "Answer"
        Nightly retraining picks up new wording fast, which would have helped in the tariff week. But a bad day of corrections (say, from a new clerk who sorts wrongly) would go straight into the model with nobody checking. Monthly retraining with a test is slower but safer, and the old version stays ready if the new one is worse. A middle path is to retrain often but still test each new version on recent complaints before it goes live, and switch back if it drops.

## Further reading

- [Hidden technical debt in machine learning systems](https://proceedings.neurips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html), Sculley and colleagues' free 2015 paper; its abstract argues that quick wins from a model often come with large running costs in real systems, and lists causes to plan for, such as changes in the outside world
- [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml), Martin Zinkevich's free guide for Google; many of its rules are about the pipeline around the model
- Hulten, G. (2018), *Building Intelligent Systems: A Guide to Machine Learning Engineering*, Apress. Chapter 1 sets out the five elements (a book, not free)
