---
title: "Asset inventories and vulnerability registers: CVE, CVSS, KEV and what to fix first"
course: information-security-and-incident-response
topic: knowing-what-you-have
order: 1
video: {type: presenter, youtube: null}
sources:
  - "ProSit 03 brief, p1 (texts list CIS Controls v8 Controls 1, 2, 4, 7 and 8) and p4, part 1 tasks P1 (design an asset inventory form that suits servers, laptops, phones and apps, fill it in for the team's own machines, use at least three template sources) and P2 (list installed software, patches, accounts, services and open ports with built-in commands, record weaknesses in a vulnerability register, check the CVE, CVSS v4.0 score and CISA KEV status, name information sources); Appendix A (p9) template fields seen but not followed; p11 reference list (NVD, KEV, FIRST CVSS v4.0 calculator); no wording, table or scenario detail reused"
  - "ProSit 06 lab guide, P3 (extend the team's own ProSit 03 inventory with a new device, CSF ID.AM and CIS Controls 1 and 2) and I1 (vendor bulletins since the device's patch level, which are in KEV, an open vulnerabilities sheet); device model, IDs and fields not reused"
  - "Week 6 deck on cyber threat intelligence, project topics slide (vulnerability prioritisation, CVSS vs EPSS vs KEV under a fixed patching budget on a small firm's inventory)"
  - "infosec-outline.md row 02-01, cross-course map (risk scoring and register in Cyber 03-03 and 03-04, link only), rulings 1, 3 and 7; infosec-taught.md B, C1, C2"
  - "cisecurity.org pages for Control 1 (Inventory and Control of Enterprise Assets), Control 2 (Inventory and Control of Software Assets) and Control 7 (Continuous Vulnerability Management), overview text only, v8.1 (read 30 Dec 2026); safeguard detail not checked (in the gated PDF)"
  - "NIST CSWP 29, The NIST Cybersecurity Framework 2.0 (ID.AM category; ID.RA-01 wording quoted)"
  - "FIRST CVSS v4.0 specification document (version history, v1.0 dated 1 November 2023; four metric groups; nomenclature CVSS-B, -BT, -BE, -BTE, NVD typically gives CVSS-B; score must be published with its vector; Exploit Maturity values, Not Defined equals Attacked; Privileges Required guidance on unchanged default credentials; Adjacent attack vector) and the v4.0 FAQ (CVSS-B scores are not risk and should not be used alone for patch prioritisation)"
  - "FIRSTdotorg/cvss-v4-calculator on GitHub (cvss_score.js and lookup tables run under node on 30 Dec 2026; base 8.6, E:A 8.6, E:U 6.1, E:A with MPR:N 9.3, E:A with MAV:A and MPR:N 8.7); cross-checked with the cvss Python package 3.6, same results"
  - "NVD API 2.0, CVE-2025-9377 (published 2025-08-29, TP-Link CVSS v4.0 8.6 High with vector, NVD CVSS 3.1 7.2, TL-WR841N/ND(MS) V9 and Archer C7(EU) V2 before 241108, end of life) and CVE-2025-1009 (published 2025-02-04, NVD CVSS 3.1 9.8, use-after-free in XSLT, fixed in Firefox 135); NVD source API (f23511db is TP-Link); nvd.nist.gov web pages returned 403 to a plain request, not worked around"
  - "Mozilla advisory MFSA 2025-07 (announced 4 February 2025, CVE-2025-1009 impact high, fixed in Firefox 135)"
  - "TP-Link FAQ 4308, Software and firmware support on end of service products (last updated 9 November 2024; affected products past end of service; firmware 241108 links for TL-WR841N(MS) V9; recommends newer hardware and avoiding remote management)"
  - "CISA KEV page and criteria (three criteria; scanning and proof of concept do not count as active exploitation; points to SSVC; CVE-2025-9377 entry says users should discontinue product use) and the KEV JSON feed (catalogue 2026.12.29, 1,874 entries; CVE-2025-9377 added 2025-09-03; CVE-2025-1009 absent)"
  - "FIRST EPSS page and FAQ (probability of exploitation activity in the next 30 days, daily, free; follow KEV when KEV and EPSS disagree; never multiply EPSS by CVSS; no universal threshold) and the EPSS API (scores dated 2026-12-29, CVE-2025-9377 scored 0.43984 at percentile 0.98823, CVE-2025-1009 scored 0.01199 at 0.69926)"
  - "Lookup script written for this lesson, run on a Mac on 30 Dec 2026 with Python 3 standard library, output pasted"
  - "Site pages linked, Cyber 06-01 (CVE, NVD, KEV introduced), Cyber 03-03, Cyber 03-04 and this course's 04-01; setting, people, devices other than the two CVEs, and the practice cases invented"
