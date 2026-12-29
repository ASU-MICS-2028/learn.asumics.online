---
title: "Intelligent systems at work in health, farming, money and language"
course: foundations-of-intelligent-computing
topic: intelligent-systems-at-work
order: 1
video: {type: presenter, youtube: null}
sources:
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Details about the PROSIT for the Foundations Seminar.md (brief p1, L39 to L42, the third and fourth questions, implications by field and examples, with weight on African ones; described in my own words, wording not used)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Group Work for Foundations Seminar.md (Seminar One p1, first example list, its unchecked items left out per ruling 11; Research Findings p3 to p5 and p10 to p11, our group's domain and example research, used only as a list of names to check; every fact in the lesson comes from the public sources below)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Post Seminar Feedback Forms.md (reflection form p1, outcome list only, outcome 3 analysing applications in domains such as e-commerce, healthcare, agriculture and education)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Details about the PROSIT for the Foundations Seminar.md (De Micco et al. 2025 abstract, results and challenges, read in the set-reading extract)"
  - "~/Projects/School/lessons/foundations-outline.md row 03 01, rulings 10 and 11; foundations-taught.md B, C1, C2, D5, D6, D13"
  - "Akogo, D. et al. (2022), minoHealth.ai, a clinical evaluation of deep learning systems for the diagnosis of pleural effusion and cardiomegaly in Ghana, Vietnam and the United States of America, https://arxiv.org/abs/2211.00644 (abstract page read 29 Dec 2026; 100 images from three datasets, a further 561 Ghanaian samples, four radiologists with 5 to 20 years, AUC figures); listing on page 20 of the ITU Kaleidoscope 2022 proceedings checked"
  - "Ramcharan, A. et al. (2019), A mobile-based deep learning model for cassava disease diagnosis, Frontiers in Plant Science 10, 272, doi 10.3389/fpls.2019.00272 (read 29 Dec 2026; offline on a phone, three conditions, field test in Tanzania, F-1 drop of 32% for pronounced and 67% for mild symptoms on real-world images, Results section, against the model's own held-out test set; accuracy figures for pronounced and mild symptoms)"
  - "FAO newsroom and Penn State news, Nuru becomes African farmers' newest ally against fall armyworm, and FAO e-agriculture, FAO and Pennsylvania State University launch app (search results read 29 Dec 2026; Nuru built by Penn State's PlantVillage with FAO, also CGIAR)"
  - "Mrisho, L. M. et al. (2020), Accuracy of a smartphone-based object detection model, PlantVillage Nuru, in identifying the foliar symptoms of the viral diseases of cassava, CMD and CBSD, Frontiers in Plant Science 11, 590889, doi 10.3389/fpls.2020.590889 (abstract read on Frontiers and PMC7775399, 29 Dec 2026; 65% against 40 to 58% for extension agents and 18 to 31% for farmers, East Africa, no internet needed)"
  - "Farmerline, Farmerline's Darli AI recognized on TIME's list of the Best Inventions of 2024, farmerline.co, 30 Oct 2024 (read 29 Dec 2026; over 27 languages including Twi, Swahili and Yoruba, WhatsApp, a call-in voice line and text; the 20 African languages figure was not on this page and is not used)"
  - "Cook, T. and McKay, C. (2015), Top 10 things to know about M-Shwari, CGAP blog, 2 Apr 2015 (read 29 Dec 2026; launched November 2012, CBA and Safaricom, credit score from phone and M-PESA usage history, CBA bears losses, over 10 million accounts, 7.5% fee for 30 days, average loan about 15 US dollars)"
  - "Khaya, App Store listing by Algorine Research, apps.apple.com/us/app/khaya/id1549294522 (read 29 Dec 2026; translation languages, speech-to-text for Twi, Ewe, Yoruba, Ga and Dagbani, models built with the Ghana NLP team); ghananlp.org (read 29 Dec 2026, open-source initiative for Ghanaian languages; lists the Khaya iOS, Android and web apps)"
  - "Lelapa AI, InkubaLM-0.4B model card, huggingface.co/lelapa/InkubaLM-0.4B (read 29 Dec 2026; about 0.4 billion parameters, isiZulu, Yoruba, Swahili, isiXhosa and Hausa plus English and French, 2.4 billion tokens in all, 1.9 billion of them for the five African languages, CC BY-NC 4.0)"
  - "InstaDeep left out: the price in our research could not be matched to one figure in BioNTech's January and July 2023 releases"
  - "Jema district planning office, Maanu Takyiwaa, the mobile-clinic phone line idea and the Kalba hospital questions are invented"
---

# Intelligent systems at work in health, farming, money and language

## What you'll learn

What some real intelligent systems in Africa do, in health, farming, money and language, and how to read any such system with Hulten's five elements and one question about evidence.

## Before you start

Read [What an intelligent system is](../02-what-intelligent-systems-are/01-what-an-intelligent-system-is.md) first: this lesson uses its five elements on every example. [When a problem needs an intelligent system](../02-what-intelligent-systems-are/02-when-a-problem-needs-one.md) helps too.

## A slide with eight names on it

Maanu Takyiwaa is a planning officer at the district assembly in Jema. The assembly's executive committee is planning the district's next four years, and the chair wants a short briefing from her: which intelligent systems already work in Africa, in clinics, on farms, with money or in local languages, that Jema could learn from?

A colleague back from a workshop hands her a slide listing eight systems, each with a big claim: a number of languages, a price someone paid, a prize. Six lead to a company page, a paper or an app. One leads nowhere. One leads to a news story whose figure doesn't match the company's own page.

Which can she stand behind in front of the committee, and what does each one actually do?

## A reading card

Maanu builds a card with six questions. The first five are Geoff Hulten's five elements from *Building Intelligent Systems*, explained in [the earlier lesson](../02-what-intelligent-systems-are/01-what-an-intelligent-system-is.md). The sixth is hers.

1. Objective: what is it for, and for whom?
2. Intelligence: what makes the guess, and from what data?
3. Experience: where does a person meet the guess, and what happens when it's wrong?
4. Implementation: what does it run on, and does it need the internet?
5. Orchestration: who keeps it working as things change, and who pays?
6. Evidence: who tested it, how, and when?

Evidence comes in grades. A company's own announcement tells you what it says about itself. A study written up with its methods tells you what happened in one test. A test in the field, with the people who will really use it, tells you most. Maanu marks each fact with where it came from.

## Health: an X-ray reader from Accra

minoHealth AI Labs is an AI company in Accra. In 2022 its team posted a paper on arXiv (a free site where researchers share papers, often before or without peer review) about two of its systems that read chest X-rays, and presented it at an ITU conference the same year.

The systems look for two conditions. **Cardiomegaly** is an enlarged heart. **Pleural effusion** is fluid building up around the lungs. According to the paper's abstract, they were tested on 100 X-rays drawn from three datasets, from Ghana, Vietnam and the United States, and also on a larger Ghanaian set of 561. Four radiologists, with 5 to 20 years' experience each, read the same 100 images on their own.

The scores are given as **AUC**, a number up to 1 (perfect), where 0.5 means no better than guessing, for how well a reader ranks sick cases above healthy ones. On cardiomegaly the two systems scored about 0.9 and 0.97, and the radiologists between 0.77 and 0.87. On pleural effusion the systems scored 0.97 and 0.91, the radiologists between 0.75 and 0.86.

Maanu fills in her card. Objective: spot two conditions on chest X-rays. Intelligence: deep learning models trained on X-ray images. Evidence: one study with stated methods, on 100 test images. The abstract says nothing about the experience (who sees the result in a clinic, and what they do with it), the implementation or the orchestration, so she leaves those lines blank.

A set reading makes the same point for health AI in general: the abstract of De Micco and colleagues' 2025 review of AI and patient safety reports promise in uses such as predicting medication errors, and names what still stands in the way: barriers to putting such systems into use, and the need for shared standards.

## Farming: a cassava doctor in your pocket

PlantVillage, a project based at Penn State University in the United States, built, with FAO and other partners, a phone app called Nuru that looks at a cassava leaf through the camera and says which disease it shows. Two papers tell its story.

The first, by Ramcharan and colleagues in 2019, came from the same research team and doesn't yet use the name Nuru. They put a cassava model on a phone that worked with no internet connection, and tested it in a cassava field in Tanzania. Against its own test set, its F-1 score (a single score that balances false alarms against missed cases) fell by 32% on real field photos of leaves with clear symptoms, and by 67% on mild ones, mostly because it missed more sick leaves. In the field photos it was right 80.6% of the time on clear symptoms, but only 43.2% on mild ones.

The second, by Mrisho and colleagues in 2020, compared Nuru with people in East Africa. Nuru diagnosed cassava disease correctly 65% of the time. Agricultural extension agents (advisers who visit farmers) managed 40 to 58%, and farmers 18 to 31%.

This card fills up more. Objective: tell a farmer or adviser which disease a plant has, in the field. Implementation: a model small enough to run on the phone, because remote fields may have no mobile signal ([Machine learning at the edge](../../machine-learning-essentials/08-further-topics/02-machine-learning-at-the-edge.md) explains how). Evidence: two field studies, one against the people who would otherwise make the call. The drop from test to field is the most useful fact Maanu has found all evening.

From Ghana, Farmerline's Darli AI gives farmers advice by WhatsApp, text and a voice line. Farmerline's own announcement says it works in over 27 languages, including Twi, Swahili and Yoruba, and that TIME named it one of the best inventions of 2024. Maanu marks both facts "company's own announcement".

The next lesson, [Building an intelligent system for smallholder farmers](02-building-for-smallholder-farmers.md), looks at building one from the inside.

## Money: loans scored from phone use

M-Shwari, in Kenya, is a savings and loan account that lives on the phone. It launched in November 2012, run by the Commercial Bank of Africa through Safaricom's M-PESA mobile money service. CGAP, a global group that works on financial services for poor people, described it in a 2015 blog post.

The intelligence is a **credit score**: a number that estimates how likely someone is to repay. The bank built each customer's score from how they had used their Safaricom phone and M-PESA. In CGAP's 2015 account, loans ran for 30 days with a 7.5% fee, the average loan was about 15 US dollars, and there were over 10 million accounts. The bank carried the losses when loans went unpaid.

On Maanu's card the orchestration line is the interesting one, because somebody has to own the losses, and here the bank did. Her evidence line says "CGAP blog post, 2015". The figures are more than ten years old, and she will say so.

## Language: Ghanaian languages, and a small model for African ones

Khaya is a translation app built by Algorine Research with GhanaNLP, an open-source group working on computer tools for Ghanaian languages. Its App Store listing says it translates between English and Twi, Ewe, Ga, Kusaal, Yoruba, Dagbani, Gurene, Kikuyu, Kimeru and Luo, and that it can turn speech into text in Twi, Ewe, Yoruba, Ga and Dagbani.

InkubaLM, from the South African company Lelapa AI, is a **small language model**: a model that predicts text, with about 0.4 billion parameters (the numbers a model learns in training), far fewer than the big chat models. Its public model card says it was trained from scratch on 2.4 billion tokens (pieces of words), 1.9 billion of them in isiZulu, Yoruba, Swahili, isiXhosa and Hausa, the rest in English and French. Its licence allows research and other non-commercial use only.

For language, the card asks where the text and speech came from, and whether people were asked. Natural Language Processing covers this for text in [Building a language model when you have little text](../../natural-language-processing/02-n-gram-language-models/04-a-model-for-a-low-resource-language.md) and for speech in [Fine-tuning Whisper for African accents](../../natural-language-processing/08-low-resource-speech/02-fine-tuning-whisper.md). The licence goes on the card too: a paid service built on InkubaLM would need Lelapa's permission.

## What goes in the briefing

Maanu lays the cards side by side.

| System | Where people meet it | Best evidence she found |
|---|---|---|
| minoHealth X-ray systems | Not stated in the abstract | One study against four radiologists |
| PlantVillage Nuru | Phone camera, offline | Two field studies |
| Darli AI | WhatsApp, text, voice line | Company's own announcement |
| M-Shwari | Phone, through M-PESA | CGAP blog post, 2015 |
| Khaya | Phone and web app | App listing |
| InkubaLM | For researchers to build on | Public model card |

She drops the system she couldn't find anywhere, and the one whose price in the news didn't match the company's own figure.

Last, she ties the cards to Jema. The district's own idea is a phone line that tells people, in their own language, when the mobile clinic will next visit their community. Her card tells her what to ask any supplier: which languages, with what evidence; does it work without data; and who owns the mistakes.

## In the course

The seminar ran as one ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)): a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems. Two of its seven questions asked what intelligent systems change in different fields, and which real ones Ghana could point to, especially African-built ones. No session taught it directly. We met it through the ProSit, our own research and one set reading.

