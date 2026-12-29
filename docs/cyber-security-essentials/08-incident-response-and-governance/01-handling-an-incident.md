---
title: "Handling an incident: facts, hypotheses, timeline and containment"
course: cyber-security-essentials
topic: incident-response-and-governance
order: 1
video: {type: mixed, youtube: null}
sources:
  - csrc.nist.gov/pubs/sp/800/61/r3/final and the PDF (April 2025, supersedes Rev. 2 of August 2012; CSF 2.0 Community Profile; section 1 definitions of event, adverse event and incident; section 2.1 Fig. 1 and Fig. 2, Table 1 mapping the four old phases to CSF functions; DE.AE-08; RS.MA R1 not first-come first-served, N2 risk factors; RS.MA-01 C1 incident lead, R2 response provider; RS.MA-02 R1 verify then estimate severity and urgency; RS.MA-03 R2, R3 and N1 trade-offs; RS.AN-06, RS.AN-07; RS.CO N1 four kinds of communication, RS.CO-02 R2; RS.MI N1 containment duration, emergency workaround within hours, temporary within two weeks, permanent; RS.MI-01 N1 containment defined)
  - cheatsheetseries.owasp.org Logging Cheat Sheet (synchronise time across servers and devices; where not possible, measure the time offset or record a confidence level)
  - csa.gov.gh/report (Incident Reporting Form goes to CERT-GH for triage and investigation; call or text 292; email, WhatsApp and the CSA GHANA app also listed) and csa.gov.gh/cert-gh.php (CERT-GH national point of contact, serves government and the private sector), both checked 29 December 2026
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (12:12 to 12:58 ProSit 3's three concepts, the third trigger is security operations and incident response; 71:18 security operations and incident response not lectured, to be learned from the course material)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 2.md (02:26 to 04:31 last year's mid-semester exercise shown, group work plus individual questions, identification, containment, eradication and post-incident reporting, templates and a report)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 13.md (53:37 business continuity as part of incident response)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (19:09 to 20:18 strongest and weakest hypothesis, each with its evidence; 49:45 to 50:30 controls for things not yet known; speaker labels drift, attributed as the lecturer per reviewer)
  - School/Cyber Security Essentials/prosits/midsem prosit (practice midsem, shape only, 90 minutes, teams of four and an individual part, timeline, observations against hypotheses and unresolved questions, a login is not proof of authorised use, one stated time zone for the evidence; no exhibits, IDs or names used)
  - School/Cyber Security Essentials/prosits/Mock Final Exam (shape only, three-hour war room, team roles including an incident commander, observations kept apart from hypotheses, do not assume an attack without evidence, restoration conditions, a two-minute individual briefing)
  - cyber-taught.md (ProSit 3 triggers by problem; the midsem and final as war rooms, shape only)
  - Run on 29 December 2026, timeline.py with uv run python3 (output in the lesson)
---

# Handling an incident: facts, hypotheses, timeline and containment

## What you'll learn

The first hours after something goes wrong: keep what you know apart from what you suspect, test each explanation, line up times from clocks that disagree, and stop the damage without destroying the evidence.

## Before you start

[Measuring risk](../03-threat-modelling-and-risk/03-measuring-risk.md) explains likelihood and impact, which come back here as severity and priority. Cloud Computing's [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) covers what Ghana's Data Protection Act asks after a breach.

## Saturday's texts at Nyankpala

A small legal-aid NGO in Nyankpala texts its clients reminders of their court hearing dates. Its paralegals send in lists of clients who have agreed to reminders, and a scheduler on the NGO's server texts each client ahead of a hearing. A normal Saturday sends about 70 texts.

At 05:20 on Saturday 7 March 2026 the NGO's hotline rang. A man had just received a text with a stranger's name, a court and a hearing date in a family case. By 07:15 a paralegal had called too: two more of her clients had reminders meant for someone else, and three had been texted five times each. The NGO's account with its SMS gateway (the company that passes its texts to the phone networks) was nearly out of credit.

