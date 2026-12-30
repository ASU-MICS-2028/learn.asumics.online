---
title: "Running a drill: tabletop and hands-on exercises"
course: information-security-and-incident-response
topic: testing-the-plan
order: 2
video: {type: presenter, youtube: null}
sources:
  - "ProSit 06 brief, part 4 items R1 and R2 (drills, after-action report, playbook version 2), checking only; no wording, scenario, drill list or timing used"
  - "ProSit 06 lab guide, Part 4 and the session plan (drills mixing tabletop and functional parts, roles, another team evaluating, hotwash, drill and decision logs, short after-action report, playbook version 2 with each change traced to a drill); its drill rules, roles list, timings, drills and openings deliberately not reused or followed"
  - "infosec-outline.md row 03-02, cross-course map, rulings 1, 3 and 7; infosec-taught.md C1 (drills A to D kept out), C2, D3"
  - "NIST SP 800-84, Guide to Test, Training, and Exercise Programs for IT Plans and Capabilities, September 2006, nvlpubs.nist.gov PDF and csrc.nist.gov/pubs/sp/800/84/final (read 30 Dec 2026; section 2 opening text, tabletop and functional definitions; 2.4 four phases design, develop, conduct, evaluate, hotwash and after action report; 4.1 and 5.1 exercise after organisational changes or plan updates; 4.2 operational tabletops two to eight hours; 4.2.5 facilitator and data collector; 4.3 short concise scenario often more effective, evaluation criteria set before the exercise; 4.4 hotwash asks where participants excelled, needed training and what plan areas to update; 4.5 report contents, plan coordinator updates the plan; 5.1 training and tabletop before a functional exercise; 5.2.5 controllers, data collectors, simulators; 5.3 MSEL and message injects, each inject has time, to whom, from whom, means and text; 5.4 participants told of exercise artificialities, director ends the exercise at once in a real emergency; footnote 17 full-scale)"
  - "FEMA, Homeland Security Exercise and Evaluation Program (HSEEP) doctrine, 2020 revision, fema.gov PDF (read 30 Dec 2026; table 2.5 tabletop, the drill table and glossary entry (validates a single operation or function), table 2.8 functional exercise, planning team members usually trusted agents not players and must not divulge exercise information, observer briefing so observers don't interrupt, player hotwash led by an experienced facilitator kept constructive, AAR/IP, SMART objectives and corrective actions tracked to completion)"
  - "CISA Tabletop Exercise Packages page, cisa.gov/resources-tools/services/cisa-tabletop-exercise-packages (read 30 Dec 2026; over 100 CTEPs; template objectives, scenarios and discussion questions; templates for invitation, slide deck, feedback form and after action report)"
  - "CISA Cybersecurity Scenarios page, cisa.gov/resources-tools/resources/cybersecurity-scenarios (read 30 Dec 2026; DOCX situation manuals for ransomware, insider threat, phishing and others)"
  - "Site pages linked, Information Security 01-03 and 03-01, Cyber 08-02, Software Engineering 06-03; setting, people, numbers, injects and practice cases invented"
---

# Running a drill: tabletop and hands-on exercises

## What you'll learn

How to plan a tabletop exercise and a hands-on (functional) one, who does what on the day, how to write injects, and how a hotwash and an after-action report turn into version 2 of your playbook.

## Before you start

[Incident response plans, playbooks and severity scales](../01-managing-security/03-plans-playbooks-and-severity.md) shows how to write the playbook you'll be testing. [Testing your plan with small simulated incidents](01-testing-with-simulated-incidents.md) tests the technical side on your own machine; this lesson tests the people.

## A playbook nobody has tried

Ahoto Cooling Services installs and services air conditioners in Kwahu-Tafo. Many customers own big family houses in town but live in Accra or abroad, so a caretaker lets the technicians in. Kwartemaa Oduro owns the firm, Kusi Ansong leads the technicians, and Asabea Ampadu keeps the bookings: each week's job list gives the house, the owner, when they're away and the caretaker's number.

In March, two men in overalls told a caretaker in the next town that a cooling firm had sent them, and left with the owner's television. Kwartemaa wrote a one-page playbook that night for someone posing as an Ahoto technician: tell Kwartemaa, call the caretaker, call the police, warn the other caretakers.

Obed Akyeampong, who teaches ICT at the senior high school, asked: "Who does each of those, with what, and how fast?" Nobody knew. Could they find out without waiting for a thief?

## Tabletop and functional exercises

NIST's guide to exercises, SP 800-84, describes two kinds. A **tabletop exercise** is a discussion. People with roles in the plan sit together, a facilitator describes a made-up incident and asks questions, and they talk through what they would do. Nothing is touched.

A **functional exercise** has people carry out their duties in a simulated setting: they make the calls and run the steps, but on test targets. NIST says an exercise of the whole plan is sometimes called full-scale, which is more than a small firm needs.

| | Tabletop | Functional |
|---|---|---|
| What people do | Talk through their actions | Carry out some of them |
| Typical length (NIST) | Two to eight hours for an operational team | Several hours to several days |

