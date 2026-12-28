---
title: "Drawing a system: scenarios, use cases, flowcharts and sequence diagrams"
course: software-engineering-essentials
topic: software-engineering-basics
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 1.md (32:00 to 37:52)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 3.md (01:52 to 19:10)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 7.md (01:07 to 05:27, 35:05 to 36:12, 48:16)
  - School/Software Engineering Essentials/prosit/2 (Prosit 2 brief)
  - github.com/ASU-MICS-2028/se-company-a-capstone docs/architecture/diagrams/README.md
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/architecture/README.md (dev branch)
---

# Drawing a system: scenarios, use cases, flowcharts and sequence diagrams

## What you'll learn

Why teams draw a system before they build it, how to write a scenario, and how to read and draw three common diagrams: use case diagrams, flowcharts and sequence diagrams. You'll also learn which diagram answers which question, so you pick the right one.

## Before you start

It helps to know what a requirement is and how teams sort them, which is in [Requirements](02-requirements.md). [How software gets built](01-how-software-gets-built.md) shows where drawing fits in the life cycle: after you know what the system must do, and before anyone writes code.

## Three people, one app, three different apps

Boatemaa Asiedu runs a gas refill point in Mpraeso, up on the Kwahu ridge. She wants an app: customers order a refill on their phone, and a rider on a motorbike collects the empty cylinder and brings it back full.

She talks it through with a developer and her lead rider. Everyone nods. A week later the developer has built "pay when the rider brings the full cylinder". The rider has been telling customers they pay first. Boatemaa assumed the rider would check the valve on every cylinder before taking it, and nobody else had heard of it.

They all agreed in the meeting. They just agreed to different things, because talk lets each person fill the gaps with their own picture.

So how could a few drawings have caught this before a line of code was written?

## Why teams draw a system

A drawing forces you to commit. In a conversation you can say "then the customer pays" and move on. In a drawing the payment box has to go somewhere, before the rider leaves or after, and everyone can see where.

No single drawing shows the whole system: each answers one question. A designer draws who uses the system, a developer draws steps and decisions, and someone wiring parts together draws which part talks to which. When the team lays the drawings side by side, the gaps and the clashes show up, and you can fix them on paper, where a fix is cheap.

## Scenarios: one person, one situation

A **scenario** is a short, concrete story about one person using the system to get one thing done. It has a person, a goal, a place and a time, and it includes what goes wrong.

Here is one for the refill app:

> It's 5:40 on a Tuesday morning. A teacher at a senior high school in Mpraeso finds her gas has run out halfway through boiling water for her children's bath. She has to leave for school at 6:30. She opens the app, picks a 12.5 kg refill, and pays by mobile money. The app tells her a rider will come in about 20 minutes. The rider arrives, looks at the cylinder, sees the valve is leaking, and swaps it for one of Boatemaa's spare cylinders instead.

Read it slowly and ask "what must the system do for this to work?". Each answer is a requirement:

- The customer must be able to choose a cylinder size.
- The app must take payment by mobile money before a rider is sent.
- The app must tell the customer roughly how long to wait.
- A rider must be able to record that a cylinder was swapped, so Boatemaa's stock count stays right.

One scenario gives a handful of requirements, so you write several, such as the customer whose payment fails. [Personas and scenarios](../02-user-experience-design/03-personas-and-scenarios.md) covers writing them well.

## Use case diagrams: who uses the system, and for what

A **use case diagram** shows who uses a system and what goals they reach with it. It doesn't show order or steps. It's one of the diagrams in UML (the Unified Modelling Language, a standard set of software diagrams).

It has four parts:

- An **actor** is anyone or anything outside the system that takes part. Usually a person in a role (customer, rider), but it can also be another system, like the mobile money provider that approves payments. An actor is a role, so one person can be two actors: Boatemaa is the manager when she sets prices, and a rider on the days she delivers a cylinder herself.
- A **use case** is one goal an actor reaches, written as a short verb phrase in the actor's words: "Order a refill", not "Order processing module".
- The **system boundary** is a box around the use cases. Inside the box is what you're building. Actors stay outside it.
- **Lines** join each actor to the use cases they take part in.