Suhuyini Abdulai, the programme manager, was still on the phone when Lamisi Tahiru, the data officer, arrived wanting to delete Friday's list and upload it again. A colleague said the server must have been hacked and should be wiped.

Both ideas would destroy the only evidence of what happened. What should Suhuyini do first?

## What NIST says incident response is

The incident response guide from NIST (the US National Institute of Standards and Technology), **SP 800-61 Rev. 3**, came out in April 2025 and replaced Rev. 2 from 2012.

An **incident**, in the definition Rev. 3 borrows from US law, is an occurrence that actually or imminently jeopardises the confidentiality, integrity or availability of information or a system without lawful authority, or breaks a law or security policy. No attacker is needed. Texts telling strangers that a named person has a court hearing break confidentiality, whatever caused them.

Rev. 2 drew a circle of four phases (preparation; detection and analysis; containment, eradication and recovery; post-incident activity), but because recovery often takes weeks or months, Rev. 3 ties incident response to the six functions of the NIST Cybersecurity Framework (CSF) 2.0, which [Governance, policies and people](03-governance-policies-and-people.md) covers.

```mermaid
flowchart TB
    subgraph Response["Incident response"]
        DE["Detect"] --> RS["Respond"] --> RC["Recover"]
    end
    IM["Improvement: lessons from every stage"]
    subgraph Prep["Preparation, all the time"]
        GV["Govern"]
        ID["Identify"]
        PR["Protect"]
    end
    Response -.-> IM
    Prep -.-> IM
    IM -.-> Response
    IM -.-> Prep
```

Lessons feed back all the time, not only at the end. This lesson covers Detect and Respond, and [Logs, evidence, backups and getting back to normal](02-evidence-backups-and-recovery.md) takes over at Recover.

## Detection and triage

To **triage** a report is to check that an incident has really happened, then estimate how bad it is and how fast you must act.

Suhuyini's triage took ten minutes. The gateway's dashboard showed 1,146 texts sent that morning, and the paralegal sent her photos of the three wrong texts. That was enough to declare an incident: details of people's court cases had gone to the wrong people, and nobody knew how many. She named herself incident lead, as Rev. 3 suggests (one lead for each incident).

## Facts, assumptions and unknowns

The team's first page had three columns. A **fact** is something seen in a record, written with its source. An **assumption** is believed but not checked. An **unknown** is a question you can't answer yet.

| Facts (with source) | Assumptions | Unknowns |
|---|---|---|
| 1,146 texts sent this morning (gateway dashboard) | Lamisi uploaded Friday's list | How many texts named the wrong person |
| `hearings_march.csv` was uploaded on Friday evening from Lamisi's account (server log) | The paralegals' list was correct | Whether anyone outside has the full list |
| Three clients got a text naming someone else (their texts) | The server hasn't been broken into | Whether more texts are queued |
| The scheduler was updated on Thursday (server log) | The gateway sent each text once | Whether tomorrow's 05:00 run will repeat it |

Look at the second row. The log shows that Lamisi's account uploaded the file, not that Lamisi did, so until something backs up her word it stays an assumption.

## Competing hypotheses

A **hypothesis** is a possible explanation. The trap is taking the first one that fits and looking only for evidence that agrees. Instead, list every one that fits, with what would back it and what would rule it out.

| Hypothesis | Would back it | Would rule it out |
|---|---|---|
| H1. Friday's list was damaged, so names and numbers don't match | From some row on, the file no longer matches the paralegals' case register | Every row matches the case register |
| H2. Someone else used Lamisi's account to upload a doctored list | Upload from a device or address she doesn't use, or while she was elsewhere | Upload from the office desktop while someone saw her do it |
| H3. The gateway had a fault and resent texts | Repeated message IDs in its delivery report | Every text has its own ID and matches one line of the NGO's send log |
| H4. Thursday's scheduler update picked far too many clients | The scheduler log shows it picked every new row | The log shows it picked about 70 |

