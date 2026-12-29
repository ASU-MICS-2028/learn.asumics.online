---
title: "Threat modelling with STRIDE"
course: cyber-security-essentials
topic: threat-modelling-and-risk
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 5.md (31:01 to 32:08 threat modelling before risk, proactive or reactive; 34:23 to 62:08 the in-class STRIDE exercise; 50:42 to 52:56 one attack spanning several letters; 79:21 to 81:17 STRIDE recap)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 6.md (09:23 to 10:47 proactive and reactive; 16:29 to 16:48 Whitman's twelve categories and STRIDE's six; 17:21 "evasion of detection"; 18:16 to 20:24 elevation of privilege and the goal each letter breaks; 50:25 to 53:01 PASTA; 53:54 to 54:24 DREAD; 68:21 to 68:41 the four-part threat statement)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (22:05 to 22:40 STRIDE worked by hand after the class exercise)
  - School/Cyber Security Essentials/lectures/ (L04 Threat Modelling and Threat Modelling Process decks; checking only, no examples reused)
  - School/Cyber Security Essentials/prosits/2/ (threat modelling and risk analysis lab brief; part C only; described by its problem only)
  - School/lessons/cyber-outline.md (row 03-01, rulings 2, 3 and 10) and cyber-taught.md (A1 rows for Lectures 5 and 6, A2, C1, C2, D1)
  - threatmodelingmanifesto.org (four questions, definition, values, authors)
  - cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html (STRIDE to properties; the four responses; review questions)
  - learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats (STRIDE descriptions)
---

# Threat modelling with STRIDE

## What you'll learn

How to work through the four threat modelling questions on a real design, how STRIDE's six letters help you find threats you'd otherwise miss (and which security goal each one breaks), and how to cut a long, messy list of threats down to one you can act on.

## Before you start

Cloud Computing's [Security goals and who is responsible for what](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md) introduces threat modelling and the Threat Modeling Manifesto's four questions, with one quick pass through them. This lesson takes those questions further. You'll also need the goals from [What security protects](../01-security-foundations/01-what-security-protects.md), especially authenticity and non-repudiation.

## A torn kaftan

Mrs Rahinatu Alolo runs a laundry in Tolon with four staff: two washers, an ironer and a counter attendant. Households drop off bags of clothes and collect them washed and ironed a few days later. Everything lives in an exercise book, and last month a customer insisted his kaftan had been fine when he dropped it off. The book said nothing either way.

So a volunteer developer is building her a small staff-only web app for next year:

- At the counter, the attendant logs each bag on the shop laptop: the customer's name and phone number, every item, and any stain or tear found, with a photo.
- The photos go into a shared folder at an online storage company, linked from each job.
- Staff log in with their own accounts to update a job (washed, ironed, ready, collected).
- Damage reports wait in a queue for Mrs Alolo, who approves each one from her phone before the customer is called. She can also export the customer list as a spreadsheet.

Customers never log in. They deal only with the counter.

Nothing is built yet, and the money covers a few weeks of the developer's time. Before he writes any code, Mrs Alolo asks: what could go wrong, how do we know we haven't missed a whole kind of problem, and which few things do we fix first?

## The four questions

The Threat Modeling Manifesto, written by 15 people who threat model for a living, defines threat modelling as "analyzing representations of a system to highlight concerns about security and privacy characteristics". A **representation** is anything that describes the system, such as a drawing or a list of parts. You study the description, often before any code exists, and ask what an attacker, or plain bad luck, could do.

The manifesto puts the job into four questions:

1. What are we working on?
2. What can go wrong?
3. What are we going to do about it?
4. Did we do a good enough job?

Each one should leave something written down: a picture of the system, a list of threats, a decision for each threat, and a check on the first three.

Doing this at design time, as Mrs Alolo is, is the **proactive** way. Doing it on a system that already runs, say after a big update, is the **reactive** way. A flaw found on a drawing is usually far cheaper to fix than the same flaw in a live system.

