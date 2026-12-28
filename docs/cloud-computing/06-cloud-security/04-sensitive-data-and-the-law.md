---
title: "Sensitive data: data protection law, data residency, health records and audit logs"
course: cloud-computing
topic: cloud-security
order: 4
video: {type: presenter, youtube: null}
sources:
  - School/Cloud Computing/lectures/week05_lecture.pptx (slides 13 to 16)
  - School/Cloud Computing/lectures/week06_lecture.pptx (slides 16 to 18)
  - School/Cloud Computing/prosit 2/week05_lab_Students.docx (Lab 5 Part C, data residency plan)
  - School/Cloud Computing/prosit 2/week06_lab_Students.docx (Lab 6 Parts C and D, FHIR-shaped schema, data minimisation pass, audit log)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 13.md (01:34 to 02:26)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 11.md (53:00 to 83:52, summary)
  - Data Protection Act, 2012 (Act 843), full text (sections 17 to 31, 37, 45 to 56, 96)
  - dpc.gov.gh (registration page, draft Data Protection Bill 2025 consultation page)
  - docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html (af-south-1 the only African region)
  - aws.amazon.com/about-aws/global-infrastructure/localzones/locations/ (Lagos launched; Johannesburg, Nairobi announced)
  - learn.microsoft.com/en-us/azure/reliability/regions-list (South Africa North and West)
  - docs.cloud.google.com/compute/docs/regions-zones (africa-south1, Johannesburg)
  - docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html (event history 90 days)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 (db/schema.sql access_log, db/rbac.sql)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (README.md section 7, backend/database.py consent constraint)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (decisions/13-region-choice-carbon.md)
---


# Sensitive data: data protection law, data residency, health records and audit logs

## What you'll learn

What makes data sensitive, what Ghana's Data Protection Act asks of anyone who keeps personal data, and why it matters that the nearest cloud region is in South Africa. Then three habits: collect only what you need, delete it when you're done, and log who looked at what.

## Before you start

Read [Security goals and who is responsible for what](./01-security-goals-and-shared-responsibility.md) first, and know what a cloud region is from [The nines, availability maths and disaster recovery](../02-scale-and-failure/02-availability-and-disaster-recovery.md).

This lesson explains the law in plain words so you can design with it in mind. It isn't legal advice. For a real product, read the Act yourself and talk to a lawyer or the Data Protection Commission.

## A clinic app with three problems

A small startup in Bolgatanga builds an app for midwives. Midwives record each pregnant woman's visits, and the app texts her reminders. It runs on AWS in Cape Town, the closest region.

Three months later a district health director asks: where is the women's data stored? Why does the form ask for each woman's religion and her husband's phone number? And one patient's HIV result is being talked about in her neighbourhood: who opened her record last week?

The team can answer the first: Cape Town, plus a disaster recovery copy in Ireland. They can't answer the second: the fields were copied from an old paper form. And nobody can answer the third, because the app never wrote down who opened which record.

## What makes data sensitive

Act 843 calls data **personal data** if it's about a person who can be identified from it, or from it plus other information the organisation holds or is likely to get (section 96). A name is personal data. So is "woman, 34, Bolgatanga, 28 weeks pregnant, lives near the market", because together those facts point to one person.

Section 37 lists **special personal data**: data about a child under parental control, or about a person's religious or philosophical beliefs, ethnic origin, race, trade union membership, political opinions, health, sexual life or criminal behaviour. You may process it only with the person's consent or where it's "necessary" in the Act's narrow sense, such as medical care given by a health professional who owes the patient confidentiality (section 37(6)(e)).

Health data is the hardest case: you can change a leaked password, but not a leaked HIV status.

## Ghana's law in plain words

The **Data Protection Act, 2012 (Act 843)** is Ghana's main law on personal data. It set up the **Data Protection Commission**, which keeps the register and enforces the Act ([dpc.gov.gh](https://dpc.gov.gh)).

A **data controller** decides why and how personal data is processed: the Bolgatanga startup. A **data processor** processes it on the controller's behalf: AWS, or the company that sends the text messages.

