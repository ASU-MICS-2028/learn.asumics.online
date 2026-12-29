---
title: "When a tech startup grows up: certifications, audits and data warehouses, a short map"
course: foundations-of-intelligent-computing
topic: talks-and-visits
order: 3
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - "~/Projects/School/lessons/foundations-outline.md (row 05 03, ruling 8, the CTO talk is a pointer; cross-course links Cyber 08-03 and Cloud 06-04)"
  - "~/Projects/School/lessons/foundations-taught.md (agenda line 20, second day of the seminar; A1 line 40 and B line 94, four lines of notes, no recording, no slides; C1 line 149 and C2, speaker and company not named, no wording reused)"
  - "KB personal notes on the visits (the CTO talk paragraph, topics only, in a different order; no wording used) and the KB Data warehouse concept note (one-line definition, checked against AWS)"
  - "ISO, ISO/IEC 27001 pages iso.org/standard/27001 and iso.org/isoiec-27001-information-security.html (direct fetch returned 403, not worked around; read only through search-result excerpts, 29 Dec 2026; third edition 2022, title Information security management systems, Requirements; defines the requirements an ISMS must meet, including assessing and treating information security risks; organisations decide whether to seek certification; an amendment published 2024); the standard itself not read or quoted"
  - "Data Protection Commission, dpc.gov.gh/regulation/instruments/act-843/ (read 29 Dec 2026; Ghana's data protection law, set up the Commission, covers registering with it; the page marks its own status as not yet verified) and dpc.gov.gh/services/register-as-a-data-controller-or-processor/ (read 29 Dec 2026; anyone processing personal data in Ghana, controllers and processors, must register before processing; form asks for sectors and purpose, what personal data and about whom, who it is shared with, transfer countries, how it is kept secure, company profile with certificate of incorporation; step 4, approved applicants receive a certificate and Privacy Seal; fees marked to be confirmed; site navigation links a draft Data Protection Bill, no date given, so the 2025 date is left to Cloud 06-04)"
  - "Data Protection Act, 2012 (Act 843), section 50, registration renewed every two years (checked in the Act PDF on dpc.gov.gh by the reviewer, and Cloud 06-04 line 63; not reread by the writer)"
  - "BSI Knowledge, knowledge.bsigroup.com/products/guidelines-for-auditing-management-systems (read 29 Dec 2026; ISO 19011 gives guidance to plan and conduct management system audits, auditing principles, audit programmes, auditor competence; BS EN ISO 19011:2018 withdrawn 28 May 2026, so no edition named here); iso.org/standard/70017.html returned 403, not read"
  - "Tamura J (Schellman), A breakdown of the ISO 27001 certification process, Cloud Security Alliance blog, 21 Aug 2025, cloudsecurityalliance.org/blog/2025/08/21/a-breakdown-of-the-iso-27001-certification-process (read 29 Dec 2026; stage 1 documents review, stage 2 checks controls work; surveillance audits yearly in the two years after certification; certificate valid three years; full recertification before expiry; keep auditing your own risks between audits)"
  - "AWS, What is a data warehouse, aws.amazon.com/what-is/data-warehouse/ (read 29 Dec 2026; central repository analysed to make better decisions; data flows in from transactional systems and databases, usually on a regular schedule; separates analytics from the transactional database; a data lake holds structured, semi-structured and unstructured data, a warehouse needs tabular data for SQL; historical analysis)"
  - "Site pages linked: Cyber 08-03, Cyber 08-04, Cloud 06-04 (registration form contents, controller and processor, data abroad left there), Foundations 02-04 and 04-02; the online shop example is invented; en.wikipedia.org ISO 19011 page read, no first, second or third party terms, so the audit split was cut"
---

# When a tech startup grows up: certifications, audits and data warehouses, a short map

## What it is

An online shop starts with one database. It records each order as it happens, and it has to stay fast while customers pay. Three years on, the owner wants to know which month sold the most school bags, and whether customers who first bought in December came back. Running that on the live database slows the checkout, and half the answer sits in the payment provider's reports and the delivery team's sheet.

That is one of several things that change as a small tech company grows: its data outgrows one database, and the law and its customers expect it to show that the data is handled properly and that someone has checked. This page explains each idea briefly and points to the lessons that go deeper.

