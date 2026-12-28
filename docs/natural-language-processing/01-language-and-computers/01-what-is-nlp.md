---
title: "What NLP is: from ELIZA to ChatGPT"
course: natural-language-processing
topic: language-and-computers
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 1.md (16:44 to 41:51, 122:22 to 137:21)
  - School/Natural Language Processing/ course outline (checking only)
  - Weizenbaum 1966, ELIZA, Communications of the ACM 9(1)
  - Turing 1950, Computing machinery and intelligence, Mind 59(236)
  - Shannon 1948, A mathematical theory of communication (section 3)
  - Brown et al. 1990, A statistical approach to machine translation, Computational Linguistics 16(2)
  - Bengio et al. 2003, A neural probabilistic language model, JMLR 3
  - Mikolov et al. 2013, Efficient estimation of word representations in vector space (arXiv)
  - Vaswani et al. 2017, Attention is all you need (arXiv)
  - Devlin et al. 2018, BERT (arXiv)
  - openai.com/index/language-unsupervised (11 Jun 2018)
  - Brown et al. 2020, Language models are few-shot learners (arXiv)
  - openai.com/index/chatgpt (30 Nov 2022)
  - Joshi et al. 2020, The state and fate of linguistic diversity (arXiv)
  - Orife et al. 2020, Masakhane, machine translation for Africa (arXiv)
  - en.wikipedia.org/wiki/Languages_of_Ghana (about 80 languages, citing Ethnologue 17th ed.)
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr README (The problem)
---

# What NLP is: from ELIZA to ChatGPT

## What you'll learn

What natural language processing (NLP) is, why human language is so hard for a computer, and how the field got from hand-written rules in the 1960s to the chatbots you use today. You'll also see the kinds of jobs NLP does, and why most African languages are still left out.

## Before you start

Nothing, this is a good place to start. Some of the history mentions neural networks. You don't need the maths for this lesson, but if you want it, Machine Learning Essentials covers it:

- [From the perceptron to neural networks](../../machine-learning-essentials/06-neural-networks/01-perceptron-to-mlp.md)
- [Recurrent neural networks](../../machine-learning-essentials/07-beyond-cnns/01-recurrent-neural-networks.md)
- [Transformers and attention](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md)

## A chatbot for a pharmacy in Winneba

Abena runs a small pharmacy near the main lorry station in Winneba. Her customers send WhatsApp messages all day: "Do you have Panadol?", "Are you open on Sunday?", "Medaase, but the price is too high." Some write in English, some in Fante, some in Effutu, the Effutu people's own language, and plenty mix two languages in one message.

She wants a program that reads these messages and replies. What would it need to understand "the price is too high"? And why is a reply in Fante so much harder to build than one in English?

## What NLP means

Abena's bot would be a **natural language processing** (NLP) system: a program that works with natural language, meaning the languages people use with each other (English, Fante, Ewe, sign languages) rather than languages built for computers, like Python. It has to make sense of what comes in (is this a question? is the customer annoyed?) and produce a reply. If it also listened to voice notes, that would count as NLP too: this course covers speech as well as text.

## Why language is hard for a computer

### One sentence, more than one meaning

"Ama told Esi that she had passed." Who passed? Ama or Esi? A person uses what they know about the two women to guess. The sentence alone doesn't say.

"I saw the nurse with the thermometer." Did you use a thermometer to see her, or was she holding one? This is **ambiguity**: the same words can carry more than one meaning.

People settle ambiguity without thinking. A computer has to do it on purpose.

### Meaning depends on context

"Is it open?" means nothing until you know what "it" is. In Abena's chat it probably means the pharmacy.

Context also includes the world. "The price is too high" from a regular customer is bargaining. From a stranger it may be a complaint. A program that only looks at the words in front of it misses most of this.

### Many languages, mixed together

There are over 7,000 languages in the world. About 80 are spoken in Ghana alone. A method built for English often breaks on them. Twi and Ewe are tonal (the pitch of a syllable can change the word), and written text often leaves the tone out.

