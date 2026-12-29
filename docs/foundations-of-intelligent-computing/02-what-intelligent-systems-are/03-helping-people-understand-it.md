---
title: Helping people understand and correct an intelligent system
course: foundations-of-intelligent-computing
topic: what-intelligent-systems-are
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB Foundations of Intelligent Computing Systems/Details about the PROSIT for the Foundations Seminar.md (L63 brief reference 3, Eiband et al. 2021 as a set reading; Eiband extract L110 to L260 abstract, introduction and the three categories, L640 to L960 mindsets, involvement, knowledge outcomes, rigour and relevance; summarised in my own words, nothing quoted)
  - Same note, Hulten 2018 ch. 1 extract L4977 to L4987 (the intelligent experience presents the intelligence's output to users, adapts the interface, makes the most of it when right and keeps the cost of mistakes low when wrong, and draws out implicit and explicit feedback); cited only, the toaster story not used
  - KB transcript of the agritech founder's talk, L29 and L38 (interfaces matter a great deal when building for Africa; one service built on several interfaces) and L285 (users don't know or care that it is AI, only about the solution; designing for people with basic phones); general points only, none of the talk's examples or wording used, founder not named
  - KB Group Work for Foundations Seminar.md, Research Findings (our group) L292 (a decision nobody can explain can't be appealed), L300 (Eiband cited), L343 (HCI and intelligent-experience design listed as a skill), L360 (outcome 5, intelligent experiences that communicate uncertainty, capture feedback and let users recover), L364 (outcome 7, decisions that can be audited, explained and contested); paraphrased
  - ~/Projects/School/lessons/foundations-outline.md row 02 03 and ruling 5; foundations-taught.md table B row "Helping users understand intelligent systems", C1, C2
  - Eiband, M., Buschek, D. and Hussmann, H. (2021), How to support users in understanding intelligent systems? Structuring the discussion, IUI '21, ACM, doi 10.1145/3397481.3450694 (doi.org returned 403 to curl; DOI taken from the paper itself)
  - Hulten, G. (2018), Building Intelligent Systems, a guide to machine learning engineering, Apress (cited only)
  - Google PAIR, People + AI Guidebook, chapters Mental Models, Explainability + Trust, Errors + Graceful Failure (pair.withgoogle.com, read 29 Dec 2026; Mental Models advises explaining the benefit, not the technology, being upfront about limits; Explainability + Trust says partial explanations are often best, confidence can mislead and is worth showing only if it helps people decide; Errors + Graceful Failure says give people a path forward, including manual control; not set in the seminar)
  - Amershi, S. et al. (2019), Guidelines for Human-AI Interaction, CHI 2019, doi 10.1145/3290605.3300233 (Microsoft Research publication page and camera-ready PDF; 18 guidelines in four phases, G1 to G2 initially, G3 to G6 during interaction, G7 to G11 when wrong, G12 to G18 over time; 49 design practitioners, 20 products; not set in the seminar)
  - Ghana Revenue Authority, Modified Taxation Scheme, gra.gov.gh/domestic-tax/tax-types/individual/modified-taxation-scheme/ (coordinator's review, 3% of turnover presumptive tax since July 2025; URL returned 200; the lesson's office, assistant and rule are invented and the lesson says so)
---

# Helping people understand and correct an intelligent system

## What you'll learn

Why the people using an intelligent system often can't tell what it did or how to fix it, a simple way to ask what they need to know (from Eiband, Buschek and Hussmann's 2021 review), and what a system can show and ask so that its mistakes are cheap and easy to correct.

## Before you start

[What an intelligent system is](01-what-an-intelligent-system-is.md) introduces Hulten's five parts of an intelligent system; this lesson is about one of them. [When a problem needs an intelligent system](02-when-a-problem-needs-one.md) helps too. For designing for users in general, see Software Engineering's [UX lessons](../../software-engineering-essentials/02-user-experience-design/index.md) (start with What UX design is). This lesson doesn't repeat them.

## A number with nothing behind it

A revenue office in Hwidiem wants more market traders to know roughly what tax they owe before the officers come round. It sets up a phone assistant. A trader answers a few questions (what she sells, how many days a week she trades, what she took in the last full week) and the assistant gives her an estimate of her tax for the year.

Behind the questions is a model trained on the records of traders who filed with the office in earlier years. It uses her answers to predict her sales for the year, and the office in this story, which is invented, takes 3% of that as tax.

Kissiwaa sells slippers and sandals by the market's main gate. She tries the assistant on the last Saturday of December. Her last full week was Christmas week, when she took in GH₵ 2,000. In a normal week she takes in about GH₵ 800.

The screen says: "Your tax for the year: GH₵ 3,120."

That is more than she clears in a month. She can't tell whether it is a bill or a guess, or whether she typed something wrong. There is no way to change an answer and no number to call. She closes the app, tells two traders beside her that it is a trick, and none of them opens it again.

