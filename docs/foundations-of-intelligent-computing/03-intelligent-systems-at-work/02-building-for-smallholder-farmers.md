---
title: Building an intelligent system for smallholder farmers
course: foundations-of-intelligent-computing
topic: intelligent-systems-at-work
order: 2
video: {type: mixed, youtube: null}
sources:
  - "KB transcript of the agritech founder's talk (Tue 1 Sep), general engineering points only, checked at L20 (start from the buyer), L29 and L38 (one service on several interfaces, including a call in the local language and people on the ground), L56 to L60 (a rules-based model first, then AI decision support for farmers and staff), L57 (credit scoring from farm activity data), L64 (traceability built from the platform's own records), L104 to L106 (now a modular monolith, after rewrites), L116 to L117 and L237 (data from satellites, drones, weather stations, soil probes and an open soil model), L244 (protocols translated into local languages), L256 (data quality and the cost of cleaning, poor connectivity, building for offline and caching), L285 (farmers don't know or care that it is AI); none of the talk's examples, figures, partners or wording used, speaker not named"
  - "KB PROSIT Capacity Building Group Recording (Transcribed).md, L583 and L589 (our group's action plan included preparing questions for the experts); described in general terms, no names or words"
  - "KB Post Seminar Feedback Forms.md, reflection form p1, outcome 3 only (analyse applications in domains such as agriculture)"
  - "~/Projects/School/lessons/foundations-outline.md row 03 02 and ruling 3(a); foundations-taught.md table B row on building for smallholder farmers, C1 (talk examples avoided), C2"
  - "Complete Farmer public site, completefarmer.com, /products/grower and /products/buyer (read 29 Dec 2026; meta description, connects growers, buyers and vendors with technology, support and market access across Ghana and beyond; products CF Grower, CF Buyer, CF Storefront; grower page, on-field agronomic support, verified buyers secured before harvest; buyer page, traceability, crops grown to a buyer's specifications; no figures used)"
  - "Iowa State University Extension, Yard and Garden FAQ, When should I harvest okra?, yardandgarden.extension.iastate.edu/faq/when-should-i-harvest-okra (read 29 Dec 2026; pods at 2 to 4 inches, often every other day at peak, pods over 5 inches tough and stringy, pods left on the plant reduce further flowering)"
  - "Wikipedia, Busunu (town in West Gonja Municipality, Savannah Region) and Gonja language (also called Ngbanyito), read 29 Dec 2026"
  - "Zinkevich, M., Rules of Machine Learning, developers.google.com/machine-learning/guides/rules-of-ml (Rule 1, launch without ML; Rule 2, metrics first), read 29 Dec 2026"
  - "Fowler, M., MonolithFirst (3 June 2015), martinfowler.com/bliki/MonolithFirst.html (successful microservice systems mostly started as a monolith that was broken up; the cost of running many services slows a team), read 29 Dec 2026"
  - "Ramatu Seidu, the Busunu service, its team, field helper, Mrs Kande, growers A to D, every figure in the story and the Mpaha question are invented"
---


# Building an intelligent system for smallholder farmers

## What you'll learn

Where to start when you build a service for small farmers, how they reach it, when rules are enough and when AI helps, and two engineering choices (saving offline, one program with walls inside) that keep a small team going.

## Before you start

[What an intelligent system is: more than a model](../02-what-intelligent-systems-are/01-what-an-intelligent-system-is.md) explains that the model is only one part of the system. [When a problem needs an intelligent system](../02-what-intelligent-systems-are/02-when-a-problem-needs-one.md) explains why simple rules often come first. This lesson puts both to work on a farm service.

## An app nobody opened

Ramatu Seidu grows okra on two acres outside Busunu, in the Savannah Region. At the peak of the season the pods have to come off about every other day. A pod left a few days too long turns tough and stringy, and old pods left on the plant mean fewer new flowers.

So her problem is selling okra on the right day. A trader turns up when it suits the trader. On the other days Ramatu slices and sun-dries what she picked, and dried okra fetches far less.

A small team signed up 140 okra growers around the town and started by sending a weekly SMS price list: what fresh okra was fetching in the bigger markets. Ramatu, who has a basic phone and reads very little, had a neighbour read it to her. Knowing the price didn't help. It never said which day a buyer would come, or how much they wanted.

The team's new plan is a voice-call service that matches growers' harvests to buyers. What should they build, and in what order?

## Start from the buyer

Fresh okra can't wait for a buyer to find it, so the new service starts with the buyer's order. Mrs Kande, who caters for weddings and offices, wants 200 kg of fresh pods, no longer than about 8 cm, collected on Thursday morning. Then it asks growers who can fill it.

That decides what the system stores. An order has an amount, a day, a quality rule and a price. A grower's answer, a promise, has an amount and a day. Everything else in this lesson hangs off those two records.

