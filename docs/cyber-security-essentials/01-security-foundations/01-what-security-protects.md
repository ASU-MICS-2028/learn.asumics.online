---
title: "What security protects: goals, assets, threats and controls"
course: cyber-security-essentials
topic: security-foundations
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 1 Friday.md (32:35 to 36:43, 37:53 to 44:15, 52:59 to 55:09, 75:30 to 91:55)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 2.md (07:54 to 34:22)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 1.md (66:29 to 69:50, the warm-up task)
  - School/Cyber Security Essentials/lectures/ (L02 Security Principles deck; checking only, no examples reused)
  - School/Cyber Security Essentials/prosits/1/Week1-WarmUp-WS.pdf and Week2-Prosit1.pdf (shape only)
  - School/lessons/cyber-outline.md (row 01-01, rulings 2 and 3) and cyber-taught.md (A1, C1, C2, D13)
  - csrc.nist.gov/glossary (vulnerability, threat, countermeasures, non-repudiation)
  - NIST FIPS 199 and NIST SP 800-30 Rev. 1
  - Stallings and Brown, Computer Security - Principles and Practice, 5th ed., chapter 1 (cited by name only)
---

# What security protects: goals, assets, threats and controls

## What you'll learn

The words for describing a security problem (assets, vulnerabilities, threats, threat agents, attacks and controls), two goals beside the usual three (authenticity with non-repudiation, and accountability), and one picture of how they fit together.

## Before you start

Read Cloud Computing's [Security goals and who is responsible for what](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md) first. It explains confidentiality, integrity, availability and accountability, and shows a simple risk register. This lesson takes those goals as known and adds the rest of the vocabulary.

## The report that came from the wrong borehole

Mrs Achiaa Ntiamoah runs a small borehole-drilling business in Kumawu: one rig, a foreman, two drillers and an office laptop. Each job ends the same way. The crew fills a sterile bottle from the new borehole and drives it to a water-testing lab in Kumasi, and the lab's report goes to the client with the handover letter. Reports reach the office through a job app on the crew's phones, where each person has their own login.

Last year she spent GH₵ 4,200 on security: a GPS tracker for the rig and a steel cage for its compressor, because rigs left at a site overnight get stripped for parts.

In June a family at the edge of town got their report, and it was clean. Ten days later the daughter phoned the lab, on the number from the lab's own website, to ask what one of the figures meant. The lab had no sample from that address. The sample number on the report belonged to a borehole the crew drilled across town in May. Behind schedule, the foreman had taken May's PDF, changed the name and the date, and uploaded it. A real sample, tested the next week, showed bacteria from a badly sealed casing. The family had been drinking that water.

The tracker and the cage did their job: the rig still had every part. So what was the GH₵ 4,200 protecting, what actually needed protecting, and which fix would have caught this?

## The goals, and two more

In her business the three classic goals are about keeping the client list private to the office (confidentiality), keeping reports and records unchanged except by the right person (integrity), and having the rig and the job app working on the day of a job (availability).

Confidentiality is often mixed up with privacy. Privacy is about a person's own say over their information: whether it's shared, with whom, and for what. Confidentiality is a duty on whoever holds data, personal or not, to keep it from people who shouldn't see it. Whether a family's house appears in her Facebook photos is the family's choice: their privacy. Keeping the client list and site locations out of sight is her confidentiality job.

The course added two more goals: authenticity, which brings non-repudiation with it, and accountability.

**Authenticity** means that data, messages and people are genuine: they came from where they claim to come from. The June report claimed to come from the lab, about this family's borehole. It didn't. Integrity broke too, since a document was changed without permission, but the deeper failure is about origin. Nobody checked the report against the one place that could confirm it, the lab's own records.

**Non-repudiation** is the property that stops someone from denying an action later, because there's proof it was theirs. To *repudiate* is to deny. When Mrs Ntiamoah asked, the foreman first said someone else must have used his phone. An upload from his login is some evidence, but phones get borrowed and passwords get shared. A digital signature (topic 05) gives real non-repudiation to whoever signs: if the lab signed each report with a key only it holds, anyone could check the report came from the lab unchanged, and the lab couldn't later deny issuing it.

