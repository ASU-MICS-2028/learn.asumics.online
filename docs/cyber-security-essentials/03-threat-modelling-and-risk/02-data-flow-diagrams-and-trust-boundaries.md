---
title: "Data flow diagrams and trust boundaries"
course: cyber-security-essentials
topic: threat-modelling-and-risk
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 6.md (05:49 to 06:24 TMT download and the Mac virtual machine guide; 22:24 to 25:14 DFDs and trust boundaries, 22:38 assets come first; 32:34 to 34:40 a three-boundary example and the tool generating threats; 34:50 to 36:18 reduction analysis and its five key concepts; 37:05 to 49:48 sample questions per component; 58:16 to 58:45 scope, and a wrong DFD gives wrong threats; 61:05 to 66:32 TMT demo in a Windows 11 virtual machine (61:19); 66:42 to 68:41 DFD vocabulary, zones, STRIDE on one flow, threat statements)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (38:45 to 39:59)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 1.md (20:42 to 25:53)
  - School/Cyber Security Essentials/lectures, Threat Modelling Process deck (slides 2, 5, 6, 8) and L04 Threat Modelling deck (slides 15 to 24, 29)
  - School/Cyber Security Essentials/prosits/2, Threat Modelling and Risk Analysis Lab brief (Part B, tool line)
  - School/Cyber Security Essentials/prosits/Mock Final Exam, instruction sheet (STRIDE and DFD task, shape only)
  - learn.microsoft.com/en-us/archive/msdn-magazine/2006/november/uncover-security-design-flaws-using-the-stride-approach (Hernan, Lambert, Ostwald and Shostack; DFD symbols, Figure 5 threats per element, DFD rules of thumb, flows inside a boundary)
  - learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-getting-started and threat-modeling-tool (SecureDesignStudio; free download, Windows desktop app, SDL TM Knowledge Base template, Analysis view, threat states, Full Report)
  - cheatsheetseries.owasp.org Threat Modeling Cheat Sheet; owasp.org/www-community/Threat_Modeling_Process (DFD elements, privilege boundary, hierarchical DFDs)
  - ~/Projects/Technical/ashesi/threatsketch/README.md and docs/coming-from-tmt.md
---

# Data flow diagrams and trust boundaries

## What you'll learn

How to draw a system as a data flow diagram (DFD), where its trust boundaries go, why threats gather on the arrows that cross them, how much detail to draw, and how to walk STRIDE over it one element at a time, by hand or in a tool.

## Before you start

Read [Threat modelling with STRIDE](01-threat-modelling-and-stride.md) first: this lesson uses the six STRIDE letters without re-explaining them. [Attack surface and defence in depth](../01-security-foundations/03-attack-surface-and-defence-in-depth.md) covers the ways into a system, and Cloud Computing's [Security goals and who is responsible for what](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md) first marks trust boundaries on a drawing. If you've never drawn a system before, Software Engineering's [Drawing a system](../../software-engineering-essentials/01-software-engineering-basics/03-modelling-a-system.md) teaches use cases, flowcharts and sequence diagrams; we won't repeat them here.

## Thirty-eight worries and a weekend

Mr Ayinbisa Akolgo is the veterinary officer in Garu, in the Upper East Region. Traders truck cattle south from the area, and his office gives each truck a movement pass saying the animals were vaccinated. The pass is a carbon-copy slip, and officers at road checkpoints can't tell a real slip from a copied one.

So the district is trying an app called HerdPass. Technicians record each vaccination on their phones against the animal's ear-tag number, even in villages with no signal. A trader asks for a pass on a web page, HerdPass checks that every tag on the list was vaccinated, and the pass code comes back by SMS. At a checkpoint, an officer types the code into a verify page to see whether it's real.

Before launch, the regional office asks Mr Akolgo for a threat model. He and the developer write down every worry they can think of: 38 by Saturday evening, in no order, from "someone steals a technician's phone" to "the server runs out of disk".

Which of the 38 should he look at first, and how can he tell whether the list has missed a whole part of the system?

## The first drawing: a flowchart

```mermaid
flowchart LR
    A["Technician vaccinates"] --> B["Record saved"] --> C["Trader asks for pass"] --> D["Pass issued"] --> E["Officer checks pass"]
```

The developer's flowchart is correct, but only shows the order of steps. "Record saved" hides whether the record is on the phone, the server or both, and who is in charge of each.

## The elements of a DFD

