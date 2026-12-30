---
title: "Building a security and incident response team: mandate, roles, services and growing up"
course: information-security-and-incident-response
topic: managing-security
order: 2
video: {type: presenter, youtube: null}
sources:
  - ProSit 01 brief, p1 and p2 (present to the board with an organogram for IT and security, explain it further to the IT and security staff, and meet the general staff; hints on mandate, authority and reporting), p3 (references list FIRST CSIRT Services Framework v2.1 and SIM3). Setting, numbers and wording not used
  - ProSit 02 brief, p1 (part 1, roles for the small team now and wider roles once the company opens offices around the country), p3 (SIM3 online tool named). Numbers and wording not used
  - The week 6 deck on threat intelligence, slides "Who decides, a RACI" (for threat-intelligence work) and "Maturity and programme design" (shape only; activities, assignments and wording not used; SIM3 given there as 44 parameters, checked against the standard below)
  - first.org/standards/frameworks/csirts/csirt_services_framework_v2.1 (version 2.1; sections 1 and 2, CSIRT definition, a clear mandate and governance model, no CSIRT expected to provide all services; section 3 enterprise and coordinating CSIRTs, single point of contact to external parties; sections 5 to 9 the five service areas and their services)
  - opencsirt.org/csirt-maturity/sim3-and-references/ (SIM3 v2 interim is the current reference; internal and not-for-profit use allowed, commercial use needs permission)
  - opencsirt.org SIM3_v2_interim_standard.pdf (1 January 2023; four quadrants O, H, T, P; levels 0 to 4 and their meaning; level 4 checking at least every 2 years as best practice, usually yearly; O-1 to O-5 descriptions, O-4 more responsibility than authority in almost all cases; O-5 start from mandate and resources; H-2 minimum three members; P-1; parameters counted, 11 O, 7 H, 10 T, 17 P)
  - nvlpubs.nist.gov NIST.SP.800-61r3.pdf (April 2025; section 2.2 roles, leadership with decision authority on high-impact actions such as shutting down services; handlers on staff, on contract or available when needed, including from a parent organisation; several teams as one coordinated federation; legal, public affairs, HR, facilities, asset owners; third parties and authority to act set in the contract)
  - it.cornell.edu/it-service-management/raci-and-rasci-definitions (R, A, C, I definitions; one A per item)
  - Kokulu et al. 2019 (CCS), on the course reading list, not used; ACM Digital Library refused automated requests, so only the abstract was seen (Semantic Scholar record)
  - Setting invented (Anidaso Ice Cream, Wamfie; Bodi in the practice questions)
---

# Building a security and incident response team: mandate, roles, services and growing up

## What you'll learn

What a security team needs before tools: a mandate, a group it serves and the authority to act. How to pick its services from FIRST's framework, how its shape changes with the organisation, how a RACI chart settles who decides, and how SIM3 measures whether any of it is written down and checked.

## Before you start

[Governance, policies, frameworks and people](../../cyber-security-essentials/08-incident-response-and-governance/03-governance-policies-and-people.md) explains who owns security in an organisation (board, chief executive, security lead, asset owners). [Handling an incident](../../cyber-security-essentials/08-incident-response-and-governance/01-handling-an-incident.md) covers what the team does once an incident starts.

## Friday night at Anidaso Ice Cream

Anidaso Ice Cream makes ice cream in Wamfie, in the Bono Region, and sells it from there and two other branches. It has 26 staff. About 400 shops and street vendors order cartons through its app. Ampofowaa Wiafe, the IT officer, looks after the computers and the app. Nobody had ever said whether security was part of her job.

At 21:40 one Friday she saw that someone had signed in to the app's admin panel from an address she didn't know. Seventeen open orders now had new delivery addresses. She wanted to switch ordering off until she understood it. Kwame Odame, the sales manager, said no: vendors stock up on Saturday morning, and switching off the app would send them to other suppliers. Kofi Bediatuo, the owner, was on the road and not answering.

Nobody had said who could switch off the app, so it stayed on. By Saturday noon nine orders, worth GHS 14,300, had gone to the wrong places.

Ampofowaa knew what she wanted to do. Where should the right to do it have come from?

## Mandate, constituency and authority

The Open CSIRT Foundation's maturity model, SIM3 (more on it below), opens with four ideas, paraphrased here.

- The mandate is the team's job as handed down by a higher level of governance. SIM3 says it should ideally come from the very top, such as the board, though it sometimes starts lower down, with the head of IT for example.
- The constituency is who the team works for. Ampofowaa's is internal: Anidaso's staff, systems and the app its customers use.
- Authority is what the team is allowed to do to its constituency: advise only, or order and enforce. It also has to come from above, or nobody will back the team when it uses it.
- Responsibility is what the team is expected to do.

SIM3 says a team almost always carries more responsibility than authority, but a wide gap means it is expected to do things it has no power to make happen. That was Friday night. FIRST's CSIRT Services Framework agrees that a properly set up CSIRT (computer security incident response team) has a clear mandate and a governance model.

