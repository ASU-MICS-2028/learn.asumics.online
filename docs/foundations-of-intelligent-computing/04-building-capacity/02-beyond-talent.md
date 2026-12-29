---
title: "Beyond talent: data, compute, power, law, money and trust"
course: foundations-of-intelligent-computing
topic: building-capacity
order: 2
video: {type: presenter, youtube: null}
sources:
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Details about the PROSIT for the Foundations Seminar.md (brief p1, the seventh question and its note that only a short first answer was expected; described by its problem only, wording not used; the minister's quote and the UNDP figure not used)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/PROSIT Capacity Building Group Recording (Transcribed).md (L405 to L462, the group's first list for question 7, in general terms only; no speakers, wording or examples used)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Group Work for Foundations Seminar.md (Seminar One p2, the six factors in the first action plan; Research Findings p6 to p7, our group's research write-up on question 7, ideas only; Research Findings p12 to p13, a groupmate's notes, ideas only, the Singapore and UAE figures not used, taught D5)"
  - "~/Projects/School/lessons/foundations-outline.md row 04 02, rulings 10 and 11; foundations-taught.md B row on factors beyond talent, C1, C2, D5"
  - "African Union, Continental Artificial Intelligence Strategy, July 2024, au.int/sites/default/files/documents/44004-doc-EN-_Continental_AI_Strategy_July_2024.pdf (read 29 Dec 2026; executive summary, capabilities to build range from electricity, broadband, data centres, cloud and computing power to data and skills; printed p26, inhibitors include the lack of computing platforms, limited data and attracting and retaining AI talent; printed p44, power outages common in most African countries, generators and UPS often relied on as primary power sources; printed p45, most public and private sector data inaccessible, Africa 15% of world population and 1.8% of large-scale data centres in 2023)"
  - "Ministry of Communication, Digital Technology and Innovations, Republic of Ghana National Artificial Intelligence Strategy 2025-2035, December 2025, moc.gov.gh/documents/9/National-Artificial-Intelligence-Strategy.pdf (read 29 Dec 2026; PDF p11, National AI Fund of 5 billion cedis for 2025 to 2030 scaling to 15 billion for 2030 to 2035; PDF p27 SWOT weaknesses, limited access and low affordability of reliable electricity, internet and data centres, insufficient local digitised datasets, data siloed, public scepticism including the impact on jobs, rural 4G 41% against urban 88%; PDF p28 threats, models trained on foreign data not fit for the local context, brain drain, limited long-term sustainability of donor-financed initiatives; PDF p52 pillar 3, reliable power supply for high-performance computing and a Compute-as-a-Utility model)"
  - "Data Protection Act, 2012 (Act 843), dpc.gov.gh/documents/9/Data-Protection-Act-2012-Act-843.pdf (read 29 Dec 2026; section 37(1) special personal data includes children under parental control, health and criminal behaviour; section 37(6)(a) and (d) processing presumed necessary in connection with a legal proceeding or in the administration of justice; section 91(1) the Act binds the Republic; section 91(4)(c) for processing decided on the Judiciary's behalf the data controller is the Judicial Secretary; section 91(5) a different person may be appointed for a different purpose)"
  - "Leadership and Ethics 07-02 for the AU and Ghana strategies in full; Cloud 06-04 for Act 843 registration, contracts and data abroad; Cloud 09-03 for cloud bills"
  - "The UNDP figure quoted in the brief was not checked against the release and is not used (ruling 11)"
  - "Brewaniase registry, Eyram Amenuvor, the vendor, every figure in the story and the Gushiegu question are invented"
---

# Beyond talent: data, compute, power, law, money and trust

## What you'll learn

You'll see what else has to be in place, once you have people who can build an intelligent system, before one works in a real Ghanaian office. We follow one small court registry through what it needs besides skilled staff, and see what Africa's and Ghana's AI strategies say about each need.

## Before you start