**Accountability** is defined in the Cloud lesson. Here it's the part of Mrs Ntiamoah's setup that worked: with a login each, the job app's log showed the upload came from the foreman's account at 21:40, on a day his phone was with him on site.

The course counted losing any of these goals as a security breach. June was a breach of authenticity and integrity, though no hacker came near a computer.

## Assets: what you're protecting

An **asset** is anything of value that needs protecting. Most lists split assets into a few kinds. Here are Mrs Ntiamoah's:

| Kind | In her business |
|---|---|
| Hardware | The rig and compressor, the crew's phones, the office laptop |
| Software and accounts | The job app and each person's login, the business email, the Facebook page |
| Data | Lab reports, each borehole's depth and GPS point, the client list, quotes |
| Networks and links | The mobile data the job app uses to send reports from site |
| People | Mrs Ntiamoah, the foreman, the two drillers, the lab staff |

People are assets because they hold knowledge and because they can be pressed or fooled. Some assets can't be held at all: her name in Kumawu rests on the promise that her water is safe because the lab said so.

The GH₵ 4,200 guarded the most expensive asset. The one that failed was a lab report, which costs a few cedis to produce and carries her whole reputation.

## Vulnerabilities, threats and attacks

A **vulnerability** is a weakness that something could use to cause harm. NIST's glossary says it can sit in a system, its security procedures, its internal controls or how it was built, so it needn't be in software at all. Mrs Ntiamoah's real weakness was in a procedure: every report passed through the crew on its way to the client, and nobody checked it with the lab. Others: any free phone app can edit a PDF, and the rig sits at a site overnight with nobody watching.

A **threat** is anything that could exploit a vulnerability and harm an asset. "Someone could hand over a report that didn't come from the lab" was a threat long before June.

A **threat agent** is whatever brings the threat about. It can be a person, a program or something with no intent at all:

- a foreman under pressure to finish one job and start the next;
- a lab clerk who types the wrong sample number by accident;
- thieves who strip unguarded rigs for parts;
- a lightning storm in the rainy season that kills the office laptop.

When the threat agent is a person or group acting on purpose, it's called an **adversary** or attacker. The thieves are adversaries, and so, in June, was the foreman: he wanted to save a day, not to hurt anyone, but he forged the report on purpose. The lab clerk and the lightning are threat agents but not adversaries, and they still count.

An **attack** is a threat that has actually been carried out, on purpose, by an adversary. The June report was an attack.

One name often covers all three. "Forged lab report" can mean the vulnerability (reports reach clients unchecked), the threat (someone could forge one) or the attack (it happened in June). When you write about security, say which one you mean.

[Who attacks and why](../02-threats-and-attacks/01-who-attacks-and-why.md) goes further into threat agents and sorts threats into categories.

## Risk, briefly

**Risk** is how far an asset is threatened: how likely the harm is, and how bad it would be if it happened. In the textbook's model risk needs all three pieces. With no asset, no weakness or nobody to use it, that particular risk mostly disappears. If reports went straight from the lab to the client, a foreman in a hurry would have nothing to forge.

[Measuring risk](../03-threat-modelling-and-risk/03-measuring-risk.md) in topic 03 measures risk properly.

## Controls: what you do about it

A **control** (also called a safeguard) is anything you put in place to protect the goals of an asset. There are two useful ways to sort controls, and every control has a place in both.

### By what they're made of

- Physical controls are things you can touch: locks, cages, guards, a GPS tracker.
- Technical controls are built into systems: passwords, access rights, encryption, firewalls, logs.
- Administrative controls (also called procedural) are rules people follow: policies, procedures, contracts, training.

### By when they act

- Preventive controls stop the harm happening.
- Detective controls notice that it has happened, or is happening.
- Responsive controls limit the damage and put things back afterwards. Corrective controls, which fix the fault that let the harm happen, are one kind.