It also gives the team something to measure from day one, which Google's [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml) asks you to do before building any machine learning (Rule 2: first, design and implement metrics): kilograms ordered that were delivered and paid for. [Requirements](../../software-engineering-essentials/01-software-engineering-basics/02-requirements.md), in Software Engineering, shows how to write these down.

## One service, several ways in

Ramatu has a basic phone, Mrs Kande has a smartphone, and some older growers have no phone at all. So the team builds one service with several ways in:

- a voice call for growers in Gonja (also called Ngbanyito), the language Ramatu speaks at home;
- a simple web page for buyers and the few growers who prefer it;
- a field helper who lives in Busunu, visits growers without phones and enters their promises on her own phone.

All of them read and write the same orders and promises, so a promise made on a call shows up on the buyer's page and can't be entered twice. Three separate lists would keep the team busy matching them up.

Growers don't need to know any of this uses AI; Ramatu cares that a buyer comes on Thursday and pays. [Helping people understand an intelligent system](../02-what-intelligent-systems-are/03-helping-people-understand-it.md) covers how to explain a system's suggestions to the people using it.

## A voice call in Gonja

The first version of the call needs no speech recognition (software that turns speech into text). It uses interactive voice response, or IVR: the system plays a recording, and the caller answers by pressing a number.

Every Tuesday evening the service calls each grower. A recording in Gonja, made by a Busunu woman the growers know, says a buyer wants okra on Thursday: press 1 if you will pick, 2 if not. Then it asks how many baskets. The team weighed a few baskets and counts one as about 10 kg.

Speech recognition would let growers just say "three baskets", but it learns from many hours of transcribed speech, and there is far less of that for Gonja than for English. Keypad answers work from day one, and recorded calls can become training data later if growers agree. The NLP lesson on [learning from unlabelled audio](../../natural-language-processing/08-low-resource-speech/01-self-supervised-speech-models.md) covers how speech models start with little labelled data.

## Rules first, then decision support

Thursday's order is 200 kg. By Wednesday morning five growers have promised:

| Grower | Promised (kg) | Share of past promises delivered | Expected (kg) |
|---|---|---|---|
| A | 60 | 90% | 54 |
| B | 50 | 60% | 30 |
| C | 40 | 100% | 40 |
| D | 40 | 75% | 30 |
| Ramatu | 30 | 90% | 27 |
| Total | 220 | | 181 |

The first matching rule is the team's own: add up the promises, and if they reach the order, tell the buyer it's covered. By that rule, 220 kg covers 200.

But promises fall short: pods are smaller after a dry week, a child is ill, another trader arrives first. A second rule multiplies each promise by that grower's past share delivered. That gives 181 kg, 19 kg short, so on Wednesday the team rings two more growers instead of letting the buyer down on Thursday.

Both are rules a person can read and check, and the team should keep them until it has months of records. Later, a model could predict each delivery from more than one past share: the week's rain, the day, how far the grower lives from the pickup point. That is AI decision support: the model suggests, and the coordinator decides. If it says grower B will bring 20 kg, the coordinator may know B's husband has just come home with a motorbike, and overrule it.

## Data from many places, and the cost of cleaning it

By the end of the season, records come from the keypad, the field helper, the buyer's scale and the payments, and the team wants rainfall and satellite images too (Cloud Computing's [IoT data pipelines](../../cloud-computing/11-iot-edge-and-ml/01-iot-pipelines-and-mqtt.md) shows how sensor data flows in). Here is one grower's Thursday:

| Source | What it says |
|---|---|
| Call log | Ramatu Seidu, 3 baskets, Thursday |
| Field helper's entry | Ramata Saidu, 2 big baskets, Thu |
| Buyer's scale | Grower 0117, 31 kg |

All three are the same woman on the same morning, but nothing in the records says so, and nobody knows whether "2 big baskets" means "3 baskets" until someone asks. A season brings hundreds of rows like this. Someone has to settle each name, give each grower one ID, turn baskets into kilograms the same way every time, and drop the team's own test calls.

People do that by hand, and it costs more than most teams plan for. Skipping it is worse: a model trained on these rows would learn the mess. Two cheap habits cut most of it: an ID for every grower from the first day, and weight from the scale instead of baskets from memory. The Machine Learning lesson on [cleaning and preprocessing](../../machine-learning-essentials/02-preparing-data/01-cleaning-and-preprocessing.md) goes further.

## Records that answer other questions

Clean records can answer two questions they weren't built for. One is credit. A record of promises kept and payments received shows how someone farms, so a lender could use it to decide on a small loan for seed, much as [M-Shwari scores loans from phone use](01-intelligent-systems-in-africa.md#money-loans-scored-from-phone-use). It needs care: a grower who fell short in a drought would score badly for something she couldn't control. Growers have to know and agree before their records go to a lender, and Ghana's Data Protection Act 2012 (Act 843) sets rules for sharing personal data like this. [Designing intelligent systems responsibly](../02-what-intelligent-systems-are/04-responsible-intelligent-systems.md) maps where to read more.