[What an intelligent system is: more than a model](../02-what-intelligent-systems-are/01-what-an-intelligent-system-is.md) and [When a problem needs an intelligent system, and when it doesn't](../02-what-intelligent-systems-are/02-when-a-problem-needs-one.md) explain what such a system is and when one is worth building. [The skills it takes](01-skills-for-building-intelligent-systems.md) covers the people.

## Eleven thousand folders and a good officer

Eyram Amenuvor is the registrar of a district court registry in Brewaniase (the registry, its staff and its numbers are made up, and nothing here describes how Ghana's courts keep their files). The back room holds about 11,400 case folders going back to 2008: land disputes, debt claims, assault charges, maintenance cases for children. Most are handwritten. The index is a hardback ledger for each year, filled in by hand.

Finding a recent file takes a clerk a few minutes. Finding a 2011 land case can take 40 minutes, and sometimes the file turns up on the wrong shelf a week later.

This year the registry got a young IT officer who studied data science, and he is good. On his laptop he has built a demo that reads a few scanned, typed judgments, pulls out names, case numbers and dates, and searches them in a second. A software vendor from Accra has also offered a ready-made "AI case manager" for GH₵ 3,500 a month.

The talent is here. Why is the registry still a long way from a tool that works?

## The lights go off

The demo needs electricity first. Say the registry had power cuts on 31 working days last dry season, and its one UPS (a battery box that keeps a computer running after the power goes) lasts about 20 minutes.

The African Union's Continental AI Strategy (July 2024) says power outages are common in most African countries, where generators and UPS systems are often the main source of power. Ghana's National AI Strategy 2025-2035 lists limited access to reliable, affordable electricity and fast internet among its weaknesses. It says 4G reaches 41% of people in rural areas on average, against 88% in towns.

That changes the design. A tool that needs the internet for every search stops whenever the mast loses power. A tool that keeps its search index (the list of words and where they appear) on a computer in the building, and syncs when the line comes back, keeps working as long as the UPS or a generator holds. [Offline first and sync](../../cloud-computing/04-storage-and-data/02-offline-first-and-sync.md) in Cloud Computing explains how.

## The files aren't data yet

The demo used typed judgments; the back room is mostly handwriting. Every folder has to be scanned first. Say a folder averages 60 pages: that is about 684,000 pages. One scanner and one careful person might do 1,500 pages a day, so the scanning alone takes 456 working days, close to two years. Then each page has to become text a computer can search. Software reads clean print well. A clerk's handwriting from 2011 is much harder, with many more mistakes.

Then there are the names. The same man may be "Kweku Ankomah", "K. Ankomah" and "Kwaku Ankoma" in three files. A search that treats those as three people misses two of his cases.

The AU strategy says most public and private sector data in Africa remains out of reach. Ghana's strategy lists too few local datasets that are digitised, accurate and up to date, with data kept separately in each sector. It also warns that models trained on foreign data that doesn't fit the local context can be less accurate and can discriminate. A vendor's name-matching model trained on European names would be one of those.

## Where the computing happens

Searching text is light work for an ordinary office desktop. Reading handwriting needs a bigger model, and running it over 684,000 pages is only practical on a computer with a GPU (a graphics chip that does this kind of maths fast), bought or rented in the cloud.

The AU strategy gives a sense of the gap: in 2023, Africa had about 15% of the world's people but only 1.8% of its large data centres. Ghana's strategy proposes a "Compute-as-a-Utility" model, to give start-ups and researchers affordable GPU access, and plans for reliable power to run high-performance computing.

The registry could send the scans to a cloud service once, to read the handwriting, and keep the searchable text at home. At about 300 KB a page that is roughly 200 GB to upload over a rural mobile connection. Or it could buy one stronger computer and run a smaller model in the building, slowly, over months. [What the cloud costs, and its carbon](../../cloud-computing/09-running-at-scale/03-cost-and-sustainability.md) shows how to estimate a cloud bill before it arrives, and the data-centre lesson in topic 05 (talks and visits) looks inside the buildings that host this work.

## What the law asks of a court

Ghana's Data Protection Act, 2012 (Act 843) calls some kinds of personal data "special", and bans processing them unless the Act allows it. Section 37(1) lists, among others, data about a child under parental control, a person's health, and criminal behaviour. A child maintenance case, a medical report in an assault file and a charge sheet all count.

The same section presumes processing is necessary for a legal proceeding or in the administration of justice (section 37(6)). The court may keep and search these files.

The Act binds the Republic, so the state too (section 91(1)). For processing decided on the Judiciary's behalf, it names the Judicial Secretary as the data controller (section 91(4)(c)), the person answerable for how the data is used, though a different person can be appointed for a different purpose (section 91(5)). So in our story, where the files go is probably not Eyram's call alone, and she checks with the Judicial Secretary's office before signing anything. If the scans leave the building, or the country, the rules on outside processors and data held abroad apply. [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) in Cloud Computing goes through them, and notes that a draft bill to replace Act 843 is under review.

## Who trusts the search

The two clerks who have run the back room for years know where the odd files are. Ghana's strategy lists public scepticism about AI, including its impact on jobs, as a weakness, and possible job losses from automation as a threat.

Lawyers worry about something else. If the search misses a related case because of a spelling, a judge may decide without seeing it. A tool that is right 95% of the time helps find files faster, but it can't be the only way anyone looks.

Trust has to be earned step by step. The tool suggests files; a clerk finds the folder and confirms it. The paper ledgers stay. The clerks build the list of name spellings, because they know them best. The system records who searched for what. [AI at work](../../leadership-and-ethics/06-ai-and-leadership/01-ai-at-work.md) in Leadership and Ethics looks at how much of a job to hand to AI, and what happens to the people who check it.

## Who pays, and for how long

The vendor's price is GH₵ 3,500 a month, or GH₵ 42,000 a year. Suppose the registry's yearly budget for everything except salaries is GH₵ 18,000. Even if a donor pays for year one, someone has to pay for year two, for two years of scanning, and for fixing the tool when an update breaks it.

Ghana's strategy names the same problem: among its threats is that projects paid for by donor partners often don't last. The strategy also plans a National AI Fund: 5 billion cedis for 2025 to 2030, rising to 15 billion for 2030 to 2035.

Money also decides whether the officer stays. Once he has built a working search system, he can earn more in Accra, or work for a foreign firm online. The AU strategy names attracting and keeping AI talent as a challenge for the whole continent, and Ghana's lists brain drain (trained people leaving for work abroad) as a threat.

## The registry's list

| Need | First step |
|---|---|
| Power and internet | Keep the search index in the building; get a generator |
| Data | Scan the most-used years first; list name spellings with the clerks |
| Computing | Search locally; price one cloud job for the handwriting |
| Law | Ask the Judicial Secretary's office before any contract |
| Trust | Tool suggests, clerk confirms; keep the ledgers |
| Money and people | Cost five years, not one; plan how to keep the officer |

[Leading with technology in Africa: a short map](../../leadership-and-ethics/07-further-topics/02-leading-with-technology-in-africa.md) in Leadership and Ethics describes both strategies more fully, including Ghana's planned Responsible AI Authority.

## In the course

This was the last of seven questions in the ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)), in which a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems. This question asked what else Ghana would need besides skilled people, and only a first sketch was expected.