Our group's first list and later research had systems and figures we couldn't match to a public source; those are left out.

Groups presented their answers at the end of the week. One of the seminar's stated learning outcomes was analysing applications in domains such as e-commerce, healthcare, agriculture and education.

The Jema assembly, Maanu and her briefing are invented. The systems and their figures are real, from the sources in Further reading.

## Revision

**Key points**

- Read a real system with Hulten's five elements: objective, intelligence, experience, implementation and orchestration. A public source often fills only some of them, and the blanks are worth saying out loud.
- Add a sixth question: who tested it, how and when. A company's announcement, a study with methods, and a field test with real users are different grades of evidence.
- Field results can be much lower than test results; give the condition. PlantVillage's early cassava model lost 32% of its F-1 score on field photos of clear symptoms, and 67% on mild ones.
- Check every figure against its source before you repeat it, and leave out what you can't find. Give old figures their date.

**Definitions**

- **AUC**: a number up to 1 (perfect), where 0.5 means no better than guessing, for how well a system ranks positive cases above negative ones.
- **F-1 score**: a single score that balances false alarms against missed cases.
- **Credit score**: a number that estimates how likely a borrower is to repay.
- **Small language model**: a language model with far fewer parameters than the big chat models, so it needs less computing power to run.
- **Extension agent**: an adviser who visits farmers to help them with their crops.