On top of that, people switch between languages inside one sentence. "Medaase, but the price is too high" starts in Akan (Twi and Fante both say it) and ends in English. This is called **code-switching**, and it is normal speech across Ghana. A system trained on one language at a time stumbles over it.

## Era 1: rules written by hand

In 1950 the British mathematician Alan Turing asked whether a machine could think, and proposed a test instead of a definition: put a person in conversation with a hidden machine and a hidden human, and see if they can tell which is which. This became known as the **Turing test**.

In 1966 Joseph Weizenbaum at MIT published **ELIZA**, one of the first chatbots. Its best-known script, DOCTOR, played a therapist. You typed a sentence, and ELIZA looked for a keyword or pattern, then turned part of your sentence back into a question. Type "I need a holiday" and it might ask "Why do you need a holiday?"

In our first lecture we tried ELIZA live, with the class suggesting what to type, and the lecturer named ChatGPT as today's best, sixty years on. ELIZA feels clever for about three messages. Then it starts to repeat itself, because there is nothing behind it except the rules.

Here is the idea in a few lines of Python. Each rule is a pattern and a reply template. The program tries the rules in order and uses the first one that matches.

```python
import re

rules = [
    (r"i need (.*)", "Why do you need {0}?"),
    (r"i am (.*)", "How long have you been {0}?"),
    (r"(.*) mother(.*)", "Tell me more about your family."),
    (r"(.*)", "Please go on."),
]

def reply(text):
    text = text.lower().strip(".!?")
    for pattern, answer in rules:
        match = re.fullmatch(pattern, text)
        if match:
            return answer.format(*match.groups())

print(reply("I need a new phone."))
print(reply("I am tired of the heat."))
print(reply("My mother sells fish at the beach."))
print(reply("I need my mother."))
print(reply("Dumsor again!"))
```

It prints:

```text
Why do you need a new phone?
How long have you been tired of the heat?
Tell me more about your family.
Why do you need my mother?
Please go on.
```

The first three look almost human. The fourth gives the trick away: "my mother" should have become "your mother". The real ELIZA had extra rules to swap "my" and "your", "I" and "you". But every fix is another rule, and the last line shows the deeper problem. "Dumsor again!" is a complaint about the lights going off, and no rule covers it, so the program falls back to "Please go on."

That is the trouble with rules. Language has far too many cases to list, and every new language needs a new rulebook written by someone who speaks it.

## Era 2: counting instead of writing rules

The next idea was to let the computer learn from real text. The seed is older than ELIZA: in 1948 Claude Shannon, working on the maths of communication, showed that if you pick each word using only how often it follows the word before, you get strings that start to look like English. Counting which words follow which is the idea behind the **n-gram model**: guess the next word from the last one, two or more words.

By the 1990s, with more text stored on computers, this statistical approach had taken over much of the field. A well-known 1990 paper from IBM translated French into English by learning from a large set of sentences in both languages, with no grammar rules written in. Statistical spam filters and spelling correctors came out of this way of working.

Counting has a weakness. A model that has only counted can't say anything about a word pair it has never seen, and it treats "doctor" and "nurse" as two unrelated strings. The next lessons cover n-grams and unseen words:

- [What a language model does: n-grams and the Markov assumption](../02-n-gram-language-models/01-predicting-the-next-word.md)
- [Unseen words and smoothing](../02-n-gram-language-models/03-smoothing-and-unknown-words.md)

## Era 3: neural networks and word vectors

A neural network learns patterns from data by adjusting millions of numbers called weights (our first lecture spent a good while on this, and the Machine Learning Essentials links under "Before you start" have the maths).

For language, the big step was giving each word a list of numbers, called a **word vector**, so that words used in similar ways get similar numbers. In 2003 Yoshua Bengio and colleagues built a language model that learned word vectors and next-word prediction together, and it beat the n-gram models of the time. In 2013 a Google team led by Tomas Mikolov released word2vec, a fast way to learn word vectors from huge amounts of text. With vectors, "doctor" and "nurse" end up close together, so what the model learns about one helps with the other.