A **data flow diagram** draws every person or outside system that sends or takes data, every piece of code that handles it, every place it rests, and the arrows between them. Threat modelling adds boundaries.

| Element | What it is | At HerdPass | Symbol in the 2006 Microsoft article |
|---|---|---|---|
| External entity (the article says "interactor") | A person or outside system that sends data in or takes it out, which your system doesn't control | Technician, trader, checkpoint officer, SMS company | Rectangle |
| Process | Code that takes data in and acts on it | Field app, sync service, pass service, verify page | Circle |
| Data store | Where data rests: a database, a file, a phone's storage | The phone's offline queue, vaccination records, passes, audit log (who did what, when) | Two parallel lines (a cylinder below) |
| Data flow | Data moving one way between two elements | "tag numbers, vaccine batch" | Arrow, labelled |
| Trust boundary | A line where the people in charge change, so one side can't take the other's word for what arrives | Between the phone and the server | Dotted line |

Name every element by what it is ("Pass service", never "P1"), and label every arrow with the data it carries, so nobody has to guess.

## Drawing HerdPass

Rectangles are external entities, circles processes, cylinders data stores, and each dashed box a trust boundary.

```mermaid
flowchart LR
    subgraph outside["People"]
        TECH["Technician"]
        TRADER["Trader"]
        OFF["Checkpoint officer"]
    end
    subgraph phone["Technician's phone"]
        APP(("Field app"))
        Q[("Offline queue")]
    end
    subgraph server["HerdPass server"]
        SYNC(("Sync service"))
        PASS(("Pass service"))
        VERIFY(("Verify page"))
        VAX[("Vaccination records")]
        PASSES[("Passes")]
        LOG[("Audit log")]
    end
    subgraph sms["SMS company"]
        GW["SMS gateway"]
    end
    TECH -- "tag numbers, vaccine batch" --> APP
    APP -- "unsent records" --> Q
    Q -- "unsent records" --> APP
    APP -- "records, when online" --> SYNC
    SYNC -- "checked records" --> VAX
    TRADER -- "pass request, tag list" --> PASS
    PASS -- "look up tags" --> VAX
    PASS -- "new pass" --> PASSES
    PASS -- "who asked, what was issued" --> LOG
    PASS -- "code, trader's number" --> GW
    GW -- "pass code SMS" --> TRADER
    OFF -- "pass code" --> VERIFY
    VERIFY -- "look up code" --> PASSES
    VERIFY -- "valid or not, head count" --> OFF
    style outside stroke-dasharray: 5 5
    style phone stroke-dasharray: 5 5
    style server stroke-dasharray: 5 5
    style sms stroke-dasharray: 5 5
```

The 38 worries mention a stolen phone, but not that the server believes whatever the phone sends. Drawing the phone as its own zone shows it: the arrow from the field app to the sync service crosses from a device HerdPass doesn't control into a server it does.

The SMS gateway is really code, but HerdPass can't see inside it, and the Microsoft article draws the far side of a boundary as external interactors. Its arrow to the trader joins two external entities, which a strict DFD would drop; it stays because the code reaching the right phone is part of what HerdPass promises.

Draw a boundary between two elements whenever different people run them, or one runs with rights the other lacks. HerdPass has four zones: the people, the phone, the server (a rented machine the district runs) and the SMS company.

## Why threats gather at the crossings

Count the arrows that cross a dashed box. Seven of the fourteen do: technician to field app, field app to sync service, trader to pass service, pass service to SMS gateway, SMS gateway to trader, and both arrows between the checkpoint officer and the verify page. When Mr Akolgo pins each worry to the box or arrow it's about, 22 of the 38 are about those seven arrows.

Inside one zone, the same people run both ends of an arrow under the same rules, so each can mostly assume the other behaves. At a crossing that breaks. The pass service can't see the trader's phone, so anything in the request could be made up. Microsoft's threat modelling authors noted that threats often appear only when systems are joined, because joining them breaks something each part assumed.

So at every crossing ask who sent this, whether it was changed on the way, and whether the receiver checks it again. That gives Mr Akolgo his order: the seven crossings first.

Arrows inside a zone still count, for less: the same article says to spend effort where the exposure is greater, since anything can fail.

## Levels of detail

DFDs are drawn in levels. A **context diagram** (sometimes called level 0) draws the whole system as one process with only the external entities around it, which fixes the scope.