On Monday, Kofi signed one page. It said the IT and security officer serves everything Anidaso runs, including the app. She may take any system offline for up to four hours to contain an incident, without asking anyone, and must tell Kofi at once. Anything longer needs his yes. If he can't be reached within an hour, the operations manager decides.

## Choosing services

The CSIRT Services Framework from FIRST (the Forum of Incident Response and Security Teams), version 2.1, sorts services into five areas:

| Service area | What it covers |
|---|---|
| Information security event management | Watching logs and sensors, and analysing events to spot possible incidents |
| Information security incident management | Taking incident reports, analysing incidents and evidence, mitigation and recovery, coordinating with others, supporting crisis management |
| Vulnerability management | Finding, receiving, analysing, coordinating and disclosing weaknesses, and responding to them |
| Situational awareness | Gathering data about what is happening in and around the constituency, analysing it and telling people |
| Knowledge transfer | Awareness, training and education, exercises, and technical and policy advice |

The framework says no CSIRT is expected to provide every service. SIM3 suggests an order: start from the mandate and your resources, pick the services you must provide, then the ones you'd like to but probably can't afford yet.

Ampofowaa's "must" list, from incident management: take reports (one phone number and one email address, printed on the staff room wall), analyse incidents, and contain and recover. From event management: watch the app's admin sign-ins. From knowledge transfer: a ten-minute talk at each monthly staff meeting. Vulnerability management went on the "later" list, apart from keeping the app's software up to date.

## Who does the work

SIM3 sets three team members, part-time or full-time, as the bare minimum, so that illness, leave or someone quitting doesn't leave the team empty.

NIST's incident response guide, SP 800-61 Rev. 3 (April 2025), lists three ways an organisation can get incident handlers: on staff, on contract (for example a managed security services provider running a security operations centre, or SOC, for you), or available when needed (a parent organisation, a security firm, a partner or the police). Many mix them, and Rev. 3 also expects leadership to decide drastic steps such as shutting down a critical service.

When an outside firm does part of the work, Rev. 3 says the contract should set out who does what, including the provider's authority to act on the organisation's behalf. Anidaso's new retainer with a security firm says the firm may look at the app's logs but may not change anything without Ampofowaa's say.

So Anidaso's team became three people and a phone number: Ampofowaa, the operations manager and one branch manager (both trained to take a report and follow the first steps), with the retainer firm on call.

## Growing up: when a parent company arrives

A year later a larger food company buys Anidaso. It owns two other firms, and its own security team already serves all of them.

Rev. 3 says an organisation with several incident response teams, each covering one part, should run them as one coordinated group (a federation), so that processes, training and information stay consistent. FIRST calls a team that pulls several together, and acts as their single point of contact with outside parties, a coordinating CSIRT. The parent's team becomes that, and Ampofowaa's team becomes one of the teams it coordinates.

```mermaid
flowchart TB
    OUT["Outside parties:<br/>partners, other CSIRTs, the press"] <--> CO["Parent company's team<br/>(coordinating CSIRT)"]
    CO <--> A["Anidaso's team:<br/>Ampofowaa and two backups"]
    CO <--> B["Sister company 1's team"]
    CO <--> C["Sister company 2's team"]
```

That changes Kofi's page. Ampofowaa keeps the right to switch off Anidaso's app for four hours, because the parent's team is too far from the freezers to decide that quickly. Talking to anyone outside now goes through the parent's team, and so do the playbooks, the written step-by-step responses to each kind of incident ([Incident response plans, playbooks and severity scales](03-plans-playbooks-and-severity.md)). The retainer firm's contract is moved to the parent, which now counts as the handlers "available when needed".

## Writing down who decides

A RACI chart settles the smaller decisions. Cornell University's IT service management pages define its four letters like this:

- R, responsible: carries out the task.
- A, accountable: owns the quality and the end result. Exactly one per row.
- C, consulted: asked for their view before the work is done.
- I, informed: kept up to date.

Here is Anidaso's, written the week after the incident.

| Decision or task | Kofi (owner) | Ampofowaa (IT and security) | Kwame (sales) | Branch managers | Retainer firm |
|---|---|---|---|---|---|
| Switch the app off for up to four hours | I | A, R | C | I | |
| Keep it off for longer | A | R | C | I | C |
| Reset every customer's password | I | A, R | I | I | C |
| Tell shops and vendors what happened | A | C | R | I | |
| Call in the retainer firm | I | A, R | | | |
| Run the review afterwards | A | R | C | C | C |

Check two things in any RACI. Each row has exactly one A: with none, or two, a decision stalls, as it did on Friday night. And the chart must match the mandate: the first row works only because Kofi's page gave Ampofowaa that authority.

Working out who goes in the C and I columns (shops, vendors, delivery drivers) is stakeholder mapping, covered in [Stakeholders](../../leadership-and-ethics/02-leading-others/03-stakeholders.md).

## How mature is the team?

SIM3, the Security Incident Management Maturity Model, is the Open CSIRT Foundation's way to measure a team. Its current reference, SIM3 v2 interim (1 January 2023), has 45 parameters in four quadrants: Organisation (O, 11), Human (H, 7), Tools (T, 10) and Processes (P, 17). Each gets one of five levels:

| Level | Meaning, paraphrased from SIM3 |
|---|---|
| 0 | Not there, or nobody has thought about it |
| 1 | Known, but only in people's heads |
| 2 | Written down inside the team, not formally approved |
| 3 | Written down and approved by the team head or someone above |
| 4 | As 3, and checked regularly on the authority of someone above the team head, with feedback to the team |

For level 4, SIM3 calls a check at least every two years best practice, usually every year. Ampofowaa scored six parameters before Friday and three months after:

| Parameter | Before | After three months |
|---|---|---|
| O-1 Mandate | 0 | 3 (Kofi's signed page) |
| O-3 Authority | 0 | 3 (same page) |
| O-5 Service description | 1 | 2 (her list, not yet approved) |
| H-2 Staff resilience | 0 | 2 (backups named in her notes) |
| T-4 Incident tracking system | 1 | 2 (a shared spreadsheet of incidents) |
| P-1 Escalation to governance level | 0 | 3 (the one-hour rule) |

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

In the first ProSit, students playing the security team of a small fictional Ghanaian lender going digital were asked to present to its board, including an organogram for IT and security, and to explain that organogram further to the IT and security staff; they were also to meet the general staff. Hints pointed them to mandate, authority and reporting lines. The second ProSit asked them to set out roles for their small team now, and the wider roles needed once the company opened offices around the country. Both briefs listed the FIRST framework and SIM3 among their references, and the second pointed to SIM3's online tool. The week 6 lecture deck, on threat intelligence, included a RACI for threat-intelligence work and a slide on maturity models.

## Revision

**Key points**

- A team needs a mandate from the top, a defined constituency and written authority. Responsibility without authority leaves it unable to act.
- FIRST's CSIRT Services Framework (v2.1) has five service areas. No team provides them all: pick the services your mandate needs, must-haves first.
- SIM3 sets three people as the minimum. Handlers can be on staff, on contract or on call; a contract should say what an outside firm may do.
- When several teams serve one group, one coordinating team keeps them consistent and speaks to outsiders, and each local mandate says what stays local.
- A RACI chart gives each decision exactly one accountable person and must match the mandate.
- SIM3 scores parameters from 0 (absent) to 4 (approved and checked from above).

**Definitions**

- **CSIRT**: a computer security incident response team, a unit or capability that serves a defined constituency in preventing, detecting, handling and responding to security incidents (FIRST).
- **Mandate**: the team's job, handed down by a higher level of governance.
- **Constituency**: the people and systems the team works for.
- **Authority**: what the team may do to its constituency, from advising to enforcing.
- **Coordinating CSIRT**: a team that pulls several teams together and acts as their single point of contact with outsiders.
- **RACI**: a chart marking, for each task, who is responsible, accountable, consulted and informed.
- **SIM3**: the Open CSIRT Foundation's maturity model for incident management teams.

**Practice questions**

1. An electrical-goods shop in Bodi has one IT person. The owner says, "Let's buy a SOC service from a provider and we're covered." Argue for and against.

    ??? note "Answer"
        For: a provider watches alerts day and night, which one person can't, and Rev. 3 treats handlers on contract as a normal choice. Against: the provider can't decide for the shop. Someone inside still needs the mandate and authority to act on its reports, the contract must say what it may do, and the IT person still needs backups. Buy it if the budget allows, but write the mandate and contract terms first.

2. The same Bodi shop's RACI gives "take the website offline" an A to both the owner and the IT person. The owner says that's safer, since either can decide. Is it?

    ??? note "Answer"
        Two As means either can act. But when they disagree, or each waits for the other, nobody owns the call, as at Anidaso, where nobody held it. One A with a written fallback (if the owner can't be reached in an hour, the IT person decides) keeps one owner and still covers absence.

3. The Bodi shop's IT person scores O-1 Mandate at level 4 because "the owner told me in person that security is my job". What level would you give it, and why?

    ??? note "Answer"
        Level 1: known but not written down. You could argue 2 if the IT person wrote it in their own notes. A signed page makes 3; level 4 needs a regular check from above, such as an auditor's yearly review with feedback.

## Further reading

- [FIRST CSIRT Services Framework v2.1](https://www.first.org/standards/frameworks/csirts/csirt_services_framework_v2.1), the full list of service areas, services and functions
- [SIM3 and references](https://opencsirt.org/csirt-maturity/sim3-and-references/), the Open CSIRT Foundation's page, with the [SIM3 v2 interim standard](https://opencsirt.org/wp-content/uploads/2023/11/SIM3_v2_interim_standard.pdf) (PDF). The foundation allows internal and not-for-profit use; commercial use, such as paid audits, needs its permission
- [SIM3 online tool](https://opencsirt.org/csirt-maturity/sim3-online-tool/), for a self-assessment
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), section 2.2 on incident response roles
- [RACI and RASCI definitions](https://it.cornell.edu/it-service-management/raci-and-rasci-definitions), Cornell University IT