The next lesson, [Tokens, tokenisers and word vectors](02-tokens-and-word-vectors.md), shows how text is cut into pieces and turned into these numbers.

## Era 4: transformers and large language models

In June 2017 a Google team published "Attention is all you need", which described the **transformer**. Instead of reading one word at a time, a transformer looks at every word in the sentence at once and learns which other words matter for each one. In "Ama told Esi that she had passed", it can learn which earlier words "she" might point to, and use the rest of the text to choose. Working on all the words in parallel lets it train much faster on GPUs, so models could get far bigger. The "T" in GPT stands for transformer.

The other half of the story is the training data. Labelled examples (text a person has tagged with the right answer, such as a message marked "complaint") are slow and costly to make, but ordinary text is everywhere. So the trick is to hide a word and train the model to predict it, which turns any text into training data with no one labelling it by hand. In October 2018 Google's BERT was trained this way and did well across many tasks. OpenAI's first GPT, from June 2018, predicted the next word instead, then was tuned for each task. GPT-3, described in May 2020, had 175 billion weights, and it showed that making the model much bigger kept making it better, even at tasks it was only shown a few examples of.

A **large language model** (LLM) is a model like this: a transformer trained on a huge amount of text to predict words. ChatGPT, released on 30 November 2022, is an LLM that was then trained further to follow instructions and hold a conversation.

```mermaid
flowchart LR
    A["1950<br/>Turing's test"] --> B["1966<br/>ELIZA"]
    B --> C["1990<br/>Statistical<br/>translation"]
    C --> D["2003<br/>Neural language<br/>model"]
    D --> E["2013<br/>word2vec"]
    E --> F["2017<br/>Transformer"]
    F --> G["2018<br/>BERT, first GPT"]
    G --> H["2020<br/>GPT-3"]
    H --> I["2022<br/>ChatGPT"]
```

## What NLP is used for

Here are the main jobs NLP does, using Abena's messages as the example.

| Task | What it does | In the pharmacy |
|---|---|---|
| Text classification | Puts a text in a category | Is this message an order, a question or a complaint? |
| Sentiment analysis | Says whether the feeling is positive or negative | Is the customer happy with the price? |
| Named entity recognition | Finds names of people, places, products, dates | Pull "Panadol" and "Sunday" out of a message |
| Machine translation | Turns one language into another | Answer a Fante message in Fante |
| Summarisation | Makes a long text short | One line on what yesterday's 60 messages were about |
| Speech recognition | Turns speech into text | Understand a voice note |

Before LLMs, each of these usually needed its own model. Now one large model can attempt most of them if you ask in plain words. It does them well in English. In Fante or Effutu it is much weaker, which brings us to the last question.

## Why African languages are left out

A model learns a language from text in that language. English has an almost endless supply online. Most languages have very little. A 2020 study of language technology found that only a small fraction of the world's 7,000-plus languages get any real attention from it. Africa has over 2,000 languages, yet they make up only a small fraction of the data and research in NLP.

A language with little digital text is called a **low-resource language**. Here is why so many African languages are in that group:

- Little is written online. Many speakers write in English, or write the local language in private chats no one can collect.
- What exists is often one kind of text, such as a Bible translation, so a model learns to sound like scripture.
- Spelling varies. Special letters (Twi's ɛ and ɔ, Ewe's ɖ and ƒ) are often typed as plain ones, so one word turns up in several forms.

The result is that a Fante speaker gets worse spell-checking, worse translation and worse speech recognition than an English speaker, from the same app. Our course spends a lot of its time on exactly this problem: see [Building a language model when you have little text](../02-n-gram-language-models/04-a-model-for-a-low-resource-language.md).

## In the course

Each of the course's three prosits (group projects built around a problem) set one kind of NLP problem:

- Prosit 1: build a language model for a low-resource Ghanaian language, then tune an English model to work well in one field.
- Prosit 2: build an app builder that lets people who can't code describe a backend API in plain words and have agents write and test it.
- Prosit 3: build dictation for hospital doctors who speak English with African accents.

The final projects were: answers drawn from Parliament's record, clinical notes from bilingual speech, and speech recognition for mixed-language clinic talk.

Group 3 took on that last one, where a patient might start a sentence in Twi, Ewe or Ga and finish it in English. Their README notes that public recordings of English and Twi mixed together exist, but that as far as they found, there are none for English with Ewe or English with Ga. [Group 3's code-switching repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)

## Revision

**Key points**

- NLP is building computer systems that work with human language: understanding it, producing it, in text and in speech.
- Language is hard for computers because of ambiguity (one sentence, several meanings), context (meaning depends on who, where and what came before) and the number of languages, often mixed in one sentence.
- Hand-written rules came first (ELIZA, 1966) and break on anything no one wrote a rule for. Counting which words follow which (n-grams) took over by the 1990s.
- Neural networks then learned word vectors (2003, word2vec 2013), and transformers (2017) trained on huge amounts of text gave large language models such as GPT-3 (2020) and ChatGPT (2022).
- Most African languages are low-resource: little digital text, uneven spelling and few datasets, so the tools work worse for their speakers.

**Definitions**

- **Natural language processing (NLP)**: building computer systems that understand or produce natural language, written or spoken.
- **Ambiguity**: when the same words can carry more than one meaning.
- **Code-switching**: switching between two or more languages within one conversation or sentence.
- **N-gram model**: a model that predicts the next word from counts of the last few words.
- **Word vector**: a list of numbers standing for a word, learned so that words used in similar ways get similar numbers.
- **Transformer**: a neural network that looks at all the words in a sequence at once and learns which ones matter for each other.
- **Large language model (LLM)**: a very large transformer trained on huge amounts of text to predict words.
- **Low-resource language**: a language with little digital text to train models on.

**Practice questions**

1. Add a rule to the ELIZA code so that "Dumsor again!" gets a better reply. Then explain why adding rules is not a good long-term plan for Abena's chatbot.

    ??? note "Answer"
        Put a rule such as `(r"(.*)dumsor(.*)", "How does the power cut affect you?")` above the catch-all `(.*)` rule, since the rules are tried in order. But customers will also write "lights off", "no light", "ECG has taken the light" and the same thing in Fante and Effutu. Each needs its own rule, and the rules start to clash.

2. Give your own example of an ambiguous sentence, and say what a computer would need to know to settle it.

    ??? note "Answer"
        Many answers work. For example, "Kofi met Yaw at the station and he paid for the trotro." "He" could be Kofi or Yaw. To settle it, a computer needs the context around the sentence (who usually pays, what was said before), not just the sentence itself.

3. A company says its new chatbot "speaks every language". Why should you test it in Ewe before believing that for Ewe speakers?

    ??? note "Answer"
        Ewe is a low-resource language, with far less text online than English. A model learns each language from the text it saw, so it may handle Ewe badly or fail on Ewe mixed with English. Test it on real Ewe messages and count the mistakes.

## Further reading

- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook; chapter 2 opens with ELIZA and regular expressions, and chapter 3 covers n-gram language models
- [ELIZA: a computer program for the study of natural language communication between man and machine](https://courses.cs.umbc.edu/331/papers/eliza.html), Weizenbaum's 1966 paper
- [Attention is all you need](https://arxiv.org/abs/1706.03762), the 2017 paper that introduced the transformer
- [The state and fate of linguistic diversity and inclusion in the NLP world](https://arxiv.org/abs/2004.09095), Joshi et al. 2020, on which languages get left out
- [Masakhane: machine translation for Africa](https://arxiv.org/abs/2003.11529), how a community of African researchers started building tools for their own languages
