---
title: What can go wrong with language models
course: natural-language-processing
topic: adapting-llms
order: 5
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 2 part 1.md (24:09 to 27:38, stochastic parrots aside)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 7.md (opening, AI-coloured photo idea only)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 16.md (40:09, keep patient data on the hospital's server)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A Q13)
  - School/Natural Language Processing/Grad NLP Final Project Fall 2026.docx.pdf (ethical analysis section)
  - Bender, Gebru, McMillan-Major and Shmitchell 2021, On the Dangers of Stochastic Parrots, FAccT '21 (sections 3, 4 and 6)
  - Mata v. Avianca, S.D.N.Y. 1:22-cv-01461, Opinion and Order on Sanctions, 22 June 2023
  - Koenecke et al. 2020, Racial disparities in automated speech recognition, PNAS 117(14)
  - Koenecke et al. 2024, Careless Whisper, arxiv.org/abs/2402.08021
  - Carlini et al. 2021, Extracting training data from large language models, arxiv.org/abs/2012.07805
  - The New York Times Co. v. Microsoft Corp. et al., S.D.N.Y. 1:23-cv-11195, complaint filed 27 Dec 2023
  - FCC Declaratory Ruling FCC 24-17, released 8 Feb 2024
  - Luccioni, Viguier and Ligozat 2022, Estimating the carbon footprint of BLOOM, arxiv.org/abs/2211.02001
  - github.com/ASU-MICS-2028/nlp-group-1-capstone (eval/results/u-user-study/run.md)
  - github.com/ASU-MICS-2028/nlp-group-2-final-project (report/sections/04-ethics.md, report/sections/03-solution-evaluation.md Table 4)
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr (README.md lines 123 and 285, docs/report_draft.md line 9, app/server.py line 8)
---

# What can go wrong with language models

## What you'll learn

How language models make things up, work worse for some people, leak private data, copy other people's work, help people deceive and use energy, and the habits that lower each risk.

## Before you start

It helps to know how a model learns from raw text ([pretraining](../03-transformers-and-llms/03-pretraining-and-scale.md)), how it picks each next word ([decoding](../03-transformers-and-llms/04-decoding.md)) and how it's taught to behave ([alignment](02-alignment-rlhf-and-dpo.md)). How to compare groups fairly is covered in Machine Learning Essentials' [fairness lesson](../../machine-learning-essentials/04-evaluating-models/03-fairness-and-responsible-ml.md), which this lesson doesn't repeat.

## A voice assistant for a bank in Bibiani

Afia manages operations at a small rural bank in Bibiani, a gold-mining town in the Western North Region. Customers ask the same questions all day: what's my balance, when is the loan repayment due, why was I charged this fee? A company offers her a WhatsApp voice assistant. A customer sends a voice note, a speech recogniser types out what they said, a large language model writes the answer, and a computer voice sends it back as a voice note.

The demo is smooth, in polite English. Twi is "coming soon".

Before she signs, Afia writes down what worries her. What happens when the bot doesn't know the answer? Will it understand an old cocoa farmer who speaks Sefwi? Where do the customers' account details go? And if a fraudster can make a voice that sounds like her branch manager, what then?

## How this was taught

There was no ethics lecture in our course. The topic came up in asides. During an early Prosit 1 check-in, the lecturer told us about the "stochastic parrots" paper (below). In another session, an AI tool asked to colour an old black-and-white photo filled the gaps with things that were never there, which led to a class rule: never hand in AI-written code you can't explain. And in the Prosit 3 presentations, keeping patients' voices on the hospital's own computers came up as a design choice.

The real work was written. The first prosit asked each of us what the ethical problems with large language models are and how to address them, and every final project report needed an ethics section built on published work. This lesson follows those questions, using public sources.

## Making things up

A language model is trained to produce likely text, not true text. When it doesn't know something, the likeliest-sounding answer is usually a confident guess. This is called **hallucination**: output that reads well but isn't supported by any source.

The photo from class works the same way: the colouring tool filled blank areas with whatever seemed likely for that scene, and it looked convincing.

One well-known case is from a New York court. In 2023 two lawyers filed a court document citing court decisions that didn't exist, with made-up quotes. One of them had asked ChatGPT for cases, and when he asked it "Is Varghese a real case", it said it was. The judge fined the lawyers and their firm US$5,000, and wrote that there's nothing wrong with using a reliable AI tool, but lawyers must check what they file.

Speech models do it too. In one 2024 study, Koenecke and colleagues found that about 1% of the transcriptions made by OpenAI's Whisper, a speech recogniser, of their test recordings (as of 2023) had whole phrases or sentences nobody said, and 38% of those included harms such as violence or false claims of authority.

What helps:

- Make the model answer from documents you trust and cite them, so a person can check (retrieval-augmented generation, later in the course).
- Let it say "I don't know", and treat its output as a draft a named person signs.

## Who it works badly for

People who are well represented in the training data get a better model. People who aren't get a worse one, often without anyone noticing, because the average looks fine.

In a 2020 study, Koenecke and colleagues ran speech recognisers from Amazon, Apple, Google, IBM and Microsoft on interviews with Black and white Americans. The average **word error rate** (roughly, the share of words the system got wrong) was 0.35 for Black speakers and 0.19 for white speakers.

Language is another gap. Most of the world's languages have very little text online (the [low-resource lesson](../02-n-gram-language-models/04-a-model-for-a-low-resource-language.md) covers why). So Afia's Sefwi-speaking customers would get the worst service from an assistant meant to serve them.

### Test each group, not just the average

The fix starts with measuring. In a trial of the assistant, Afia could record which language each test voice note was in, the words in it and how many the system got wrong.

```python
# Each test voice note: the sender's language, words said, words the bot got wrong
notes = [
    ("English", 40, 4), ("English", 35, 3), ("English", 50, 5), ("English", 45, 4),
    ("English", 30, 3), ("English", 40, 4), ("Twi", 30, 9), ("Twi", 25, 8),
    ("Sefwi", 20, 11),
]

def error_rate(rows):
    words = sum(r[1] for r in rows)
    wrong = sum(r[2] for r in rows)
    return wrong / words

print(f"all senders: {error_rate(notes):.2f}")
for group in ["English", "Twi", "Sefwi"]:
    rows = [r for r in notes if r[0] == group]
    print(f"{group}: {error_rate(rows):.2f} ({len(rows)} of {len(notes)} notes)")

# all senders: 0.16
# English: 0.10 (6 of 9 notes)
# Twi: 0.31 (2 of 9 notes)
# Sefwi: 0.55 (1 of 9 notes)
```

0.16 overall sounds acceptable. Split by group, the Sefwi speaker lost more than half their words; the English notes are most of the test, so they pull the average towards their score. The printout also shows how thin the evidence is: one Sefwi note tells you almost nothing, so Afia needs many more, from different people.

## Private data going where it shouldn't

The first risk is in the training data. Models can repeat text they were trained on word for word. Carlini and colleagues showed this with GPT-2: by asking the model the right way, they pulled out hundreds of exact passages from its training text, including names, phone numbers and email addresses that had appeared publicly online, each in just one document. Bigger models leaked more.

The second is what you send in. Every question Afia's customers ask, with names and account numbers, goes to whoever runs the model, so the bank needs to know where it's stored, who can read it, and whether it trains the next model. In Ghana, the Data Protection Act, 2012 (Act 843) covers personal data like this.

What helps:

- Keep sensitive data in-house. In the Prosit 3 presentations, one group recommended running Whisper on the hospital's own server so patient data never has to leave the hospital.
- Strip names and account numbers before text reaches the model.
- Get consent for anything you record or keep, and say how long you'll keep it.

## Whose work is it?

Large models are trained on text collected from the web, much of it under copyright, usually without asking the people who wrote it. In December 2023 The New York Times sued Microsoft and OpenAI in a New York federal court. Its complaint says their models were built by copying millions of its articles, and it shows examples of GPT-4 repeating long stretches of Times articles almost word for word. The companies say training is fair use. This is a lawsuit, so these are claims by one side, not a ruling.

For your own work: check the licence of every dataset you train on (the [low-resource lesson](../02-n-gram-language-models/04-a-model-for-a-low-resource-language.md) explains the codes), credit sources, and check output isn't a copy before you publish it.

## Used on purpose to deceive

Some people use these tools to deceive on purpose, from scam messages in fluent English to cloned voices.

For Afia, the worst is a fraudster who uses the branch manager's voice from a radio interview to make a call asking a teller to move money. In February 2024 the US Federal Communications Commission ruled that calls using AI-generated voices count as "artificial voice" calls under its robocall law, so they need the consent of the person called. Its ruling notes that a cloned voice can convince someone that a person they trust wants them to do something they otherwise wouldn't.

What helps is mostly old-fashioned: never act on a voice or a message alone, call back on a known number, and require two people to approve money moves. Builders can also train the model to refuse obvious misuse (the [alignment lesson](02-alignment-rlhf-and-dpo.md) shows how), but nobody should rely on that alone.

## The energy bill

Large models use a lot of electricity. Luccioni and colleagues estimated that the final training run of BLOOM, an open model with 176 billion weights, emitted about 24.7 tonnes of CO₂-equivalent counting only the power the chips drew while training, and about 50.5 tonnes counting everything from making the hardware to running the data centre.

So ask whether you need a big model at all. A small model fine-tuned for one job can be good enough and run on a laptop.

## Stochastic parrots

Most of these worries were raised together in one 2021 paper: "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" by Emily Bender, Timnit Gebru, Angelina McMillan-Major and "Shmargaret Shmitchell" (a pen name). "Stochastic" means random, based on probabilities. A parrot repeats sounds without knowing what they mean. The paper describes a language model as a system for stitching together bits of language it has seen in its training data, according to how likely they are to go together, "but without any reference to meaning: a stochastic parrot".

Three of its points match this lesson:

- The costs and benefits don't fall on the same people. It asks whether it's fair for people in the Maldives, or the 800,000 people in Sudan hit by floods, to pay the climate price of ever-larger English models when similar models aren't being built for Dhivehi or Sudanese Arabic.
- Training sets too big to document leave you with "documentation debt": nobody can find out what's in them, so their harms go unchecked. The authors say to budget for documentation from the start.
- Fluent text makes people believe there's a mind behind it, so they trust it more than they should.

Whether models "only" parrot is still argued about (our class discussion ended on how you define creativity).

## Everyday safeguards

These habits answer Afia's list, in order.

```mermaid
flowchart LR
    D["Datasheet:<br/>what's in the data,<br/>licence, consent"] --> T["Test each group:<br/>language, accent,<br/>enough people per group"]
    T --> M["Model card:<br/>what it's for,<br/>results per group,<br/>known gaps"]
    M --> H["Human review:<br/>a named person<br/>approves"]
    H --> W["Watch it after<br/>launch: complaints,<br/>errors, misuse"]
    W --> T
```

1. Write a **datasheet** for each dataset (Gebru and colleagues, 2018): where it came from, who is in it, its licence and consent, and what it shouldn't be used for.
2. Test each group separately, with enough people in each.
3. Write a **model card** (Mitchell and colleagues, 2019): what the model is for and not for, its results for each group and its weak spots. Hugging Face puts model cards on its model pages.
4. Let the model draft and a named person approve, especially for money, health and law, and make the sources easy to check, because people won't check what's hard to check.
5. Watch it after launch: read complaints, track errors and misuse, and feed what you find back into testing.

## In the course

Each group's final project put one of the safeguards above into practice.

- Group 1 built a site that answers "What did my MP say?" from Parliament's record, with every point citing a dated speech. Six people tried the live site in a user study. They rated their trust in the summary 4.4 out of 5, but 3 of 5 could not tell whether the cited speech backed the summary, and nobody noticed on their own the line saying a second AI model had checked each point. [Group 1's capstone repo](https://github.com/ASU-MICS-2028/nlp-group-1-capstone)
- Group 2 turned doctor and patient speech in accented English and Twi into English clinical notes, and measured fairness across accents. With Whisper used as it comes, accents with no training data in AfriSpeech scored a word error rate of 0.515, against 0.375 for the rest. Fine-tuning cut Ghanaian speakers' rate from 0.338 to 0.231, but the accents it never saw moved from 0.515 to 0.626, a change they couldn't separate from zero with 62 held-out speakers. They report Twi separately rather than folding it into one average.
- Group 3 built speech recognition for clinic talk mixing English with Twi, Ewe and Ga. Their only new recordings were 25 role-played doctor and patient sentences from one group member, who signed a consent form, and the audio was never pushed to GitHub. Their app keeps a patient's audio only if the patient consents. [Group 3's code-switching repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)