Two can be true at once: H1 could explain the wrong names and H4 the volume. H2, the one with an attacker, is the one people jump to, so it needs the same evidence as the others.

## Building a timeline

A **timeline** puts every event from every source in one order, which catches stories that can't be true. The team had four sources:

- the server log, in UTC (Coordinated Universal Time). Ghana keeps UTC all year with no summer time, so this is Ghana time;
- the gateway's dashboard, in West Africa Time (UTC+1, as in Nigeria), an hour ahead;
- the "last saved" time on the file in the office desktop Lamisi used, whose clock turned out to be 9 minutes fast when checked against a phone on Monday;
- the hotline's call log, which takes its time from the phone network.

A clock that runs ahead of or behind true time has **clock skew**. OWASP's Logging Cheat Sheet says to synchronise time across servers and devices, and where you can't, to measure the offset. Save this as `timeline.py` and run `uv run python3 timeline.py`:

```python
from datetime import datetime, timedelta, timezone

# Each source: its time zone, and how far its clock runs fast
CLOCKS = {
    "server": (timezone.utc, timedelta(0)),  # Ghana time is UTC
    "gateway": (timezone(timedelta(hours=1)), timedelta(0)),  # shows WAT
    "desktop": (timezone.utc, timedelta(minutes=9)),  # 9 minutes fast
    "hotline": (timezone.utc, timedelta(0)),  # phone network time
}

# (source, time as that source showed it, what happened)
EVENTS = [
    ("hotline", "2026-03-07T05:20", "call: a text with another client's name"),
    ("gateway", "2026-03-07T06:02", "first text delivered"),
    ("server", "2026-03-06T18:56", "hearing list uploaded"),
    ("desktop", "2026-03-06T19:01", "hearing list last saved"),
    ("server", "2026-03-07T05:00", "scheduler queues 1,146 texts"),
    ("gateway", "2026-03-07T06:41", "last text delivered"),
]


def to_utc(source, shown):
    zone, fast = CLOCKS[source]
    local = datetime.fromisoformat(shown).replace(tzinfo=zone)
    return (local - fast).astimezone(timezone.utc)


print("As shown:")
for source, shown, what in sorted(EVENTS, key=lambda e: e[1]):
    print(f"  {shown[5:]}  {source:8} {what}")

print("In UTC:")
for source, shown, what in sorted(EVENTS, key=lambda e: to_utc(e[0], e[1])):
    print(f"  {to_utc(source, shown):%m-%dT%H:%M}  {source:8} {what}")

# As shown:
#   03-06T18:56  server   hearing list uploaded
#   03-06T19:01  desktop  hearing list last saved
#   03-07T05:00  server   scheduler queues 1,146 texts
#   03-07T05:20  hotline  call: a text with another client's name
#   03-07T06:02  gateway  first text delivered
#   03-07T06:41  gateway  last text delivered
# In UTC:
#   03-06T18:52  desktop  hearing list last saved
#   03-06T18:56  server   hearing list uploaded
#   03-07T05:00  server   scheduler queues 1,146 texts
#   03-07T05:02  gateway  first text delivered
#   03-07T05:20  hotline  call: a text with another client's name
#   03-07T05:41  gateway  last text delivered
```

The first list has two impossible things: the file saved five minutes after it was uploaded, and a complaint 42 minutes before the first text was delivered. In UTC both make sense: saved, then uploaded four minutes later, and sending from 05:02 to 05:41.

So write every time with its zone (`05:20 UTC`), note how each clock was checked, and put any clash left over in the unknowns column.

## Severity and priority

**Severity** is how much harm a problem does or could do. **Priority** is how soon you act, which also weighs how fast the harm grows and what you can do about it.