What the Act asks of a controller:

1. Register before processing any personal data (sections 27(1) and 53), and renew every two years (section 50). Processing without registering is an offence (section 56). The Act's registration sections name controllers; the Commission's new (beta) website says processors must register too.
2. Collect for a purpose that is "specific, explicitly defined and lawful" (section 22) and tell the person what it is (section 23). Don't use the data for another purpose unless the person agrees or another exception in section 25 applies.
3. Get the person's consent first, unless another reason in section 20 applies, such as a contract with them or a legal duty.
4. Collect the minimum. Section 19, headed "Minimality", allows processing only where the purpose is "necessary, relevant and not excessive".
5. Don't keep data longer than the purpose needs, apart from some exceptions (section 24). At the end, destroy, delete or de-identify it so it can't be rebuilt.
6. Protect it with "appropriate, reasonable, technical and organisational measures", and check and update them regularly (section 28).
7. If you have reasonable grounds to believe someone got at personal data without authority, tell the Commission and the person "as soon as reasonably practicable" (section 31).

The Ministry asked for comments on a draft Data Protection Bill, 2025, which would replace Act 843. Comments closed on 14 November 2025, and the Commission's page still listed it as under review in December 2026, so check there first.

## What the Act says about putting data abroad

In one class the point came up that hospitals hold back from the cloud because data protection law limits moving patient data off their premises. But there's no line in Act 843 saying "health data may not go to the cloud" or "data must stay in Ghana". Our slides described the Act as restricting transfers abroad unless the other country has adequate protection or specific safeguards are in place, which is close to how the EU's GDPR works. We couldn't find a rule worded that way in Act 843. Other rules can still require local storage: a regulator's directive, a contract, or a hospital's own policy. What the Act does have are three sections that follow your data wherever it goes.

- The Act applies to information that "originates partly or wholly" from Ghana (section 45(1)(c)), wherever it's stored.
- A controller must have a written contract with each processor requiring it to keep the data secure (section 30). If the processor isn't based in Ghana, the controller must make sure it follows Ghana's relevant laws (section 30(4)).
- When you register, you name the countries you may transfer the data to (section 47(1)(g)). The Commission's registration form still asks for it.

On our reading, nothing in Act 843 stops the startup hosting in Cape Town. It would still need to list South Africa (and Ireland, for the backup) as transfer countries when it registers, have a written contract with AWS covering security, and meet every rule above. A lawyer should confirm this for a real product.

## Data residency

**Data residency** means the country where your data physically sits. For Ghana, that's a real constraint. These are the African regions on the three biggest providers' own region lists in December 2026:

| Provider | Region in Africa | City |
|---|---|---|
| AWS | af-south-1 | Cape Town |
| Microsoft Azure | South Africa North; South Africa West (restricted access) | Johannesburg; Cape Town |
| Google Cloud | africa-south1 | Johannesburg |

All are in South Africa, about 4,600 to 4,800 km from Accra. AWS also lists a Local Zone (a small outpost running only some services) in Lagos, with Johannesburg and Nairobi announced. None of the three has a region in Ghana.

Your data also makes more copies than you think. A patient's record can land on the midwife's phone, the API server, the database, the disaster recovery copy in Ireland, the application logs, the SMS provider's servers and a developer's laptop.

A residency plan lists each of these, its country, and why. To pick a region, weigh the law, speed from Ghana, cost, and whether the services you need run there.

If a law, a regulator or a client insists the data stays in Ghana, use a data centre inside Ghana, or keep the sensitive part at home and send only de-identified numbers to the cloud.

## Collect less

The cheapest data to protect is data you never collected. Here is the startup's form, checked against its purpose (antenatal visits and reminders).

| Field | Needed? | Decision |
|---|---|---|
| Full name | Yes, to find the right woman at the next visit | Keep |
| Date of birth | Age matters for risk, the exact date doesn't | Keep year only |
| Phone number | For reminders, if she wants them | Keep, optional |
| Religion | No | Drop |
| Ethnic group | No | Drop |
| Husband's phone number | No, and calling it could put her at risk | Drop |