## Question 1: what are we working on?

You can't find threats in a system you haven't described. The usual description is a **data flow diagram**: boxes for the parts, arrows for data moving between them, and dashed **trust boundaries** wherever data crosses from a part you trust less into one you trust more. [Data flow diagrams and trust boundaries](02-data-flow-diagrams-and-trust-boundaries.md) teaches how to draw one properly, and how to draw it in a tool. A rough version is enough to start.

```mermaid
flowchart LR
    C["Customer at the counter"]
    L["Shop laptop<br/>(staff accounts)"]
    O["Mrs Alolo's phone"]
    subgraph Site["The web app"]
        API["Web app"]
        DB[("Jobs and customers")]
    end
    P[("Photo folder<br/>at a storage company")]
    C -- "name, phone, clothes" --> L
    L -- "log bags, update jobs" --> API
    O -- "approve reports, export list" --> API
    API --> DB
    API -- "save photos" --> P
```

Beside it, list the **assets**, the things worth protecting: the job records (the whole point is a record nobody can argue with), the customers' names and phone numbers, the damage photos, the five staff logins, and the app being up on busy days. The photos need a second look: they sit at an outside company, behind that company's sharing settings rather than the app's logins.

## Question 2: what can go wrong?

**STRIDE** gives you six kinds of threat to ask about, one at a time, for each part of the diagram. Loren Kohnfelder and Praerit Garg came up with it at Microsoft in 1999, and Microsoft's Threat Modeling Tool still sorts threats by it.

Each letter breaks one security goal. This table is adapted from the OWASP Threat Modeling Cheat Sheet and Microsoft's descriptions:

| Letter | Threat | What it means | Goal it breaks |
|---|---|---|---|
| S | Spoofing | Pretending to be someone or something you're not | Authentication |
| T | Tampering | Changing data or code you shouldn't, stored or on its way | Integrity |
| R | Repudiation | Doing something, then denying it, with no way to prove otherwise | Non-repudiation (OWASP calls it accounting) |
| I | Information disclosure | Data reaching someone who shouldn't see it | Confidentiality |
| D | Denial of service | Stopping the right people from using the system | Availability |
| E | Elevation of privilege | Getting rights you weren't given, such as a user acting as an administrator | Authorisation |

**Authentication** is checking who someone is. **Authorisation** is checking what they're allowed to do once you know.

### Writing a threat down

Write each threat as a sentence with four parts: who, does what, to which part, causing what harm. "Someone hacks the database" fails that test. Here is one per letter for the laundry.

1. S: A woman who knows her neighbour's name and phone number gives them at the counter as her own, and the attendant hands over the neighbour's bag, because the app finds a job by name and phone number alone.
2. T: The ironer, after losing a shirt, edits the job from 12 shirts to 11 so the loss never shows.
3. R: A customer says nobody told him about the tear in his kaftan and demands a new one, and the app can't show that he was shown the photo at drop-off.
4. I: Any logged-in staff account can press "export" and get a spreadsheet of every customer's name and phone number, and a copy ends up in a WhatsApp group.
5. D: A sacked washer's login, never switched off, is used to file thousands of junk damage reports, burying Mrs Alolo's approval queue so real ones wait for days.
6. E: A washer's account, meant only to update jobs, can also approve damage reports, because the app checks that someone is logged in but not who.

Some threats fit more than one letter: the ironer who edits the count also leaves no trace of who did it, which is repudiation. Don't argue over the box. File it under the harm you care about most and move on.

### Other names you'll meet

Six letters on every box and arrow gets long. [Data flow diagrams and trust boundaries](02-data-flow-diagrams-and-trust-boundaries.md) shows how STRIDE per element narrows which letters to ask for each kind of part.