**Practice questions**

1. A company offers the district hospital at Kalba an app that reads chest X-rays. Its brochure says it beat radiologists in a study. The hospital's head wants to sign this month. What would you ask first, and is there a case for signing anyway?

    ??? note "Answer"
        Ask which conditions it was tested on, on how many images, from where, against how many radiologists, and whether the methods were published. Then ask about the missing elements: who sees the result, what happens when it's wrong, does it need the internet, and who updates it. For signing: the hospital may have no radiologist on hand, so a second opinion could help if a clinician still makes the call. Against: a score on someone else's X-rays may fall on Kalba's, as PlantVillage's cassava model's did from test to field. A short trial, with a radiologist checking the results, answers both.

2. The district hospital at Kalba wants its written notices (clinic days, vaccination dates) translated into the languages its patients read. One officer wants to use Khaya. Another wants to build a tool on InkubaLM. Weigh the two.

    ??? note "Answer"
        First check which of the patients' languages each one covers: Khaya covers several Ghanaian languages but not all, and none of those Ghanaian languages is among InkubaLM's five. Then the licence: InkubaLM is for non-commercial use, which may suit free hospital notices, but the hospital should ask Lelapa first. Khaya is ready now, but the hospital controls little of it, and a wrong vaccination date is costly, so a fluent speaker should check each notice. Building on InkubaLM gives more control but needs data, people and money to keep it running. A middle path is Khaya plus a human checker for the languages it covers, and nothing machine-made for the rest.