```mermaid
flowchart LR
    TECH["Technician"] -- "vaccinations" --> H(("HerdPass"))
    TRADER["Trader"] -- "pass request" --> H
    H -- "code, number" --> GW["SMS company"]
    GW -- "pass SMS" --> TRADER
    OFF["Checkpoint officer"] -- "pass code" --> H
    H -- "valid or not" --> OFF
```

The big diagram above is level 1: the main processes and stores, with boundaries. Level 2 opens up one process. Go deeper only where it changes the threats.

The Microsoft article's rules of thumb catch most drawing mistakes:

- Data doesn't appear from nowhere or vanish, so every store needs a writer and a reader. Look at the audit log above: the pass service writes it and nothing reads it. The next version needs a reader, such as a monthly report to the regional office.
- Data always moves through a process: a notebook can't flow straight into a database, and whatever types it in can be attacked.

## Walking STRIDE over the diagram

Walking the diagram gives each kind of element a fixed set of STRIDE questions, so fewer threats get skipped than by brainstorming. This is Figure 5 of the 2006 Microsoft article:

| Element | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| External entity (interactor) | yes | | yes | | | |
| Process | yes | yes | yes | yes | yes | yes |
| Data store | | yes | | yes | yes | |
| Data flow | | yes | | yes | yes | |

You can't tamper with a trader, but you can pretend to be one, and a trader can deny asking for a pass. A process does the work, so all six apply. Stores and flows only hold or carry data, so ask whether it can be changed, read or blocked. Figure 5 gives stores no R, but later versions of the table, such as the one in Adam Shostack's book *Threat Modeling* (2014), add it for stores that hold logs, since a wiped or rewritten log lets someone deny what they did.

For HerdPass that's 86 checks (4 entities times 2 letters, 4 processes times 6, and 4 stores plus 14 flows times 3). Most take seconds. Start at the crossings.

The arrow from checkpoint officer to verify page (a data flow, outside to server):

- T and I: could someone on the network change or read the code or the answer on the way? Only if the page doesn't use HTTPS, the encrypted form of a web connection, so check that it does.

The verify page (a process):

- I: pass codes run HP-000101, HP-000102 and so on, so anyone can try the next one and see other traders' passes. Use long random codes, and show only "valid or not" and the head count.
- D: if the page is down at 6 am, when the trucks leave, nobody can check. Decide in advance what officers do then.

The trader (an external entity):

- S: anyone with a trader's name and number can ask for a pass in their name, so make traders sign in.
- R: a trader stopped with 40 head says he asked for 25. Log every request with who asked.

The pass service (a process) gets all six, and E, elevation of privilege, matters most. If it believes what the request says about vaccination instead of checking each tag against the records, the trader has given himself the power to issue passes.

The offline queue (a data store on the phone):

- T: anyone holding the phone could add fake records before it syncs. So the sync service, at the crossing, checks each one: is this technician signed in, and was this vaccine batch issued to them? That fix adds a "vaccine batches" store to the diagram.

The course wrote each finding as a threat statement, a four-part form naming the actor, the action, the component and the impact: "a trader holding a technician's lent phone adds 30 fake records to the offline queue, so HerdPass issues passes for unvaccinated cattle". [Measuring risk](03-measuring-risk.md) scores statements like that.

## Drawing it in a tool

