---
title: "What threat intelligence is, and how to produce it"
course: information-security-and-incident-response
topic: threat-intelligence
order: 1
video: {type: mixed, youtube: null}
sources:
  - The week 6 deck, slides on what CTI is, its levels, the lifecycle, requirements and analysis (checking what was covered and which primary sources it cites; no wording, table, example or slide order used)
  - ProSit 03 brief, p4 (task P3, threats of the past year with dated sources), p12 (CTI appendix part 1, key terms) and p16 (part 3, a two-page CTI brief with a strategic part for the board and a tactical part for the team, every claim with source, date and confidence, and a TLP label). Setting and wording not used
  - nvlpubs.nist.gov NIST.SP.800-150.pdf (October 2016, a guide to sharing; section 2.1 threat information types and the definition of threat intelligence as aggregated, transformed, analysed, interpreted or enriched for decision-making; section 2.3 external information has value only if the organisation can act on it, confirm it is correct and relevant and weigh action against inaction; section 3.1 goals and objectives first; section 3.2 internal sources and gaps, Table 3-1 incl. router, firewall and antivirus; section 3.3 a narrow scope for limited resources)
  - Bank of England, CBEST Understanding Cyber Threat Intelligence Operations, v2.0, 2016, CC BY 4.0 (section 2.4.1 data, information and knowledge pyramid, data alone has no intrinsic value, information is data in context, knowledge is interpretation to solve a problem or make a decision, often an if-then rule; section 2 three levels attributed to Gartner 2015; section 3.3 life cycle of direction, collection, analysis, dissemination and review, with caveats on iteration; 3.4 misunderstood requirements lead to collecting the wrong data; 3.5.5 processing as parsing, correlating, filtering, de-duplicating and aggregating, part of collection or a bridge to analysis)
  - UK government, Cyber Threat Intelligence in Government, A Guide for Decision Makers and Analysts, v2.0, March 2019, Open Government Licence v3.0, TLP WHITE (section 3.2 five-phase lifecycle from military intelligence; 3.3 strategic, operational and tactical levels, technical folded into tactical)
  - Mandiant, A Requirements-Driven Approach to Cyber Threat Intelligence, 2023, services.google.com PDF (five criteria for requirements, threat and impact-centric, outcome-focused, structured and repeatable, rated and prioritised, achievable; appendix intelligence requirement template with a PIR name and columns for requirement, priority, collection sources, priority stakeholders, intent and primary product types, trimmed in the lesson)
  - Heuer, Psychology of Intelligence Analysis, CIA Center for the Study of Intelligence, 1999, cia.gov PDF (chapter 2, we perceive what we expect, mind-sets quick to form and resistant to change; chapter 5, eight handicappers, 40 races, 5, 10, 20 and 40 variables, accuracy flat while confidence rose; chapter 8, ACH, diagnosticity, seek to disprove, milestones; chapter 12, anchoring, the 10 and 65 percent anchors giving 25 and 45, from Tversky and Kahneman 1974, footnote 137; verbal probability words from 1 to 99 percent; 23 NATO officers)
  - dni.gov ICD-203.pdf (Intelligence Community Directive 203, Analytic Standards, signed 2 January 2015, technical amendment 21 January 2022; section D.6.b(2) seven likelihood bands with ranges, do not combine a confidence level and a degree of likelihood in one sentence; D.6.b(3) distinguish underlying information from assumptions and judgements)
  - csa.gov.gh (loads; no specific advisory cited)
  - attack.mitre.org technique pages returned an empty page to a plain request, not worked around; no technique ID used
  - Cyber 02-01, 02-03 and 08-01, and this course's 04-02 and 04-03 (linked, not repeated)
  - Setting invented (Kyei Pure Water, Akwatia, Sarpomaa Kyei, Ebenezer Owiredu; a cane-and-rattan furniture workshop in Bunso in the practice questions)
---

# What threat intelligence is, and how to produce it

## What you'll learn

What turns threat data into intelligence, how to start from the questions a decision-maker needs answered, how the intelligence lifecycle runs, how your own mind misleads analysis, and how to write one finding for each of its readers.

## Before you start

[Who attacks and why](../../cyber-security-essentials/02-threats-and-attacks/01-who-attacks-and-why.md) covers threat actors, the Cyber Kill Chain and MITRE ATT&CK.

