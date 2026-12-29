---
title: "Governance, policies, frameworks and people"
course: cyber-security-essentials
topic: incident-response-and-governance
order: 3
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (35:48 lecturer asks whether governance was taught and introduces a guest; guest lecture from 77:25 outline; 78:32 to 79:20 governance as the direction of security, tied to what the organisation exists to do; 81:00 to 82:46 governance vs management; 82:46 to 86:30 accountability and roles, board sets risk appetite 83:12 to 83:48, CEO funds and CISO advises 83:52 to 84:44, data owners and custodians 85:14 to 85:42, users, internal audit 86:14; 87:12 to 87:30 a framework as a blueprint, identify, protect, detect, respond, recover; 89:06 security plan; 90:43 to 94:41 policy says what and why, standards are binary and measurable, guidelines optional, procedures step by step, NIST free and ISO paid at 94:06; 94:57 to 95:54 enterprise, issue-specific and system-specific policies; 96:12 to 99:26 an enforceable policy carries sanctions, is distributed, readable and applies to everyone; 99:39 to 103:18 policy document contents, version control, purpose, scope, roles, referenced standards, enforcement, exceptions, review cycle; 110:16 to 112:54 frameworks organise a programme, ISO compliance voluntary but asked for by partners and investors; 116:26 to 118:49 ISO/IEC 27001 and 27002, NIST CSF 2.0 adds governance, ISACA, PCI DSS; 122:23 to 123:35 people as a system with tendencies; 124:01 to 125:14 awareness, training, education; 125:32 to 127:17 design for what people care about; 127:32 no blame culture; 128:02 to 134:28 insider risk; guest unnamed; checked against the guest's examples, firewall request (81:34), apply-to-everyone wording (99:10), graded sanctions (101:46, 109:17), breach-notification window (100:26 to 100:42), policy-contents order (99:39 to 103:18), company that later aimed for ISO (112:39 to 112:54) and insider causes and fixes (128:34 to 134:28) all removed or replaced)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 14.md (01:32 to 01:55 governance matters in practice but is not a major exam element)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 3 part 1.md (52:33 to 56:24 standards bodies, some standards free and some paid, an ISO/IEC controls standard shown on screen, standards used for auditing)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (47:01 a group grounds its recommendations in frameworks; 69:08 controls mapped to the NIST CSF; 102:05 to 102:12 which of the cited frameworks were actually used)
  - School/Cyber Security Essentials/prosits/1/Week2 - Workshop.pdf (exit reflection asks why awareness training alone is not enough against phishing, and for one defence-in-depth example; shape only)
  - School/Cyber Security Essentials/prosits, Mock Final Exam (asked for NIST CSF; shape only)
  - nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf (NIST CSF 2.0, 26 February 2024; six Functions and their one-line outcomes; Govern at the centre of the wheel; Govern's six Categories GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC; GV.RR-01, GV.RR-04, GV.PO-01, GV.PO-02, GV.OV-03; PR.AT Awareness and Training; 22 Categories in Table 1; "does not prescribe outcomes nor how they may be achieved"; Current and Target Profiles, gap analysis and action plan; a Current Profile can be shared with prospective customers; Tiers Partial, Risk Informed, Repeatable, Adaptive characterise an organisation's practices; may be adopted voluntarily; practitioners give managers and executives KPIs and KRIs; Quick Start Guides)
  - csrc.nist.gov/pubs/sp/800/50/r1/final (Building a Cybersecurity and Privacy Learning Program, September 2024; supersedes SP 800-50 and SP 800-16; awareness, training and education programmes; behaviour change and culture; metrics)
  - csrc.nist.gov/pubs/sp/800/55/v1/final (Measurement Guide for Information Security, Volume 1, December 2024)
  - ISO/IEC 27001:2022 and ISO/IEC 27002:2022 (cited only; no text used)
  - iso.org/certification.html (ISO does not certify; external certification bodies do; accreditation not compulsory)
  - cisa.gov/topics/physical-security/insider-threat-mitigation/defining-insider-threats (an insider is any person who has or had authorized access to or knowledge of an organization's resources)
  - Code run with uv run python3 (Python 3.14.10) on 29 December 2026 on our own Mac, no network use (measures.py; output in the lesson)
---

# Governance, policies, frameworks and people

## What you'll learn

Who in an organisation owns security, how policies, standards, procedures and guidelines differ, how NIST's Cybersecurity Framework 2.0 and ISO/IEC 27001 organise a security programme, why people need more than a yearly talk, and how to tell whether any of it works.

## Before you start

[Measuring risk](../03-threat-modelling-and-risk/03-measuring-risk.md) and [Treating risk](../03-threat-modelling-and-risk/04-treating-risk.md) explain risk appetite and the choices for each risk; this lesson is about who makes those choices. [What security protects](../01-security-foundations/01-what-security-protects.md) sorts controls into physical, technical and administrative.

## Forty-one questions from the client

Tipagya Mbagba runs Mbagba Tower Services in Yagaba, a contractor that keeps mobile phone towers running across the north. It has 80 staff: 71 technicians in field crews who refuel generators, swap batteries and fix faults, and 9 people in a small office. Crews carry company tablets with a job app; the office keeps the padlock codes for every site.

In March, the mobile network operator that brings in most of its work sent a security questionnaire: 41 questions, due in six weeks. Who is responsible for security? Send your information security policy. When did staff last have security training? How fast will you tell us if a site code leaks? It would accept an ISO/IEC 27001 certificate or "equivalent evidence".

Tipagya's first plan took one afternoon. She asked Sulemana Kpemaya, the office manager who also looks after the computers, to download a policy template, put the company's name on it, and renew the antivirus licences on the office PCs. The 34-page template mentioned a server room the company doesn't have and said nothing about tablets, crews or padlock codes.

What would a real answer to those 41 questions look like, and who has to give it?

## Governance and management

**Governance** is deciding what security the organisation needs, how much risk it will carry, and who answers for it. **Management** is running the work that carries out those decisions, and checking it gets done.

The template skipped governance. It answered "how" for some other company, and nobody had decided what Mbagba cared about. When Tipagya sat down with her two fellow directors, they named three things in an hour: towers back up fast, padlock codes kept from thieves (stolen batteries and diesel are the real losses at towers), and keeping the operator's contract. The antivirus renewal helped none of the three much, since the codes live on the tablets.

They also set the risk appetite: they would accept a crew losing an hour to a locked tablet, but not a padlock code getting outside the company.

## Who owns security

Accountability needs names, or every task belongs to nobody. A large company has a chief information security officer (CISO), a senior person who runs the security programme. At Mbagba fewer people hold the roles.

| Role | What it does | At Mbagba |
|---|---|---|
| Board (directors) | Sets direction and risk appetite, approves policy, answers for it in the end | Tipagya and two fellow directors, quarterly |
| Chief executive | Funds the programme and keeps it running | Tipagya, as managing director |
| Security lead (CISO in a big firm) | Runs the programme, writes policies, reports to the board | Sulemana, one day a week, with a budget line |
| Asset owner | Decides who may use a system or data, and how | The operations manager, for site codes and the job app |
| Custodian | Runs the system day to day for the owner | The firm hosting the job app; Sulemana for the tablets |
| Users | Follow the rules, report what looks wrong | All 80 staff |
| Independent check | Tests whether rules are followed | The finance officer twice a year, plus the operator's audit |

Sulemana now gets the crew roster every Monday, because code access has to follow it ([Accounts over time](../04-identity-and-access/05-accounts-over-time.md)).

## Policy, standard, procedure, guideline

A **policy** says what the organisation wants and why, in a page or two, approved by the people who govern. A **standard** sets a measurable rule the policy needs: you meet it or you don't. A **procedure** gives the steps, in order, for one task. A **guideline** is advice, good practice that nobody is disciplined for ignoring.

Here they are for one problem: a tablet left on a pickup's dashboard at a fuel station, with that week's site codes on screen.

```mermaid
flowchart TD
    P["Policy: company devices holding client or site data<br/>are protected, and a loss is reported at once"]
    S["Standard: screen lock after 2 minutes,<br/>encryption on, system updates within 14 days"]
    R["Procedure: lost tablet<br/>1 call the office, 2 office locks and wipes it,<br/>3 office changes the codes it held, 4 tell the operator within 12 hours"]
    G["Guideline: keep the tablet in the cab's lockbox,<br/>not on the dashboard"]
    P --> S
    P --> R
    P -.-> G
```

Policies come at three levels. An **enterprise information security policy** covers the whole organisation: its aims, its roles and the policies under it. An **issue-specific policy** covers one topic across all systems; Mbagba's first was on site codes and padlock keys, who may hold them and how they are handed over. A **system-specific policy** covers one system, such as who may approve jobs in the job app.

## A policy people can be held to

You can only fairly hold someone to a policy if they were given it, can find it again and can understand it. Mbagba's crew leads read the main points out at the Monday briefing in the languages the crews use, and each technician signs once a year to say they've had it. Directors are held to it like the crews, and it says what happens if you break it: a crew lead who hands a code to anyone outside that day's job loses code access until the operations manager reviews the case.

It carries a version, an owner and a review date. Mbagba's site-codes policy got its first exception in April: one remote site has no phone signal, so its crew may carry a printed code in a sealed envelope, signed out and back in.

## NIST CSF 2.0

A **framework** gives you a structure for a whole programme. A widely used one is NIST's **Cybersecurity Framework (CSF) 2.0**, published on 26 February 2024. It is free, and NIST says it may be adopted voluntarily.

The CSF lists outcomes, arranged as Functions, Categories and Subcategories, and NIST says it does not prescribe how to achieve them. Version 2.0 added a sixth Function, Govern, and drew it at the centre of its wheel of Functions, because it shapes how the other five are done.

| Function | NIST's outcome, briefly | One Mbagba answer |
|---|---|---|
| Govern (GV) | Strategy, expectations and policy are set, communicated and monitored | The three priorities, the roles table, the policies |
| Identify (ID) | Current cybersecurity risks are understood | A list of every tablet, the job app and the code store, with the risks to each |
| Protect (PR) | Safeguards are used | Screen locks, encryption, codes only for that day's crew, training |
| Detect (DE) | Possible attacks and compromises are found and analysed | The code store's access log, checked weekly |
| Respond (RS) | Action is taken on a detected incident | The lost-tablet procedure |
| Recover (RC) | Affected assets and operations are restored | Spare tablets ready; new codes out within a day |

One Govern Category, cybersecurity supply chain risk management (GV.SC), fits Mbagba twice: the job-app firm is Mbagba's supplier, and Mbagba is the operator's supplier, which is why the questionnaire came. [Handling an incident](01-handling-an-incident.md) and [Logs, evidence, backups and getting back to normal](02-evidence-backups-and-recovery.md) are Respond and Recover in practice.

A **Profile** describes your security in CSF terms: a Current Profile says which outcomes you achieve now, a Target Profile which you're aiming for, and the gap becomes your action plan. NIST says a Current Profile can be shared with prospective customers, which is close to what the operator wanted. **Tiers** describe how thoroughly an organisation's practices manage risk as a whole: Partial (1), Risk Informed (2), Repeatable (3) and Adaptive (4). Sulemana judged Mbagba at Tier 1 (Partial), aiming for Tier 2 (Risk Informed) within a year.

## ISO/IEC 27001

The other name on the questionnaire was **ISO/IEC 27001:2022**, the international standard for an **information security management system (ISMS)**: the policies, roles, risk process and reviews an organisation uses to run security as an ongoing job. ISO/IEC 27002 is its companion guide to controls. Both are paid standards. ISO itself doesn't certify anyone: independent certification bodies do, and ISO's [certification page](https://www.iso.org/certification.html) says their accreditation isn't compulsory, so ask who accredited a certifier. A certificate means someone outside has checked, which is why clients ask for one. Mbagba sent CSF Profiles as its "equivalent evidence".

## People: awareness, training and education

At dusk a man in a reflective vest arrives at a site gate, says he is from the operator and asks the technician to open up so he can check the equipment. Whether the gate opens is a security decision.

Three kinds of learning do different jobs. **Awareness** is short and frequent, for everyone: Mbagba's five-minute slot at the Monday briefing covers one danger each week (that week: operator staff arrive on a job sheet the office has already sent). **Training** builds a skill for a role: Sulemana took a course on the device-management console, the app he uses to lock and wipe tablets. **Education** is deeper and longer, a degree or a professional qualification. NIST's SP 800-50 Rev. 1 (September 2024) treats all three as one learning programme, and the CSF files awareness and training under Protect (PR.AT).

Awareness alone won't settle that gate ([Phishing and social engineering](../02-threats-and-attacks/03-phishing-and-social-engineering.md) explains why). So Mbagba changed the system too: the app lists each visit the operator has booked, shows each crew only that day's codes, and codes change after every visit.

Reporting needs a culture where nobody is punished for owning up, as the blame-free review in [Logs, evidence, backups and getting back to normal](02-evidence-backups-and-recovery.md#the-lessons-learned-review) shows.

CISA [defines an insider](https://www.cisa.gov/topics/physical-security/insider-threat-mitigation/defining-insider-threats) as anyone who has or had authorised access to, or knowledge of, an organisation's resources; at Mbagba that includes short-contract crews and the job-app firm's staff. The controls are in [Access control models](../04-identity-and-access/04-access-control-models.md) and [Accounts over time](../04-identity-and-access/05-accounts-over-time.md).

## Measuring the programme

A useful measure can change a decision, and it should track outcomes as well as activity. "Everyone attended the briefing" is activity; "how long a lost tablet goes unreported" is an outcome.

NIST's SP 800-55 Volume 1 (December 2024) guides you in choosing measures that show whether policies, procedures and controls are adequate. Sulemana picked three, each tied to a rule or a promise, from records he already kept:

```python
# Three measures for Mbagba Tower Services, from invented records
from statistics import median

# Each field tablet: (tablet, days since last system update, screen lock on?)
tablets = [
    ("T01", 3, True), ("T02", 41, True), ("T03", 9, False), ("T04", 12, True),
    ("T05", 88, False), ("T06", 6, True), ("T07", 15, True), ("T08", 2, True),
    ("T09", 30, True), ("T10", 7, True), ("T11", 19, False), ("T12", 4, True),
]
# Hours from noticing a tablet was lost to telling the office, this quarter
lost_report_hours = [2, 30, 5, 72, 1]
# Suspicious visitors, calls or messages reported by crews, per fortnight since the briefings began
reports = {"Weeks 1-2": 1, "Weeks 3-4": 4, "Weeks 5-6": 9}

ok = [t for t, days, lock in tablets if days <= 14 and lock]
print(f"Tablets updated within 14 days, screen lock on: {len(ok)} of {len(tablets)} ({len(ok) / len(tablets):.0%})")
print(f"Median hours to report a lost tablet: {median(lost_report_hours)}")
late = sum(h > 12 for h in lost_report_hours)
print(f"Lost tablets reported after 12 hours: {late} of {len(lost_report_hours)}")
print("Suspicious contacts reported:", ", ".join(f"{m} {n}" for m, n in reports.items()))

# Tablets updated within 14 days, screen lock on: 6 of 12 (50%)
# Median hours to report a lost tablet: 5
# Lost tablets reported after 12 hours: 2 of 5
# Suspicious contacts reported: Weeks 1-2 1, Weeks 3-4 4, Weeks 5-6 9
```

Save it as `measures.py` and run `uv run python3 measures.py` (output from our Mac, 29 December 2026).

Half the tablets miss those two rules, so the directors gave Sulemana one Saturday a month to update them. A median of 5 hours looks fine, but 2 of 5 losses took over a day, and the operator has been promised 12 hours, so the board watches the late count. Reports rose from 1 to 9 a fortnight; the crew leads said such visits and calls hadn't become more common, so this is probably people speaking up, and the board pack says so beside the number.

Six weeks after the questionnaire, Mbagba sent back a two-page policy, the roles table, its Profiles, the briefing records and the three measures. The operator's one follow-up question was about the envelope.

## In the course

Governance was the last topic. Lecture 14 had said it mattered in practice but wouldn't be a major part of the exam (01:32 to 01:55). Partway through Lecture 16 the lecturer said governance hadn't been taught and brought in a guest (35:48). The guest covered governance, roles, policy and its kinds (78:32 to 103:18), then frameworks and controls, including ISO/IEC 27001 and 27002 and NIST CSF 2.0 (110:16 to 118:49), then people: awareness, training and education, culture and insider risk (122:23 to 134:28). This lesson's examples are new, and measuring a programme wasn't covered in class; that section comes from NIST.

Lecture 3 (part 1) had shown that some standards are free and some must be bought, and that standards are what auditors check against (52:33 to 56:24). In the ProSit 1 presentations, on a fictional Ghanaian label and logistics company's confusing Monday incident, one group grounded its recommendations in frameworks (47:01) and another mapped its controls to the NIST CSF (69:08); feedback asked which of the cited frameworks a group had actually used (102:05 to 102:12). The mock final asked for a NIST CSF mapping too. The week 2 phishing workshop ended with an exit question asking why awareness training alone isn't enough against phishing, and for one way defence in depth helps.

## Revision

**Key points**

- Governance decides what security is for, how much risk to carry and who answers for it; management carries it out and checks. Name every role, even if one person holds several.
- A policy says what and why; a standard is a measurable rule; a procedure gives steps; a guideline is advice. A policy you can hold people to is given out, understood, binds the directors too and states consequences.
- NIST CSF 2.0 (February 2024) has six Functions, Govern, Identify, Protect, Detect, Respond and Recover, with Govern at the centre; Profiles show where you are and where you're heading. ISO/IEC 27001:2022 can be certified.
- Awareness, training and education do different jobs; none replaces designing for how people behave, and blame stops reporting.
- Measure outcomes as well as activity, and explain each number.

**Definitions**

- **Governance**: setting security direction, risk appetite and accountability.
- **Policy**: a short, approved statement of what the organisation wants and why.
- **Standard**: a measurable rule you either meet or don't.
- **Procedure**: step-by-step instructions for one task.
- **Guideline**: recommended practice that isn't compulsory.
- **Profile (CSF)**: an organisation's current or target security, described in CSF outcomes.
- **Insider**: anyone who has or had authorised access to, or knowledge of, an organisation's resources (CISA).

**Practice questions**

1. A fish smokers' association in Janga writes down four things: (a) "Members' personal details are used only for association business, so members aren't pestered or put at risk"; (b) "The members' spreadsheet is kept only in the association's own cloud account, with two-step sign-in on"; (c) "To add a member: check their card, enter them, send the welcome text, file the card"; (d) "Try not to read members' details aloud at the market". Label each as policy, standard, procedure or guideline.

    ??? note "Answer"
        (a) Policy: what and why, in broad terms. (b) Standard: you can check whether it's met. (c) Procedure: ordered steps for one task. (d) Guideline: advice, not a rule anyone is disciplined for.

2. The association's chairman says, "Our treasurer understands computers, so security is her job." What's missing?

    ??? note "Answer"
        She can be the security lead, but the committee (acting as the board) still decides what matters, sets the risk appetite, approves the policy, pays for the work and stays accountable. Someone else should check now and then that the rules are followed, and every member who handles the spreadsheet has a user's duties.

3. After a talk on people asking for members' phone numbers, the Janga association reports "members who attended: 96%". Why is this weak alone, and what would you add?

    ??? note "Answer"
        Attendance is activity; it doesn't show anyone behaving differently. Add a measure of behaviour, such as how often the committee turns down requests for a member's number from someone without the right to it, out of all such requests. Explain the number when you show it.

## Further reading

- [NIST Cybersecurity Framework 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf), the framework itself, free
- [NIST CSF Quick Start Guides](https://www.nist.gov/quick-start-guides), short guides, including one for small businesses
- [NIST SP 800-50 Rev. 1, Building a Cybersecurity and Privacy Learning Program](https://csrc.nist.gov/pubs/sp/800/50/r1/final)
- [NIST SP 800-55 Vol. 1, Measurement Guide for Information Security](https://csrc.nist.gov/pubs/sp/800/55/v1/final)
- [UK NCSC Board Toolkit](https://www.ncsc.gov.uk/collection/board-toolkit), what boards should ask about security
- [CISA Cyber Essentials](https://www.cisa.gov/cyber-essentials), a plain guide for leaders of small organisations