## Revision

**Key points**

- A language model produces likely text, not true text. Ground it in trusted sources and have a person check.
- Models work worse for people thin in the training data, such as some accents and most African languages. Test each group, not the average.
- Models can repeat private training text, and what you send a hosted model leaves your hands. Keep sensitive data in-house.
- Training data is often copyrighted. Check licences and credit sources.
- Scams and cloned voices are now cheap. Don't act on a voice or message alone.
- Big models use a lot of energy. Ask whether a small one would do.
- Datasheets, model cards, per-group tests and human review are the everyday safeguards.

**Definitions**

- **Hallucination**: output that reads well but isn't supported by any source, such as an invented court case.
- **Word error rate**: roughly, the share of spoken words a speech recogniser gets wrong.
- **Stochastic parrot**: Bender and colleagues' name for a language model, which stitches together language it has seen by probability, without reference to meaning.
- **Datasheet**: a document recording where a dataset came from, who is in it, its licence and consent, and what it shouldn't be used for.
- **Model card**: a document recording what a model is for, how it was tested, its results for each group and its known weak spots.

**Practice questions**

1. A clinic tests a dictation tool on 200 recordings and reports a word error rate of 0.12. 180 of the recordings are from doctors trained in Accra and 20 are from doctors trained in Tamale. What would you ask before trusting the 0.12, and why?

    ??? note "Answer"
        Ask for each group's error rate separately. With 180 of 200 recordings from one group, 0.12 is mostly that group's score, and the other group's could be much worse without moving the average much. Also ask how many doctors made the 20 recordings: if it's two, the result says more about them than about the group.