## A forwarded message at Kyei Pure Water

Kyei Pure Water makes sachet water in Akwatia, in the Eastern Region. It has 18 staff and sells to 45 distributors and shops around the town, who order on WhatsApp and pay by mobile money to the factory's merchant number. Ebenezer Owiredu runs the office and looks after its two laptops and the router.

One Monday a message went round the water producers' WhatsApp group: "URGENT. Hackers attacking water factories. Block these addresses now." Below it were 312 IP addresses, with no name, date or source. Sarpomaa Kyei, the owner, forwarded it to Ebenezer: "Are we under attack? Should I pay someone?"

Ebenezer also found a free blocklist feed (a list a provider updates automatically) with 41,000 more. His router takes addresses one at a time, and he still couldn't answer either question.

## Data, information and intelligence

The Bank of England's guide for its CBEST testing scheme (2016) uses a pyramid of three layers. At the bottom is data: plain facts, such as IP addresses, which on their own have no value. Above it is information, data in context: Ebenezer learns that most of the 312 addresses belong to big cloud hosting firms, shared by thousands of ordinary customers, and that his router's log for the last 30 days shows none of them.

The top layer the guide calls knowledge: using information to make a decision, often as an if-then rule. Ebenezer's: if none of these shared cloud addresses has touched our network, blocking them protects nothing and could break apps we use, so don't spend on a feed this month.

NIST's SP 800-150, from 2016, gives the definition most often quoted: threat intelligence is threat information that has been "aggregated, transformed, analyzed, interpreted, or enriched to provide the necessary context for decision-making processes".

SP 800-150 says information from outside has value only if you can act on it, and before acting you should check it is correct and relevant and weigh acting against not acting. The forward failed on every count.

## Start from the decision, not the data

SP 800-150, writing about sharing, says to set goals first and, with few resources, keep the scope narrow. The CBEST guide warns that a misunderstood requirement means collecting the wrong data.

An intelligence requirement is a question the decision-maker needs answered. Mandiant's 2023 paper says a good one names the threat and its harm, is tied to an action, has a fixed form and a priority, and is narrow enough to finish. Its template groups detailed requirements under a PIR (priority intelligence requirement).

Ebenezer and Sarpomaa wrote two, using a trimmed version of the columns in Mandiant's template:

| Requirement | Priority | Collection sources | For | Intent |
|---|---|---|---|---|
| Before Friday's price list goes to distributors: is anyone asking them to pay a number other than ours, and how do they reach them? | High | Distributors' reports, the week's merchant statement | Sarpomaa | Decide what the price list should warn about |
| Before the March budget: is there anything in our own router and laptop logs, or in the Cyber Security Authority's advisories since October, that justifies paying for outside help? | Medium | Router and laptop logs, the authority's advisories | Sarpomaa | Decide whether to pay a security firm |

The forward answers neither. SP 800-150 also says to take stock of your own sources (Table 3-1: router, firewall, antivirus logs); the gaps show what to get from outside.

On Tuesday the first requirement turned urgent. Two distributors phoned: each had a message from "Kyei Pure Water Accounts", with the factory's logo, asking them to pay this week's order to a new mobile money number.

## The intelligence lifecycle

The UK government's 2019 guide to threat intelligence says the lifecycle came from military intelligence and uses five phases: direction, collection, processing, analysis and dissemination. The CBEST guide puts processing inside collection and ends with a review that feeds the next round. It also warns that real work loops back, for instance when analysis shows more data is needed.

```mermaid
flowchart LR
    D["Direction<br/>what must we decide?"] --> C["Collection"]
    C --> P["Processing<br/>one clean table"]
    P --> A["Analysis<br/>what does it mean,<br/>how sure are we?"]
    A --> S["Dissemination<br/>a product per reader"]
    S --> F["Feedback<br/>did it help?"]
    F --> D
    A -. "need more data" .-> C
```

Collection was the screenshots, the merchant statement and a Cyber Security Authority public advisory. Processing (parsing, filtering, removing duplicates) was one spreadsheet: time, sender, request, recipient.

## Analysis, and the traps in your own head