---

# Asset inventories and vulnerability registers: CVE, CVSS, KEV and what to fix first

## What you'll learn

How to list what a small business owns and runs, record its weaknesses in a register, read CVSS v4.0, the KEV catalogue from CISA (the US government's cyber security agency) and FIRST's EPSS, and decide what to fix first.

## Before you start

Cyber Security Essentials' [How networks look to an attacker](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md) explains what a CVE is, what the National Vulnerability Database (NVD), NIST's public list of CVEs, adds and what the KEV catalogue lists. [Measuring risk](../../cyber-security-essentials/03-threat-modelling-and-risk/03-measuring-risk.md) and [Treating risk](../../cyber-security-essentials/03-threat-modelling-and-risk/04-treating-risk.md) cover scoring risks and the risk register.

## Forty-one findings at Dwumfour Saws

Ekuba Tandoh runs Dwumfour Saws in Samreboi, selling and servicing chainsaws for farm-clearing and timber contractors. Contractors pay by mobile money. Orders, prices and every contractor's phone number live in a spreadsheet on the office laptop.

Over Christmas her sales clerk, Paa Yawson, who did a computing certificate, ran a free vulnerability scanner on that laptop. It found 41 problems, six marked critical. Top of the list, at 9.8 out of 10, was the laptop's copy of Firefox, still on version 134.

"I'll start at the top and work down," Paa said. Ekuba asked if that was what was most likely to hurt them. Nobody knew. And the scanner had never looked at the box on the back workshop wall.

## The wrong way: start at the top

Sorting by the scanner's score has two problems. The list covers only the laptop, not the phones or routers.

And the number at the top is a base score. FIRST, the global forum of incident response teams that looks after CVSS, says in its CVSS v4.0 FAQ that base scores are not risk and shouldn't be used alone to decide what to patch. A base score assumes a reasonable worst case everywhere; it doesn't know whether anyone is attacking the flaw, or how much the machine matters to you.

## Walking the shop: the asset inventory

An **asset inventory** lists everything you'd be sorry to lose or have misused: devices, software, online services and data. The CIS Critical Security Controls (version 8.1), free priorities from the Center for Internet Security, put it first and second: Control 1 asks you to actively manage every device, phones, network equipment and Internet of Things gadgets included, so you can spot anything unauthorised or unmanaged, and Control 2 does the same for software. NIST's Cybersecurity Framework 2.0 (CSF 2.0) calls it asset management (ID.AM).

Paa walked the premises, following cables, and opened the office router's list of devices on its Wi-Fi. He knew seven of the eleven, and three were contractors' phones. The last was the workshop's own Wi-Fi router, a TP-Link TL-WR841N that the first internet provider's technician had screwed to the wall in 2019. Nobody had logged into it since.

His list, cut to what you'd need when a warning arrives:

| Asset | Who looks after it | What it runs | Still supported? | If it's lost or misused |
|---|---|---|---|---|
| Office laptop | Ekuba | Windows 11, Firefox 134, the spreadsheet | Firefox out of date | Orders, prices, contractors' numbers |
| Ekuba's phone | Ekuba | Android, WhatsApp Business, mobile money | Check the maker's list | Orders and payments |
| Workshop router | Nobody | TL-WR841N(MS) V9, firmware unknown | No, end of service | Wi-Fi that contractors also join |
| Online storage | Ekuba | Spreadsheet backup | The provider | The records, if the laptop dies |

The label on the back of the router mattered most. TP-Link sells several hardware versions under one model name, and the flaw below affects only some, so record the exact model, hardware and software versions, and the end of support.

## From a flaw to a register entry

A **vulnerability register** lists the known weaknesses in your assets, with what you decided about each, who does it and by when. CSF 2.0 asks for vulnerabilities in assets to be "identified, validated, and recorded" (ID.RA-01). Not every entry is a CVE: Paa's first was that the workshop router still took its factory admin password.

For the rest, he looked the CVEs up in the NVD:

- CVE-2025-1009, a use-after-free flaw in Firefox (the program reuses memory it has already handed back, which an attacker can sometimes turn into running their own code), fixed in Firefox 135. The NVD scores it 9.8, Critical, under CVSS version 3.1.
- CVE-2025-9377, in the TL-WR841N(MS) V9 and one other TP-Link router: someone logged in as administrator can run commands through the parental controls page. TP-Link scores it 8.6, High, under CVSS v4.0; the NVD gives 7.2 under version 3.1. So each entry says whose score it is, and FIRST asks that a score always come with its vector string, the short code showing how it was reached.

## CVSS v4.0 and the letters after it

FIRST published CVSS v4.0 in November 2023. Base metrics describe the flaw itself, usually set by the vendor or a database. The threat group has one metric, Exploit Maturity: Attacked, Proof-of-Concept (public demonstration code exists) or Unreported. Environmental metrics describe your setup and can override any base value; supplemental ones add notes without changing the score. Scores are labelled by the groups used: CVSS-B, -BT, -BE or -BTE. The NVD usually gives CVSS-B; the T and the E are your job.

The router's vector begins `AV:N/AC:L/AT:N/PR:H`: reachable over a network, not hard, no special conditions needed (AT:N), but needing an admin login. Paa set Exploit Maturity to Attacked, since the flaw is in KEV. He set Modified Privileges Required to None, because the specification says unchanged default passwords count like passwords built into the code. And he set Modified Attack Vector to Adjacent: remote management was off, so an attacker would need to be on the workshop Wi-Fi. The scoring code behind FIRST's own calculator gave:

| What was scored | Label | Score |
|---|---|---|
| TP-Link's published vector | CVSS-B | 8.6 High |
| With Exploit Maturity: Attacked | CVSS-BT | 8.6 High |
| Plus default password and Wi-Fi-only reach | CVSS-BTE | 8.7 High |
| For comparison, Exploit Maturity: Unreported | CVSS-BT | 6.1 Medium |

"Attacked" changed nothing, because a blank Exploit Maturity already counts as Attacked: the threat group can only pull a score down. The default password more than cancelled the small drop from Wi-Fi-only reach. On scores alone, Firefox's 9.8 still won.

## Is anyone attacking it?

CISA's **Known Exploited Vulnerabilities (KEV) catalogue** lists a flaw only when it has a CVE, there is reliable evidence of exploitation in the wild and there is a clear action to take. CVE-2025-9377 was added on 3 September 2025.

FIRST's **Exploit Prediction Scoring System (EPSS)** is a machine-learning model that gives each published CVE a daily probability, from 0 to 1, that exploitation activity will be seen in the next 30 days. Most scores sit near zero, because most flaws are never exploited.

This script checks the shop's two CVEs with Python's standard library:

```python
import json, urllib.request

def get(url):
    with urllib.request.urlopen(url) as r:
        return json.load(r)

cves = ["CVE-2025-1009", "CVE-2025-9377"]
kev = get("https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json")
in_kev = {v["cveID"]: v["dateAdded"] for v in kev["vulnerabilities"]}
for row in get("https://api.first.org/data/v1/epss?cve=" + ",".join(cves))["data"]:
    c = row["cve"]
    print(c, "KEV since " + in_kev[c] if c in in_kev else "not in KEV",
          "EPSS", round(float(row["epss"]), 3), "on", row["date"])
```

On 30 December 2026 it printed:

```text
CVE-2025-9377 KEV since 2025-09-03 EPSS 0.44 on 2026-12-29
CVE-2025-1009 not in KEV EPSS 0.012 on 2026-12-29
```

That's 44% for the router, higher than 98.8% of scored CVEs, against about 1% for Firefox. Record the date, since EPSS moves daily. The FAQ adds two rules: if a flaw is in KEV, follow KEV even when EPSS is low, because KEV is evidence and EPSS a forecast; and never multiply EPSS by a CVSS score, since a probability times a ranking means nothing. Where warnings like these come from is the subject of [What threat intelligence is](../04-threat-intelligence/01-what-threat-intelligence-is.md).

## Deciding what to fix first

[Measuring risk](../../cyber-security-essentials/03-threat-modelling-and-risk/03-measuring-risk.md) scores a risk by likelihood and impact. KEV and EPSS are free evidence on likelihood; the inventory's last column gives the impact. The shop's rule:

| If the flaw is | And the asset | Then |
|---|---|---|
| In KEV | Is anything you run | This week: patch, or unplug it if there's no fix |
| Not in KEV, EPSS 0.1 or more | Can be reached from the internet or the shared Wi-Fi | This month |
| Neither | Holds the records or takes payments | Next update round, highest CVSS-BTE first |
| Neither | Matters little | When convenient, or accept it |

0.1 is a common choice, but FIRST says it carries no special authority and there's no universal threshold, so pick one that gives you fixes you can keep up with.

Anything that can't be fixed goes into the [risk register](../../cyber-security-essentials/03-threat-modelling-and-risk/04-treating-risk.md) with a treatment and an owner.

## Back at the shop

That afternoon Paa changed the workshop router's admin password and installed TP-Link's firmware 241108, which fixes the flaw although the router is past end of service. TP-Link recommends newer hardware and CISA's KEV entry tells users to stop using the affected routers, so Ekuba budgeted a replacement for January, with a guest network for contractors.

A five-minute Firefox update and Windows' own updates cleared 33 of the 41 findings; the rest went into the register.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital. One brief asked them to design an asset inventory form that copes with different kinds of device and app, and fill it in for their test machines. It also had them list each machine's software, services and open ports, and record the weaknesses in a vulnerability register with each flaw's CVE, CVSS v4.0 score and KEV status. A later lab guide had them add a new device to that inventory and check the vendor's newer bulletins against KEV. The week 6 deck's project ideas included comparing CVSS, EPSS and KEV when deciding what to patch first with limited time and money.

## Revision

**Key points**

- You can only fix what you've listed: record exact models, versions and end of support.
- A vulnerability register holds every known weakness, CVE or not, with whose score it is, a decision, an owner and a date.
- A CVSS base score is severity, not risk; the threat and environmental parts are yours to add.
- KEV is evidence of attacks and EPSS a 30-day forecast. Follow KEV when they disagree; never multiply EPSS by CVSS.

**Definitions**

- **Asset inventory**: a kept-up list of an organisation's devices, software, services and data, and who looks after each.
- **Vulnerability register**: a list of known weaknesses in those assets, with scores, decisions, owners and deadlines.
- **CVSS-BTE**: a CVSS v4.0 score from the base, threat and environmental metrics together.
- **KEV catalogue**: CISA's list of CVEs with reliable evidence of exploitation in the wild and a clear action to take.
- **EPSS**: FIRST's daily estimate of the chance that exploitation of a CVE is seen in the next 30 days.

**Practice questions**

1. A metal-gate fabricator in Wassa-Akropong has time for one fix tonight, and two made-up flaws. A, in a design program: CVSS-B 9.3, not in KEV, EPSS 0.01. B, in the PDF reader: CVSS-B 7.2, in KEV for a year, EPSS 0.03. Which goes first?

    ??? note "Answer"
        B: someone has been seen exploiting it, and the EPSS FAQ says to follow KEV over a low EPSS. For A, 9.3 means worse damage and EPSS is only a forecast, but a base score assumes the worst everywhere. Check the reader's version is affected, fix B tonight and register A for this month.

2. The fabricator says an inventory is pointless: "I can see everything I own from my chair." His welders' own phones use the workshop Wi-Fi. Do they belong in one?

    ??? note "Answer"
        For: CIS Control 1 wants you to spot unmanaged devices on your network. Against: you can't patch phones you don't own, and listing them raises privacy questions. A middle way is one line ("staff phones on the Wi-Fi, not managed") and a risk in the register.

3. A flaw in the workshop's network printer has Attack Vector: Adjacent. The owner wants a lower environmental score because "only people inside can reach it". The Wi-Fi password is on a sign for customers. Is he right?

    ??? note "Answer"
        Right about the risk, wrong about the number. Adjacent is already in the base score; the lower values are Local (the attacker works on the machine itself, at the keyboard or logged in, for example over SSH, or gets a user to do it) and Physical (touching it). With the password on the wall, every customer is inside anyway. A staff-only network, with customers on a guest one, lowers the real risk; the score still can't drop.

## Further reading

- Center for Internet Security, [Control 1](https://www.cisecurity.org/controls/inventory-and-control-of-enterprise-assets), [Control 2](https://www.cisecurity.org/controls/inventory-and-control-of-software-assets) and [Control 7](https://www.cisecurity.org/controls/continuous-vulnerability-management) (continuous vulnerability management)
- FIRST, [CVSS v4.0 specification](https://www.first.org/cvss/v4.0/specification-document), [calculator](https://www.first.org/cvss/calculator/4.0) and [FAQ](https://www.first.org/cvss/v4.0/faq)
- FIRST, [EPSS](https://www.first.org/epss/) and its [FAQ](https://www.first.org/epss/faq), on probability, percentile and how EPSS differs from CVSS and KEV
- CISA, [Known Exploited Vulnerabilities catalogue](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), its [criteria](https://www.cisa.gov/known-exploited-vulnerabilities) and [SSVC](https://www.cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc)
- NIST, [Cybersecurity Framework 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf), categories ID.AM and ID.RA
- [National Vulnerability Database](https://nvd.nist.gov/)
