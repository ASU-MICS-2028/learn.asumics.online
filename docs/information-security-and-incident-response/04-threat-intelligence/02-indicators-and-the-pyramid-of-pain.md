---
title: "Indicators of compromise, indicators of attack and the Pyramid of Pain"
course: information-security-and-incident-response
topic: threat-intelligence
order: 2
video: {type: mixed, youtube: null}
sources:
  - Week 6 deck on cyber threat intelligence, the indicator and analysis-model slides (topics covered, checked only; its tables, examples, wording, order and confidence bands not reused)
  - ProSit 03 brief, CTI appendix, p12 (key terms incl. IoC, IoA, Pyramid of Pain, checked only) and p16 (Part 3, list IoCs and IoAs per top threat with the ATT&CK technique; an indicator report from students' own tests ranked on the Pyramid of Pain; swapping the indicator file with another team); suggested CSV columns seen, not followed
  - Bianco, The Pyramid of Pain, detect-respond.blogspot.com, posted 1 March 2013, revised 17 January 2014 (hash level added; six levels; flipping a bit changes a hash; IPs changed with little effort, e.g. Tor; domains registered, paid for and hosted; network and host artefacts send the attacker back to reconfigure or recompile; tools; TTPs make them learn new behaviours)
  - RFC 9424, Paine, Whitehouse, Sellwood and Shaw, Informational, August 2023 (3.1 definition and Figure 1 with pain, fragility and precision; 3.2.7 end of life and removing IoCs from detection; 4.1.2 inexpensive and easy to deploy; 5.1.1 fragility varies within a type and by actor, fragile IoCs not worthless, varying fragilities for one kill chain; 5.2.1 false positives rise up the pyramid, user-agent example; 5.2.2 cloud IPs reassigned, remote administration tool hash less precise where the defender uses it)
  - Caltagirone, Pendergast and Betz, The Diamond Model of Intrusion Analysis (2013, 61 pages, approved for public release), read from the authors' copy at activeresponse.org since apps.dtic.mil refused automated requests (Axiom 1; core features; confidence value per feature; 4.5.1 timestamp allows a decay function; section 7 pivoting, Figure 5 pivots 4 and 5; footnote 11 success not guaranteed)
  - Iklody, Wagener, Dulaunoy, Mokaddem and Wagner, Decaying Indicators of Compromise, arxiv.org/abs/1803.11052, 29 March 2018, draft for review (base score from tags and source confidence; equation 5 with end-time and decay speed; larger decay speed drops faster at first; score reset on a new sighting; at zero the indicator can be discarded; values per attribute type from statistical analysis of an existing dataset; confirmed malware hash need not decay but some systems cannot handle millions of hashes, example end-time of two months)
  - CrowdStrike, IOA vs IOC, Kurt Baker, 4 October 2022 (vendor page; IOA as the attacker's intent regardless of the malware or exploit used; by the time IOCs are found the organisation has probably been breached)
  - Hash demo run on macOS (shasum) and decay table computed with python3 from equation 5; outputs pasted
  - Cyber 02-01 (Kill Chain, ATT&CK) linked, not repeated
---

# Indicators of compromise, indicators of attack and the Pyramid of Pain

## What you'll learn

Indicators of compromise and of attack, David Bianco's Pyramid of Pain, pivoting with the Diamond Model, and how to rank your own indicators and retire them.

## Before you start

[What threat intelligence is, and how to produce it](01-what-threat-intelligence-is.md) explains where intelligence comes from and who it's for. Cyber Security Essentials' [Who attacks and why](../../cyber-security-essentials/02-threats-and-attacks/01-who-attacks-and-why.md) covers the Cyber Kill Chain and MITRE ATT&CK, which this lesson uses without re-teaching.

## Three tickets nobody sold

Afetsi Travel and Tours is a two-desk travel agency in Atimpoku, near the Adomi Bridge. Akorfa Dumega owns it; Woelinam Gbeve runs the booking desk. They sell flights through an airline ticketing portal, paid from a deposit.

On Monday 2 November 2026 Woelinam searched for a quicker way to compare fares. A paid ad at the top offered a free "fare calendar" desktop tool for the portal, and she installed it. On Wednesday the portal listed three tickets issued under her login, at GHS 4,200, 4,900 and 5,500, that nobody at Afetsi had sold.

Their technician found the installer had also added a remote-support program, the kind helpdesks use to work on your screen from afar, and someone had used it to drive Woelinam's signed-in browser. He wiped the laptop, reset her password and handed Akorfa a list:

1. The SHA-256 hash of the installer (a hash is a fingerprint of a file's contents).
2. The IP address the remote-support program connected to, 192.0.2.77.
3. The download site, `farecalendar-tool.example`.
4. The folder the program installed itself into.
5. The remote-support program itself, a real product with honest uses.
6. The method: a search ad for a fake helper tool, then remote support used to work a signed-in session.

Akorfa asked which of these Afetsi should keep watching for, and for how long.

## What an indicator is

RFC 9424, an informational document from the Internet Engineering Task Force (IETF, which publishes internet standards), defines **indicators of compromise (IoCs)** as observable artefacts relating to an attacker or their activities. It says IoCs are inexpensive and easy to deploy, which suits smaller organisations.

**Indicator of attack (IoA)** is a vendor's term. CrowdStrike's explainer defines it by the attacker's intent, whatever malware or exploit is used, and argues that by the time IoCs turn up, the organisation has probably already been breached. RFC 9424 never uses the term and counts attack tools and techniques as IoCs too, so the line between the two is blurry.

On Akorfa's list, items 1 to 5 are IoCs (RFC 9424 lists tools as an IoC type). Item 6 is closer to an IoA: it describes what the attacker did, whatever file they used. A rule for it would need a log of which programs start on each laptop, which Afetsi doesn't keep.

## Bianco's Pyramid of Pain

In March 2013 David Bianco posted the Pyramid of Pain on his blog, *Enterprise Detection & Response*. It ranks indicator types by how much pain you cause an attacker when you detect them and respond. In January 2014 he added hash values as their own bottom level. The top level is **TTPs**, tactics, techniques and procedures: how an attacker works, as ATT&CK catalogues it.

| Level, from the bottom | Afetsi's item | What dodging it costs the attacker, per Bianco |
|---|---|---|
| Hash values | 1 | Almost nothing: any change, even a flipped bit, gives a new hash |
| IP addresses | 2 | Very little; proxies such as Tor (a network that hides where traffic comes from) let them change often |
| Domain names | 3 | A bit more: a domain must be registered, paid for and hosted |
| Network and host artefacts | 4 | Going back to reconfigure or recompile their tools |
| Tools | 5 | Time to find or build, and learn, another tool |
| TTPs | 6 | Learning new behaviour, the slowest fix of all |

To see how cheap the bottom level is, hash two files that differ by one character (on macOS or Linux):

```bash
printf 'Afetsi fare calendar 1.5\n' > cal-a.txt
printf 'Afetsi fare calendar 1.6\n' > cal-b.txt
shasum -a 256 cal-a.txt cal-b.txt
# f4944ac39afcc1dc5ebcc4f81c8a16dff73df09cf047bff55f82807bbfd00507  cal-a.txt
# 8647eb7e364a94573de7d3cba4d355eb154b1906dbf0a6e3c72d45dbfd91b414  cal-b.txt
```

## Pain, fragility and precision

RFC 9424 adds two ideas. An indicator that is painless for the attacker to change is **fragile** for you. And precision usually falls as you climb: a hash almost never raises a false alarm, while higher indicators can match innocent software.

Afetsi met this within a week: an alert on item 5 fired on the technician himself, fixing the printer. RFC 9424 (section 5.2.2) describes this case: a common remote administration tool is less precise wherever your own staff use it. Now Afetsi alerts on any install but the approved one.

The RFC still keeps the bottom levels, since an attacker may not bother to change them. It suggests collecting indicators of different fragility across the stages of one intrusion; the [Cyber Kill Chain](../../cyber-security-essentials/02-threats-and-attacks/01-who-attacks-and-why.md#the-cyber-kill-chain) is a quick check that your clues don't all come from one stage.

## The Diamond Model: one clue leads to others

*The Diamond Model of Intrusion Analysis* (Caltagirone, Pendergast and Betz, 2013) says every intrusion event has four core features: an adversary uses a capability over infrastructure against a victim.

```mermaid
flowchart TD
    A["Adversary<br/>unknown"] --- C["Capability<br/>fake fare tool,<br/>remote support"]
    A --- I["Infrastructure<br/>search ad, download site,<br/>192.0.2.77"]
    C --- V["Victim<br/>Woelinam's login"]
    I --- V
```

Following the edges is **pivoting**: take one known element, combine it with a data source, and find related ones. One of the paper's own pivots goes from the attacker's IP address to the victim's firewall logs, to find other machines that talked to it.

At Afetsi, the technician searched the router logs for any other agency machine that had talked to 192.0.2.77. One had: Akorfa's laptop, on the Monday afternoon Woelinam showed her the calendar, so it was checked too. The paper warns that pivoting shows what is possible, with no guarantee of success.

## Ranking your own indicators

Akorfa's sheet asked how hard each item is to dodge, how often it would match innocent activity in October's logs, and how long it will stay true.

| Item | Dodge cost | Innocent matches in October | Stays true for | Decision |
|---|---|---|---|---|
| 1, hash | Trivial | None | Until the file changes | Block |
| 2, IP address | Low | None, but cloud addresses get reassigned (RFC 9424) | Days | Block for two weeks |
| 3, domain | Low to medium | None | Weeks | Block for a month |
| 4, folder | Medium | None | Until the tool is rebuilt | Alert |
| 5, tool | Usually medium to high | The technician's own use | Months | Alert unless it's the approved install |
| 6, method | High | No log shows it | Years | Staff rule and a money check |

Read the dodge costs as typical: RFC 9424 (section 5.1.1) says fragility varies within one type and from one attacker to another.

Item 6's defence is a habit (no tools from search results) and a second person approving any ticket over GHS 3,000, which would have stopped all three of Wednesday's. What to share with other agencies is in [Sharing threat intelligence safely](03-sharing-intelligence-safely.md).

## Ageing indicators out

RFC 9424 says IoCs can be aged automatically, and should be removed from detection at the end of their life to cut false alarms.

Iklody and colleagues proposed a scoring model for MISP (an open-source platform for sharing indicators) in a 2018 draft paper. Each indicator gets a **base score** from 0 to 100, built from how far you trust its source and the tags on it. The score then falls with the time since it was last seen:

$$
\text{score} = \text{base} \times \left(1 - \left(\frac{t}{\tau}\right)^{1/\delta}\right)
$$

Here \( t \) is the time since the last sighting, \( \tau \) the end-time (when the score hits zero) and \( \delta \) the decay speed: the larger it is, the faster the early fall. A new sighting resets the score to the base, and at zero the paper says the indicator can be discarded.

The technician gave both a base of 70: the IP address \( \tau \) = 14 days and \( \delta \) = 2, the hash \( \tau \) = 90 days and \( \delta \) = 0.5. The paper says a confirmed malware hash needn't decay at all, but some systems can't hold millions of hashes, so even hashes get an end-time. Equation 5 gives (computed in Python, rounded to one place, and staying at zero after the end-time):

| Days since last seen | 1 | 7 | 14 | 30 | 60 | 90 |
|---|---|---|---|---|---|---|
| IP address | 51.3 | 20.5 | 0 | 0 | 0 | 0 |
| Hash | 70.0 | 69.6 | 68.3 | 62.2 | 38.9 | 0 |

If 192.0.2.77 shows up again on day 10, it goes back to 70. The paper suggests setting values per indicator type from a statistical analysis of past data, so a small team can start from its own sightings.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital. While preparing, they were asked to list the IoCs and IoAs each top threat would leave on the lender's machines, with its ATT&CK technique. After their own small simulated incidents (see [Testing your plan with small simulated incidents](../03-testing-the-plan/01-testing-with-simulated-incidents.md)), they were asked to write an indicator report, rank each indicator on the Pyramid of Pain and say which would still work if a file were renamed or a port changed, then pass the file to another team to hunt with.

## Revision

**Key points**

- RFC 9424 defines IoCs as observable artefacts of an attacker or their activities. CrowdStrike frames an IoA around the attacker's intent, whatever tool is used.
- Bianco's pyramid, from the bottom: hashes, IP addresses, domains, network and host artefacts, tools, TTPs. Higher levels usually cost the attacker more to change.
- Low indicators are fragile but precise; high ones last but match more innocent activity.
- The Diamond Model's four linked features let one clue lead to others.
- Give every indicator an end of life; Iklody et al.'s score falls over time and resets on each sighting.

**Definitions**

- **Indicator of compromise (IoC)**: an observable artefact of an attacker or their activity, such as a hash, address, domain or tool.
- **Indicator of attack (IoA)**: in CrowdStrike's framing, a sign of the attacker's intent, whatever malware or exploit is used.
- **Pyramid of Pain**: Bianco's ranking of indicator types by how hard they are for an attacker to change.
- **Fragility**: how easily an indicator stops matching because the attacker changed something.
- **Pivoting**: using one known element and a data source to find related ones.

**Practice questions**

1. Someone signed in to a bamboo furniture maker's online shop account in Agomanya and changed the payout number. The only clue is one IP address in the sign-in history. Which two pivots are worth doing, and what can't they prove?

    ??? note "Answer"
        First, search the workshop's router logs for any of its devices that talked to that address, the Diamond Model's firewall-log pivot; a hit points to an infected machine. Second, look up who the address is registered to and what else it hosts. Neither proves who did it: the address may be a cloud host or a proxy shared by thousands, and the paper says pivoting shows only what is possible. Both are cheap, so do them, and record the result as a lead.

2. The furniture maker can alert on one of two behaviours on its order laptop: (a) any remote-support program starting, or (b) a remote-support program starting and the online shop's payout page opening within ten minutes. Which should it choose?

    ??? note "Answer"
        (a) catches more, but fires whenever the workshop's own helper fixes something, and ignored alerts protect nobody. (b) rarely false-alarms, but an attacker who waits eleven minutes slips past. Count how often each would have fired last month: if (a) fired twice, keep it and check each one; if daily, use (b) and add a second approval for payout changes.

3. The furniture maker blocked a phishing domain three weeks ago and nothing has matched since. One partner says keep it forever; the other says remove it. What would you do?

    ??? note "Answer"
        No matches could mean the attacker moved on or the block worked. One domain costs little, but lists grow, and an old entry misfires if the domain changes hands. Following RFC 9424 and Iklody et al., set an end-time (say three months after the last sighting), let any new match reset it, and check the domain's owner before it drops.

## Further reading

- David Bianco, [The Pyramid of Pain](https://detect-respond.blogspot.com/2013/03/the-pyramid-of-pain.html) (March 2013, revised January 2014)
- K. Paine and others, [RFC 9424: Indicators of Compromise (IoCs) and Their Role in Attack Defence](https://www.rfc-editor.org/rfc/rfc9424) (IETF, August 2023), sections 3 and 5
- S. Caltagirone, A. Pendergast and C. Betz (2013), [The Diamond Model of Intrusion Analysis](https://www.activeresponse.org/wp-content/uploads/2013/07/diamond.pdf), the authors' copy; section 7 covers pivoting
- A. Iklody and others, [Decaying Indicators of Compromise](https://arxiv.org/abs/1803.11052) (arXiv, 2018)
- CrowdStrike, [IOA vs IOC](https://www.crowdstrike.com/en-us/cybersecurity-101/threat-intelligence/ioa-vs-ioc/) (2022), a vendor's explainer of the IoA idea