Two special links come up often and are easy to mix up.

An **include** link means one use case always runs another as part of it. Every refill order includes paying by mobile money, so "Order a refill" includes "Pay by mobile money". The arrow points from the main use case to the one it includes.

An **extend** link means one use case sometimes adds to another, only when a condition holds. Swapping a damaged cylinder only happens if the rider finds a fault, so "Swap a damaged cylinder" extends "Collect the empty cylinder", with the condition written on the link. The arrow points from the extra use case to the one it adds to.

A quick test: if it happens every time, it's include. If it happens only sometimes, it's extend, and you should be able to name the condition.

Draw one small use case diagram per scenario rather than one giant one. A project usually ends up with several.

Mermaid, the text-to-diagram tool this site uses, has no use case diagram, so this one is a flowchart drawn in use case shapes: actors are boxes marked [actor] instead of stick figures, and the arrowheads are solid where UML draws them open. PlantUML (Further reading) draws the real thing.

**Figure UC-1:** what customers, riders and the manager can do with the refill app, and the outside system that takes part.

```mermaid
flowchart LR
    cust["Customer<br/>[actor]"]
    rider["Rider<br/>[actor]"]
    mgr["Manager<br/>[actor]"]

    subgraph app ["Refill app"]
        order(["Order a refill"])
        pay(["Pay by mobile money"])
        track(["Track my order"])
        collect(["Collect the empty cylinder"])
        swap(["Swap a damaged cylinder"])
        deliver(["Deliver the full cylinder"])
        price(["Set today's prices"])
    end

    momo["Mobile money provider<br/>[actor: outside system]"]

    cust --- order
    cust --- track
    rider --- collect
    rider --- deliver
    rider --- swap
    mgr --- price
    order -. "«include»" .-> pay
    swap -. "«extend»<br/>[valve leaking or cylinder dented]" .-> collect
    pay --- momo
```

Notice the label above the figure: every diagram gets an ID and a one-line description, so a team with a dozen diagrams can say "see UC-1".

A common mistake is drawing steps. Arrows going "Open app" to "Pick size" to "Pay" are a flowchart in the wrong shapes. Order belongs in the next two diagrams.

## Flowcharts: the steps and the decisions

A **flowchart** shows the steps of one process in order, and every point where the path splits.

Stick to the standard shapes so anyone can read yours:

- A rounded box (an oval or "stadium") for start and end.
- A rectangle for a step the system or a person does.
- A diamond for a decision, a question with a yes or no answer.
- A slanted box (a parallelogram) for input or output, such as a text message sent to the customer.

Arrows join them, and every arrow leaving a diamond is labelled with its answer.

Here's the wrong way first. The developer's first flowchart of Boatemaa's process was a straight line: order arrives, take payment, send rider, fill cylinder, deliver. It's tidy, and it describes the morning when nothing goes wrong. But the payment can fail, every rider can be out, and a valve can leak. This drawing has no diamonds, so it has no answer to any of those, and the code built from it won't either. A flowchart with no decisions usually means you've drawn only the happy path (the run where nothing goes wrong).

Here is the fixed version:

**Figure FC-1:** what happens to one refill order, from the moment it arrives to delivery.

```mermaid
flowchart TD
    S(["Order arrives"]) --> P{"Payment<br/>approved?"}
    P -- No --> F[/"Text customer:<br/>payment failed, try again"/] --> X(["Order closed"])
    P -- Yes --> R{"Rider free?"}
    R -- No --> W["Add order to waiting list"] --> T[/"Text customer<br/>the expected wait"/] --> Q["Wait until a rider<br/>comes free"] --> A
    R -- Yes --> A["Assign rider"] --> C["Rider collects empty cylinder"]
    C --> V{"Valve and body<br/>in good shape?"}
    V -- No --> SW["Swap for a station cylinder<br/>and record the swap"] --> FL
    V -- Yes --> FL["Fill cylinder"]
    FL --> K{"Weight matches<br/>size ordered?"}
    K -- No --> FL
    K -- Yes --> D["Rider delivers"] --> E(["Customer confirms, order done"])
```