**PASTA** (Process for Attack Simulation and Threat Analysis) is a longer method that runs from the business's goals, through simulated attacks, to an analysis of the risk to the business. **DREAD** scores a threat you've already found on Damage, Reproducibility, Exploitability, Affected users and Discoverability; [Measuring risk](03-measuring-risk.md) covers the scoring this course used.

## Cutting the list

Going round the diagram letter by letter, the developer, Mrs Alolo and her staff filled a sheet with 17 lines. That's normal. Here is part of the sheet.

| Raw threat | What they did |
|---|---|
| The six threats above | Kept, numbered 1 to 6 |
| The attendant photographs the customer list on her own phone | Merged with 4: same cause, staff can see more than their job needs |
| "Hackers take over the website" | Too vague to fix; rewritten as parts of 4 and 6 |
| A bag stolen from the shelf overnight | Out of scope: real, but a lock-and-key problem, so it went on the shop's own list |
| "We should add fingerprint login" | Removed: a fix looking for a threat |

The other seven lines went the same ways. That left nine threats: the six above and three smaller ones, among them the photo folder being shared as "anyone with the link".

Four kinds of cut did most of the work:

- Merge duplicates that one fix would close.
- Rewrite or delete anything too vague to point at a part of the diagram.
- Move real problems outside the system you drew, and write down where they went.
- Take out fixes that crept in as threats. They come back in question 3 if a kept threat needs them.

Nine is still too many for a few weeks of work, so the next step is ranking them by likelihood and impact. A rough first cut will do: threats 4, 5 and 6 can each hit every customer at once, so they sit above threats that touch one bag at a time.

## Question 3: what are we going to do about it?

The OWASP cheat sheet says every threat on the final list "must have a response", and gives Adam Shostack's four: mitigate (make it less likely), eliminate (remove the feature causing it), transfer (make someone else responsible, often by contract or insurance) or accept (live with it, on purpose, and write down why). [Treating risk](04-treating-risk.md) uses the course's five options, where "mitigate" means only making the damage smaller. The developer's first pass:

- Threats 6 and 4: on every action, check the account's role. Only Mrs Alolo can approve reports or export, and the export leaves out phone numbers unless she asks for them. A few hours' work, done first.
- Threat 5: switch off a login the day its owner leaves, and let Mrs Alolo clear every report from one account in a single step.
- Threat 3: at drop-off, the app prints a slip listing the items and the damage photo's number, and the customer signs it.
- Threat 1: release a bag only to someone holding that slip, or after a call to the number on the job.
- Threat 2: accepted for this year, because items are counted again in front of the customer at collection, so a missing shirt shows up there. Written down, with her name next to it.

## Question 4: did we do a good enough job?

The OWASP cheat sheet suggests asking: does the diagram match what's being built, has every threat got an agreed response, and can each fix be tested?

For the laundry that meant three tests before launch. The developer logged in as a washer and tried to approve a damage report. He tried the export button from the attendant's account. He switched off a test login and tried to use it again. Each should fail, and each result went on the sheet next to its threat.

The manifesto also values "continuous refinement" over a single delivery. If Mrs Alolo later lets customers book collections online, that's a new outsider on the diagram and a fresh STRIDE pass.

## In the course

In Lecture 5 the lecturer said threat modelling usually comes before risk assessment and can be proactive or reactive (31:01 to 32:08). He then set an in-class exercise: one threat per STRIDE letter for a university portal's login page (34:23 to 62:08). In the discussion he argued that one attack can fit several letters, depending on where it enters the system (50:42 to 52:56), and recapped the six letters at the end (79:21 to 81:17).

In Lecture 6 the lecturer went over proactive and reactive modelling again (09:23 to 10:47) and said the twelve threat categories from earlier could be sorted into STRIDE's six (16:29 to 16:48). Listing the letters, he called E "evasion of detection" (17:21). Moments later he described E correctly, as logging in with one kind of account and getting higher privileges (18:16), and mapped each letter to the goal it breaks, with E as authorisation (18:36 to 20:24). The standard name, used here, is elevation of privilege. He also named PASTA (50:25 to 53:01) and DREAD (53:54 to 54:24), and gave the four-part threat statement this lesson uses: threat actor, action, affected components and impact (68:21).