Religion and ethnic group are special personal data, so dropping them removes risk and paperwork at once. (Section 37(8) only allows processing ethnic origin to find and end discrimination, with safeguards.) The reminder says "You have a clinic visit on Tuesday", not "Your 28-week check for high blood pressure". The district report says "41 women registered in Bolgatanga", not a list of names. Logs hold the patient's ID, never her notes.

## Keep it only as long as you need it

The simplest way to meet section 24 is to give each kind of record a **retention period**: how long you keep it, and what happens at the end. Health records often must be kept for years, so "delete everything fast" is wrong too. The startup might keep antenatal records as long as health rules require, keep SMS delivery logs 90 days, and keep no test copies on laptops at all (developers use made-up data).

Deleting in the cloud has two traps. Backups keep old rows for as long as you keep the backups, so set their retention to match. And "deleted" often means a flag in a column, which isn't the destruction section 24(6) describes.

## Audit logs: who did what, when

Back to the third question: who opened that record? An **audit log** answers it. It's a record, written by the system itself, of each time someone views, changes or tries to reach sensitive data. (Health data has its own standard format, FHIR, with a ready-made shape for this called `AuditEvent`.) Each entry says who did it and in what role, what they did, to which record, when, and whether it worked or was refused.

Log the refusals too: a clerk who keeps hitting "access denied" is what the log is for. Keep patient details out; the record's ID is enough.

Then protect the log from the person it would catch. Make it append-only (the app can add lines, never change or remove them), let only an auditor role read it, and keep a copy where the app can't write. Chaining makes edits visible: each entry carries a hash (a fingerprint, from the [encryption lesson](./03-encryption-and-secrets.md)) of the one before, so changing an old entry breaks the chain from there on.

```python
import hashlib

log = []  # in a real app this is a database table nobody may edit

def record(who, action, patient, outcome, when):
    prev = log[-1]["hash"] if log else ""
    line = f"{prev}|{who}|{action}|{patient}|{outcome}|{when}"
    log.append({"who": who, "action": action, "patient": patient,
                "outcome": outcome, "when": when, "prev": prev,
                "hash": hashlib.sha256(line.encode()).hexdigest()})

def first_broken_entry():
    prev = ""
    for i, e in enumerate(log):
        line = f"{prev}|{e['who']}|{e['action']}|{e['patient']}|{e['outcome']}|{e['when']}"
        if e["prev"] != prev or hashlib.sha256(line.encode()).hexdigest() != e["hash"]:
            return i
        prev = e["hash"]
    return None

record("midwife-07", "read", "P-1182", "success", "Mon 09:14")
record("midwife-07", "write", "P-1182", "success", "Mon 09:20")
record("clerk-02", "read", "P-0451", "denied", "Wed 19:02")
record("clerk-02", "read", "P-1182", "success", "Wed 19:03")
print(first_broken_entry())   # None

log[3]["who"] = "midwife-07"  # someone edits the log to hide the clerk's read
print(first_broken_entry())   # 3
```

Someone with full control could rebuild every hash, so also send the latest hash somewhere they can't reach.

The cloud account needs its own log too. On AWS, **CloudTrail** records actions taken in your account by users, roles and services, such as who deleted a bucket. Its event history keeps 90 days of these at no charge, and a trail saves them to an S3 bucket for as long as you choose.

## How we learnt this

Weeks 5 and 6 weren't recorded; their slides covered Act 843, splitting data by country and health data rules. Lab 5 asked for a one-page residency plan, and in Lab 6 teams built a patient schema in FHIR's shapes, justified each column against the Act's minimality rule, and logged every access to a patient record. The security seminar near the end opened with hospitals holding back from the cloud.

## In the course

The second prosit was telehealth for rural health workers; the third was a smart-city system for Accra.