The US Homeland Security Exercise and Evaluation Program (HSEEP), run by FEMA, keeps "drill" for a hands-on check of one function; here it means any practice run.

NIST suggests a tabletop first, so people know their roles before they're timed. Ahoto held the tabletop on Saturday 25 April and the hands-on part the next Saturday.

## Planning one

NIST's method has four phases: design, develop the documents, conduct, evaluate. Start with objectives. HSEEP asks for SMART ones: specific, measurable, achievable, relevant and time-bound. Obed and Kwartemaa wrote two:

1. Within 30 minutes of a caretaker's report, every caretaker is warned.
2. Everyone can say who decides each step, and who speaks for the firm outside it.

Then the scenario. NIST warns that long, detailed scenarios get picked apart instead of played. Obed's was four lines: a normal morning, and a caretaker phones to say two Ahoto technicians are at the gate for a job that isn't on the list. You needn't start from nothing: CISA offers over 100 Tabletop Exercise Packages (CTEPs), each with template objectives, discussion questions and an after-action report. They're written for the US, so swap in your own people and laws.

Then the boundaries. NIST says players are told in advance what is simulated, and play ends at once if a real emergency starts. No real caretaker or customer would be called unless they had agreed beforehand.

Last, write down what the note-taker should look for. NIST bases it on the objectives and fixes it in advance, so the notes show whether each was met.

## Who does what

NIST names two staff for a tabletop: a **facilitator**, who leads the discussion, and a **data collector**, who records what happens. HSEEP calls the people being exercised **players**, and lets **observers** watch, briefed first so they don't interrupt. A functional exercise adds controllers, who keep play on schedule, and **simulators**, who play outsiders such as a customer or the police.

A small firm doubles up. HSEEP says planners usually don't play; they're trusted agents who keep the scenario to themselves. At Ahoto, Obed facilitated, controlled and played every outsider by phone. Kwartemaa's sister, who keeps the books on Fridays, was data collector and timed every decision. Kwartemaa, Asabea and Kusi played, and Kusi's two apprentices watched as observers.

## Injects

An **inject** is a prepared message given to players to move the story on and make someone act. NIST says each records when it goes in, to whom, from whom, how it arrives and its exact text. Bigger exercises keep them in a master scenario events list. Obed's was one sheet:

| Time | From | To | How | Message |
|---|---|---|---|---|
| 14:05 | "Caretaker" | Asabea | Call | "Your two technicians are at the gate for the servicing. Shall I open?" |
| 14:20 | "Second caretaker" | Kusi | Call | "Your man phoned last night to confirm Thursday. He knew the owners are in London." |
| 14:40 | "Owner in Accra" | Kwartemaa | Call | "My caretaker says your men took the outdoor unit for repair. I booked nothing." |
| 14:55 | "Radio presenter" | Kwartemaa | Call | "Listeners say Ahoto's men are robbing houses. Will you come on air at noon?" |

The second mattered most: whoever is calling has the job list.

## Two Saturdays

The tabletop ran from 14:00 to 15:10. Asabea told Kwartemaa six minutes after the first call. Then the talk stalled: a caretaker had no way to check that a technician was real, and nobody could say where the job list went. Kwartemaa and Kusi argued for ten minutes over a warning on the town's Facebook group.

At 15:15 the next Saturday, Obed handed Asabea the first card again for the hands-on part. Kwartemaa wrote a warning and sent it by SMS to six staff and family numbers standing in for the 37 caretakers. Kusi phoned three caretakers who had agreed to take a practice call.

The warning landed at 15:49, 34 minutes after that card, so objective 1 was missed by four. Twenty-two of those minutes went on agreeing the wording. The calls took 11 minutes, because the caretakers' numbers were only in Kusi's phone.

