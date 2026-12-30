---
title: "What an information security management system is, and how it keeps itself going"
course: information-security-and-incident-response
topic: managing-security
order: 1
video: {type: mixed, youtube: null}
sources:
  - "ProSit 01 brief, p1 (weeks 1 to 2, present to the board in 30 minutes what a small fictional lender should do for security management and incident response; texts list says to search ISO/IEC 27001:2022 clause 5) and p3 (references, ISO/IEC 27001:2022 clauses 4 to 6 and the Annex A control list headings); no wording, table or scenario detail reused"
  - "ProSit 02 brief, p1 and p3 (same clause 5 hint and the same clauses 4 to 6 and Annex A reference)"
  - "infosec-outline.md row 01-01, cross-course map (ISMS as a management system, link Cyber 08-03 and Foundations 05-03), rulings 1 and 3; infosec-taught.md B (nothing shows clauses 7 to 10 or the Statement of Applicability were taught), C1, C2"
  - "ISO/IEC 27001:2022 publisher preview PDF from VDE Verlag, assets.vde-verlag.de (read 30 Dec 2026; title page, contents with clause and sub-clause titles 4 to 10 and Annex A, foreword, introduction 0.1 and 0.2, clause 1 scope; third edition 2022-10; aligned with the harmonized structure and ISO/IEC 27002:2022; order of requirements does not reflect importance or order of implementation; Annex SL compatibility; clauses 4 to 10 cannot be excluded when claiming conformity); no text quoted beyond clause titles"
  - "IEC webstore, webstore.iec.ch/publication/79694 (read 30 Dec 2026; published 2022-10-25, edition 3.0; abstract wording establishing, implementing, maintaining and continually improving, attributed in the lesson) and webstore.iec.ch/publication/92579 (ISO/IEC 27001:2022/AMD1:2024, Amendment 1, Climate action changes, 2024-02-23)"
  - "iso.org/standard/27001 returned 403 to a plain request, not worked around; ISO page details taken only from search-result excerpts (any size and sector, organisations decide whether to certify, Amd 1 2024 listed)"
  - "ISO27k (IsecT), iso27001security.com/html/27001 (read 30 Dec 2026; clause summaries 4 to 10; Annex A names the ISO/IEC 27002 controls, used to check completeness, not every control must be implemented; 2024 amendment asks for climate change to be considered in 4.1 and 4.2; certification optional; Annex A wording in the lesson is a plain-words description, the Schellman count is cited here)"
  - "ISO27k FAQ on ISMS documentation, iso27001security.com/faq/docs (read 30 Dec 2026; ISMS scope clause 4.3; Statement of Applicability clause 6.1.3 d, necessary and unnecessary controls with justifications and implementation status; internal audit programme and reports 9.2.2; management review reports 9.3.3; sharing the SoA carries risk, but withholding it can lose business and certification)"
  - "Advisera, clause 9.2 and clause 9.3 pages, advisera.com/iso27001 (read 30 Dec 2026; audits at planned intervals, check the ISMS is effectively implemented and conforms to the standard and own rules, auditor without conflict of interest, programme and reports mandatory, results go to top management and management review; management review regularly checks the ISMS stays suitable, adequate and effective, minutes mandatory, at least one top manager takes part)"
  - "Kosutic D, Has the PDCA cycle been removed from the new ISO standards, Advisera blog, 13 April 2014 (read 30 Dec 2026; PDCA shown in older revisions' introduction, no edition year given, not shown explicitly in the current one; author maps clauses 4 to 7 to Plan, 8 to Do, 9 to Check, 10 to Act)"
  - "Mackie R (Schellman), ISO/IEC 27002:2022, understanding the update, Cloud Security Alliance blog, 23 Feb 2022 (read 30 Dec 2026; 93 controls in four themes, organizational, people, physical, technological)"
  - "Site pages linked, Cyber 08-03, Cyber 03-03, Cyber 03-04, Cyber 04-05 (account reviews, linked from the Check step), Foundations 05-03; setting, people, numbers and practice cases invented"
---

# What an information security management system is, and how it keeps itself going

## What you'll learn

