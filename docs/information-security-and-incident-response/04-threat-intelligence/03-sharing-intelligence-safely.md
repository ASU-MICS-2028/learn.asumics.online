---
title: "Sharing threat intelligence safely: TLP, STIX and not tipping off the attacker"
course: information-security-and-incident-response
topic: threat-intelligence
order: 3
video: {type: presenter, youtube: null}
sources:
  - ProSit 03 brief, CTI appendix part 3 (students asked to put a TLP label on their CTI brief, and to pass a labelled indicator file to another team, who were to check whether they could use it); file format and example not used
  - ProSit 06 lab guide, Part 3 (students asked to choose which parts of their phone threat brief to pass to sector peers or the national cyber authority, under which label, and which to keep back); not rebuilt
  - Week 6 deck on threat intelligence, sharing and governance slides (TLP 2.0, STIX, TAXII, MISP, sharing models and communities, leakage and tipping off), checking only; order, tables and wording not used, every fact taken from the primary sources below
  - first.org/tlp (TLP 2.0, a set of four labels used to indicate the sharing boundaries to be applied by the recipients, quoted in Definitions; authoritative from August 2022; RED, AMBER, AMBER+STRICT, GREEN, CLEAR definitions; community, organisation and clients defined; capitals, no spaces; label before the information and in the email subject, header and footer of documents; wider sharing needs the source's permission; not a formal classification scheme, not for licensing or encryption rules)
  - nvlpubs.nist.gov NIST.SP.800-150.pdf (October 2016; section 3.4.1 PII, a common practice is to focus on the exchange of indicators to the maximum extent possible, hashes and ports largely free of PII, redact PII not relevant before sharing; Table 3-2 phishing email samples and logs; section 3.5 communities by region, sector, business interest or threat space, ISACs among example partners, informal communities make no assertions about quality, formal ones may define membership rules; section 4.5.1 under-investigation markings may forbid active collection such as retrieving malware samples from a suspect website or DNS lookups on suspect hostnames that might tip off an actor, later downgraded, retracting indicators shared by mistake)
  - docs.oasis-open.org STIX v2.1 OASIS Standard 10 June 2021 (section 7.2.1.4 built-in TLP markings are white, green, amber and red; indicator properties incl. pattern, pattern_type, valid_from, valid_until; confidence a common property)
  - oasis-open.github.io cti-documentation STIX intro (language and serialisation format, JSON, 18 domain objects, relationship and sighting) and TAXII intro (exchanging CTI over HTTPS; Collections specified, Channels reserved but not specified in 2.1; hub-and-spoke, peer-to-peer, source-subscriber)
  - github.com/oasis-open/cti-stix-common-objects, extension-definition-specifications/tlp-2.0 (TLP 2.0 marking extension; TLP:GREEN marking id bab4a63c)
  - misp-project.org (software for collecting, storing, distributing and sharing cyber security indicators, free to use) and circl.lu (CIRCL is the CERT for the private sector, communes and non-governmental entities in Luxembourg) and circl.lu/doc/misp/using-the-system (distribution levels, sharing groups, unpublishing does not recall shared copies, sightings)
  - usenix.org USENIX Security 2019 page for Li et al., Reading the Tea leaves (authors, pages 851 to 867, abstract only, quoted for significant limitations and challenges)
  - nationalisacs.org/about-isacs (ISACs established by critical infrastructure owners and operators, typically non-profit, sector by sector; a US body)
  - Code run with stix2 3.0.2 on macOS; output pasted
  - Cyber 02-01, 08-01, 08-02, 08-04 and this course's 01-03, 04-01, 04-02 (linked, not repeated)
  - Setting invented (Fafa Curtains and Blinds, Ve-Golokwati, its supplier Afenyo Textiles and a Volta traders' association; a floor-finishing contractor in Leklebi in the practice questions)
---

# Sharing threat intelligence safely: TLP, STIX and not tipping off the attacker

## What you'll learn

How to label what you share with the Traffic Light Protocol, what to strip out first, and how a careless warning can alert the attacker. Also what STIX, TAXII and MISP do.

## Before you start

[What threat intelligence is, and how to produce it](01-what-threat-intelligence-is.md) covers what intelligence is. [Indicators of compromise, indicators of attack and the Pyramid of Pain](02-indicators-and-the-pyramid-of-pain.md) covers the indicators you'd share.

## A price list nobody asked for

Fafa Curtains and Blinds is a small shop in Ve-Golokwati. Nutifafa Agbodza sews and fits; her niece Elinam Gbedemah handles the shop's email and orders. Most of their fabric comes from Afenyo Textiles, a wholesaler that posts its price list each January.

At 10:15 on Tuesday 8 December 2026 an email arrived from "Afenyo Textiles Sales": the 2027 price list, to view before prices rise. The link went to `afenyotextiles-prices.example` (`.example` is reserved, so this can't be real), where a page asked for the reader's email address and password to open the document. Elinam stopped. The To: line held about 60 addresses, many of them shops Nutifafa knew from the Volta Furniture and Upholstery Traders' Association.

Nutifafa phoned Afenyo. The sales manager said they'd sent nothing, then, asking her to keep it to herself, that a staff email account had been broken into the week before.

Elinam wanted to hit reply-all: "SCAM, don't click!", with a screenshot. What should go to whom, and could a warning make things worse?

## Tipping off

Tipping off is giving the attacker a clue that you've seen them, so they change course before you've dealt with it.

A reply-all goes to the sender too, who may be the attacker. Within the hour they could mail the same 60 shops from a new domain and take the fake page down before the hosting company or the police have seen it. A domain sits low on the [Pyramid of Pain](02-indicators-and-the-pyramid-of-pain.md), one step above IP addresses, because it's cheap to replace.

Looking can tip them off too. NIST's *Guide to Cyber Threat Information Sharing* (SP 800-150, October 2016) says a community may mark information as under investigation and ask members not to collect actively, such as fetching files from a suspect site or looking up its hostnames, because that might tip off the actor (section 4.5.1). Looking up a hostname means asking the Domain Name System (DNS) where a name points, and whoever runs that name's DNS server, possibly the attacker, sees the question. Elinam had reloaded the page four times; better to screenshot it once, note the time, and stop. ([Logs, evidence, backups and getting back to normal](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md) covers keeping copies you can trust.)

## The traffic lights

FIRST, the Forum of Incident Response and Security Teams, describes the Traffic Light Protocol (TLP) as "a set of four labels used to indicate the sharing boundaries to be applied by the recipients". Version 2.0 has been authoritative since August 2022. The source picks the label; receivers follow it.

| Label | Who may see it, per FIRST | At Fafa |
|---|---|---|
| TLP:RED | Only the people it was given to; in a meeting, only those present | What Afenyo's sales manager told Nutifafa about the broken-in account |
| TLP:AMBER+STRICT | The receiving organisation only | (Not used) |
| TLP:AMBER | The receiving organisation and its clients, on a need-to-know basis | (Not used) |
| TLP:GREEN | The receiver's community, but not through public channels | The fake domain, the email's wording and its time, for the association |
| TLP:CLEAR | Anyone; copyright still applies | Her message, relabelled once the page was gone |

"Clients" in AMBER means people who get cybersecurity services from the organisation, so a curtain shop's customers aren't clients. For GREEN, FIRST defines a community as a group with common goals, practices and informal trust; if nobody defines it, assume the cybersecurity community. In the association, GREEN means paid-up members.

To share wider than the label allows, ask the source first. Labels go in capitals with no spaces, directly before the information, and FIRST says an email's subject line should carry the label too. TLP isn't a formal classification scheme.

## What stays out

SP 800-150 says a common practice is to share indicators wherever possible, since many, such as file hashes and port numbers, carry almost no personal data. Where personal data does appear, remove what doesn't help anyone investigate or stop the threat (section 3.4.1). Phishing email headers hold email addresses, it notes, so strip what isn't needed to describe what happened (Table 3-2).

So Nutifafa didn't forward the original, whose To: line would have handed 60 addresses, some of them not members, to the whole list. She typed a fresh message and left out the shop owner who phoned to say she'd typed her password, and Afenyo's break-in, which was RED.

For what Ghana's Data Protection Act says about sharing personal data, see [Privacy, cyber law and ethics](../../cyber-security-essentials/08-incident-response-and-governance/04-privacy-cyber-law-and-ethics.md). Reporting is a separate duty, covered in [Incident response plans, playbooks and severity scales](../01-managing-security/03-plans-playbooks-and-severity.md#who-to-tell-in-ghana-and-by-when).

## Sharing communities and ISACs

SP 800-150 says sharing communities form around a region, a sector, a business interest or a type of threat (section 3.5). Informal ones make no promises about quality and trust members on their reputation. Formal ones may set rules on who may join, sponsorship, fees and what information they accept.

The traders' association is formal. A shop joins when two members vouch for it and pays yearly dues, members meet on the first Saturday of each month, and only members can post to its email list. That known membership gives GREEN a clear edge.

The guide's possible partners include CERTs (computer emergency response teams) and ISACs (Information Sharing and Analysis Centers). The US National Council of ISACs says ISACs are set up by owners and operators of critical infrastructure, are typically non-profit, and work within their own sectors.

## When software does the sharing: STIX, TAXII and MISP

A CERT taking indicators from many organisations needs them in a form software can read. STIX (Structured Threat Information Expression), from the standards body OASIS, is that form; version 2.1 was approved on 10 June 2021. STIX writes intelligence in JSON (JavaScript Object Notation), a plain-text format of names and values that most programming languages can read. Version 2.1 has 18 kinds of domain object, such as indicator, malware and threat actor, plus a relationship and a sighting (someone reporting they saw it too) to link them.

The fake domain as a STIX indicator, printed by the `stix2` Python library (version 3.0.2):

```json
{
    "type": "indicator",
    "spec_version": "2.1",
    "id": "indicator--3f0c2a8e-6b1d-4c4e-9a52-7d8e1f0b6c21",
    "created": "2026-12-08T13:00:00.000Z",
    "modified": "2026-12-08T13:00:00.000Z",
    "name": "Fake supplier price list asking for email sign-in",
    "pattern": "[domain-name:value = 'afenyotextiles-prices.example']",
    "pattern_type": "stix",
    "pattern_version": "2.1",
    "valid_from": "2026-12-08T10:00:00Z",
    "valid_until": "2027-01-31T00:00:00Z",
    "confidence": 85,
    "object_marking_refs": [
        "marking-definition--bab4a63c-aed9-4cf5-a766-dfca5abac2bb"
    ]
}
```

A receiver's software can match the pattern against its logs until `valid_until`, and `confidence` (0 to 100) says how sure the sender is. STIX 2.1's built-in TLP markings are the older version's four (WHITE, not CLEAR, and no AMBER+STRICT), so the last property points to the TLP:GREEN marking in OASIS's TLP 2.0 extension.

OASIS calls TAXII (Trusted Automated Exchange of Intelligence Information) "an application protocol for exchanging CTI over HTTPS", CTI being cyber threat intelligence and HTTPS the encrypted form of the web's protocol. Version 2.1 defines Collections, where a server holds intelligence that clients ask for, and leaves Channels, for pushing to subscribers, to a later version.

MISP's own site describes it as free software for "collecting, storing, distributing and sharing cyber security indicators". Each event has a distribution setting, from your organisation only up to all communities, or a sharing group: a named list of organisations and servers. The MISP guide from CIRCL (the Computer Incident Response Center Luxembourg, a CERT) warns that unpublishing an event doesn't recall copies already shared. Fafa needs none of this.

## What arrives at the other end

Vector Guo Li and colleagues (USENIX Security 2019) measured threat intelligence feeds (lists of known-bad IP addresses, domains and file hashes) from many public and commercial sources, checking coverage and accuracy against outside measurements. Their results suggest existing feeds have "significant limitations and challenges" for their stated goals.

So a feed arriving doesn't mean you're protected.

Whatever you send lands on someone else's pile, and a message with a time, a confidence and an end date is easier to act on than "watch out for this site" (see [how indicators go stale](02-indicators-and-the-pyramid-of-pain.md#ageing-indicators-out)).

## Back at Fafa

Elinam didn't reply. At 11:40 Nutifafa emailed the association list:

> Subject: TLP:GREEN Fake Afenyo Textiles price list email
>
> TLP:GREEN (association members only). At 10:15 today an email from "Afenyo Textiles Sales" offered a 2027 price list. Its link goes to afenyotextiles-prices.example, which asks for your email password. Afenyo sent no such email. Don't open, reply or forward it outside the association. If you typed your password, change it now.

Afenyo reported the page to its host once its own account was secure. By Friday the page was gone, and Nutifafa relabelled her message TLP:CLEAR.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital. Their threat intelligence brief was to carry a TLP label, and they were asked to pass a labelled file of indicators from their own tests to another team, and the other team was to check whether they could use it. In a later lab on phones, they were asked to choose which parts of their phone threat brief they'd pass to others in their sector or to the national cyber authority, under which label, and which they'd keep back.

## Revision

**Key points**

- A reply, a post or a lookup can tip off the attacker. Save the evidence once, then stop touching their systems.
- TLP 2.0 (FIRST, August 2022): the source picks RED, AMBER, AMBER+STRICT, GREEN or CLEAR, and sharing wider needs its permission.
- Share indicators; strip personal data that doesn't help stop the threat (NIST SP 800-150). Reporting under Ghana's law is a separate duty.
- Li et al. (2019) found existing feeds have significant limitations and challenges.
- Put a confidence and an end date on what you send.

**Definitions**

- **Tipping off**: anything you do that lets the attacker see they've been noticed while you still need them not to know.
- **Traffic Light Protocol (TLP)**: in FIRST's words, "a set of four labels used to indicate the sharing boundaries to be applied by the recipients".
- **ISAC (Information Sharing and Analysis Center)**: a sharing body set up by organisations in one sector; the US National Council of ISACs says they are typically non-profit.
- **STIX**: OASIS's JSON-based format for threat intelligence.
- **TAXII**: OASIS's "application protocol for exchanging CTI over HTTPS".
- **MISP**: free software for "collecting, storing, distributing and sharing cyber security indicators".

**Practice questions**

1. A terrazzo floor contractor in Leklebi finds a lookalike of his cement supplier's ordering page, its domain one letter off. He wants to tell his foreman and two site staff, the supplier, and the contractors at a monthly builders' meeting. As the source, which labels should he choose, and when?

    ??? note "Answer"
        His staff are members of his own organisation, so even AMBER+STRICT reaches them. The supplier is outside it and isn't his client, so it needs its own copy; AMBER lets its staff act on a need-to-know basis. The builders' meeting fits GREEN if it has said who counts as a member. For waiting: the supplier may want to check first, and a wide warning can tip off whoever made the page. Against: other contractors may order through the fake page in the meantime. A fair answer is AMBER to the supplier today and GREEN to the builders soon after.

2. The contractor's IT firm can look at the lookalike on Monday. It's Friday. His foreman says report the domain to its registrar (the company that sold the name) now. Argue both sides.

    ??? note "Answer"
        For now: if the registrar acts, nobody orders through the fake page over the weekend. Against: a takedown tells the attacker they've been spotted, so they may move to a domain he doesn't know, and unsaved evidence goes with it. A middle way: save the page once, warn the supplier, then report. Waiting makes more sense if nobody is being sent the page yet.

3. A vendor offers him a paid feed of "10,000 new malicious domains a day". His IT firm says an informal group of local business owners would serve him better. Who's right?

    ??? note "Answer"
        For the feed: it's automatic and covers threats nobody local has seen. Against: Li et al. (2019) found significant limitations and challenges in existing feeds, and he has nothing that could use 10,000 domains a day. The group promises nothing about quality but talks about scams hitting firms like his. Start with the group; a feed makes sense once a firewall or mail filter can read it.

## Further reading

- FIRST, [Traffic Light Protocol (TLP) 2.0](https://www.first.org/tlp/)
- NIST, [SP 800-150, Guide to Cyber Threat Information Sharing](https://csrc.nist.gov/pubs/sp/800/150/final) (October 2016), sections 3.4, 3.5 and 4.5.1
- OASIS, [STIX](https://oasis-open.github.io/cti-documentation/stix/intro) and [TAXII](https://oasis-open.github.io/cti-documentation/taxii/intro) introductions
- CIRCL, [Using the MISP system](https://www.circl.lu/doc/misp/using-the-system/), on distribution and sharing groups
- Li et al., [Reading the Tea leaves: A Comparative Analysis of Threat Intelligence](https://www.usenix.org/conference/usenixsecurity19/presentation/li) (USENIX Security 2019), free to read