Microsoft's **Threat Modeling Tool** (TMT) is a free Windows desktop app. You drag stencils (ready-made shapes such as a web application or a SQL database) onto a canvas, join them and draw trust boundaries as red dotted lines. For general models, Microsoft's guide says to pick the SDL TM Knowledge Base template (SDL is Microsoft's Security Development Lifecycle). Analysis view then lists the threats generated from the diagram, by STRIDE category. You give each a state (Not Started, Needs Investigation, Not Applicable or Mitigated) and a justification, then print a Full Report.

**ThreatSketch** is a free, open-source app in TMT's style, built by students of the class, under the MIT licence (anyone may use, change and share it). It runs in the [browser](https://elikplimsunu.github.io/threatsketch/) and on macOS, Windows and Linux. Its README says the stencils and rules come from TMT's SDL TM Knowledge Base template, and threats appear as you draw, depending on the stencils, their properties and which trust boundaries each flow crosses. It has the same states, report and files as TMT, and nothing is uploaded: the threat engine runs on your computer. Against one real model built in TMT 7.3, it gave the same 54 threats.

Try either: draw the whole level 1 HerdPass diagram with its four boundaries, and compare the threats with your walk. The tool knows stencils, not the job, so it won't say that phones get lent to family.

## In the course

Lecture 6 taught this. From 22:24 to 25:14 it said threat modelling starts by drawing how data moves, then corrected itself at 22:38: you identify the assets first. At 32:34 it walked through an example with three trust boundaries and said the tool generates threats from the diagram (34:15 to 34:40). At 58:16 it warned that a wrong or incomplete DFD gives wrong threats. From 66:42 to 68:41 it named the DFD vocabulary and the untrusted and controlled zones, and applied STRIDE to one flow.

The same session was a TMT lab. At 05:49 the lecturer pointed to the download and an install guide for Mac users on setting up a virtual machine; from 61:05 to 66:32 he showed TMT in a Windows 11 virtual machine. The lab, on a university mobile banking app, asked for a readable DFD with labelled trust boundaries.

We also drew DFDs in the ProSits on a fictional label and logistics company. In ProSit 1, one group said every line crossing a boundary should be checked, though most were normal work, and marked the suspicious ones in red (38:45 to 39:59). In ProSit 2, the lecturer asked a group to show on their DFD where things went wrong; their labels, P1, P2 and B1 to B3, meant nothing to a reader such as a CEO (20:42 to 25:53). The mock final also asked for a DFD with STRIDE.

## Revision

**Key points**

- A flowchart shows steps in order. A DFD shows where data comes from, where it goes, where it rests and who is in charge of each part, with trust boundaries wherever the people in charge change.
- Threats gather where flows cross boundaries, because the receiver can't take the sender's word. Check crossings first, but not only crossings.
- A context diagram fixes scope; go deeper only where it changes the threats. Name every element and label every arrow.
- STRIDE per element: S and R for external entities, all six for processes, T, I and D for stores and flows.

**Definitions**

- **Data flow diagram (DFD)**: a drawing of a system's external entities, processes, data stores and the data flowing between them.
- **External entity**: a person or outside system that sends data in or takes it out, and that your system doesn't control.
- **Trust boundary**: a line on a DFD where the people in charge change, so one side can't take the other's word for what arrives.
- **Context diagram**: the top-level DFD, with the whole system as one process and only the external entities around it.

**Practice questions**

1. A tyre-repair stand in Chiana keeps its queue on a tablet. A customer types their phone number and number plate into the tablet, which sends them to a queue service on a rented server; the service saves each job in a database. The mechanic marks the job done on the tablet. Name the elements and say where the trust boundaries go.

    ??? note "Answer"
        External entities: customer and mechanic. Processes: tablet app and queue service. Data store: jobs database. Flows: number and plate from customer to app, "done" from mechanic to app, jobs from app to service, service to database. Boundaries: between the people and the tablet, and between the tablet (anyone at the stand can pick it up) and the server.

2. Using STRIDE per element, which letters do you check for (a) the jobs database, (b) the customer, (c) the queue service? Give one threat for (b).

    ??? note "Answer"
        (a) T, I and D. (b) S and R. (c) All six. For the customer: someone types another person's plate and phone number, then collects that person's repaired tyre (spoofing), or a customer says they never booked a job that was done (repudiation).

3. A developer draws one trust boundary round all of HerdPass, phone, server and SMS company together, saying "everything inside is ours". What does the diagram hide, and which threat would the walk miss?

    ??? note "Answer"
        The crossings between phone, server and SMS company, so the sync looks like a trusted internal flow. The walk would then miss fake records added to the offline queue on a lent phone.

## Further reading

- [Uncover Security Design Flaws Using the STRIDE Approach](https://learn.microsoft.com/en-us/archive/msdn-magazine/2006/november/uncover-security-design-flaws-using-the-stride-approach), by Hernan, Lambert, Ostwald and Shostack (MSDN Magazine, 2006)
- [Getting started with the Microsoft Threat Modeling Tool](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-getting-started), Microsoft's walkthrough
- [Microsoft threat modeling tools](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool), which also describes SecureDesignStudio, Microsoft's open-source, browser-based tool
- [ThreatSketch](https://github.com/ElikplimSunu/threatsketch), the open-source TMT-style app, and its [web version](https://elikplimsunu.github.io/threatsketch/)
- [OWASP Threat Dragon](https://owasp.org/www-project-threat-dragon/), another free threat-modelling tool
- [Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html), from OWASP