We practised in a lab: in pairs, a threat model of a university's mobile banking app, with at least six threats covering all six STRIDE letters. ProSit 1, a confusing Monday morning at a fictional Ghanaian label and logistics company, also asked for a threat model. At the presentations the lecturer asked one group whether they'd used Microsoft's tool; they said they'd worked it by hand, following the class exercise (22:05 to 22:40).

## Revision

**Key points**

- Threat modelling answers four questions: what are we working on, what can go wrong, what are we going to do about it, did we do a good enough job. Each leaves something written down.
- Spoofing breaks authentication, tampering integrity, repudiation non-repudiation, information disclosure confidentiality, denial of service availability, and elevation of privilege authorisation.
- Write each threat as who, does what, to which part, causing what harm. If it fits two letters, file it under the harm you care about most.
- Cut the list (merge, sharpen, move out-of-scope items, remove fixes), then rank it.
- Every remaining threat gets a response: mitigate, eliminate, transfer or accept.

**Definitions**

- **Threat modelling**: analysing a description of a system to find what could go wrong with its security and privacy, and deciding what to do about it.
- **STRIDE**: six kinds of threat (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) used as prompts.
- **Elevation of privilege**: gaining rights you weren't given.
- **Authorisation**: deciding what an identified person or program may do.
- **Threat statement**: one sentence naming who, does what, to which part, causing what harm.

**Practice questions**

1. A tile and paint shop in Kumbungu takes orders on WhatsApp, and the attendant types each one into a spreadsheet on the shop's one laptop. Write one threat statement for each of S, R and E, and name the goal each breaks.

    ??? note "Answer"
        S: someone messages from a new number claiming to be the owner, who is travelling, and tells the attendant to cut the price of a tile for one buyer (authentication). R: the attendant deletes an order line after a mix-up and later says the customer never ordered, and the spreadsheet on the shop's one laptop keeps no record of who changed what (non-repudiation). E: a weekend helper who should only read the spreadsheet can edit it and changes prices (authorisation).

2. A team's threat list includes "Hackers could attack us", "The delivery van breaks down", "Add two-factor login", and "Order data could leak" twice, once from each of two people. What would you do with each line?

    ??? note "Answer"
        Rewrite "Hackers could attack us" as specific threats tied to parts of the diagram, or delete it. The van is real but outside the system: move it to the business's own list and say so. "Add two-factor login" is a control: remove it, and bring it back as a response if a kept threat (a stolen staff password, say) needs it. Merge the two leak lines into one that says where the data could leak.

3. A youth centre's team says its threat model is finished: it has a diagram and a list of 12 STRIDE threats, each written as a proper threat statement. Using the four questions, what is still missing, and when will they need to do it again?

    ??? note "Answer"
        They've answered only the first two questions. Question 3 needs a response for every threat, with accepted ones written down and owned by someone. Question 4 needs checks: does the diagram match what's built, are the responses agreed, and does each fix pass a test? They'll go round again whenever the design changes, such as when a new outside service is added.

## Further reading

- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/), the four questions, values, principles and common mistakes on one page
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html), a free step-by-step guide with the STRIDE table and the four responses
- [Microsoft: Threat Modeling Tool threats](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats), Microsoft's short descriptions of the six STRIDE categories
- [Elevation of Privilege card game](https://github.com/adamshostack/eop), Adam Shostack's free deck for finding STRIDE threats in a group (more fun than it sounds)
- [Shostack + Associates threat modelling resources](https://shostack.org/resources/threat-modeling), free articles and a whitepaper from Adam Shostack, whose book on threat modelling is widely used