Richards Heuer spent decades at the CIA. His *Psychology of Intelligence Analysis* (1999), free from the agency, is about how good analysts go wrong.

We see what we expect, he writes, and mind-sets form fast and change slowly. After Monday's forward, Ebenezer's first thought was "those hackers got into our phone".

More information raises confidence, not accuracy. In an experiment Heuer describes, eight horse-race handicappers predicted 40 past races with 5, 10, 20 and 40 items of data per horse. Accuracy stayed flat; confidence kept rising.

The first idea anchors you. In an experiment Heuer cites (Tversky and Kahneman's), people who started from 10% adjusted to an average of 25%, and those who started from 65% ended at 45%.

Listing every explanation and what would rule each one out is taught in [Handling an incident](../../cyber-security-essentials/08-incident-response-and-governance/01-handling-an-incident.md). Heuer's Analysis of Competing Hypotheses (ACH) adds a grid: explanations across the top, evidence down the side. Evidence that fits every explanation has low diagnosticity (it can't tell them apart); evidence that clashes with one is what counts.

Ebenezer's grid (C consistent, I inconsistent, a dash for no bearing):

| Evidence | H1: a new look-alike account | H2: someone is sending from our own account | H3: a staff member sent them | H4: the distributors' phones are infected |
|---|---|---|---|---|
| Our logo and this week's price list (both on our public WhatsApp Status) | C | C | C | C |
| Sent from a number that isn't ours | C | I | C | C |
| Two distributors on different networks, same day | C | C | C | I |
| The new mobile money number is in a name no staff member uses | C | - | I (weakly) | - |

The first row felt strongest and decides nothing. Messages from our own account would come from our number, so H2 falls. H4 needs two unrelated phones infected on one day. H3 is weakened (an insider could borrow a name). H1 has no clashes.

Heuer's last step is to set milestones: write down what would change your mind. Ebenezer's: a fake message from the office's own number sends him back to H2.

## Saying how sure you are

Heuer notes that "possible" can mean anything from 1% to 99%. When 23 NATO officers put numbers on probability words, they agreed on "better than even" and spread widely on most others.

The US intelligence community's analytic standards, ICD 203 (2015), fix seven bands of likelihood words to ranges ("likely" is 55 to 80%, "very likely" 80 to 95%). They also ask you to keep the underlying facts apart from assumptions and judgements (the same split [Handling an incident](../../cyber-security-essentials/08-incident-response-and-governance/01-handling-an-incident.md) uses), and not to put a likelihood word and a confidence level in one sentence: confidence describes your evidence, likelihood the event.

So Ebenezer wrote: "It is likely that someone built a look-alike account from our public WhatsApp Status pictures. Our confidence is moderate: it rests on two distributors' screenshots."

## Writing for each reader

The UK guide sorts intelligence by reader. Strategic is prose for senior managers' business and spending decisions. Operational is how attackers work, for those planning defence and responding to incidents. Tactical is technical detail such as indicators of compromise (traces an attack leaves, like a phone number or web address; see [Indicators of compromise and the Pyramid of Pain](02-indicators-and-the-pyramid-of-pain.md)), for whoever runs the controls.

| Level | Reader | What Ebenezer gave them |
|---|---|---|
| Strategic | Sarpomaa | Half a page: no sign of anyone in our network; the risk this year is fake accounts diverting payments; recommend a warning on every price list and no feed for now |
| Operational | Ebenezer and the two sales staff | How look-alike accounts work, and one playbook line: check any change of payment number by calling the factory's known number ([Phishing and social engineering](../../cyber-security-essentials/02-threats-and-attacks/03-phishing-and-social-engineering.md)) |
| Tactical | Ebenezer | The look-alike number, to block and report to WhatsApp; the mobile money number, to report to the network's fraud line |

Friday's price list, in Twi and English, said the merchant number never changes and to call the office before paying anyone else.

Feedback came three weeks later, when a third distributor got the message, read the warning and called. Next round: what to tell the producers' group ([Sharing threat intelligence safely](03-sharing-intelligence-safely.md)).

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