3. You are writing a briefing and find an impressive figure (a number of users) about a real African system. The only source is the company's own press release. Do you use it?

    ??? note "Answer"
        You can, if you say where it came from and when ("the company says"). A company's own figure is still evidence, and often the only one there is. Against: a committee may remember the number and forget the label, and nobody else may have checked it. If the figure carries your argument, look for an outside source or a study first. If it is a side detail, leave it out.

## Further reading

- [minoHealth.ai: a clinical evaluation of deep learning systems for pleural effusion and cardiomegaly](https://arxiv.org/abs/2211.00644), Akogo and colleagues (2022), free on arXiv
- [A mobile-based deep learning model for cassava disease diagnosis](https://doi.org/10.3389/fpls.2019.00272), Ramcharan and colleagues (2019), open access; the drop from test to field
- [Accuracy of a smartphone-based object detection model, PlantVillage Nuru](https://doi.org/10.3389/fpls.2020.590889), Mrisho and colleagues (2020), open access; Nuru against extension agents and farmers
- [Top 10 things to know about M-Shwari](https://www.cgap.org/blog/top-10-things-know-about-m-shwari), Cook and McKay for CGAP (2015)
- [InkubaLM model card](https://huggingface.co/lelapa/InkubaLM-0.4B), Lelapa AI, with its languages, training data and licence
- [GhanaNLP](https://ghananlp.org/), the open-source group behind the models in Khaya
- [Artificial intelligence in healthcare: transforming patient safety with intelligent systems](https://doi.org/10.3389/fmed.2024.1522554), De Micco and colleagues (2025), open access; one of the seminar's set readings