Here is how her business could cover the June threat and the one she'd already worried about:

| Control | Type | When it acts | Goal it protects |
|---|---|---|---|
| The lab sends each report straight to the client and to the office; the crew only delivers the bottle | Administrative | Preventive | Authenticity, integrity |
| Before handover, the office checks the sample number with the lab itself, using the lab's own records or the number on its website, never details printed on the report | Administrative | Detective | Authenticity |
| A personal login for each crew member, with a log of every upload | Technical | Detective | Accountability |
| Disinfect the borehole, tell the family to boil water, and send a new sample | Administrative | Responsive (corrective) | Integrity of the report, and the family's safety |
| The GPS tracker and the compressor cage | Physical and technical | Preventive and detective | Availability |

The Cloud lesson says to name the goal before adding a control. Name the asset and the threat too: the GH₵ 4,200 covered a real threat (theft) to one asset, while the threat that hurt a family went through a procedure. The fix that closes it, the first row, costs almost nothing.

### Controls and countermeasures

The course drew a line between two words most people use as one. A **countermeasure** is a control aimed at one particular threat, often added in reaction to it, like the lab-direct rule Mrs Ntiamoah brought in the week after June. Every countermeasure is a control, but a general control such as a written security policy isn't aimed at any one threat. NIST's glossary treats countermeasures, security controls and safeguards as the same thing, so elsewhere you'll see the words swapped freely.

## How it all fits together

Owners value assets and want to keep risk to them low, so they put controls in place. Threat agents want to abuse or damage assets, which gives rise to threats. Threats exploit vulnerabilities, which raises the risk. Controls push it back down. Stallings and Brown's textbook draws this as one picture; here it is in her terms:

```mermaid
flowchart LR
    O["Owner<br/>Mrs Ntiamoah"] -- values --> A["Assets<br/>rig, lab reports, her name"]
    O -- puts in place --> C["Controls<br/>reports straight from the lab"]
    TA["Threat agent<br/>a foreman in a hurry"] -- gives rise to --> T["Threat<br/>a forged report"]
    T -- exploits --> V["Vulnerability<br/>reports pass through the crew unchecked"]
    V -- exposes --> A
    T -- raises --> R["Risk to the assets"]
    C -- removes or reduces --> V
    C -- lowers --> R
```

On any system, list the assets and the goal that matters most for each, find the weaknesses in technology, procedures and people, ask who or what could use them, and only then pick controls. Mrs Ntiamoah bought controls first.

Layering controls, so the check with the lab catches what the lab-direct rule misses, is defence in depth: see [Attack surface and defence in depth](03-attack-surface-and-defence-in-depth.md). Rules for designing systems that need fewer fixes are in [Security design principles](02-security-design-principles.md).

## In the course

This was taught in two lectures. The week 1 Friday lecture gave NIST's definition of cybersecurity (32:35 to 36:43), then the goals: confidentiality and privacy (37:53 to 41:57), integrity (42:34 to 44:15), availability (52:59 to 55:09), authenticity and non-repudiation (75:30 to 82:28), and accountability through logs (82:43 to 88:05), ending on what a breach is (91:55). Lecture 2 recapped the goals (07:54 to 12:39) and defined assets (13:12 to 14:51), vulnerabilities (14:51 to 18:05), threats, threat agents, adversaries and attacks (18:13 to 24:12), controls and countermeasures (24:17 to 28:51), risk (28:58 to 31:24) and the textbook's picture of how they relate (31:58 to 34:22).

Earlier in week 1, an ungraded warm-up workshop had groups research a real breach from the past two years and suggest one measure that would have helped.

ProSit 1, launched in Lecture 2, put the words to work at a fictional Ghanaian label and logistics company whose Monday starts with a phishing click, failed logins overnight with one success, files nobody can open and a forgotten vendor connection still open to the internet. Groups had to separate what was known from what was assumed, then name what the company was protecting and from what.

## Revision

**Key points**