The course's week 6 lecture deck (the only one in the course files) covered data, information and intelligence, the three levels, the lifecycle, requirements and bias, citing Heuer and NIST SP 800-150 among others. The third ProSit, set at a small fictional Ghanaian lender going digital, asked students to find the past year's main threats with dated sources and write a two-page threat intelligence brief with one part for the board and one for the team, giving a source, date and confidence level for every claim and a sharing label on the whole.

## Revision

**Key points**

- Threat intelligence is threat information analysed and put in context for a decision. Outside information is worth something only if you can act on it (NIST SP 800-150).
- Requirements come first: narrow questions tied to a named decision, a date and an action. Check your own logs before buying feeds.
- Expectations, piles of data and first ideas mislead. ACH tests every explanation against clashing evidence.
- Give likelihood in fixed words and confidence separately (ICD 203), and write each finding for its reader.

**Definitions**

- **Threat intelligence**: threat information analysed, interpreted or enriched to give the context a decision needs.
- **Intelligence requirement**: a written question a decision-maker needs answered.
- **Intelligence lifecycle**: direction, collection, processing, analysis, dissemination and feedback, repeated.
- **Strategic, operational and tactical intelligence**: products for senior managers, for defenders and responders, and for whoever runs the controls.
- **Analysis of Competing Hypotheses (ACH)**: Heuer's method of testing every explanation against the evidence in a grid, trying to disprove rather than prove.
- **Diagnosticity**: how far evidence helps tell explanations apart.

**Practice questions**

1. A cane-and-rattan furniture workshop in Bunso pays an IT contractor, who emails a 40-page global threat report from a security vendor every month and calls it "our threat intelligence". Argue for and against.

    ??? note "Answer"
        For: a vendor report is analysed, not raw data, and parts may be strategic intelligence about trends that touch the workshop. Against: it answers no requirement the workshop set, and nobody will read 40 pages a month. By SP 800-150's test (can you act on it?), it becomes intelligence only when someone pulls out the points that bear on a decision the owner faces.

2. The Bunso workshop's owner asks for "a report on all cyber threats to Ghana". Rewrite it as a requirement and say what you gain and lose.

    ??? note "Answer"
        For example: "Before we start taking online orders in June: which scams have targeted small Ghanaian firms' customers paying by mobile money since January, and what would we tell customers to stop them?" It names a decision and a date and ends in an action. You lose breadth (a stolen laptop falls outside it), so review requirements each round.

3. The Bunso workshop's contractor writes: "It is possible our email account has been opened by someone else." The owner reads this as almost certain and orders every laptop replaced, then blames the contractor for the cost. Is that fair? Argue both sides.

    ??? note "Answer"
        Fair: Heuer shows "possible" can mean anything from 1% to 99%, and readers fill it with what they already fear. The contractor should have used a fixed likelihood word and said how good the evidence was. Unfair: the owner spent money without asking what "possible" meant, and a cautious word may honestly reflect thin evidence. Both sides can fix it: agreed likelihood words, and asking "how likely, and based on what?" before acting.

## Further reading

- [NIST SP 800-150](https://csrc.nist.gov/pubs/sp/800/150/final), sections 2 and 3 on threat information and your own sources
- [Psychology of Intelligence Analysis](https://www.cia.gov/resources/csi/books-monographs/psychology-of-intelligence-analysis-2/), Heuer's book, free from the CIA; chapter 8 is ACH
- [Cyber Threat Intelligence in Government](https://hodigital.blog.gov.uk/wp-content/uploads/sites/161/2020/03/Cyber-Threat-Intelligence-A-Guide-For-Decision-Makers-and-Analysts-v2.0.pdf) (PDF), the UK government's 2019 guide
- [Understanding Cyber Threat Intelligence Operations](https://www.bankofengland.co.uk/-/media/boe/files/financial-stability/financial-sector-continuity/understanding-cyber-threat-intelligence-operations.PDF) (PDF), the Bank of England's CBEST guide (2016)
- [A Requirements-Driven Approach to Cyber Threat Intelligence](https://services.google.com/fh/files/misc/requirement-driven-approach-to-cti-rpt-en.pdf) (PDF), Mandiant, with templates
- [ICD 203, Analytic Standards](https://www.dni.gov/files/documents/ICD/ICD-203.pdf) (PDF), with the table of likelihood words
- [Cyber Security Authority, Ghana](https://www.csa.gov.gh/), for local advisories
