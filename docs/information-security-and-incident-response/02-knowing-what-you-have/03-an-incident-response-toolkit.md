---
title: "An incident response toolkit: what to have ready, and what it costs"
course: information-security-and-incident-response
topic: knowing-what-you-have
order: 3
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - ProSit 02 brief, part 2, p2 (a list of tools per PICERL phase drawn from the textbook, for a mostly Windows office, noting what each does, whether it is open source, its licence and cost, with an estimate for the firm; nothing to be installed); checking only, not quoted, structure not followed
  - ProSit 03 brief, pp10 to 11, the recommended commands and tools table (Autopsy, FTK Imager and KAPE from ProSit 02, Sysinternals downloads; download extras once and share them by USB or a shared folder); seen, not followed
  - ProSit 06 brief, item 1, and lab guide V4 (cost memo with current prices and terms checked with a date, counting the server, staff hours and licence terms, not just the licence price); fictional quote and scenario not used
  - Deepanshu Khanna, Digital Forensics and Incident Response (BPB), cited only as set reading; title checked against the ISBN on bpbonline.com search; product page returned 429, so left unlinked and no year given; not opened
  - NIST SP 800-61 Rev. 3 (April 2025), nvlpubs PDF (supersedes Rev. 2 of August 2012; scope section says how-to details change too often for one static publication; RS.AN-07 N1 most malware incidents will not result in prosecution, formal chain of custody not performed for every incident, but collected data is still evidence; R1 weigh the cost of keeping the data and the hardware and software needed to access it in the future)
  - NIST SP 800-61 Rev. 2 (August 2012, superseded), nvlpubs PDF, section 3.1.1 (several separate and different communication mechanisms; contact lists with primary and backup contacts and how to verify identity; a reporting route that allows anonymous reports; secure evidence storage; blank media; trusted programs on removable media; clean OS and application images; baselines and hashes of critical files; jump kit ready at all times, holds many of the same items, avoid borrowing from it; evidence accessories incl. bags and tags, chain-of-custody forms, cameras; two computing devices per handler, the investigative one scrubbed and reinstalled after each incident)
  - Kral, Incident Handler's Handbook, SANS white paper 33901 (page dated 21 February 2012), PDF via the direct-download form of the page's own download link (Preparation, tools in a jump bag grabbed quickly; jump bag list incl. a handler's journal for who, what, where, why and how, contact list of team members, USB drives, bootable USB with up-to-date anti-malware, laptop with forensic software, tool kits, hard duplicators with write-block; containment, take a forensic image before wiping and reimaging)
  - exterro.com FTK Imager page (imaging and preview completely for free; disk images, hash verification, RAM capture)
  - wireshark.org FAQ (GNU General Public License version 2; free software, no licence fee)
  - github.com/volatilityfoundation/volatility3 (memory forensics framework; Volatility Software License, a custom licence, v1.0)
  - learn.microsoft.com Sigcheck page (file version, timestamp and digital signature details, optional VirusTotal check)
  - learn.microsoft.com Sysinternals licence terms (any number of copies on your devices; may not publish for others to copy, rent, lease, lend or transfer; as is, support may not be given; saved files may hold usernames, passwords and paths)
  - magnetforensics.com Magnet Axiom page (no price; form for sales to contact you; free trial)
  - kroll.com KAPE page refused automated requests (403), so KAPE's terms are unchecked and not described
  - Cyber 08-01 and 08-02, Infosec 01-02 and 01-03 (linked, not repeated)
---


# An incident response toolkit: what to have ready, and what it costs

## What it is

An incident response toolkit is what a team needs in the first hour of an incident, gathered before that hour comes. Nobody should have to search, download or borrow anything while a machine is still talking to an attacker.

NIST's incident response guide, SP 800-61, changed shape in Rev. 3 (April 2025). It says how-to details change too often for one fixed document. The older Rev. 2 (August 2012, now superseded) still has the fullest list of what to keep ready, in section 3.1.1. Patrick Kral's SANS *Incident Handler's Handbook* has a shorter packing list. [Handling an incident](../../cyber-security-essentials/08-incident-response-and-governance/01-handling-an-incident.md) covers the phases themselves.

### People, and more than one way to reach them

The first tool is a contact list. Rev. 2 asks for a primary and a backup contact for each person and outside team, and a way to check that a caller is who they say. Your [team's mandate](../01-managing-security/02-building-a-security-team.md) says who is on it; your [plan](../01-managing-security/03-plans-playbooks-and-severity.md) says whom you must tell outside.

Rev. 2 also asks for several separate channels, in case one fails. If the attacker is reading company email, a printed phone tree still works. At least one way to report a problem should let staff stay anonymous.

### The jump bag

A jump bag (Rev. 2 says "jump kit") is a packed case a responder can grab and go. Kral's list includes a journal for the who, what, where, why and how; USB drives; a laptop with forensic software; tool kits for opening machines and wiring network cables; and a disk duplicator with a write-blocker, a device that reads a disk without changing a byte of it. Rev. 2's wider list adds evidence bags and tags, chain-of-custody forms and a camera, and says a kit holds many of the same items. It says to avoid borrowing from the kit.

Rev. 2 also gives each responder a second laptop for risky work, wiped after every incident.

### Clean media

A compromised machine's own programs can't be trusted. Kral packs a bootable USB drive with up-to-date anti-malware tools. Rev. 2 asks for trusted copies of the programs you'll use to gather evidence, blank media for copies, and clean images of the operating system and applications for rebuilding. Rev. 2 also lists hashes (short fingerprints that change if a file changes) of critical files, to speed up checking. Hash the tools on your USB drive too, to show later they weren't changed.

### Evidence and imaging tools

Kral says to take a forensic image (an exact, bit-for-bit copy of a disk) before you wipe and reinstall anything. Rev. 3 notes that most malware incidents won't lead to prosecution, so formal chain-of-custody handling isn't done for every incident, but what you collect is still evidence. [Evidence, backups and recovery](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md) teaches the order of volatility, hashing and chain of custody. Khanna's textbook (below) covers forensics in depth.

### What "free" costs

Much good software here has no licence fee.

| Tool | What it does | Licence and price |
|---|---|---|
| FTK Imager (Exterro) | Disk images, hash checks, memory capture | Exterro says imaging and preview are "completely for free" |
| Volatility 3 | Reads evidence from a copy of a machine's memory (RAM) | Source on GitHub under its own Volatility Software License |
| Wireshark | Captures and reads network traffic | Open source (GPL v2) |
| Sysinternals (Microsoft) | Windows utilities such as Sigcheck, which shows a file's version and digital signature | Free, under Microsoft's own licence terms |
| Magnet Axiom | Commercial forensic suite | No price shown; a form for sales to contact you, and a free trial |

"Free" still has terms. Sysinternals lets you install any number of copies on your own devices, but not lend them or publish them for others to copy. It comes "as is", and Microsoft warns that saved files can hold usernames and passwords, so store and share the output as carefully as the evidence itself.

Often the bigger cost is people's time. Someone must learn each tool, update it, repack the bag and practise in a [drill](../03-testing-the-plan/02-tabletop-and-functional-drills.md). A tool that needs a server, such as [Wazuh](../05-detection/04-host-monitoring-with-wazuh.md), adds the machine and the hours to run it. Rev. 3 adds the cost of keeping evidence, and the hardware and software to read it in the future.

### Recovering

Rebuilding needs those clean images, tested backups and a current list of what you own, which [Assets and vulnerabilities](01-assets-and-vulnerabilities.md) builds, and [baselines](02-baselines-and-logging.md) to check a rebuilt machine against.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital, with a mostly Windows office. One brief asked them to list, without installing anything, the tools from the textbook they could use in each phase of incident response, with each one's licence and cost for the firm. A later brief advised downloading extras once and sharing them by USB. Near the end, students were asked to write a one-page memo comparing a paid scanner with a monitoring tool that has no licence fee, including what it takes to run each, not just the price. The textbook's forensics chapters were set as reading; no lab guide has students image a disk.

## Further reading

- NIST, [SP 800-61 Rev. 2](https://csrc.nist.gov/pubs/sp/800/61/r2/final) (August 2012, superseded), section 3.1.1 for the full list of what to keep ready, and [SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) (April 2025) for current guidance
- Patrick Kral, [Incident Handler's Handbook](https://www.sans.org/white-papers/33901/) (SANS), with the jump bag list under Preparation
- Deepanshu Khanna, *Digital Forensics and Incident Response* (BPB), the course's textbook, for forensics in depth
