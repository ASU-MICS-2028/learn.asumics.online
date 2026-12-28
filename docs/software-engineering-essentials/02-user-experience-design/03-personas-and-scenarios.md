---
title: Personas and scenarios that people can picture
course: software-engineering-essentials
topic: user-experience-design
order: 3
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 2.md (35:48 to 36:00, 80:23 to 83:12)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 4.md ([2:23 to 3:28])
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 7.md (summary)
  - School/Software Engineering Essentials/Quiz 1 rubric (Question 3 marking only)
  - github.com/ASU-MICS-2028/se-company-a-capstone (docs/ux/personas.md and the 6 Dec personas change note)
  - github.com/ASU-MICS-2028/se-company-b-capstone (docs/requirements/ux-and-requirements.md, docs/scrum/sprint-4-retro.md)
  - nngroup.com articles on personas, persona types and mapping a user's steps
---

# Personas and scenarios that people can picture

## What you'll learn

What a persona is and isn't, what goes into one, and the difference between a quick guess at a user and one built from research. You'll also write scenarios, map a user's steps, and use all of it to settle design arguments.

## Before you start

Read [What UX design is, and why the user comes first](01-what-ux-design-is.md). It helps to have seen use case diagrams in [Drawing a system](../01-software-engineering-basics/03-modelling-a-system.md), but you can follow this lesson without it.

## Five people, five different farmers

A small palm-oil mill in Kade wants an app. Farmers bring in their fresh palm fruit, and on busy mornings the queue at the gate runs for hours. Fruit sits in the sun on the back of a hired truck, and the mill pays less for fruit that has waited too long. The owner wants farmers to see the day's price and book a time to drop off.

Five of you sit down to design it. Someone says, "The farmer will want a map of the mill." Someone else says, "The farmer won't have data for a map." A third says, "The farmer's son will do all of this for him anyway."

All three mean "the farmer", each pictures a different person, and the meeting goes round in circles.

This lesson's answer is a persona, plus a few short stories about that persona using the app.

## What a persona is

A **persona** is a made-up person who stands for a group of real users. You give them a name, a face, an age, a situation and, most of all, goals and frustrations. The team can then ask "would she do this?" about one specific person, instead of arguing about an average farmer who doesn't exist.

The person is made up, but the details aren't. Every goal, habit and complaint in a good persona comes from something you saw or heard from real users: an interview, a visit, a survey answer, a published study. You pour those findings into one believable person so people can keep them in their heads.

A persona isn't a stereotype. "Older farmers don't use phones" is a belief. If your research found that most farmers at the gate use mobile money every week, your persona does too, whatever the team assumed.

It isn't a market segment ("oil palm farmers aged 40 to 65" says nothing about what anyone is trying to get done), and it isn't a real person. Copying one interviewee's name, photo and story exposes someone who trusted you and ties the design to one person's quirks. A persona blends what several people told you.

## What goes in one

Here is the wrong way first. A team in a hurry writes this:

> Farmer Yaw, 55. Not tech-savvy. Likes things simple. Wants good prices.

Everyone nods, and nothing in it can settle an argument. Every user "likes things simple" and "wants good prices". "Not tech-savvy" is a guess, and it doesn't say which technology. A team could use this persona to defend any design.

Now suppose the team spends two mornings at the mill gate and talks to nine farmers and two of the clerks who weigh the fruit. (The visits and people in this example are invented for this lesson.) They write this:

| Part | Akyiaa Konadu, primary persona |
|---|---|
| Picture | A stock photo or drawing of a woman in her late fifties (never an interviewee's photo) |
| Who | 58, grows oil palm on four acres outside Kade, has sold to the mill for eleven years |
| Device and data | A button phone for calls and mobile money. A grandson in Koforidua sets up anything new for her on weekend visits |
| Language | Speaks Twi. Reads prices and short words; long English texts are hard |
| Goals | Know the price before she pays a truck to carry her fruit. Get her fruit weighed before it loses value. Be paid the same day |
| Frustrations | Paying for a truck, then hearing at the gate that the price has dropped. Waiting at the gate till noon. Not knowing if the weighbridge is working |
| In her words | "If I knew the queue was long, I would cut tomorrow instead." |
| Backed by | 7 of the 9 farmers had button phones; 8 named the queue as their biggest problem; both clerks said the weighbridge breaks about once a month |

The "Backed by" row matters most. It points each claim back to what the team found, so a sceptic can check it. Without it, a persona slides back into the team's opinion with a photo attached. A name and a face help too: "Akyiaa can't see a map on her phone" ends an argument faster than "some users may lack smartphones".

Leave out details that won't change a decision. Akyiaa's favourite food doesn't help you design a booking app; her phone and her language do.

### Primary and secondary personas

Most products have more than one kind of user. The mill app also has the clerk who weighs fruit and checks bookings. So the team writes a second persona: Baffour Okyere, 33, a weighbridge clerk who uses the mill office laptop and a smartphone, who mostly wants fewer shouting matches about who arrived first.

Pick one **primary persona**: the person the design must work for above all. When Akyiaa's needs and Baffour's clash, Akyiaa wins, because the app exists to get her fruit in on time. The others are **secondary personas**: you keep them happy where that doesn't hurt the primary persona.

## Proto-personas and research-based personas

Sometimes you can't do research first: the deadline is next week, or you can't reach users yet. Teams then write a **proto-persona**: a persona built from what the team already believes, written down early so the beliefs can be checked.

That's fine, as long as you're honest about it. Writing "we think Akyiaa has a button phone" turns a vague belief into a claim someone can go and test. Label it as an assumption and list what you'd need to find out.

A **research-based persona** is one where every important claim has a source. You usually get there like this:

1. Talk to real users, or watch them, and write down what they do and say.
2. Group people by what they do and what they're trying to get done, not by age or gender. "Farmers who hire a truck" and "farmers who bring fruit on a tricycle" may need more different things than men and women do.
3. Write one persona per group that matters, marking where each detail came from.
4. Show it to a few users, or to staff who meet users every day, and ask if it rings true.

## Scenarios: the persona in a story

A persona describes a person. A **scenario** describes that person trying to get something done: a short story with a goal, a setting, the steps they take and how it ends. You write it in plain words, before you design any screens.

Here's one for Akyiaa:

> It's Thursday evening and Akyiaa's farmhands have cut about a tonne of fruit. Before she calls the truck driver, she dials the mill's short code on her button phone. The menu tells her today's price and says the gate is quiet before 9 a.m. tomorrow. She books the 7:30 slot and gets a text with a four-digit booking number. On Friday the truck arrives at 7:20. Baffour types in her number, the fruit is weighed by 7:45, and the money reaches her mobile money wallet before she gets home.

The requirements hiding inside are a USSD menu (the text menus you reach by dialling codes like `*123#`), a daily price, bookable slots, a text with a booking number, a screen for the clerk and a mobile money payment. The [modelling lesson](../01-software-engineering-basics/03-modelling-a-system.md) shows how the goals in scenarios like this become use cases.

Write scenarios where things go wrong, too. The weighbridge breaks on Friday morning. Akyiaa's truck is an hour late and misses her slot. She has no network at the farm. These stories find the gaps that a smooth story hides.

Keep scenarios about goals, not buttons. "Akyiaa taps Book" assumes a touchscreen she doesn't have. "Akyiaa books a slot" leaves the design open.

## Mapping a user's steps

A scenario is one story. Sometimes you want the whole experience laid out stage by stage, with how the person feels at each point, drawn as a map of the user's steps (UX teams call this a journey map, which is the name in the reading). <!-- avoid-ok: proper name -->

For each stage you note what the person does, how they feel and where it hurts. An **as-is** map shows how things work today, and a **to-be** map shows them with your product. Draw the as-is map first: it shows where the real pain is.

Here is Akyiaa's as-is map, with no app:

```mermaid
flowchart LR
    A["Fruit is cut<br/>(Thursday)"] --> B["Hires a truck<br/>(pays up front)"]
    B --> C["Drives to the mill<br/>(price unknown)"]
    C --> D["Queues at the gate<br/>(2 to 4 hours)"]
    D --> E["Fruit weighed"]
    E --> F["Paid, sometimes<br/>days later"]
    C -.- P1["Pain: may find<br/>the price has dropped"]
    D -.- P2["Pain: fruit loses<br/>value in the sun"]
    F -.- P3["Pain: chasing<br/>payment"]
```

The pains sit at the price, the gate and the payment, so that's where the app should help. Cutting the fruit and hiring the truck aren't problems an app can fix, and an honest map says so. If your to-be map still has a long painful stretch, the design hasn't solved the problem yet.

## Using personas to make decisions

A persona earns its keep when it settles an argument. Go back to the meeting at the start.

"The farmer will want a map." Akyiaa has a button phone, and so did 7 of the 9 farmers the team met (in our made-up visits). So the first version is a USSD menu and text messages, and the map waits.

"The farmer's son will do it." Akyiaa's grandson sets things up on weekend visits, but he isn't there on Thursday evening when she needs to book. So booking has to work for Akyiaa herself, with prices and a few short words she can read.

Our class was taught to sum up each persona's needs in one sentence, in the shape agile teams use for user stories (covered in the lesson on [backlogs, user stories, sprint goals and estimating](../03-agile-and-scrum/03-backlogs-user-stories-and-estimates.md)): "As [the persona, with name and a detail or two], I want [the key features] so that [the goal]." For Akyiaa:

> As Akyiaa, a 58-year-old oil palm farmer with a button phone, I want to see today's price and book a drop-off time by dialling a short code, so that I don't pay for a truck trip that ends in a long queue or a lower price.

## Common mistakes

- Writing the persona once and never mentioning it in a design meeting again.
- Leaving out people with a disability or older phones as "a small group". The [inclusive design lesson](02-inclusive-and-accessible-design.md) explains why they matter.
- Letting the persona change between documents, so the Akyiaa in the scenarios has a smartphone and the Akyiaa in the requirements doesn't.

## In the course

Personas were taught mostly through feedback on our work. In the first problem, an inclusive ordering system for a campus cafeteria for students with visual impairment or ADHD, each team wrote personas and user journeys. When the teams presented, one was told their persona needed a picture so the audience could relate to the person (Lecture 2, 35:48). Later in the same session the teams were asked to formalise their personas in the "As [named person, age], I want ..., so that ..." shape used above (Lecture 2, 80:23 to 83:12). Lecture 4 (2:23 to 3:28) repeated the point about a name and enough detail, and a later presentation was praised for keeping one persona the same throughout (Lecture 7). Quiz 1 then asked for personas and scenarios, and its marking gave credit for personas built on what real users do, and for explaining how personas cut down guesswork.

In the final project, both companies wrote personas, and between them they show both kinds.

- Company A, building Twɛn (a virtual queue for outpatient departments), wrote three fictional personas in which every goal, frustration and device cites where it came from: one of their two interviews, a survey question or research finding, a requirement, or a published reference. Each persona has a "Backed by" line listing those sources. [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B, building Nkenten AutoCare (service reminders and checked mechanics for drivers in Accra), wrote personas for a driver, a mechanic and an admin. Their Sprint 4 retrospective records the planned interviews with two drivers and one mechanic as not done, and says the personas still rest on assumptions. Their requirements document says the same: "The personas are assumptions until we interview two drivers and one mechanic." That's what this lesson calls a proto-persona. [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- A persona is a made-up user built from research, with a name and a face.
- Include what changes decisions, and where each claim came from.
- A proto-persona is a labelled guess, to be checked with real users.
- The primary persona wins when needs clash.
- A scenario is a short story of a persona reaching a goal; it pulls out requirements.
- Map the user's steps as they are today before designing the new ones.

**Definitions**

- **Persona**: a fictional but realistic person, built from research about real users, that a team designs for.
- **Proto-persona**: a persona built from the team's own assumptions before or without research, to be checked later.
- **Primary persona**: the one persona whose needs come first when needs clash.
- **Secondary persona**: another user the design should also serve, as long as that doesn't hurt the primary persona.
- **Scenario**: a short story, in plain words, of a persona trying to reach a goal with the product.
- **Map of the user's steps**: a drawing of every stage a person goes through to reach a goal, with what they do, how they feel and where it hurts.
- **As-is and to-be maps**: a map of the user's steps showing how things work today, and one of how they will work with the product.

**Practice questions**

1. A team's persona reads: "Edem, 23, student, loves tech, always on his phone, wants things fast." What's wrong with it, and how would you fix it?

    ??? note "Answer"
        It's a stereotype with no sources, and every detail is too vague to settle a decision ("wants things fast" is true of everyone). Talk to real users, then swap the vague traits for ones that affect the design (his actual phone and data, what he's trying to get done, what annoys him) and note where each came from. With no time for research yet, label it a proto-persona and list what needs checking.

2. You're designing an app for a lorry station where passengers can see which bus leaves next. Write one short scenario, then list the requirements you can pull out of it.

    ??? note "Answer"
        Many answers work. For example: "Esinam arrives at the station at 6 a.m. with a heavy bag. She checks her phone, sees the next Kumasi bus leaves at 6:40 with 4 seats left, pays for a seat by mobile money and gets a text with her seat number. At the loading bay, the driver's mate checks the number." Requirements: show the next departure and seats left on each route; take mobile money; text a seat number; let the driver's mate check it. A good answer keeps to Esinam's goal and doesn't name buttons or screens.

3. Your team wrote personas in week 1 from what you believed. In week 4 you've done four interviews, and two of them disagree with your primary persona. What should you do?

    ??? note "Answer"
        Update the persona: the week 1 version was a proto-persona all along. Change the details the interviews contradict, add the sources, and check whether any design decision rested on the old version. If the interviews also disagree with each other, you may have two kinds of user, or you may need a few more conversations.

## Further reading

- [Personas make users memorable for product team members](https://www.nngroup.com/articles/persona/), Nielsen Norman Group on what personas are for
- [3 persona types: lightweight, qualitative, and statistical](https://www.nngroup.com/articles/persona-types/), on assumption-based and research-based personas
- [An introduction to mapping a user's steps](https://www.nngroup.com/articles/journey-mapping-101/), from Nielsen Norman Group
- [Start by learning user needs](https://www.gov.uk/service-manual/user-research/start-by-learning-user-needs), the UK government's guide to finding out what users need before you design