- Group 1's telehealth database has an `access_log` table shaped like a FHIR `AuditEvent`: who, role, patient, action, outcome (success, denied, not-found or error), purpose and time. Triggers refuse any UPDATE, DELETE or TRUNCATE, each entry's SHA-256 hash includes the previous entry's hash, and `verify_access_log()` returns the first entry that doesn't match. Every role may add entries; only auditors may read them. [Group 1's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's telehealth README has a section built around Act 843: registration is refused without consent in the form, the API and a database constraint (`CHECK (consent = 1)`), and referral text messages carry only a reference, age, risk level and the health volunteer, with no patient name. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3 proposed, in a decision record for their smart-city system, staying in AWS af-south-1 (and Google's africa-south1 for a second build). They listed 74 ms median latency from Ghana against 175 ms for us-east-1, with af-south-1 29% dearer per hour for the same small server. One reason they gave was keeping Accra residents' data in Africa. [Group 3's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- Personal data identifies a person, alone or with other data. Health, religion and a few other kinds are special personal data (section 37).
- Act 843 asks you to register, collect the minimum for a clear purpose with consent or another lawful reason, keep it only as long as needed, secure it and report breaches.
- The Act follows Ghanaian data abroad: you need a written contract with each processor, you must make sure a foreign processor follows Ghana's relevant laws, and you list transfer countries when you register (the Commission's registration form still asks for it).
- The big three's African regions are all in South Africa, so list every copy of your data and the country it's in. Collect less, send less, and set a retention period for each kind of record.
- An audit log records who did what to which record, when, and with what result, refusals included. Make it append-only and auditor-only, and keep patient details out. CloudTrail does this for the cloud account.

**Definitions**

- **Personal data**: data about a person who can be identified from it, or from it plus other information the holder has or is likely to get.
- **Special personal data**: kinds of personal data the Act protects more strictly, such as health, religion and data about children.
- **Data controller / data processor**: whoever decides why and how personal data is processed; and anyone who processes it on their behalf, such as a cloud provider.
- **Audit log**: a record, written by the system, of who accessed or changed what, when, and with what result.

**Practice questions**

1. A team says, "We host in Cape Town, which is in Africa, so we aren't sending data abroad." What's wrong, and what does Act 843 expect of them?

    ??? note "Answer"
        Cape Town is in another country, and the Act still applies because the data comes from Ghana (section 45). The Act expects them to list South Africa as a transfer country when they register (section 47), have a written contract with AWS covering security, and make sure AWS follows Ghana's relevant laws (section 30). They should also check where backups and logs sit.

2. A telehealth form asks for name, phone, date of birth, religion, next of kin's phone, Ghana Card number and symptoms. The app books consultations and sends reminders. Which fields would you question?

    ??? note "Answer"
        Religion has nothing to do with booking and is special personal data: drop it. The Ghana Card number isn't needed to book. Next of kin's phone needs a real reason, such as an emergency contact. Symptoms may help the consultation but must never go into a reminder text. Section 19 allows processing only where the purpose is "necessary, relevant and not excessive".

3. A patient's diagnosis has leaked. The app logs only errors and crashes. What should it have logged, and how would you stop someone deleting their own entries?

    ??? note "Answer"
        Every read and change of a patient record, and every refused attempt: user and role, action, record ID, time and outcome. Make the log append-only, readable only by an auditor role, chained with hashes, and copied somewhere the app's accounts can't change. CloudTrail covers the account level, such as sharing or exporting a database snapshot.

## Further reading

- [Data Protection Act, 2012 (Act 843)](https://dpc.gov.gh/regulation/instruments/act-843/), the Commission's page for the Act
- [Register with the Commission](https://dpc.gov.gh/services/register-as-a-data-controller-or-processor/), what registration asks for, including transfer countries
- [AWS Regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html), the current list with each region's country
- [FHIR AuditEvent](https://hl7.org/fhir/R4/auditevent.html), the standard's shape for an audit log entry
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), what to log, what to leave out and how to protect logs
- [What is AWS CloudTrail?](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html), recording actions on your AWS account
