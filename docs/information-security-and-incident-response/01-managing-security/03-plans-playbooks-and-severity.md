---
title: "Incident response plans, playbooks and severity scales"
course: information-security-and-incident-response
topic: managing-security
order: 3
video: {type: mixed, youtube: null}
sources:
  - ProSit 02 brief, part 1 (IR roles, plans and playbooks; checking only, not quoted)
  - ProSit 03 brief, part 1 tasks P6 (one-page severity scale, criteria for declaring, who may declare) and P9 (one PICERL playbook per top incident, naming roles, tools and the severity covered); Appendix A playbook template seen but not followed
  - ProSit 06 lab guide, Part 4 (writing a mobile playbook in the ProSit 03 format; notification duties named as the Bank of Ghana, CERT-GH within 24 hours under Act 1038 and the Data Protection Commission under Act 843); worked playbook, outlines and drills not reused
  - Week 6 deck on cyber threat intelligence, the slide on reporting in Ghana (Act 1038 s.47(5), a Bank of Ghana directive of March 2026 para 50, Act 843); each checked against the published text, not taken from the slide
  - csrc.nist.gov/pubs/sp/800/61/r3/final and the PDF (April 2025, supersedes Rev. 2 of August 2012; section 2.1 Fig. 2 and Table 1 mapping the previous four phases to CSF 2.0 functions, preparation not part of incident response itself, lessons shared as soon as identified, use the model that suits; section 2.3 policy elements incl. roles and authorities and guidelines for estimating severity, procedures for the most common incident types, playbooks, CISA playbooks as examples; ID.IM-04 plans; DE.AE-08 declared against criteria, consider known false positives; RS.MA N2 risk factors, R1 not first come first served; RS.MA-03 R1 categorise by type; RS.CO-02 R2 and R3 what to report to whom and when, notification laws)
  - SANS white paper 33901, Kral, Incident Handler's Handbook (GIAC GCIH Gold paper accepted 5 December 2011; SANS page dates it 21 February 2012), PDF from the SANS page's own download link (six phases in order, follow them in sequence; prioritise by organisational impact; communication plan; lessons-learned meeting within two weeks; the incident handler's checklist questions per phase, used to build the playbook)
  - cisa.gov Federal Government Cybersecurity Incident and Vulnerability Response Playbooks page and PDF (publication November 2021, TLP CLEAR, written for US federal civilian agencies, incident playbook organised by the NIST Rev. 2 phases)
  - cisa.gov National Cyber Incident Scoring System page (priority levels from Baseline to Emergency, Baseline split into Minor and Negligible; a new methodology forthcoming)
  - Cybersecurity Act, 2020 (Act 1038), csa.gov.gh PDF (sections 39(1)(a), 44(8)(b), 47(5), 47(6), 48(2), 97 definition of cybersecurity incident quoted in Q2, Second Schedule penalty for 47(6) of 250 to 5,000 penalty units)
  - Data Protection Act, 2012 (Act 843), dpc.gov.gh PDF (section 31(1), (2), (4) delay applies to notice to the data subject, (6); section 37(1)(b) health as special personal data)
  - Bank of Ghana, Cyber and Information Security Directive, March 2026, bog.gov.gh PDF (scope list of regulated financial institutions, incl. Foreign Exchange Act licensees, printed there as Act 732, the Act being 723; para 3 proportionality, provisions set by risk profile, final classification by the BoG; para 50(1) to (9), incl. 50(7)(c) and (f))
  - ISO/IEC 27035-1:2023 named only (paid; iso.org refused automated requests)
  - Cyber 08-01, 08-02, 08-04 and Cloud 06-04 (linked, not repeated)
---


# Incident response plans, playbooks and severity scales

## What you'll learn

What an incident response plan holds and who may declare an incident, how to write a playbook and a severity scale, how the SANS phases compare with NIST's model, and what Ghana's laws ask you to report.

## Before you start

Cyber Security Essentials' [Handling an incident](../../cyber-security-essentials/08-incident-response-and-governance/01-handling-an-incident.md) covers triage, severity against priority, and containing without losing evidence. [Building a security and incident response team](02-building-a-security-team.md) covers who is on the team and what it may do.

## Saturday at Nunya Eye Care

Nunya Eye Care is an optician's shop in Adidome. The owner, Dzidzorm Agbemafle, is the optometrist; Sedinam Kludze runs the front desk. Their patient list is a spreadsheet in a cloud folder: 640 patients, with names, phone numbers, dates of birth, prescriptions and a notes column ("glaucoma, referred").

At 21:40 on Friday 20 March 2026 a stranger sent the shop's WhatsApp a message. A link to that spreadsheet had been posted in a public Facebook group that sells phone-number lists to marketers. Sedinam read it at 08:10 on Saturday. The link opened their sheet, still set to "anyone with the link", from when she had shared it with a frame supplier the year before.

She called Dzidzorm. "Nobody hacked us," Dzidzorm said. "It's a setting. Fix it and we'll talk on Monday."

Sedinam wasn't sure. Was this an incident at all, and how bad? And was a legal clock already running, from 21:40 or from 08:10?

## Plan, playbook and scale

The **incident response plan** is the standing agreement on who may declare an incident, who decides what, and who must be told; NIST's guide, SP 800-61 Rev. 3, calls it the roadmap. A **playbook** is the step-by-step for one kind of incident, and Rev. 3 suggests documenting procedures for your most common types, since you can't cover every situation. A **severity scale** turns "this looks bad" into a level, and each level says who is called and how fast.

## What the plan says

Rev. 3 says an incident response policy should cover roles and authorities and how to estimate severity. Patrick Kral's *Incident Handler's Handbook*, published by the SANS Institute (a security training organisation), adds a communication plan, so everyone knows whom to contact, when and why.

After that weekend, Dzidzorm's plan fitted on two pages, including:

- Anyone on staff reports anything odd to Sedinam or Dzidzorm, noting when they first saw it.
- Sedinam or Dzidzorm may declare an incident, each without the other, when an event meets a level on the severity scale.
- Whoever declares sets the level, starts the incident log (each action, who did it, and when) and opens the matching playbook.
- Telling patients or calling the police needs Dzidzorm.

Rev. 3 says incidents are declared when events meet defined criteria, so declaring is a decision against the scale, and you can close it again as a false alarm. And nobody needs to have hacked anything: the definition in Cyber 08-01 needs no attacker.

## A severity scale on one page

Dzidzorm's first scale ranked incidents by type: a virus was "high", a settings mistake "low", so Saturday's spreadsheet was low.

Harm doesn't follow the label. Kral says to rank incidents by their effect on the organisation: one workstation down is minor, stolen personnel records are high. So her second scale asks what is harmed:

| Level | When | Who leads, and how fast |
|---|---|---|
| 1 Low | One device or staff account affected, no patient data, the shop works normally | Sedinam, within the week |
| 2 Medium | A system down for under a day, or an account misused but no sign patient data left | Sedinam at once; Dzidzorm told that day |
| 3 High | Patient data may have reached someone without authority, money may have moved, or the shop can't see patients for a day | Declare; Dzidzorm told within the hour; reporting checked |
| 4 Critical | Level 3, and still spreading or the person responsible still has access | Dzidzorm leads; outside help called |

Planned work, such as a scheduled update, isn't an incident at any level. If you're torn between two levels, pick the higher and lower it later.

Saturday's case is level 3, and the notes column holds health details, which Act 843 treats as special personal data (s.37).

## A playbook for the incidents you expect

Nunya wrote a playbook for each incident its setup made likely, starting with patient data exposed by mistake, built on the checklist of questions for each phase that ends Kral's handbook.

Identification, in Sedinam's case: she opened the link on her phone, signed out of the shop's account, to see what a stranger would see. She screenshotted the Facebook post with its date, then found the supplier's old share and the open link on the file's sharing page. That answered Kral's first questions: where it happened, who reported it, and how far it reached (one file, 640 patients, a public group). She logged each time and set the level.

The other phases, each with the Kral question it answers:

1. Preparation: does everyone know whom to contact? A contacts page, and a list of every place patient data lives.
2. Containment: can the problem be isolated, and have copies been made first? Save the sheet and its sharing page, then share it with named people only and report the post to Facebook.
3. Eradication: has everything left behind been removed? Check every other file for "anyone with the link" and remove the old supplier share.
4. Recovery: how long do you watch it? Check the sharing page weekly for a month.
5. Lessons learned: has all the documentation been written? Meet within two weeks, then update the playbook and the plan.

[Logs, evidence, backups and getting back to normal](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md) shows how to prove saved copies weren't changed.

## PICERL and NIST's six functions

**PICERL** is the SANS order: Preparation, Identification, Containment, Eradication, Recovery, Lessons learned. Kral's handbook, a GIAC paper accepted in December 2011, says to follow them in sequence, each building on the one before.

Rev. 3 ties incident response to the six Cybersecurity Framework (CSF) 2.0 functions, as [Handling an incident](../../cyber-security-essentials/08-incident-response-and-governance/01-handling-an-incident.md) explains, and its Table 1 maps NIST's old phases onto them. Building on Table 1 and the CSF's own outcomes (triage is RS.MA-02), PICERL lines up roughly like this. The mapping is this lesson's, not NIST's.

| PICERL phase | Nearest CSF 2.0 function |
|---|---|
| Preparation | Govern, Identify, Protect |
| Identification | Detect, then triage under Respond |
| Containment, Eradication | Respond |
| Recovery | Recover |
| Lessons learned | Identify (its Improvement category), at any stage |

PICERL is the order of work on one incident; the CSF functions are outcomes kept up all the time. Kral holds the lessons-learned meeting within about two weeks, where Rev. 3 says lessons should often be shared as soon as they're found.

Rev. 3 says to use whichever model suits you. A small team can write playbooks in PICERL steps, the order people work in under pressure, and file the plan under the CSF functions with its [security management system](01-what-an-isms-is.md). ISO/IEC 27035-1:2023 covers the same ground. ISO sells it, so this lesson only names it.

## Who to tell in Ghana, and by when

Rev. 3 says the plan should record what must be reported to whom and when. Ghana's published texts say:

| Rule | Who it binds | Trigger | Deadline | Tell whom |
|---|---|---|---|---|
| Act 1038, s.47(5) | The person in charge of an institution | A cybersecurity incident | Not more than 24 hours after detection | The relevant sectoral CERT or the national CERT |
| Act 843, s.31 | The data controller, or whoever processes data for it | Reasonable grounds to believe an unauthorised person accessed or acquired personal data | As soon as reasonably practicable | The Data Protection Commission and the people affected |
| Bank of Ghana directive (March 2026), para 50 | Regulated financial institutions | Every incident; a listed set of serious ones | Monthly summary by the 15th (nil if none); listed events immediately | The Bank of Ghana |

A **CERT** (computer emergency response team) collects reports and coordinates the response; the national one is CERT-GH, and [Handling an incident](../../cyber-security-essentials/08-incident-response-and-governance/01-handling-an-incident.md#when-to-call-outside-help) gives its reporting page. Missing the 24 hours carries a penalty of 250 to 5,000 penalty units (s.47(6)). [Privacy, cyber law and ethics](../../cyber-security-essentials/08-incident-response-and-governance/04-privacy-cyber-law-and-ethics.md) covers the Act's definition of an incident and its silence on "institution".

Beyond Cloud's [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md), Act 843 adds two points: the notice must tell people enough to protect themselves (s.31(6)), and the notice to the people affected, though not the one to the Commission, must wait if the security agencies or the Commission say it would get in the way of a criminal investigation (s.31(4)).

The Bank of Ghana's *Cyber and Information Security Directive* is public. It says the Bank will set a reporting policy with severity levels (para 50(8)), so a regulated institution's own scale should line up with it.

## Back to Saturday

With the plan, Sedinam declares at 08:25, level 3, and logs that the warning arrived at 21:40 and was read at 08:10. If Act 1038 covers a sharing mistake, it doesn't say whether an unread message counts as detection, so she counts the 24 hours from 21:40 on Friday. Act 843 rules out "say nothing": there are reasonable grounds to believe strangers opened the sheet. By 09:00 the link is closed and Dzidzorm is on her way in.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital. They were first asked to set out incident response roles, plans and playbooks. A later brief asked for a one-page severity scale saying when to declare and who may declare, and a PICERL playbook for each top incident type, naming roles, tools and the levels covered. Testing them comes in the topic on testing the plan.

## Revision

**Key points**

- The plan says who may declare, who decides what and whom to tell. A playbook holds the steps for one incident type.
- Rate severity by harm, not by the technical label. When torn, pick the higher level.
- PICERL (Kral, SANS) is the order of work on one incident; NIST SP 800-61 Rev. 3 (April 2025) uses the CSF 2.0 functions.
- Ghana: a CERT within 24 hours of detection (Act 1038); the Commission and the people affected as soon as reasonably practicable (Act 843); monthly and immediate reports to the Bank of Ghana for the institutions it regulates.

**Definitions**

- **Incident response plan**: the standing document that says who responds, who may declare and decide, and who must be told.
- **Playbook**: the written steps for responding to one kind of incident.
- **Severity scale**: levels defined by harm, each setting who leads and how fast.
- **PICERL**: Preparation, Identification, Containment, Eradication, Recovery, Lessons learned, the SANS incident handling phases.

**Practice questions**

1. At a forex bureau in Denu, the till computer's antivirus quarantines a file from a USB stick a customer handed over with a scanned document on it. Nothing else looks wrong. Using the scale in this lesson, would you declare an incident, and at what level?

    ??? note "Answer"
        Against: the control worked, and declaring every quarantine teaches staff to ignore the scale. For: a stranger's stick went into the machine that handles cash and customer records, and nobody knows yet whether anything ran first. A fair answer is level 1: check the computer and the antivirus log, and close it as a false alarm if both are clean.

2. A spreadsheet of the bureau's customers (names, phone numbers, amounts exchanged) is emailed by mistake to an outside address. Which reporting duties might apply, and where is it unclear?

    ??? note "Answer"
        The Bank of Ghana's directive covers institutions licensed under the Foreign Exchange Act, so paragraph 50 very likely applies (with the monthly return), though paragraph 3 lets the Bank decide which provisions fit an institution's risk profile. For an immediate report, 50(7)(c) is worded about bank customers, but (f) catches any other significant event with significant impact on data management and protection. Act 843 s.31 asks for notice to the Commission and the customers. Act 1038 defines a cybersecurity incident as "any act or attempt, successful or unsuccessful, to gain unauthorised access to, disrupt or misuse an information system or information stored on such information system" (s.97); whether a misaddressed email fits is the open question in [Privacy, cyber law and ethics](../../cyber-security-essentials/08-incident-response-and-governance/04-privacy-cyber-law-and-ethics.md). If it does, banking and finance is a named sector (s.44(8)(b)), so there may be a sectoral CERT; if not, s.48(2) sends the report to the national one.

3. The bureau's owner wants to be the only person who may declare an incident, so nobody overreacts. Her manager wants any staff member to be able to. Argue both sides and suggest a plan.

    ??? note "Answer"
        One declarer gives consistent decisions, but stalls whenever she's travelling or asleep, and Act 1038's 24 hours run from detection, not from when she answers. Anyone declaring is fast but uneven. A middle way: anyone reports at once and notes the time, and two named people may declare against the written scale. What happens when neither can be reached is part of the team's mandate (see [Building a security and incident response team](02-building-a-security-team.md)).

## Further reading

- NIST, [SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (April 2025), section 2.3 on policies, plans and playbooks
- Patrick Kral, [Incident Handler's Handbook](https://www.sans.org/white-papers/33901/) (SANS), with a checklist for each phase
- CISA (the US Cybersecurity and Infrastructure Security Agency), [incident response playbooks](https://www.cisa.gov/resources-tools/resources/federal-government-cybersecurity-incident-and-vulnerability-response-playbooks) (November 2021) and the [National Cyber Incident Scoring System](https://www.cisa.gov/news-events/news/cisa-national-cyber-incident-scoring-system-nciss), six priority levels from Baseline to Emergency, now being revised
- [Cybersecurity Act, 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf), sections 39, 47 and 48, and the [Data Protection Act, 2012 (Act 843)](https://dpc.gov.gh/regulation/instruments/act-843/), section 31
- Bank of Ghana, [Cyber and Information Security Directive (2026)](https://www.bog.gov.gh/reg_directives/cyber-and-information-security-directive-2026/), paragraph 50