Keep each flowchart to one process: restocking gas from the supplier would be a second flowchart.

## Sequence diagrams: who talks to whom, and when

A **sequence diagram** shows the messages that pass between the parts of a system, in time order, for one scenario.

How to read one:

- Each part (a person, an app, a server, an outside system) gets a column called a **lifeline**, and time runs downwards.
- Each arrow is a **message**: solid for a request, dashed for a reply. Number them, so people can say "step 5 is wrong".
- A box marked **alt** shows alternative paths: only one of its sections happens, depending on the condition written on each.

Again, the wrong way first. The developer's first sequence diagram stopped at "payment approved, rider assigned". But the mobile money provider can also say no (wrong PIN, not enough money), or say nothing because the network on the ridge drops. If the diagram doesn't show those, nobody decides what the app does, and the customer stares at a spinning wheel at 5:45 in the morning.

Here is the version with all three paths:

**Figure SD-1:** paying for a refill by mobile money, including a refusal and no reply.

```mermaid
sequenceDiagram
    autonumber
    actor C as Customer
    participant A as Refill app
    participant S as Refill server
    participant M as Mobile money provider
    participant R as Rider app

    C->>A: Choose 12.5 kg refill and tap Pay
    A->>S: Create order
    S->>M: Request payment
    M->>C: Prompt for PIN on her phone
    C->>M: Enter PIN
    alt Payment approved
        M-->>S: Approved
        S->>R: New job with address
        S-->>A: Paid, rider on the way
    else Payment refused
        M-->>S: Refused
        S-->>A: Payment failed, nothing charged
    else No reply within 2 minutes
        S->>M: Check payment status
        M-->>S: Current status
        S-->>A: Show the status, or ask her to wait
        Note over S,A: If approved, carry on as in the first section
    end
```

The third path matters most. When an outside system goes quiet, your system should ask it again before telling the customer anything, because the money may have left her account even though the reply got lost.

## Which diagram answers which question

Pick the drawing by the question you need answered:

| Your question | Draw this |
|---|---|
| What happens to one real person in one situation? | A scenario |
| Who uses the system, and what can each of them do? | A use case diagram |
| What are the steps of this process, and what happens at each decision? | A flowchart |
| Which parts send which messages, in what order, and what if a reply never comes? | A sequence diagram |
| What are the big parts of the system, and which connect to which? | A box-and-line diagram: a box for each part and a line for each connection |

The usual order follows the table: scenarios first, then use case diagrams from their goals, then flowcharts for processes with decisions, then sequence diagrams where parts talk and things can fail.

Then put them side by side and look for disagreements. For Boatemaa, the scenario, the first diamond in FC-1 and steps 3 to 7 in SD-1 all put payment before the rider leaves, so the argument from the opening is settled on paper.

Laying them side by side also finds a gap. FC-1 asks "Payment approved?" and has only Yes and No, but SD-1 has a third path: no reply within 2 minutes. The flowchart needs a third exit from that diamond, "No reply", leading to "Check payment status". Neither drawing alone would have shown that.

Keep diagrams as text next to the code, so they get updated with it.

## In the course

Drawing was taught in three short stretches. In the first lecture (32:00 to 37:52), design diagrams came straight after requirements: people from different backgrounds draw different diagrams, and putting them together gives the team a fuller picture to agree on before building. In Lecture 3 (01:52 to 19:10) we heard how to break a problem into scenarios and pull requirements out of each, each with its own use case diagram, and teams were told to do this for the cafeteria. As a class we then worked through a box-and-line diagram of the cafeteria's flow.