What turns security policies into a system that keeps working after the first push: its scope, the clauses of ISO/IEC 27001 that hold its requirements, the plan, do, check, act loop, the Statement of Applicability, internal audit and management review.

## Before you start

Cyber Security Essentials' [Governance, policies, frameworks and people](../../cyber-security-essentials/08-incident-response-and-governance/03-governance-policies-and-people.md) explains governance, policies and what ISO/IEC 27001 is. Foundations' [When a tech startup grows up](../../foundations-of-intelligent-computing/05-talks-and-visits/03-when-a-startup-grows-up.md) covers certification and the audit cycle. [Measuring risk](../../cyber-security-essentials/03-threat-modelling-and-risk/03-measuring-risk.md) and [Treating risk](../../cyber-security-essentials/03-threat-modelling-and-risk/04-treating-risk.md) explain how to score and treat a risk.

## A login from February

In July 2026 a mining contractor's transport manager rang Amissah Vehicle Tracking in Nsuaem. Her login history on Amissah's web map showed an account belonging to a technician who had left Amissah in February. It had signed in four times since and opened the live map of her company's staff buses.

Amissah fits GPS trackers into contractors' pickups and buses and runs that map. Kakra Amissah, the managing director, has 12 staff. Egya Bentum, the head technician, also looks after the computers, the tracking platform (rented from a cloud host) and the SIM cards in about 260 trackers.

Kakra found the company's 20-page security policy, written in 2024, in a binder. One line says a leaver's accounts are closed on their last day. Nobody had followed it, and nothing at Amissah would have noticed.

What would have caught it in March instead of July?

## What makes it a management system

Cyber 08-03 introduced the **information security management system (ISMS)**. Here is what makes it a management system: a loop that sets goals, does the work, checks the results and fixes what it finds, again and again. Amissah had the goal and the work. It had no check.

ISO/IEC 27001 is the international standard for an ISMS; it is sold, so this lesson describes it from public pages (catalogue entries, VDE Verlag's free preview of its first pages, and the ISO27k site), with clause titles from the preview and a summary of those guides for what each asks. The current edition, the third, came out in October 2022. In the words of its catalogue abstract, it sets requirements for "establishing, implementing, maintaining and continually improving" an ISMS. Amissah's binder did the first and stopped.

## The clause map

Clauses 4 to 10 hold the requirements (1 to 3 are scope, references and terms), and an organisation claiming to meet the standard can't leave any out. Here they are, with what each meant at Amissah once Kakra started again.

| Clause | What it covers | At Amissah |
|---|---|---|
| 4 Context of the organization | What affects the business, who has a stake, where the ISMS starts and stops; since a 2024 amendment, also whether climate change matters | Clients, their staff on the buses, the SIM network, the cloud host |
| 5 Leadership | Top management's commitment, the security policy, who holds which role | Kakra owns it; Egya is the security lead, one day a week |
| 6 Planning | Assess and treat risks, set security objectives | A risk list; "no account outlives its owner by more than a day" |
| 7 Support | People, skills, awareness, communication, controlled documents | A two-page policy everyone has read, with a version and review date |
| 8 Operation | Do the planned work, reassess risks when things change | The leaver checklist; a risk review when a new client signs |
| 9 Performance evaluation | Monitor and measure, internal audit, management review | Monthly account check, yearly audit, quarterly review |
| 10 Improvement | Fix nonconformities, act on causes, keep improving | Each failed check gets a cause and a fix |

The standard's introduction says this order isn't the order of importance or of doing things.

## Drawing the scope

Clause 4.3 asks you to decide the **scope**: which parts of the organisation, information and systems are inside the ISMS. Risks are assessed, controls chosen and audits run only inside that line.

Kakra's first draft said "all of Amissah's information", which included the payroll on the accountant's laptop, more than they could check in year one. They settled on the tracking platform and its client accounts, the tracker SIMs, the office laptops that log in to the platform and the staff who fit or manage trackers. Payroll waits for next year.

## Plan, do, check, act

The loop that keeps an ISMS going is often drawn as **plan, do, check, act (PDCA)**:

```mermaid
flowchart LR
    P["Plan<br/>clauses 4 to 7<br/>scope, roles, risks, objectives"] --> D["Do<br/>clause 8<br/>run the controls"]
    D --> C["Check<br/>clause 9<br/>measure, audit, review"]
    C --> A["Act<br/>clause 10<br/>fix causes, improve"]
    A --> P
```

Older editions drew this cycle in their introduction; the current one doesn't, and clause 10 simply asks for continual improvement. Many guides still map the clauses onto it as above (this mapping is from Advisera's Dejan Kosutic). One turn of the loop at Amissah:

- Plan: the risk list rates "a former staff member's login still works" as likely and serious, since the data is people's live locations. Objective: no account open more than one working day after its owner leaves.
- Do: the leaver checklist, signed by Kakra, now includes closing platform accounts and changing the shared SIM portal password.
- Check: on the first Monday of each month, Egya compares the platform's user list with the staff list (how to run the review: [Accounts over time](../../cyber-security-essentials/04-identity-and-access/05-accounts-over-time.md)). In September it turned up a client's own leaver.
- Act: that risk goes on the list, and the next plan covers clients' users too.

## Risk treatment and the Statement of Applicability

Clause 6 asks for a risk assessment and a treatment plan (Cyber's [Treating risk](../../cyber-security-essentials/03-threat-modelling-and-risk/04-treating-risk.md) covers the choices). ISO/IEC 27001 adds a check that you haven't missed anything.

The standard's **Annex A** is a reference list of controls, the same ones ISO/IEC 27002:2022 describes: 93 of them, in four themes (organisational, people, physical and technological). ISO27k explains that you compare your chosen controls with Annex A to find gaps, but needn't use every control.

The result goes into the **Statement of Applicability (SoA)**, required by clause 6.1.3. ISO27k describes it as the list of controls, each marked needed or not needed, with the reason and whether it is in place. A few of Amissah's rows (controls described in plain words):

| Control area | Needed? | Why | In place? |
|---|---|---|---|
| Removing access when someone leaves | Yes | The July login | Yes, since August, checked monthly |
| Rules for suppliers | Yes | The cloud host holds all client data | Partly: contract found, security terms not yet read |
| Secure areas for equipment | Yes | Spare trackers and SIMs in the workshop | Yes, locked cabinet |
| Developing software securely | No | Amissah writes no software; the platform is rented | Not applicable |

ISO27k's FAQ points out that the SoA maps your weak spots, so sharing it is a risk, but refusing to show it can lose you clients and a certificate.

## Internal audit

Clause 9.2 asks for **internal audits** at planned intervals. In Advisera's summary, an audit checks that the ISMS meets the standard and the organisation's own rules and actually works, done by someone with no conflict of interest, to a programme that says what gets audited when.

At a company of 12 that rule bites: Egya runs the controls, so he can't audit them. Kakra paid a freelance auditor for one day in November, and agreed that the accountant, who has no platform access, would check the leaver checklist against the staff file every six months.

The audit found the monthly account check done, with notes, every month since August. It also found the SIM portal password in a spreadsheet on the shared drive that all 12 staff can open. That's a **nonconformity**: something that doesn't meet a requirement, here Amissah's own rule that passwords are kept in the password manager.

## Management review

Clause 9.3 asks **top management** to review the ISMS at planned intervals and decide whether it is still suitable, adequate and effective, with minutes kept. Advisera's summary says the audit results are among what they must look at.

Amissah's first review, in December, took Kakra, Egya and the operations lead 90 minutes, with the audit report, the monthly checks and a new client's request to track fuel tankers on the table. The minutes record the decisions: move the SIM password that week, bring the tankers into scope with a fresh risk assessment, and give Egya a second security day a month until April.

## Improvement

Clause 10 closes the loop: fix each nonconformity, find out why it happened, and change something so it doesn't come back. The SIM password ended up in a spreadsheet because the password manager had no shared folder. The fix was a shared folder for the two people who need it.

Back to the question at the start: with the monthly account check, the February leaver's login would have turned up on the first Monday in March.

The next lesson, [Building a security and incident response team](02-building-a-security-team.md), turns to who does the work, and [Incident response plans, playbooks and severity scales](03-plans-playbooks-and-severity.md) to what they do when something goes wrong.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

In the first ProSit (weeks 1 and 2), students took charge of security at a small fictional Ghanaian lender going digital. They were to prepare a 30-minute talk telling the board what the company should put in place for security management and incident response. Its references, repeated in the second ProSit, pointed to clauses 4 to 6 of ISO/IEC 27001:2022 and its Annex A headings, with a hint to look up clause 5 (leadership). Nothing in the course files shows clauses 7 to 10, the SoA, audit or review were covered; those parts come from public sources.

## Revision

**Key points**

- An ISMS is a loop that sets goals, runs controls, checks them and fixes what it finds; plan, do, check, act is the usual picture. A policy on its own is only the first step.
- ISO/IEC 27001:2022 holds its requirements in clauses 4 to 10, from context to improvement, inside a scope you choose and can actually check.
- The Statement of Applicability lists each control, whether it's needed, why, and whether it's in place, checked against Annex A.
- Internal audit, by someone who doesn't run what they audit, checks the ISMS works. In management review, top management decides what to do about the findings.

**Definitions**

- **Information security management system (ISMS)**: the policies, roles, risk decisions, records and regular checks an organisation uses to run security as an ongoing job.
- **Scope**: the parts of the organisation, information and systems the ISMS covers.
- **Annex A**: the reference list of information security controls at the back of ISO/IEC 27001, matching ISO/IEC 27002.
- **Statement of Applicability (SoA)**: the record of which controls are needed, why, and whether each is in place.
- **Internal audit**: a planned, impartial check that the ISMS meets its rules and works.
- **Management review**: top management's planned look at the ISMS, ending in recorded decisions.
- **Nonconformity**: something that doesn't meet a requirement, whether the standard's or the organisation's own.

**Practice questions**

1. A shallot trading company in Abor buys from farmers and sells to buyers by WhatsApp and a price-list spreadsheet. The owner wants an ISMS and proposes a scope of "the WhatsApp ordering phone only", because that's where orders come in. Her business partner, who handles payments, says the scope should be "everything the company does". Argue for a scope you'd choose.

    ??? note "Answer"
        The phone-only scope is easy to check but leaves out the price list with buyers' contacts and the payment records, where a leak would cost most. "Everything" sounds thorough, but a small firm can't assess and audit it all in year one. A fair middle: the phone, the price list, the payment records and the people who use them, with the rest (say, farmers' paper receipts) written down as outside the scope until next year.

2. The same company's Statement of Applicability marks "rules for suppliers" as needed but not in place. A buyer asks to see the SoA before signing a contract. Should the owner share it?

    ??? note "Answer"
        Sharing it shows the firm has thought about each control and is honest about gaps, and the buyer may refuse to sign without it. But it also tells the reader exactly where the firm is weak. A reasonable choice is to share it under a confidentiality agreement, or share a summary and offer the full SoA to the buyer's auditor, and to set a date for closing the supplier gap.

3. The Abor company has four staff. The owner plans to audit the ISMS herself every year, since she wrote most of it. Is that good enough?

    ??? note "Answer"
        In its favour: she knows the system, and her audit beats none. Against it: she'd be checking her own work, and she's the one most likely to miss what she designed badly. Cheap options: swap audits with another small business, ask someone who runs none of the controls to check records against the rules, or pay an outside auditor for a day. Either way, the findings go to a management review that decides what to change.

## Further reading

- [ISO/IEC 27001:2022 on the IEC webstore](https://webstore.iec.ch/publication/79694), the standard's catalogue entry and abstract.
- [ISO/IEC 27001 on ISO27k](https://www.iso27001security.com/html/27001), a free plain-language summary of each clause and of Annex A.
- [ISO27k FAQ on ISMS documentation](https://www.iso27001security.com/faq/docs), which documents the standard asks for, including the SoA and audit records.
- [Has the PDCA cycle been removed from the new ISO standards?](https://advisera.com/27001academy/blog/2014/04/13/has-the-pdca-cycle-been-removed-from-the-new-iso-standards/), Advisera (2014), on the cycle and the clause structure.
- [ISO/IEC 27002:2022, understanding the update](https://cloudsecurityalliance.org/blog/2022/02/23/iso-iec-27002-2022-understanding-the-update), Cloud Security Alliance blog (2022), on the 93 controls and four themes.