### A data warehouse: one place to ask questions

A **data warehouse** is a separate store built for questions like the shop owner's. AWS describes it as a central store of information that can be analysed to make better decisions. Data flows in from the day-to-day systems, usually on a schedule (say, every night), and is prepared and put into tables so it can be queried with SQL, the standard language for asking a database questions. It keeps history, so you can compare this year with the last three, and the heavy questions run there instead of on the live database. A **data lake** is the looser cousin: it holds data of any shape, including unstructured data, while a warehouse wants tables.

### Registering under Act 843

Ghana's Data Protection Act, 2012 (Act 843) sets the rules for how organisations collect, use, keep and protect personal data, and it set up the Data Protection Commission. The Commission's site says anyone who processes personal data in Ghana must register with it before processing, and the Act (section 50) has registration renewed every two years. The registration page says approved applicants receive a certificate and a Privacy Seal. Fees were still marked "to be confirmed" when we checked (29 Dec 2026), so ask the Commission.

The duty doesn't wait for the company to grow: a two-person startup with a customer list is already covered. Cloud Computing's [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) walks through what registration asks for, the Act's other duties, data sent abroad and the draft Data Protection Bill the Commission's site lists. Cyber Security Essentials' [Privacy, cyber law and ethics](../../cyber-security-essentials/08-incident-response-and-governance/04-privacy-cyber-law-and-ethics.md) covers the wider law. Law and trust as national needs are in [Beyond talent](../04-building-capacity/02-beyond-talent.md), and the ethics of data in [Designing intelligent systems responsibly](../02-what-intelligent-systems-are/04-responsible-intelligent-systems.md).

### ISO/IEC 27001: a security system someone else can check

ISO/IEC 27001 is an international standard for running information security as a managed system (an information security management system, or ISMS). ISO's page for the standard says the current edition is from 2022, that it sets the requirements an ISMS must meet, including assessing and treating security risks, and that each organisation decides whether to seek certification. The standard is sold, so we haven't read it. Cyber Security Essentials' [Governance, policies, frameworks and people](../../cyber-security-essentials/08-incident-response-and-governance/03-governance-policies-and-people.md) explains the ISMS, its companion ISO/IEC 27002, who issues the certificates and how it compares with NIST's framework, so we won't repeat it.

### Audits: someone checking the evidence

An **audit** is a planned check of what an organisation does against written rules (the law, a standard, or its own policies), based on evidence such as records, logs, interviews and a look at how a control actually works. ISO 19011 is ISO's guidance on planning and running audits of management systems. It sets out principles for auditing, how to manage a programme of audits, and how to judge whether auditors are competent.

Audits repeat. A guide from the auditing firm Schellman, published by the Cloud Security Alliance, describes the usual ISO/IEC 27001 cycle: a first audit in two stages (the documents, then whether the controls really work), a lighter check each year for the next two years, and a full recertification before the three-year certificate runs out. Between visits the company is expected to keep checking its own risks.

## In the course

On the second day of the seminar, the CTO of a Ghanaian software company gave a talk. There is no recording or slides, only a few lines of notes. They record the topics: data warehouses, regular audits, ISO and data protection certifications, and how an established company works differently from a startup. This page doesn't try to report what was said. It explains those ideas from the public sources listed below.

## Further reading

- [ISO/IEC 27001, Information security management systems](https://www.iso.org/standard/27001), ISO's page for the standard.
- [Register as a data controller or processor](https://dpc.gov.gh/services/register-as-a-data-controller-or-processor/), Data Protection Commission, what registration asks for.
- [Data Protection Act, 2012 (Act 843)](https://dpc.gov.gh/regulation/instruments/act-843/), the Commission's page for the Act.
- [A breakdown of the ISO 27001 certification process](https://cloudsecurityalliance.org/blog/2025/08/21/a-breakdown-of-the-iso-27001-certification-process), Cloud Security Alliance blog (2025), the audit stages step by step.
- [What is a data warehouse?](https://aws.amazon.com/what-is/data-warehouse/), AWS, with the difference between a warehouse, a database and a data lake.