The other is traceability: saying where a batch of food came from and what happened to it. Say one Thursday's okra fails a pesticide-residue test, and Mrs Kande needs to know which growers' crates to pull. If each crate got a grower ID at the scale, and the field helper recorded spraying when it happened, that's a quick search of the records. If not, she throws out the whole batch.

## Offline first

Most of the field helper's visits are on farms with no signal. If her app needs the internet to save, she writes on paper and types it all again at night (with new mistakes).

So her app saves every entry on the phone first and sends it when the signal returns. This is called offline first. The hard part is what to do when two people changed the same promise; the Cloud Computing lesson on [offline-first apps and sync](../../cloud-computing/04-storage-and-data/02-offline-first-and-sync.md) works through it.

## One program with walls inside

The team is two people, so they build a modular monolith: one program, deployed in one go, with one database, split inside into modules (calls, orders and promises, growers, payments). A module uses another only through the few functions it offers, never by reaching into its tables, so if payments ever need to run on their own, the wall is already in place.

Martin Fowler's essay [MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html) observes that almost all the successful microservice systems he had heard of began as a monolith that was later split. Splitting into microservices (separate small programs, each deployed on its own and talking over the network) can wait until a wall proves it needs to.

## In the course

On the Tuesday, Complete Farmer, a Ghanaian agritech company, spoke to us. Its site describes a platform linking growers, buyers and input sellers in Ghana and beyond. Its page for growers lists on-field agronomic (crop-growing) support and buyers secured before harvest; its page for buyers offers traceability and crops grown to a buyer's specifications.

The talk covered, in general terms, the ideas this page is built on; its own examples, figures and partners are left out.

The talk came during the self-study days of the seminar's ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)), in which a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems. Our group's action plan included preparing questions for the experts, and analysing applications in fields such as agriculture was one of the seminar's stated learning outcomes. [Intelligent systems at work in health, farming, money and language](01-intelligent-systems-in-africa.md) looks at other real examples.

Ramatu, the Busunu service and every number in the story are invented. The okra facts come from Iowa State University Extension.

## Revision

**Key points**

- Start from the buyer: an order with a day, an amount and a quality rule tells growers what to pick and gives you something to measure.
- Build one service with several ways in, all using the same records. A local-language call can start with recorded prompts and keypad answers.
- Match with written rules first. Add AI decision support once you have clean records, and let a person decide.
- Data from many sources is messy and costly to clean; grower IDs and weighing at the scale prevent most of it. Clean records can then support credit (with consent) and traceability.
- Save on the phone first where signal is poor, and build a small team's system as one program with walls inside.

**Definitions**

- **Decision support**: a system that suggests a decision while a person makes it.
- **Interactive voice response (IVR)**: a phone system that plays recordings and takes answers from the keypad.
- **Traceability**: being able to say where a batch came from and what happened to it along the way.
- **Offline first**: an app that saves on the device first and sends to the server when it can.
- **Modular monolith**: one program, deployed as one unit, split into modules that use each other only through agreed functions.

**Practice questions**

1. A new farm service in Mpaha has three developers and 60 growers. One developer wants separate microservices for calls, orders and payments from the start, "so it can grow with us". Make the case for and against.

    ??? note "Answer"
        For: if the service grows fast, each part can be deployed and scaled on its own. Against: three people would spend their time running services and network links instead of building what growers need, and nobody knows yet where the right boundaries are. A modular monolith keeps the walls now and lets them split a module out later, once its boundary has held up.

2. A microfinance lender asks a farm service for every grower's record of promises and deliveries, to decide who gets loans for seed. Should the service share it?

    ??? note "Answer"
        For: growers who keep their promises could get credit they can't get today. Against: shortfalls from drought or illness would count against growers, and sharing without their knowledge breaks their trust and may break the law on personal data. A middle path: ask each grower first, share only what the decision needs, mark bad-weather seasons, and let growers see and question their own record.

3. A team wants its farmers' voice line to understand spoken answers in a language with very little recorded speech. A vendor offers a speech model trained mostly on English. What should the team do first?

    ??? note "Answer"
        For the vendor: speaking is easier for many farmers than pressing keys. Against: a model that has rarely heard the language will mishear amounts, and a wrong amount means a wrong match. Start with recorded prompts and the keypad, keep recordings with callers' permission, and test speech recognition on those real calls later, with the keypad as a fallback.

## Further reading

- [Offline-first apps: PWAs, sync and conflicts](../../cloud-computing/04-storage-and-data/02-offline-first-and-sync.md), from this site's Cloud Computing course.
- [Monoliths, modular monoliths and layered systems](../../software-engineering-essentials/05-software-architecture/02-monoliths-and-layers.md), from this site's Software Engineering course.
- [MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html), Martin Fowler's short essay on starting with a monolith.
- [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml), Martin Zinkevich's free guide from Google, starting with launching without machine learning.
- [Complete Farmer](https://completefarmer.com), the public site of the Ghanaian agritech company that spoke to us.