| Problem | Severity | Priority |
|---|---|---|
| Texts naming the wrong person | High: a named person's court case, perhaps a family matter they have kept private | High: can't be undone, and the clients need to hear from someone they trust |
| Tomorrow's 05:00 run repeating it | High, the same harm again | First: under 24 hours away, and the NGO can stop it |
| Duplicate texts and the drained credit | Low: annoying and costly | Low: can wait until Monday |

## Containment that keeps the evidence

**Containment** means stopping an incident from spreading. Rev. 3 suggests deciding how long each measure should last: an emergency workaround for hours, a temporary one for up to two weeks, or a permanent fix.

Lamisi's idea would erase the damaged file that tests H1. Wiping the server would remove the scheduler log that tests H4 and the login records that test H2. The better move: cut the thing off so it can do no more harm, and leave it as it is.

Suhuyini:

1. Disabled the scheduler job (without deleting it), so tomorrow's run couldn't start.
2. Asked the gateway's support desk to hold any queued texts on the account.
3. Before anyone edited anything, copied the uploaded file, the logs and a database export to a USB drive, and downloaded the gateway's delivery report. [Lesson 02](02-evidence-backups-and-recovery.md) shows how to hash copies so you can later prove they weren't changed.
4. Once the login records were saved, had Lamisi change her password and sign out of every session, since H2 was still open.
5. Kept an action log: each step, who did it and when, in UTC. Rev. 3 asks for this record and for it to be protected, since it holds sensitive details too.

Steps 1 and 2 were emergency measures. Rev. 3 notes that every response decision has trade-offs, such as getting back to normal quickly against investigating fully. Clients with Monday hearings still needed reminding, so Suhuyini kept the scheduler paused and the paralegals phoned them instead.

## Who decides, and who is told

One person runs the response. At Nyankpala that was Suhuyini, who also spoke to the gateway, so it heard one story. Lamisi and the part-time developer did the technical work. The director decided who outside the NGO would be told.

The quick way to warn the clients was another text. But the NGO could no longer trust which number belonged to whom, so a text about a privacy breach might reach the wrong person too. The director asked the paralegals to tell the affected clients in person, from a list checked against the case register.

## When to call outside help