The model did what it was built to do. It took GH₵ 2,000 as her usual week and multiplied by 52. If it had known that only about four weeks a year look like Christmas week, it would have said nearer GH₵ 1,392 (48 weeks at GH₵ 800 and four at GH₵ 2,000, then 3%).

So how should the assistant have shown its answer so that Kissiwaa could understand it, and fix it?

## Why these systems are hard to understand

Eiband and colleagues point out that intelligent systems break two old rules of interface design: their output isn't always predictable, and their errors aren't always easy to correct. Much of what goes on inside is hidden from the user. Researchers call this being opaque, or a black box.

Hulten calls the part that faces the user the intelligent experience (see [What an intelligent system is](01-what-an-intelligent-system-is.md)).

## What does the person want to know?

Researchers use many words here: transparency, explainability, scrutability (being able to inspect what a system thinks about you and correct it) and more. Eiband, Buschek and Hussmann's [2021 review](https://doi.org/10.1145/3397481.3450694) argues these words are used loosely, with different ideas about users underneath, and offers three plain questions to sort them out.

The first is what the person wants to know, which they call the user's **mindset**. They describe three.

- A utilitarian mindset wants to get a practical job done. Kissiwaa wants to know what she will owe and what she can do about it.
- An interpretive mindset wants to make sense of something odd that happened. Kissiwaa, staring at GH₵ 3,120, wants to know why it is so high.
- A critical mindset asks whether the system is fair, how it was built and who answers for it. A traders' association might ask whether the model learned mostly from big wholesale stalls and so overestimates small ones.

The second question is how the person comes to know it, which they call **involvement**. Information can flow from system to user (passive: the system tells you why), or from user to system (active: you correct it, try a different answer and see what changes).

The third question is what kind of knowledge the person ends up with, the **knowledge outcome**. The paper names four kinds:

- output knowledge, about one answer ("this figure came from my Christmas week");
- process knowledge, about how the model works in general;
- interaction knowledge, about how to do something with it ("I can change my weekly figure here");
- meta knowledge, about the system's background, such as who built it and how it is kept up to date.

The paper also asks for explanations to be sound (true) and, where possible, complete. But it argues an explanation must also be relevant: useful to that person for what they are trying to do. A full account of the model's maths is complete and useless to Kissiwaa.

## Redesigning the assistant

Two free guides turn this into design choices. Google's People + AI Research team (PAIR) publishes the *People + AI Guidebook*. Amershi and colleagues, mostly at Microsoft Research, published 18 guidelines for human-AI interaction in 2019, grouped by when they apply: when a person first meets the system, during use, when it is wrong, and over time. They tested them with 49 designers on 20 AI products.

Before the first question, say what it is and isn't. Amershi's first two guidelines are to make clear what the system can do and how well it can do it. PAIR's chapter on mental models (the picture a person has in their head of how something works) advises being upfront about limits the first time someone uses a product. One line does it: "This is an estimate to help you plan. It is not a bill, and the officers do not see it."

Ask when in doubt. A week's takings in late December is a known trap. Amershi's guideline 10 is, when in doubt, to check what the person means or do less. So if the date is in December, or the figure is far above what similar stalls report, the assistant asks one more question: "Was last week busier than usual?"

Show why, in her terms. Amershi's guideline 11 is to make clear why the system did what it did. PAIR's chapter on explainability says a partial explanation is often the best choice; here, one about this answer. "You said you took in GH₵ 2,000 last week. I used that as a normal week, for 52 weeks." That one sentence would have let Kissiwaa spot the problem herself.

Show how sure it is, if that helps her decide. PAIR warns that confidence shown badly can mislead, and that it is only worth showing if it changes what the person does. A range does change it: "Likely between GH₵ 1,200 and GH₵ 1,700. Keep about GH₵ 120 a month aside."

Make correction quick. Amershi's guideline 9 is to support efficient correction. Next to each answer the assistant used, put a "change" button. Change "normal week" to GH₵ 800 and the estimate updates in front of her. That is active involvement: she learns by trying.

Give a way out to a person. PAIR's chapter on errors says to give people a path forward when the system can't help. Here that is a person: a line with the office's number, or "show this screen to any revenue officer", turns a dead end into a next step.

Ask for feedback the model can use. Amershi's guideline 15 is to encourage specific feedback. "Was this close to what you paid last year? Too high, about right, too low." An answer of "too high" from many December users is the signal the Hwidiem team never got.

The rebuilt assistant works as a loop:

```mermaid
flowchart TD
    A[Kissiwaa answers<br/>a few questions] --> B{Does an answer<br/>look unusual?}
    B -- Yes --> C[Ask one more question]
    C --> D
    B -- No --> D[Show a range, and the<br/>answers it was based on]
    D --> E[She changes an answer<br/>and sees the new range]
    E --> D
    D --> F[Office number for help]
    D --> G[Too high, about right,<br/>too low? goes to the model team]
```