At the launch meeting our group made a first list as hypotheses: money, legal frameworks, red tape and regulation, network infrastructure, stable power, and whether people would take up the systems at all. Our research widened it. One write-up put data first and added computing, procurement rules, checks on what vendors sell, independent testing, trust and keeping trained people in Ghana. A groupmate's notes added undigitised records and local data centres. The groups presented their answers at the end of the week.

The AU and Ghana strategies and Act 843 weren't set readings; they are public sources added here.

## Revision

**Key points**

- Besides skilled people, a system needs dependable power and internet, data a computer can read, computing to run it, a legal basis for the data, people who trust it, and money for every year after the first.
- Paper records aren't data yet. Scanning them, reading handwriting and matching spellings of names can take longer than building the tool.
- Under Act 843, health, criminal behaviour and children's data are special personal data. A court may process them for its proceedings, but the Judiciary's data controller is the Judicial Secretary, so a local office probably can't decide alone where the files go.
- Trust grows when the tool suggests, a person confirms, and the old system stays for a while.

**Definitions**

- **UPS (uninterruptible power supply)**: a battery unit that keeps equipment running for a short time after the mains power goes off.
- **Search index**: a list of every word in a set of documents and where it appears, so a search doesn't have to read every page each time.

**Practice questions**

1. A farmers' cooperative in Gushiegu keeps its membership and loan register by hand. A donor offers to pay, for one year, for software and a laptop that would read the register, search it and flag members who are behind on repayments. Should the cooperative accept?

    ??? note "Answer"
        For: the first year costs nothing, the treasurer learns what the tool can and can't do, and a scanned, searchable register stays useful whatever happens to the tool. Against: after a year the cooperative must pay or stop, by which time members may rely on it. Handwriting means mistakes, and a wrong "behind on repayments" flag can shame a member or cost them their next loan, so someone has to check every flag against the paper. The register holds members' personal and money details, so the cooperative must know where the scans go. Accept only with a written plan for year two (who pays, or how to go back to paper), keep the scans on the cooperative's own laptop, and have the treasurer confirm every flag before anyone acts on it.

2. An office with frequent power cuts must choose between a cloud search service hosted abroad and one stronger computer in its own building. Which would you choose for searching its records, and why?

    ??? note "Answer"
        Every search on the cloud service needs the internet, so a cut stops work. The data also sits abroad, so the data controller has to agree, and the Act's rules on processors and data abroad apply. The local computer keeps working on a UPS or generator and keeps the data at home, but the office must look after it and back it up. A mix often works best: run a heavy one-off job, such as reading handwriting, in the cloud if the law allows, and keep everyday search on the local machine.

3. Six months after a records-search tool goes live, the head clerk suggests putting the paper index into storage, since nobody has opened it for weeks. Is that wise?

    ??? note "Answer"
        For: running two systems costs time, and if everyone trusts the search, the ledgers only take up space. Against: six months may not have included the old or badly spelt cases the tool is most likely to miss, and nobody may notice a missed file until it matters in court. First test the tool on hard cases the clerks choose, count how often it missed a file the ledger found, and keep the ledgers where they can still be reached.

## Further reading

- [Continental Artificial Intelligence Strategy](https://au.int/en/documents/20240809/continental-artificial-intelligence-strategy), African Union, July 2024. Section 2.4.3, on building Africa's capabilities, covers power, data and computing.
- [Republic of Ghana National Artificial Intelligence Strategy 2025-2035](https://moc.gov.gh/regulation/instruments/national-ai-strategy-2025-2035/), Ministry of Communication, Digital Technology and Innovations, December 2025. The strengths and weaknesses table lists many of the gaps in this lesson.
- [Data Protection Act, 2012 (Act 843)](https://dpc.gov.gh/regulation/instruments/act-843/), the Data Protection Commission's page for the Act. Section 37 covers special personal data.