- Beside confidentiality, integrity and availability, the course added authenticity and accountability, and counted losing any of them as a breach.
- Non-repudiation stops someone denying an action later; a digital signature gives it, a shared phone doesn't.
- Assets include hardware, software, data, networks, people and reputation.
- A vulnerability is a weakness, a threat a possible harm, a threat agent what brings it about, and an attack a threat carried out on purpose. Vulnerabilities can sit in procedures and people.
- Controls are physical, technical or administrative, and prevent, detect or respond. Building on the Cloud lesson's "name the goal" rule, tie each control to an asset and a threat too.
- With no asset, no weakness or nobody to use it, that particular risk mostly disappears.

**Definitions**

- **Authenticity**: data, messages and people are genuine and come from where they claim to.
- **Non-repudiation**: proof that stops someone from later denying an action was theirs.
- **Privacy**: a person's own say over their information: whether it's shared, with whom and for what.
- **Asset**: anything of value that needs protecting.
- **Vulnerability**: a weakness in a system, its procedures, its controls or how it was built, that something could use to cause harm.
- **Threat**: anything that could exploit a vulnerability and harm an asset.
- **Threat agent**: the person, program or event that brings a threat about.
- **Adversary**: a threat agent that is a person or group acting against you on purpose.
- **Attack**: a threat that has been carried out on purpose.
- **Risk**: how far an asset is threatened, from how likely the harm is and how bad it would be.
- **Control**: anything put in place to protect the security goals of an asset; also called a safeguard.
- **Countermeasure**: a control aimed at one particular threat or attack, often added in reaction to it.

**Practice questions**

1. A hair salon keeps its bookings and customers' phone numbers on a tablet. The tablet has no screen lock and sits charging on the counter beside the open door. Children from next door often run in to play games on it, and the street outside is busy. Name the asset, the vulnerability, the threat and the threat agents. Which threat agent, if any, is an adversary?

    ??? note "Answer"
        Asset: the bookings and numbers (and the tablet). Vulnerability: no screen lock, unattended by an open door. Threats: someone copies the numbers, bookings get deleted, or the tablet is stolen. Threat agents: the children, who mean no harm, and a passer-by. Only a thief, acting on purpose, is an adversary.

2. A technician uses "default password" three times in one conversation: (a) "Your Wi-Fi router still has the default password from the box." (b) "Anyone who finds the manual online could sign in to it." (c) "Last night someone signed in with it and changed the network name." Which sentence describes the vulnerability, which the threat, and which the attack? Who is the threat agent in (c), and is it an adversary?

    ??? note "Answer"
        (a) is the vulnerability: a weakness, whether or not anyone uses it. (b) is the threat: a possible harm through it. (c) is the attack: the threat carried out. The person who signed in is the threat agent, and an adversary, since they did it on purpose.

3. Give each control's type (physical, technical or administrative) and when it acts (preventive, detective or responsive): (a) two people count the cash box at closing; (b) a strong lock on a storeroom; (c) an alert on the owner's phone each time someone signs in to the business email.

    ??? note "Answer"
        (a) Administrative, detective: it finds missing cash after the fact. (b) Physical, preventive. (c) Technical, detective: it tells the owner about a sign-in but doesn't stop it.

## Further reading

- [NIST glossary: vulnerability](https://csrc.nist.gov/glossary/term/vulnerability), [threat](https://csrc.nist.gov/glossary/term/threat) and [countermeasures](https://csrc.nist.gov/glossary/term/countermeasures), the standard definitions with their sources (the last lists safeguards and security controls as synonyms)
- [NIST FIPS 199](https://csrc.nist.gov/pubs/fips/199/final), the short US standard that defines confidentiality, integrity and availability and rates how bad losing each would be
- [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final), NIST's guide to risk assessment, with threat sources, vulnerabilities and likelihood
- [Ross Anderson, Security Engineering (3rd edition)](https://www.cl.cam.ac.uk/archive/rja14/book.html), free online in full; chapter 1 is a readable start on what security is for