## How much to explain

More explanation is not always better: PAIR suggests skipping it when the system behaves as expected, and keeping private data (such as a neighbour's takings) out of it.

Eiband's point about relevance means Kissiwaa gets a short reason and a button, while the traders' association, with its critical mindset, gets meta knowledge on a public page: what records the model learned from, when it was last checked and who answers for it.

PAIR's chapter on mental models advises explaining the benefit, not the technology, so the explanation should be about her answers and her tax, not machine learning. Saying plainly that it is an automatic estimate still matters: a trader who thinks the number came from an officer will treat it as a bill, and can't contest a decision she doesn't know was automated.

## In the course

In the ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)), a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems. Eiband, Buschek and Hussmann's paper and Hulten's first chapter were set readings; no session taught them directly. The People + AI Guidebook and Amershi et al.'s guidelines weren't set in the seminar; they are public sources added here.

The founder of a Ghanaian agritech company, who spoke to us on the Tuesday, spent real time on interfaces. His general points were that interfaces matter a great deal when building for users in Africa, that one service may need several ways in, that many users neither know nor care that a product uses AI, and that you have to design for basic phones as well as smartphones.

Our group's research listed human-computer interaction and the design of intelligent experiences as a skill Ghana would need. One of the learning outcomes we proposed for a graduate programme was designing experiences that show how unsure a system is, collect feedback, and let people recover from its mistakes. Another was making automated decisions possible to explain and contest, because people can't appeal a decision that nobody is able to explain.

The office, its assistant and its tax rule are invented. Ghana's real scheme for small traders is the GRA's [Modified Taxation Scheme](https://gra.gov.gh/domestic-tax/tax-types/individual/modified-taxation-scheme/) (gra.gov.gh); don't use these numbers to work out real tax.

## Revision

**Key points**

- Intelligent systems are hard to understand: their output isn't fully predictable, their errors aren't easy to correct, and their workings are hidden.
- Eiband, Buschek and Hussmann ask three questions: what does the person want to know (mindset), how do they come to know it (involvement), and what do they end up knowing (knowledge outcome).
- Practical moves from PAIR and Amershi et al.: say what the system can and can't do, ask when unsure, explain this answer in the user's terms, show a useful range, make correction quick, offer a human and ask for feedback.
- Explain what is relevant to the person, keep other people's data out, and give critical questions (fairness, who is responsible) their own public answer.

**Definitions**

- **Scrutability**: being able to inspect what a system believes about you and correct it.
- **User mindset**: what a person wants to know about a system: utilitarian (to get a job done), interpretive (to make sense of what happened) or critical (to judge whether it is fair and who answers for it).
- **Active and passive involvement**: the user telling or correcting the system (active), or the system telling the user (passive).
- **Knowledge outcome**: what the user ends up knowing: about one output, the process, how to interact with it, or its background (meta).

**Practice questions**

1. A shoemakers' cooperative in Duayaw uses a tool that suggests the price for each pair. A member wants it to show, for every price, the full list of past orders it compared against. Should it?

    ??? note "Answer"
        For: she can check the price herself and catch a tool copying a few odd orders. Against: a long list is hard to read on a phone and may reveal other members' customers and prices. A middle way is a short reason ("based on 12 similar pairs this year, most between GH₵ 90 and GH₵ 120") with a fuller report for the cooperative's officers.

2. An app tells users "92% sure" next to every answer. Users say they like the number. Is that enough reason to keep it?

    ??? note "Answer"
        Liking it isn't the test. Keep it if it changes what people do, such as checking answers below 70%. Drop or replace it if it isn't calibrated (answers marked 92% are right far less often than that) or if people stop checking anything. A plain "check this one" label may help more.

3. A team retrains its estimate model on new records, and the same answers now give most users a lower figure. The product manager says nobody complains about good news, so there's no need to tell anyone. Is she right?

    ??? note "Answer"
        For her: a lower figure won't cause alarm, and a notice is one more thing to read. Against: people who planned around the old figure, or compare notes with a neighbour, will wonder which number to trust, and a silent change makes the next unexplained jump look random too. Amershi et al.'s guideline 18 is to tell users about changes; one short line on first use after the update ("estimates now use this year's records") is cheap.

## Further reading

- [People + AI Guidebook](https://pair.withgoogle.com/guidebook/), Google PAIR's free guide, including the chapters on [mental models](https://pair.withgoogle.com/chapter/mental-models/), [explainability and trust](https://pair.withgoogle.com/chapter/explainability-trust/) and [errors and graceful failure](https://pair.withgoogle.com/chapter/errors-failing/)
- [Guidelines for Human-AI Interaction](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/), Amershi et al.'s 2019 paper, with a free PDF of all 18 guidelines