[MTBF and MTTR](../../software-engineering-essentials/06-software-quality/03-mtbf-and-mttr.md#what-mttr-is-made-of) finds most repair time passes before anyone acts; here it went on words that could have been written months earlier.

## The hotwash

A **hotwash** is the short debrief straight after play. NIST has the facilitator ask where people did well, where they need training, and what in the plan should change. HSEEP wants it led by an experienced facilitator and kept constructive.

Obed's one rule: talk about the plan, not the person. Asabea said the job list was printed every Monday and pinned on the workshop wall. The apprentices, asked last, said customers waiting for repairs read it. They settled the Facebook argument: a short post, from Kwartemaa only, once an incident is declared.

## The after-action report

The **after-action report** writes it down. NIST says it gives the background (purpose, objectives, players, scenario), what the facilitator and data collector saw, and recommendations for the plan. HSEEP pairs it with an improvement plan of SMART corrective actions, tracked until done. Ahoto's ended with:

| What we saw | Change | Owner | By |
|---|---|---|---|
| Caretakers can't check a technician | Card for each caretaker: only open after calling the shop's number | Kwartemaa | 9 May |
| Job list on the workshop wall | Full list on the office laptop only; technicians get the day's jobs | Asabea | 9 May |
| 22 minutes to agree a warning | Pre-written SMS and Facebook post in the playbook | Kwartemaa | 16 May |
| Caretakers' numbers only in Kusi's phone | Office contact list, updated weekly | Asabea | 16 May |
| Nobody named for the radio | Kwartemaa speaks; others refer callers to her | Kwartemaa | 9 May |

After a real incident, the [lessons-learned review](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md#the-lessons-learned-review) does the same job.

## Playbook version 2

NIST ends the cycle with the plan's owner updating it from the report. Each change in Ahoto's version 2 points to a row above:

1. Beforehand: caretaker cards handed out, the job list kept off the wall, caretakers' numbers on the office list.
2. Asabea declares as soon as a caretaker reports a visit that isn't on the day's jobs, and tells Kwartemaa.
3. Kwartemaa sends the pre-written SMS to every caretaker and posts the warning; Kusi phones the houses booked that week.
4. Kwartemaa reports to the police, checks the reporting duties, and is the only one who speaks to the press.

The header now reads "Version 2, after the drill of 25 April". Who may declare, and the severity levels, still come from the plan in [Incident response plans, playbooks and severity scales](../01-managing-security/03-plans-playbooks-and-severity.md).

NIST says to exercise again after the plan or the organisation changes, so Obed booked the same scenario for six months' time.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital. In ProSit 06, after writing a playbook for the company's phones and tablets, teams were asked to run drills built on the company's recent incidents, each a tabletop discussion and some with a hands-on part, with roles assigned and another team evaluating. Then came a hotwash, a short after-action report and a version 2 of the playbook, and each change in it had to point back to what a drill showed.

## Revision

**Key points**

- A tabletop talks a scenario through and finds gaps in who decides. A functional exercise carries out steps on test targets and finds the slow ones.
- Before the day: SMART objectives, a short scenario, what is simulated, and what to record. Planners don't play.
- Each inject has a time, sender, receiver, channel and exact text, and should make someone act.
- Hotwash straight after; the after-action report gives corrective actions with owners and dates; version 2 traces each change to it.

**Definitions**

- **Tabletop exercise**: a facilitated discussion of a made-up incident, where nothing is touched.
- **Functional exercise**: an exercise where people carry out their duties in a simulated setting.
- **Facilitator**: the person who leads a tabletop and asks the questions.
- **Data collector**: the person who records what players do and when.
- **Players**: the people whose roles in the plan are being exercised.
- **Observers**: people who watch an exercise without taking part.
- **Simulator**: exercise staff playing an outside person or organisation.
- **Inject**: a prepared message given to players to move the scenario on.
- **Hotwash**: the debrief held straight after an exercise.
- **After-action report**: the written record of an exercise, with observations and recommended changes.

**Practice questions**

1. A goat trader in Donkorkrom wants a functional exercise on the firm's real payment account "to make it realistic", sending small real payments to a fake supplier. Argue for and against.

    ??? note "Answer"
        For: real systems show real delays, such as a bank holding a new payee. Against: real money moves, the bank may treat it as an attack, and one mistake makes the exercise an incident. NIST describes functional exercises as run in a simulated setting. A middle way: a test payee agreed with the bank, and the bank told when play starts.

2. A Donkorkrom district office's only IT officer wants to facilitate the tabletop on his own playbook and play in it too. What could go wrong, and what would you suggest?

    ??? note "Answer"
        He wrote the scenario, so he'll steer towards what he already worries about, and others will wait for his answers. HSEEP lets planners play when staff are short, as long as they don't give the scenario away, which is hard when it's yours. Better: someone else facilitates from his scenario while he plays.

3. After a tabletop at a Donkorkrom leatherworks with eight staff, the after-action report has twelve recommendations and no owners, because "everyone is responsible". The manager says that's fine, the hotwash was so good. Argue both sides.

    ??? note "Answer"
        For: the discussion itself taught people their roles. Against: HSEEP asks for specific, time-bound corrective actions tracked to completion, and an item nobody owns usually isn't done. Twelve is a lot for eight people. A fair answer: keep the three or four that matter most, each with an owner and a date, and check them at the next exercise.

## Further reading

- NIST, [SP 800-84, Guide to Test, Training, and Exercise Programs for IT Plans and Capabilities](https://csrc.nist.gov/pubs/sp/800/84/final) (September 2006), sections 4 and 5, with sample facilitator guides, injects and after-action reports in its appendices
- CISA (the US Cybersecurity and Infrastructure Security Agency), [Tabletop Exercise Packages](https://www.cisa.gov/resources-tools/services/cisa-tabletop-exercise-packages), and the downloadable [cybersecurity scenarios](https://www.cisa.gov/resources-tools/resources/cybersecurity-scenarios), including ransomware and phishing
- FEMA, [Homeland Security Exercise and Evaluation Program (HSEEP)](https://www.fema.gov/emergency-managers/national-preparedness/exercises/hseep), 2020 doctrine, on objectives, hotwashes and improvement plans