The practice came in the second prosit. Two teams had designed an inclusive ordering system for a campus cafeteria, one for students with visual impairment and one for students with ADHD, and each now turned its design into two use case diagrams, two flowcharts and two sequence diagrams. The feedback in Lecture 7 is where several of this lesson's habits come from: use the standard flowchart shapes rather than numbered boxes (01:07 to 01:41), know the difference between include and extend (02:06 to 02:32), give every diagram an ID and a one-line description (04:39 to 05:27), and draw alternative paths and number the messages in sequence diagrams (36:02, 48:16). One team was praised for drawing the screen reader as an outside actor in its use case diagram (02:47). There are no public repos for the prosits.

In the final project, both companies drew diagrams as Mermaid text in their repos:

- Company A drew two use case diagrams for Twɛn, their virtual queue for outpatient departments (one for patients and outside systems, one for clinic staff), and four sequence diagrams. Every figure has an ID and a line naming the requirements it covers. [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B's system context view of Nkenten AutoCare shows three kinds of people (drivers, mechanics and Nkenten admins) and five outside systems, from manufacturers' maintenance guides to a shared USSD gateway. It's a context view, not a use case diagram: one box for the whole system, with the people and outside systems around it. Each person's box lists what they do in one line, so it covers the same ground as a use case diagram's actors, but with no separate use cases and no include or extend links. [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- A drawing makes you commit, so disagreements show up before the code does. Each diagram answers one question.
- A scenario is a concrete story of one person in one situation, and a source of requirements.
- A use case diagram shows actors and their goals, with no order. Include happens every time, extend only under a named condition.
- A flowchart shows the steps and decisions of one process, in standard shapes. A flowchart with no diamonds probably shows only the happy path.
- A sequence diagram shows numbered messages between parts over time. Use alt sections for refusals and for replies that never come.
- Give every diagram an ID and a one-line description.

**Definitions**

- **Scenario**: a short, concrete story of one person using the system to reach one goal in one situation.
- **Actor**: a role outside the system that takes part in it, either a person or another system.
- **Use case**: one goal an actor reaches with the system, written as a verb phrase.
- **Include**: a link meaning one use case always runs another as part of it.
- **Extend**: a link meaning one use case adds to another only when a stated condition holds.
- **Flowchart**: a diagram of the steps and decisions in one process, in order.
- **Sequence diagram**: a diagram of the messages passed between parts of a system, in time order, for one scenario.

**Practice questions**

1. Boatemaa wants to know what happens when two riders tap "accept" on the same job at the same moment. Which diagram would you draw to answer her, and why not a use case diagram?

    ??? note "Answer"
        A sequence diagram, because the question is about messages and their order: two rider apps send "accept", the server gets them one after the other, and the second rider must get "job already taken". A use case diagram only shows that riders can accept jobs. It has no order, so it can't show the clash.

2. A classmate's use case diagram has "Customer" joined to "Order a refill", with an «extend» arrow from "Apply a loyalty discount" to "Order a refill" and no condition on it. Another «extend» arrow goes from "Pay by mobile money" to "Order a refill". What would you change?

    ??? note "Answer"
        The discount only happens sometimes, so extend is right, but it should name its condition on the link, such as "[customer has ordered 10 times]". Paying happens on every order, so it should be an «include», pointing from "Order a refill" to "Pay by mobile money".

3. Here is a flowchart for a rider's shift, written as text: "Start shift, check phone for jobs, go to the job, come back, end shift." What is missing, and what is one decision you would add?

    ??? note "Answer"
        It has no decisions, so it assumes there's always a job and nothing goes wrong. Add "Any jobs waiting?": Yes leads to "Go to the job", No leads to "Wait at the refill point" and back to checking. "Customer at home?" on arrival would also work.

## Further reading

- [Mermaid: flowchart syntax](https://mermaid.js.org/syntax/flowchart.html), with every shape.
- [Mermaid: sequence diagram syntax](https://mermaid.js.org/syntax/sequenceDiagram.html), including numbering and alt sections.
- [PlantUML: use case diagrams](https://plantuml.com/use-case-diagram), with proper actor figures and ovals.
- [uml-diagrams.org: use case diagrams](https://www.uml-diagrams.org/use-case-diagrams.html), on actors, include and extend.
