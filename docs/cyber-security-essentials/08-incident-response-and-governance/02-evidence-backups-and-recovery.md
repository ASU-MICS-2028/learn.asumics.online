---
title: "Logs, evidence, backups and getting back to normal"
course: cyber-security-essentials
topic: incident-response-and-governance
order: 2
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 1 Friday.md (CL3; 82:37 to 85:38 accountability, every action traced back to a user through system logs; 85:49 a student asks whether that is a privacy concern; the lecturer's own example not reused)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 4.md (56:40 to 57:14 regular backups as the technical control for ransomware and other availability threats; 58:40 to 58:48 disaster recovery plans and monitoring among operational controls)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (52:54 to 53:38 mitigation through an incident response plan, a disaster recovery plan and a business continuity plan)
  - School/Cyber Security Essentials/lectures/L05 Risk Management deck, slide 73 (mitigation's three plans, IRP, DRP and BCP; checking only)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (67:38 to 67:54 a presenting group says wiping every machine loses the evidence, isolate instead)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 2.md (23:34 to 24:12 which authentication, authorisation, privilege, administrative and remote-access events should be logged, to build accountability)
  - School/Cyber Security Essentials/lectures/ProSit 3 Trigger 3, Evidence and Recovery (problem only; no names, IDs, times or numbers reused)
  - NIST SP 800-92 (September 2006; retention vs preservation, clocks synced to a common source, NTP, original logs kept unaltered for evidence); SP 800-92 Rev. 1 is still an initial public draft (11 October 2023), checked 29 December 2026
  - ASD's ACSC with CISA and partners, Best practices for event logging and threat detection (21 August 2024; four key factors; UTC and ISO 8601; default retention often insufficient, up to 18 months to discover an incident, 70 to 200 days dwell; protect logs from unauthorised modification and deletion; store in a separate or segmented network)
  - RFC 3227 (BCP 55, February 2002; order of volatility; don't shut down before collecting; note clock vs UTC; bit-level copy, analyse a copy of the evidence copy; checksums; chain of custody items)
  - NIST SP 800-61 Rev. 3 (April 2025; RS.AN-07, PR.DS-11, RC.RP-02 recovery actions selected, scoped and prioritised, RC.RP-03, RC.RP-05, RC.RP-06 after-action report, ID.IM-03 lessons-learned meetings)
  - NIST SP 800-34 Rev. 1 (RTO, RPO and MTD definitions)
  - CISA, Data Backup Options (2012; the 3-2-1 rule); CISA #StopRansomware Guide (September 2023; offline encrypted backups, test restores, variants that delete accessible backups, object lock, immutable storage with caution)
  - evidence.py run with uv run python3 on 29 December 2026 (output in the lesson)
---


# Logs, evidence, backups and getting back to normal

## What you'll learn

What to log, how to collect evidence that still means something later, how to build backups that survive a mistake, and how to get back to normal and learn from it.

## Before you start

[Handling an incident](01-handling-an-incident.md) covers the timeline and containment; this lesson picks up from there. Cloud Computing's [The nines](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md) defines RTO and RPO, and [Hashes, MACs and digital signatures](../05-cryptography/04-hashes-macs-and-signatures.md) explains SHA-256.

## The Friday the drawings were gone

Salamatu Dokurugu runs a four-person architects' office in Pishigu. Its drawings live on a NAS (network-attached storage: a box of disks that shares folders over the office network). In November 2026 the main job was six staff bungalows for a health directorate, due in a week.

The office had two things it called backups. Mumuni Zakaria, the junior architect, kept a two-way synced copy of the Projects folder on his laptop for site visits. And every night at 23:30 the NAS copied the Projects folder to a USB disk plugged into its back.

On Thursday 19 November, just after 17:00, Mumuni's laptop ran low on space. He deleted his local Projects folder, thinking that would only free up room on the laptop, then emptied the bin. The sync app sent every deletion to the NAS. At 23:30 the nightly job made the USB disk match the share, and deleted the same files there.

At 07:50 on Friday Salamatu found the share nearly empty. Her newest full copy, on a portable disk at home, was from the Thursday before: a week of drawings was gone.

Had someone done it on purpose? And what could she get back, and how fast?

## Logs: the office's memory

A **log** is a record a system writes about what happened on it. The NAS kept one. It showed 3,412 deletions from Mumuni's account, from his laptop's address, between 17:05 and 17:09, then the 23:30 job deleting the same number. No failed sign-ins, no unknown addresses. That pointed to an accident, as Mumuni confirmed when asked. But the NAS kept only seven days of logs: noticed a week later, the deletions would have gone from the log too.

### What to log, and for how long

NIST's log management guide, SP 800-92, from 2006, is still the final version (Rev. 1 has been a draft since October 2023). It says to require the events that matter most. For a small office: sign-ins (failed ones too), admin and permission changes, deletions in the folders that matter, remote access, and backup results, each saying who did what, to what, from where, when, and whether it worked.

The 2024 event-logging guide from Australia's cyber centre (ASD's ACSC), published with CISA and others, says default retention is often too short: in some cases an incident takes up to 18 months to discover, and some malware sits on a network for 70 to 200 days before doing visible harm. Text logs from a four-person office take little space, so Salamatu now keeps 90 days on the NAS and 18 months in the cloud copy below.

SP 800-92 separates **retention**, keeping logs as routine, from **preservation**, keeping logs you'd normally throw away because they now matter to an incident. Her first job on Friday was preservation: export the log before the seven days ran out.

Mumuni's laptop clock turned out to be seven minutes slow. SP 800-92 says to keep every device's clock in step with **NTP** (Network Time Protocol), and the ACSC guide prefers times in UTC, written in ISO 8601 order, year first (`2026-11-19T17:05:12Z`); [Handling an incident](01-handling-an-incident.md) shows how to line up clocks that disagree.

### Keep the log out of reach

The ACSC guide says to protect logs from unauthorised change and deletion, limit who can read them, and store them on a separate or segmented part of the network. Cloud Computing's [Sensitive data](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md#audit-logs-who-did-what-when) lesson shows a hash chain that makes edits to old lines visible. Logs about staff are personal data too; [Privacy, cyber law and ethics](04-privacy-cyber-law-and-ethics.md) covers how far monitoring should go.

## Evidence: collect first, look later

Salamatu's instinct was to copy everything back from her home disk, which would have overwritten the state of the NAS that showed what had happened. Until you know a mistake was a mistake, treat what you find as **evidence**: data you may later need to show a client, an insurer or the police. NIST's incident response guide, SP 800-61 Rev. 3 (April 2025), says formal evidence handling may not be done for every incident, but collected data is still evidence.

### Order of volatility

RFC 3227, the internet community's guide to collecting evidence, says to go from what disappears fastest to what lasts: memory and network state first, then temporary files, disk, logs held elsewhere, and archives last. Memory goes when a machine is switched off, so the RFC says not to shut down until you've collected what you need. She took Mumuni's laptop, still on, off the Wi-Fi so it couldn't send anything more, photographed the sync app's activity screen and exported its log. Next came the NAS log, at risk from the seven-day limit. The disks came last.

These were the office's own machines. Collecting from devices you don't own, or opening someone's private files, needs permission; [Permission first](../06-network-security/01-networks-and-reconnaissance.md#permission-first) explains Ghana's law.

### Hash the copy, work on another copy

A **hash** is a short fingerprint of a file: change one byte and it changes completely. Hash each file as you collect it and write the hash down, so anyone can later check they have what you took. RFC 3227 adds: don't analyse the evidence copy, because analysis changes it (even opening a file can update its access time). Make a second copy for that. This script does all three steps on an invented NAS log:

```python
import hashlib
import shutil
import tempfile
from pathlib import Path

# An invented NAS audit log (times in UTC, ISO 8601)
work = Path(tempfile.mkdtemp())
original = work / "nas_audit.log"
original.write_text(
    "2026-11-19T17:05:12Z user=mzakaria ip=10.8.1.23 action=delete path=/Projects/P-114/A-101.dwg\n"
    "2026-11-19T17:05:12Z user=mzakaria ip=10.8.1.23 action=delete path=/Projects/P-114/A-102.dwg\n"
    "2026-11-19T23:30:03Z user=system action=mirror_job result=ok copied=0 deleted=3412\n"
)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


# 1. Hash the original as soon as you collect it
first = sha256(original)

# 2. The evidence copy goes somewhere nobody works on it
evidence = work / "evidence" / "nas_audit.log"
evidence.parent.mkdir()
shutil.copy2(original, evidence)

# 3. Analysis happens on a second copy, never the evidence copy
working = work / "working_copy.log"
shutil.copy2(evidence, working)
with open(working, "a") as f:
    f.write("# note: two deletes shown, 3,410 more in the full log\n")

print("original:     ", first[:16])
print("evidence copy:", sha256(evidence)[:16], sha256(evidence) == first)
print("working copy: ", sha256(working)[:16], sha256(working) == first)

# original:      3d79a4e7137cb48b
# evidence copy: 3d79a4e7137cb48b True
# working copy:  8a8f0b22288d6878 False
```

Save it as `evidence.py` and run `uv run python3 evidence.py` (output from our run, 29 December 2026; we print 16 of the 64 characters, but you'd record all of them). The working copy, with one note added, no longer matches. On the command line, `shasum -a 256 file` or PowerShell's `Get-FileHash file` does the same.

### Chain of custody

A **chain of custody** is the written history of a piece of evidence. RFC 3227 lists what to note: where, when and by whom it was found and collected; who handled or examined it; who held it, when and how it was stored; and each handover. Salamatu's was a notebook page:

| When (UTC) | What | SHA-256 (first 16) | Who | Where it went |
|---|---|---|---|---|
| 2026-11-20T08:20Z | NAS audit log exported | 3d79a4e7137cb48b | S. Dokurugu | USB stick in a sealed envelope, office safe |

It took ten minutes, and it meant she could show the client the log hadn't been changed since she exported it.

## Backups that survive the mistake

Neither "backup" was one. A **sync** keeps two places the same, so a deletion in one becomes a deletion in both. A **mirror**, like the nightly job, is a one-way sync with the same problem a few hours later. Both cover a dead disk, not a wrong action, as Cloud Computing says of replicas. A **backup** is a separate copy you can go back to as it was at an earlier time.

```mermaid
flowchart LR
    L["Mumuni's laptop<br/>folder deleted 17:05"] -- "two-way sync<br/>sends 3,412 deletions" --> N["NAS Projects share"]
    N -- "23:30 mirror job<br/>copies the deletions" --> U["USB disk on the NAS"]
    H["Portable disk at home<br/>copied the Thursday before"]
```

### 3-2-1, and one copy nobody can touch

CISA's guide to backup options gives the **3-2-1 rule**: keep 3 copies of any important file (the original and 2 backups), on 2 different types of media, with 1 copy offsite. Because ransomware hunts for backups to delete or encrypt, many teams add that at least one copy should be **offline** (unplugged) or **immutable** (nobody, not even an administrator, can change or delete it before a set date). CISA's #StopRansomware Guide (2023) asks for offline, encrypted backups and suggests object lock, a cloud setting that blocks deletion for a set period. It warns that immutable storage doesn't meet every regulation.

Salamatu's new setup:

| Copy | Where | How often | What it covers |
|---|---|---|---|
| Live | NAS Projects share | always | nothing on its own |
| Snapshots | read-only versions on the NAS, kept 14 days, removable only by the admin account | hourly | a wrong deletion or edit |
| Cloud | versioned backup with object lock for 30 days, plus the logs | nightly | the NAS dying, fire, theft, a stolen password |
| Offline | two USB disks swapped each Friday, one always unplugged at her house | weekly | everything above failing at once |

Snapshots sit on the same box as the live data, so they don't count towards 3-2-1; they make the commonest accident quick to undo.

### RPO and RTO, the real ones

[The nines](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md) defines RPO and RTO. NIST's contingency planning guide, SP 800-34 Rev. 1, adds that the RTO has to fit inside the **maximum tolerable downtime**, the longest the business process itself can stop.

Salamatu had believed her RPO was a day, because the mirror ran nightly. It was really a week: the age of the one copy no sync could reach. Now a deletion costs at most an hour of work, and losing the NAS at most a day. She set a six-hour RTO.

### Test the restore, not the job

The mirror job wrote `result=ok` on the night it wiped the disk: a job's "OK" only tells you it ran. SP 800-61 Rev. 3 says backups should be tested, and checked for corruption or compromise before you restore from them. Salamatu's schedule:

- Monthly, restore a random project folder from the cloud copy into a scratch folder, check the hashes against the live share, open three drawings, and log the result.
- Quarterly, restore a whole project from an offline disk onto a spare laptop and time it against the RTO.

## Getting back to normal

SP 800-61 Rev. 3 asks you to choose and order the recovery actions, check restored systems before putting them back into use, and declare recovery over against criteria you set.

Salamatu restored the home disk's copy into a new folder, not over the share, so the NAS kept its evidence. Three sheets came back from emails to the structural engineer; about four days of drawing had to be redone.

Before the share went back into use she checked the file count, opened ten random drawings, removed the sync app and saw the first hourly snapshot run. As the owner, she signed it off and told the client the bungalows would be four days late. While the share was rebuilt, the office worked on two smaller jobs from printed sets: business continuity, which [Denial of service](../06-network-security/03-denial-of-service.md) covers; [Treating risk](../03-threat-modelling-and-risk/04-treating-risk.md) sets it beside incident response and disaster recovery plans.

## The lessons-learned review

Two weeks later the four of them met for an hour. SP 800-61 Rev. 3 suggests a lessons-learned meeting as recovery ends, hearing from everyone involved, and an after-action report.

The review looked at the setup, not at Mumuni, who had done something the tools made easy ([Governance, policies, frameworks and people](03-governance-policies-and-people.md#people-awareness-training-and-education) explains why blame stops reporting). They wrote down:

- what went well: the NAS log existed, nobody restored over the evidence, the engineer had copies;
- what went badly: two syncs called backups, a seven-day log limit, an unchecked clock, no restore ever tried;
- each change with a name and a date, down to the first restore test on Monday 7 December.

## In the course

None of this was lectured; it reached us through the ProSits and exam practice, with a few pieces in lectures. The first week's Friday lecture defined accountability as tracing every action on a system back to a user through its logs (82:37 to 85:38), and a student asked whether that much logging is a privacy concern (85:49). Lecture 4 named regular backups as the technical control for ransomware and other threats to availability (56:40 to 57:14), with disaster recovery plans among the operational controls (58:40 to 58:48). Lecture 7 covered mitigation through incident response, disaster recovery and business continuity plans (52:54 to 53:38), from slide 73 of the risk management deck.

In ProSit 1's presentations, one group warned that wiping every infected machine would lose the evidence, and said to isolate them instead (67:38 to 67:54). In ProSit 2's feedback, a group was asked which authentication, authorisation, privilege, administrative and remote-access events should be logged, as the way to build accountability (23:34 to 24:12).

ProSit 3's third trigger set this lesson as a problem: a fictional company lined up records from three systems and had to decide what to preserve before any restart, whether a backup whose last restore test was months old could be trusted, what could run on a manual fallback, who should approve the return to normal, and what to tell a customer without claiming more than the evidence showed. The midsem and final war rooms also asked for recovery steps.

## Revision

**Key points**

- Log sign-ins, admin changes, deletions that matter, remote access and backup results. Keep logs longer than the default, off the machine they describe.
- Collect evidence before fixing, most volatile first; hash each copy, analyse a second copy, keep a chain of custody.
- A sync or mirror copies mistakes. Use 3-2-1 with one offline or immutable copy; your real RPO is the age of the newest copy a mistake can't reach.
- Test restores on a schedule, restore beside the live data, and hold a blame-free review with owners and dates.

**Definitions**

- **Log preservation**: keeping logs you'd normally discard because they matter to an incident.
- **Order of volatility**: the order to collect evidence, from what vanishes fastest (memory) to what lasts (archives).
- **Chain of custody**: the written record of who found, held, handled and passed on a piece of evidence, and when.
- **3-2-1 rule**: three copies, on two types of media, one offsite.
- **Immutable backup**: a copy nobody can change or delete before a set date.

**Practice questions**

1. A tie-and-dye workshop in Kubori keeps its orders and pattern files in a cloud folder that syncs to the owner's laptop and the office PC. The owner says that's three copies, so the records are safe. What would you tell her, and what would you add?

    ??? note "Answer"
        It's three copies of one thing: a deletion or ransomware in one place spreads to all three. Add snapshots or version history for quick undo, an immutable copy (for example with object lock), and an offline disk kept away from the office, then restore something from each to prove it works.

2. The Kubori workshop's office PC starts behaving oddly, and the owner wants to restart it and run a virus scan at once. What should be collected first, and how would you show later that the copies weren't changed?

    ??? note "Answer"
        Take it off the network but leave it on. Collect the most volatile first: running programs and connections (a photo of the screen, or a memory capture), then its logs, logs held elsewhere such as the router's, then the disk. Hash each copy as it's taken, note the hash, time and who took it, lock the evidence copy away and read a second copy.

3. The workshop's PC copies its folder to a USB disk at 22:00 every night, deleting from the disk whatever was deleted on the PC. On the first of each month the owner also copies everything to a disk she keeps at home. On 18 March, at 15:00, a design folder is deleted by mistake; nobody notices until the next morning. The owner says her RPO is one day. What is it really, and how would you bring it down?

    ??? note "Answer"
        The 22:00 job copied the deletion, so the newest copy that still holds the folder is the home disk from 1 March: up to 17 days of work on it is lost, and in the worst case almost a month. A mirror never counts towards your RPO. Keep dated versions instead (snapshots, or a backup that keeps each night's copy for a few weeks), with at least one copy immutable or offline; then the real RPO is the gap between versions, at most a day (here, the 17 hours since the 22:00 copy on 17 March).

## Further reading

- NIST SP 800-92, [Guide to Computer Security Log Management](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-92.pdf) (2006), and the draft [SP 800-92 Rev. 1](https://csrc.nist.gov/pubs/sp/800/92/r1/ipd) (2023)
- ASD's ACSC, CISA and partners, [Best practices for event logging and threat detection](https://www.cisa.gov/resources-tools/resources/best-practices-event-logging-and-threat-detection) (2024)
- [RFC 3227: Guidelines for Evidence Collection and Archiving](https://www.rfc-editor.org/rfc/rfc3227), short and readable
- NIST SP 800-61 Rev. 3, [Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (2025)
- CISA, [Data Backup Options](https://www.cisa.gov/sites/default/files/publications/data_backup_options.pdf) and the [#StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide)
- NIST SP 800-34 Rev. 1, [Contingency Planning Guide for Federal Information Systems](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final)