2. Afia's team wants to paste customer complaints, with names and account numbers, into a free online chatbot to write replies faster. Name two risks and one change that lowers both.

    ??? note "Answer"
        The customers' details leave the bank for a company that may store them abroad, let staff read them or train later models on them, and Ghana's Data Protection Act covers this data. A model trained on that text could also repeat it to someone else. Removing names and account numbers before pasting lowers both risks.

3. Group 1's users trusted the summaries (4.4 out of 5), but most couldn't tell whether the cited speech backed them. Why is that a problem, even if the summaries were mostly right?

    ??? note "Answer"
        High trust without checking means that when the model is wrong, nobody catches it, and the wrong claim gets pinned on a real MP. Citations only protect people who can use them, which is why, after the study, the group turned the line about the AI check into a box telling people to open the cited speeches.

## Further reading

- [On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?](https://dl.acm.org/doi/10.1145/3442188.3445922), Bender, Gebru, McMillan-Major and Shmitchell, 2021
- [Mata v. Avianca, Opinion and Order on Sanctions (S.D.N.Y., 2023)](https://www.nhd.uscourts.gov/sites/default/files/pdf/Mata-v-Avianca-sanctions-order.PDF), the court's order on the invented cases
- [Careless Whisper: speech-to-text hallucination harms](https://arxiv.org/abs/2402.08021), Koenecke and colleagues, 2024
- [Racial disparities in automated speech recognition](https://pmc.ncbi.nlm.nih.gov/articles/PMC7149386/), Koenecke and colleagues, 2020
- [Extracting training data from large language models](https://arxiv.org/abs/2012.07805), Carlini and colleagues, 2021
- [Estimating the carbon footprint of BLOOM](https://arxiv.org/abs/2211.02001), Luccioni, Viguier and Ligozat, 2022
- [Datasheets for datasets](https://arxiv.org/abs/1803.09010), Gebru and colleagues, 2018
- [Model cards for model reporting](https://arxiv.org/abs/1810.03993), Mitchell and colleagues, 2019
- [Model cards on Hugging Face](https://huggingface.co/docs/hub/model-cards), how to write one for your own model