Ghana's **Cyber Security Authority** (CSA) runs **CERT-GH**, the national computer emergency response team for the private sector as well as government. The CSA's [Report an incident](https://www.csa.gov.gh/report) page (checked 29 December 2026) has a form that goes to CERT-GH for triage and investigation, and lists the short code 292 for calls or texts, plus email, WhatsApp and the CSA GHANA app.

Act 843's section 31 says the NGO must tell the Data Protection Commission and the people affected as soon as reasonably practicable, and the director did. The Act is explained in [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md), and [Privacy, cyber law and ethics](04-privacy-cyber-law-and-ethics.md) goes further.

## What the evidence showed

By Monday the evidence had settled it. A paralegal had sorted the spreadsheet by the name column alone, so from row 214 on, names and numbers no longer matched (H1). Thursday's update read the new dates in the wrong format, so every new row looked overdue, and it queued one text for every reminder it thought was missed, so some people got five (H4). The upload came from the office desktop while a colleague sat beside her (H2 ruled out), and every text had its own ID matching the send log (H3 ruled out).

## In the course

Incident response wasn't lectured. In Lecture 16 the lecturer said security operations and incident response were part of the course but not lectured, and were for us to learn from the course material (71:18); earlier he named them as the subject of ProSit 3's third trigger (12:12 to 12:58). Lecture 13 mentioned business continuity as part of incident response in passing (53:37).

We practised it in the war rooms instead. In Lecture 10 the lecturer showed last year's mid-semester exercise (identification and containment, eradication and a post-incident report, filled into templates) and said ours would be group work plus individual questioning (part 2, 02:26 to 04:31). The practice midsem asked teams for a timeline, observations kept apart from hypotheses and open questions, and why a successful login isn't proof of authorised use. The mock final pack set out a three-hour war room with roles such as incident commander and a two-minute individual briefing. The real midsem and final were war rooms of the same kind.

At ProSit 1's presentations, on a confusing Monday-morning incident, the lecturer asked one group for its strongest and weakest hypothesis, each with evidence (19:09 to 20:18), and another group what controls it had for things not yet known (49:45 to 50:30). ProSit 3 ran in three triggers: records that disagreed about whether an order had passed a quality check, an unexpected network connection, then evidence and recovery, which [lesson 02](02-evidence-backups-and-recovery.md) picks up.

## Revision

**Key points**

- NIST SP 800-61 Rev. 3 (April 2025) ties incident response to CSF 2.0: Govern, Identify and Protect prepare; Detect, Respond and Recover respond. It replaced Rev. 2's four-phase circle.
- An incident doesn't need an attacker. Triage first: is it one, how bad, how urgent.
- Keep facts (with sources), assumptions and unknowns apart. A login shows which account was used, not who used it.
- Write each hypothesis with the evidence that would back it and rule it out, and put every time in one zone after correcting each clock's skew.
- Priority adds urgency to severity. Contain by cutting things off and pausing them (don't wipe), and copy the evidence before anyone edits anything.

**Definitions**

- **Incident**: an occurrence that puts at risk the confidentiality, integrity or availability of information or a system without lawful authority, or breaks a law or security policy (NIST).
- **Hypothesis**: a possible explanation, written with the evidence that would back it and rule it out.
- **Clock skew**: how far a device's clock is ahead of or behind true time.
- **Severity**: how much harm a problem does or could do.
- **Priority**: how soon to act, given severity and how fast the harm grows.
- **Containment**: stopping an incident from spreading, while keeping the evidence.

**Practice questions**

1. A workers' canteen in Diare sells prepaid meal cards that staff top up by text. On Tuesday the owner finds 40 cards showing a zero balance, though their holders say they had credit. Sort into facts, assumptions and unknowns: (a) 40 cards show zero (canteen dashboard); (b) a hacker emptied them; (c) the balances were reset from the cashier's login (system log); (d) whether other cards are affected; (e) the cashier reset them.

    ??? note "Answer"
        Facts: (a) and (c), each with its source. Assumptions: (b) and (e); the log shows the cashier's login was used, not who used it. Unknown: (d).

2. The canteen's server logs in UTC, its payment provider's report shows West Africa Time (UTC+1), and the cashier's phone, used to approve top-ups, is 6 minutes slow. The provider shows a payment at 14:10, the server a top-up at 13:12, the phone an approval at 13:00. Put them in order in Ghana time.

    ??? note "Answer"
        14:10 WAT is 13:10 UTC. A slow clock shows an earlier time than the true one, so the phone's 13:00 is really 13:06. Order: approval 13:06, payment 13:10, top-up 13:12. Uncorrected, the approval and payment would look 70 minutes apart instead of 4.

3. The owner wants to reset the server to factory settings tonight, and the cashier wants to text every card holder that their data may have leaked. What would you advise, and who else might the owner contact?

    ??? note "Answer"
        Don't reset it: that destroys the logs. Copy the logs and the payment report, then disable the cashier's login, end its sessions and pause text top-ups. Hold the mass text until you know whose data, if any, was exposed. If someone may have got in, report it to CERT-GH (the CSA's report page or 292). If card holders' personal data reached someone without authority, Act 843's section 31 says the owner must tell the Data Protection Commission and the people affected as soon as reasonably practicable.

## Further reading

- NIST, [SP 800-61 Rev. 3: Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (2025). Section 2 has both life-cycle diagrams; Table 3 has the Detect, Respond and Recover recommendations.
- NIST, [Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework)
- OWASP [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), on what to log and keeping clocks in step
- Ghana's Cyber Security Authority, [Report an incident](https://www.csa.gov.gh/report) and [CERT-GH](https://www.csa.gov.gh/cert-gh.php)
