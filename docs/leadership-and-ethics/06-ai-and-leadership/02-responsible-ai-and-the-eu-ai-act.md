---
title: "Responsible AI: bias, fairness and the EU AI Act"
course: leadership-and-ethics
topic: ai-and-leadership
order: 2
video: {type: animation, youtube: null}
sources:
  - "KB/ashesi/notes/Leadership and Ethics Seminar/Lectures/Lecture 8.md (guest session; 63:43 the guest turns to ethical and responsible AI; 65:01 to 65:13 responsible AI as the practical side, accountable and transparent use; 67:26 to 68:21 ethics as the higher, philosophical level; 68:26 to 73:21 self-driving dilemma and Moral Machine, covered in 03-02; 73:21 to 78:49 several AI uses he argued society should limit, C1, not described; 78:54 to 82:57 OECD AI Incidents Monitor shown live, his Ghana incidents not used; 83:04 to 84:18 Microsoft's six principles on a slide, little discussion; 84:18 to 86:56 EU AI Act, with 84:22 to 84:39 relevant to firms doing business in the EU, 84:39 up to 7% for unacceptable risk, 85:24 chatbots must say they are AI, 86:10 a 3% tier, 86:25 to 86:49 CV screening described as forbidden, which D10 corrects to high-risk under Annex III 4(a); all paraphrased, nothing quoted; the client recruiting example at 65:43 to 67:19 and every case in 68:26 to 82:14 are C1 and not reused)"
  - ~/Projects/School/lessons/leadership-outline.md row 06-02, rulings 2, 5 and 10; leadership-taught.md table B rows "Ethical AI, bias, fairness" and "Responsible AI principles; EU AI Act", C1 guest rows, C2, D10
  - Final assessment brief (shape known from the outline only; one general line in In the course; the story avoids health, triage, a deal deadline, override rates and party-by-party blame)
  - "Regulation (EU) 2024/1689 (the AI Act), read on the European Commission's AI Act Service Desk (ai-act-service-desk.ec.europa.eu), which follows the EUR-Lex consolidated version as at 27 July 2026; EUR-Lex not fetched (returns HTTP 202 with no body to automated requests). Article 2(1)(a) to (c) scope; article 4 AI literacy as amended by the Digital Omnibus (providers and deployers take measures to support AI literacy, no set level guaranteed); article 5(1)(a) to (h) bans, plus new points (ba) and (bb) on non-consensual intimate images and child sexual abuse material, applying from 2 December 2026; article 6(2), 6(3)(a) to (d) and the profiling rule; article 10(2)(f) and (g) bias examination and measures; article 26(11) informing people subject to Annex III decisions; article 50(1) to (4); article 86(1) right to explanation; article 99(3) to (6) fines (35m or 7%; 15m or 3%, including articles 26 and 50; 7.5m or 1%; SMEs whichever is lower); article 113 (general application 2 August 2026; chapters I and II from 2 February 2025; chapter V from 2 August 2025; Annex III high-risk from 2 December 2027 and Annex I from 2 August 2028, as amended); Annex III headings 1 to 8, points 3(a), 3(b), 3(c) (quoted in full from the Service Desk), 4(a), 5(a) (essential public assistance benefits and services, for or on behalf of public authorities)"
  - KB/ashesi/notes/Leadership and Ethics Seminar/Lectures/Lecture 9.md (19:47 to 20:09 a decision made by AI with no human input is high risk and should have human input; general point only, the lending company at 19:28 to 19:43 is C1 and not used)
  - Data Protection Act, 2012 (Act 843), section 41 (named only, via 05-02)
  - Regulation (EU) 2026/1744, the Digital Omnibus on AI (cited by the Service Desk as OJ L 2026/1744; publication 24 July 2026 and entry into force 27 July 2026 as recorded in 05-02's sources)
  - European Commission, AI Act regulatory framework page, digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai (the Act defines four levels of risk; unacceptable, high, transparency, minimal or no risk)
  - OECD AI Principles, oecd.ai/en/ai-principles (adopted 2019, updated 2024; five values-based principles named as on the page; five recommendations for policymakers)
  - OECD AI Incidents and Hazards Monitor, oecd.ai/en/incidents (beta; news-based; incidents vs hazards; not official OECD views)
  - Microsoft, Responsible AI principles and approach, microsoft.com/en-us/ai/principles-and-approach (six principles; the Responsible AI Standard mentioned; read with WebFetch, curl gets no response)
  - Kpeve (Old Town in Afadjato South, New Town capital of South Dayi) and Vakpo (North Dayi), Volta Region, from en.wikipedia.org page summaries; the college, its placement tool, the refrigeration and air-conditioning course and every number are invented (refrigeration has no other use on the site; welding avoided because Cyber 01-03 and 04-02 use it)
---

# Responsible AI: bias, fairness and the EU AI Act

## What you'll learn

Why bias in an AI tool usually comes from choices leaders made, what transparency and accountability ask of them, and how the European Union's AI Act sorts AI into risk levels, read from the regulation itself.

## Before you start

[AI at work](01-ai-at-work.md) looks at how far to hand work to AI. [Governing AI inside a company](../05-power-and-governance/02-governing-ai-in-a-company.md) covers AI councils, human oversight under article 14 of the AI Act and who is to blame. For the technical side of testing a model group by group, see Natural Language Processing's [What can go wrong with language models](../../natural-language-processing/04-adapting-llms/05-llm-ethics.md#test-each-group-not-just-the-average) and Machine Learning's [Fairness and responsible machine learning](../../machine-learning-essentials/04-evaluating-models/03-fairness-and-responsible-ml.md).

## A course nobody asked for

A vocational college in Kpeve, in the Volta Region, teaches eight trades, from tailoring to refrigeration and air-conditioning. Each new student says which trade they want, and each trade has a two-year certificate course and a one-year foundation course for students who need more grounding first.

Until last year the heads of department placed every new student by hand. This year the principal, Mrs Xorlali Kumah, bought a placement tool. The seller trained it on eight years of the college's records of who was placed where and who finished. It picks the trade and course each new student is most likely to finish, and the college follows it unless a head of department objects.

Mr Fiawoo teaches refrigeration and air-conditioning. Senanu Dogbe, 26, has spent most of the years since school fixing fridges in a roadside shop, and asked for that certificate course. The tool put him on the one-year foundation course in tailoring.

Mr Fiawoo asked the office for numbers. This year 110 new students asked for the 80 places on his certificate course, and 24 of them had left school more than three years before. The tool gave places to 76 of the 86 school leavers who asked, and to 4 of the 24 older students.

The old records showed why. On the certificate courses, older students had dropped out more often: 31 in every 100, against 12 in every 100 for school leavers. Most left when second-term fees came due or they needed to earn. The tool had done what it was asked: it had learned that the year on a student's exam certificate, and the answer to "What do you do now?", predicted who would leave, and it moved those students onto shorter courses in trades with spare places.

## What responsible AI asks of a leader

Published lists of rules for AI look alike. The OECD's AI Principles, first adopted in 2019 and updated in 2024, name five: inclusive growth, sustainable development and well-being; human rights and democratic values, including fairness and privacy; transparency and explainability; robustness, security and safety; and accountability. Microsoft's six are fairness, reliability and safety, privacy and security, inclusiveness, transparency, and accountability.

Each item is easy to agree with and hides a choice. Here are three in Kpeve.

## Bias is usually a choice somebody made

**Bias** in an AI tool means it treats some group of people worse than others in a way that can't be justified. People call it a software fault, but in Kpeve it came from three decisions.

### Choosing what the tool predicts

The tool was told to predict "will finish the course", which sounds neutral. But who finishes depends on the college as well as the student: whether fees can be paid in instalments, whether classes fit around work, whether anyone checks on a student who stops coming. A tool trained on who finished learns the college's past failures and hands them back as placements.

The college could have asked for something else, such as who passes the first-term practical test, or who is working in their trade two years later. Each target favours different people, so picking one says what the college is for. Nobody at the college chose on purpose; the seller chose by default.

### Choosing which groups to check

Nobody checked the placements by age before launch, and leaving out an age field wouldn't have helped, because the exam year and current job act as a **proxy** for age (the [ML lesson explains proxies](../../machine-learning-essentials/04-evaluating-models/03-fairness-and-responsible-ml.md#a-harmless-looking-column-stands-in-for-a-protected-trait)).

Testing by group is technical work; deciding which groups to test, and what gap would stop a launch, is a leader's job.

### Choosing what "fair" means here

Mrs Kumah can aim for different things that pull against each other. She could ask that older students get the course they ask for about as often as everyone else: 80 places for 110 students is 73 in 100, which would mean about 17 of the 24, not 4. She could ask that the tool be equally accurate for both groups, so its judgement means the same thing whatever your age. Or she could say that past dropout is fair to weigh, because a place given to someone who leaves in the second term is a place another student lost.

The ML lesson shows why you usually can't have all three; a leader picks one and says why.

## Transparency: who knows a machine was involved

**Transparency** here means that the people affected know an AI tool took part in a decision, and can find out roughly how. Senanu was told his placement, not that software chose it, so he couldn't ask why.

There are two levels. The first is telling: a line in the offer letter saying that a tool suggests placements, what it looks at, and who can change them. The second is explaining: telling one student the main things that moved him (for Senanu, his exam year and his current job).

## Accountability: one person answers

**Accountability** means a named person answers for what the tool does, can explain it and can change it. Here that is Mrs Kumah: she chose the tool, and the college's name is on every placement letter. How to build this into an organisation is the subject of the governing lesson linked above.

## The EU AI Act's risk levels

The EU's AI Act, Regulation (EU) 2024/1689, puts the most duties on the uses that can do the most harm. The European Commission's summary says the Act defines four levels of risk: unacceptable, high, transparency, and minimal or no risk. The regulation never lists them in one place; they show up as four groups of rules, some pointing to annexes (lists attached at the end).

```mermaid
flowchart TD
    A[An AI system] --> B{Banned by article 5?}
    B -- Yes --> C[Unacceptable risk:<br/>not allowed]
    B -- No --> D{Safety part of a product in Annex I,<br/>or a use listed in Annex III?}
    D -- Yes --> E[High risk:<br/>strict duties before and during use]
    D -- No --> F{Talks to people, makes content<br/>or reads emotions?}
    F -- Yes --> G[Transparency risk:<br/>tell people, article 50]
    F -- No --> H[Minimal risk:<br/>no new duties beyond AI literacy]
```

### Unacceptable risk: banned

Article 5 lists practices that may not be used at all. In plain words: AI that manipulates people, or exploits their age, disability or hard social or economic circumstances, into harmful choices; social scoring, where people are rated on their behaviour and treated badly elsewhere in life; predicting crime from profiling alone; scraping the internet or CCTV for face databases; reading people's emotions at work or in schools and colleges, except for medical or safety reasons; guessing race, religion, politics or sexual orientation from body data; and live face recognition in public by police, with narrow exceptions.

These bans have applied since 2 February 2025. A later amending law, the Digital Omnibus on AI (Regulation (EU) 2026/1744), adds two more from 2 December 2026: sexual images of real people made without consent, and child sexual abuse material. Breaking a ban can cost up to 35 million euros or 7% of a company's worldwide yearly turnover, whichever is higher.

### High risk: allowed, with strict duties

Article 6 makes two kinds of system high-risk. One is a safety part of a product covered by EU safety laws listed in Annex I, such as machinery. The other is AI used in an area listed in Annex III: biometrics, critical infrastructure, education and vocational training, employment, essential services and benefits, law enforcement, migration and borders, and justice and democratic processes.

The Kpeve tool fits Annex III point 3(c): AI used to assess the level of education a person will receive or can access within a training institution (here, foundation or certificate). Point 3(a), on admitting or assigning people to institutions, may also apply; choosing a trade inside one college is less clearly covered.

Under article 6(3), an Annex III system escapes if it doesn't really shape the outcome, but one that profiles people (uses their personal details to judge or predict things about them) is always high-risk, and scoring students on how likely they are to finish is profiling.

The builder (the provider) must, among other things, manage risks, check its data for biases that could lead to discrimination and reduce them (article 10), keep records and design for human oversight. The user (the deployer) must tell people that an Annex III system is used to make or help make decisions about them (article 26(11)), and someone harmed by such a decision can ask for a clear explanation of the AI's role and the main reasons (article 86).

The Omnibus pushed these dates back: high-risk duties now apply from 2 December 2027 for Annex III systems and 2 August 2028 for Annex I. Most breaches carry fines of up to 15 million euros or 3% of turnover.

### Transparency risk: tell people

Article 50 covers systems that could fool people. A chatbot must make clear it is an AI, unless that's obvious. AI-generated content must be marked so machines can detect it. Deepfakes (realistic fake images, sound or video of real people, places or events) must be disclosed, and people exposed to emotion recognition, where it is still allowed, must be told.

### Minimal risk: everything else

Most AI, such as a spell checker, gets no new duties of its own, though article 4 (as amended) asks every provider and deployer to support AI literacy among their staff. General-purpose models, the large models many tools are built on, have separate rules (chapter V) that have applied since 2 August 2025.

### Does it reach Ghana?

Mostly not. Article 2 covers anyone putting AI on the EU market, users in the EU, and providers and users elsewhere whose AI's output is used in the EU. A Kpeve college is outside it; a Ghanaian firm selling the same tool to colleges in Portugal would be inside.

The AI Act isn't law in Ghana, but Mrs Kumah can still adopt its high-risk duties as college policy. Section 41 of Ghana's Data Protection Act, 2012 (Act 843) gives people some rights over decisions taken by automated means alone; see the governing lesson linked above.

## Back in Kpeve

She has four options. She could drop the tool and place by hand again, though heads of department have biases nobody has ever counted.

She could remove the age-linked fields, but proxies hide in other fields and the tool would be worse at spotting who leaves, so she would need to test again by group.

She could limit the tool to flagging missing documents and let the heads place every student.

Or she could change what the tool learned from: offer instalments or evening classes, so that in a few years the records, and any tool trained on them, look different.

Whichever she picks, she can tell students how placements are made, and write down which groups get checked and what gap stops the tool. Senanu can still be moved onto the course he asked for.

## In the course

Responsible AI was taught in the guest session on AI at work (Lecture 8). From 63:43 the guest turned to ethical and responsible AI. He described responsible AI as the practical side (accountable, transparent use) and ethics as the more philosophical level (65:01 to 68:21). He went through further examples (not used here), showed the OECD AI Incidents Monitor live (78:54 to 82:57), put Microsoft's six principles on a slide with little discussion (83:04 to 84:18), and closed with a short tour of the EU AI Act (84:18 to 86:56), including its reach to firms trading in the EU, fines of up to 7% of turnover for banned practices, and chatbots having to say they are AI. One correction: under the Act, AI that screens job applications is high-risk (Annex III, point 4(a)), not banned, and keeping applicants' data is mainly a data protection question. The sections on where bias comes from go beyond the session.

The last session (Lecture 9, 19:28 to 20:17) came back to the Act briefly: a decision made by AI with no human input should count as high risk and have a person in it (see the governing lesson linked above).

The final assessment, a case about an Accra health startup whose AI triage tool worked less well for some patients, turned on the same questions of fairness and responsibility. The Kpeve story is invented, and nothing here comes from any group's report.

## Revision

**Key points**

- Bias in a tool usually comes from people's choices: what it predicts, which groups anyone checks, and which meaning of "fair" the organisation picks. Removing a protected field rarely fixes it, because proxies remain.
- The EU AI Act bans some practices (article 5), puts strict duties on high-risk uses such as admission, placement and recruitment (article 6, Annex III), asks chatbots and generated content to declare themselves (article 50), and leaves the rest largely alone.
- Annex III duties apply from 2 December 2027 after the Digital Omnibus; the Act reaches Ghana only when AI is sold into the EU or its output is used there.

**Definitions**

- **Responsible AI**: building and using AI in ways that are fair, safe, transparent and answerable to the people it affects.
- **Bias**: a tool treating one group of people worse than others in a way that can't be justified.
- **Proxy**: a harmless-looking field that carries information about a protected trait, such as an exam year standing in for age.
- **Transparency**: people knowing an AI took part in a decision about them and being able to learn roughly how.
- **Accountability**: a named person answering for what a tool does, with the power to explain and change it.
- **High-risk AI system**: under the EU AI Act, AI that is a safety part of a regulated product or is used in an area listed in Annex III, such as education or employment.
- **Profiling**: using someone's personal details to judge or predict things about them.

**Practice questions**

1. An office in Vakpo runs a hardship fee waiver for poor households on behalf of the district assembly. Its AI tool sorts incoming letters into folders by subject for staff to read. The office now wants the same tool to score each household and decide who gets the waiver. If the office were in the EU, what would change?

    ??? note "Answer"
        Sorting letters decides nothing about anyone and isn't an Annex III use, so it's minimal risk. Scoring households for a waiver run for a public authority falls under Annex III 5(a), essential public assistance benefits and services, and profiles people, so it becomes high-risk: households must be told and can ask for an explanation, and the tool needs bias checks and human oversight. The AI Act isn't law in Ghana; section 41 of Act 843 gives some rights over decisions taken by automated means alone (see [Governing AI inside a company](../05-power-and-governance/02-governing-ai-in-a-company.md)).

2. A college drops the age-linked fields from its placement tool. Older students now get the course they ask for more often, but the tool misjudges who will finish more often. The board says it has become unfair to school leavers. Argue both sides.

    ??? note "Answer"
        For the board: some places go to people who'll leave, and a school leaver loses each one. Against: "who finishes" partly measures the college's own support, so fairer access is a fair aim. The college has to pick a meaning of fair openly, check results by group, and help the students it places to finish.

3. A firm selling a tool that ranks people for training places says how it scores them is a trade secret, so it can't explain any single result. Should a buyer accept that?

    ??? note "Answer"
        It protects the seller's work, and the buyer can still test results by group. But the buyer can't explain or defend its own decisions, and in the EU would owe affected people an explanation. Ask for the main factors behind each decision and the group test results, or don't buy.

## Further reading

- [AI Act Service Desk](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-5), the Commission's free text of the Act, from article 5; also [Annex III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3) and [article 113](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-113) (dates)
- [The AI Act's four risk levels](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai), the European Commission's plain summary
- [The EU AI Act on EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng), the official text of Regulation (EU) 2024/1689
- [OECD AI Principles](https://oecd.ai/en/ai-principles)
- [OECD AI Incidents and Hazards Monitor](https://oecd.ai/en/incidents), a searchable record of AI harms reported in the news
- [Microsoft's responsible AI principles](https://www.microsoft.com/en-us/ai/principles-and-approach), including its Responsible AI Standard
