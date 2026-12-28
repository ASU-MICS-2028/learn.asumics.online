---
title: Adapting a model to one field without breaking it
course: natural-language-processing
topic: adapting-llms
order: 4
video: {type: mixed, youtube: null}
sources:
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section C questions)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (69:01 to 69:43)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 6.md (49:35 to 50:37)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 (results/stage5_domain.json, results/agriculture_leakfree.json, rescore_agri.py, stage5_domain.py lines 30 to 40)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 (README.md; report/latex/main.tex sections C2, C5 and C6, Tables C6, C8 and C9)
  - arxiv.org/abs/2004.10964, arxiv.org/abs/1612.00796, arxiv.org/abs/2308.08747, arxiv.org/abs/2405.09673, arxiv.org/abs/2403.08763
  - arxiv.org/abs/2005.11401 (Lewis et al. 2020, retrieval-augmented generation)
  - McCloskey and Cohen 1989, Catastrophic interference in connectionist networks, Psychology of Learning and Motivation 24
---

# Adapting a model to one field without breaking it

## What you'll learn

What a domain is, the three ways to make a general model good at one (continued pretraining, fine-tuning and retrieval), why tuning can make a model forget what it knew, how to measure the gain and the loss together, and how mixing data and choosing what to tune keep the loss small.

## Before you start

You should know what pretraining is ([pretraining and scale](../03-transformers-and-llms/03-pretraining-and-scale.md)), what instruction tuning does ([instruction tuning](01-instruction-tuning.md)) and how perplexity scores a model ([perplexity](../02-n-gram-language-models/02-perplexity.md)). The mechanics of cheap tuning are in [fine-tuning cheaply with LoRA](03-lora.md). For the network side, see [transformers and attention](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md) in Machine Learning Essentials.

## A cocoa helper that forgot how to write a letter

Mr Agyapong is an agricultural extension officer in Juaso. Cocoa farmers call him about black pod, capsids and when to spray, and he can't reach them all. He asks a small open language model about black pod and gets a vague answer that reads like a textbook from another continent.

So he tunes it. He gathers 800 question-and-answer pairs from his office's leaflets and trains the model on them for a few hours on a borrowed GPU. Now it answers cocoa questions in the leaflets' style, with the right spray intervals.

A week later a farmer asks it to help write a short letter to the district assembly about a bad road. The reply drifts into fungicide advice halfway through. The model that could write a polite letter before tuning can't do it well now.

How do you teach a model one field without breaking what it already knew? And how would Mr Agyapong have spotted the damage before the farmer did?

## What a domain is

A **domain** is a kind of text marked by its topic, its words and its style. The model learnt from general text, mostly web pages, so a domain is any area where real text looks different from that.

- Medicine: clinical notes full of short forms ("BP", "Hx", "2/7" for two days), drug names, and a clipped style with no full sentences.
- Farming: crop and pest names, local units ("bags per acre"), and advice tied to seasons and places.
- Law: long sentences, old words ("hereinafter"), and references to acts and sections that must be exact.

The same word can mean different things in each. "Discharge" in a hospital means leaving the ward or a fluid from a wound; in law it means being released from a duty; on a farm it might be water leaving an irrigation pipe. A general model has seen all of these, but not in the mix a doctor or Mr Agyapong needs.

## Three ways to get there

In our class this topic wasn't a lecture. It was Section C of the first prosit: build an English model for one domain, explain the routes you could have taken, then show how you trained and tested it. We learnt it by doing it, and defended it in the viva. In a later lecture the lecturer pointed out that the Section C tuning we did was still next-word prediction, checked with perplexity, much like the first route below. In another he described keeping one small adapter per domain, one for agriculture and one for health, and switching them on and off.

### Continued pretraining

Keep training the model the way it was first trained: predict the next word on raw text, only now the text is from your domain. No labels are needed, just a lot of domain text: research reports, leaflets, court judgments. This is also called **domain-adaptive pretraining**.

Gururangan and colleagues tested this on four domains (biomedical papers, computer science papers, news and reviews). A second round of pretraining on in-domain text helped on tasks in every one of them, and a further round on the task's own unlabelled text helped again.

It teaches the field's words and style, but not how to answer questions.

### Fine-tuning on examples

Train on pairs of input and the answer you want: a farmer's question and the right reply, a doctor's notes and a clean summary. This is supervised fine-tuning, the same idea as [instruction tuning](01-instruction-tuning.md) but with domain examples. It needs fewer examples than continued pretraining, but each one must be checked by someone who knows the field, because the model will copy their mistakes too.

Many teams do both: continued pretraining for the vocabulary, then fine-tuning for the behaviour.

### Retrieval

Leave the weights alone. When a question comes in, search a collection of domain documents, paste the best few into the prompt, and ask the model to answer from them. This is **retrieval-augmented generation** (RAG), which Lewis and colleagues named in 2020, and it gets its own lessons later in this course.

Nothing in the model changes, so it can't forget. When the spray schedule changes, Mr Agyapong swaps one leaflet instead of retraining. The cost is that the model still writes like a general model, and a bad search gives it the wrong page to read.

| | Continued pretraining | Fine-tuning | Retrieval |
|---|---|---|---|
| What changes | The weights | The weights | Only the prompt |
| Data needed | Lots of raw domain text | Hundreds to thousands of checked examples | Documents to search |
| Teaches | Words and style | Behaviour and format | Facts, at the moment of asking |
| Risk of forgetting | Yes | Yes | None |
| When facts change | Train again | Train again | Swap the document |

## Catastrophic forgetting

Every skill a neural network has lives in the same weights. Each update on cocoa leaflets nudges them so cocoa text becomes more likely, and nothing in that update cares what happens to letters or health questions. Push long enough and the weights drift away from the settings that made those things work.

McCloskey and Cohen described this in 1989 in small networks taught one task after another: learning the second task wiped out much of the first. It became known as **catastrophic forgetting**. Kirkpatrick and colleagues later showed a way to limit it in networks learning one game after another: slow down learning on the weights that matter most for the old tasks.

It still happens in large language models. Luo and colleagues tuned models on a series of tasks and found forgetting in general across models from 1 billion to 7 billion weights, and in that range the bigger models forgot more.

Forgetting gets worse with:

- a higher learning rate (bigger steps move the weights further);
- more training steps on the same narrow data;
- narrower data (800 leaflets in one style pull harder than a broad mix);
- usually, changing more of the weights.

It isn't only facts that go. A model can lose a habit, such as saying "I don't know" or declining a question it shouldn't answer. That kind of loss is easy to miss, because nobody thinks to test for it.

## Measuring the gain and the loss together

Mr Agyapong only tested on cocoa questions, and every number went the right way.

To see both sides you need at least two held-out test sets (text kept out of training), scored on the base model and the tuned model:

1. In-domain: domain text the model never trained on. If you split by question, keep near-copies of a question on the same side, or the score flatters you.
2. General: ordinary text from outside the domain, such as Wikipedia paragraphs. This shows what was lost.

A third set helps: another domain, or a few everyday requests (write a letter, decline an off-topic question) whose answers you read yourself.

Perplexity works for the first two because the base and tuned models share a tokeniser, so their scores are comparable. For each test, report the change from the base:

$$
\text{change} = \frac{\text{tuned} - \text{base}}{\text{base}} \times 100\%
$$

For perplexity, a negative change means better. Set your rule before you look, for example: keep a run only if in-domain perplexity falls by at least 20% and no other test gets more than 5% worse.

Here's that rule on three made-up training runs for Mr Agyapong's model.

```python
# Perplexity on three held-out test sets, before and after tuning (lower is better)
base = {"cocoa": 14.2, "general": 18.0, "health": 11.5}
runs = {
    "gentle":  {"cocoa": 8.9, "general": 18.6, "health": 11.9},
    "hard":    {"cocoa": 7.1, "general": 26.3, "health": 16.2},
    "replay":  {"cocoa": 7.6, "general": 18.4, "health": 11.8},
}

def change(new, old):
    return round(100 * (new - old) / old, 1)   # percent; negative means better

for name, scores in runs.items():
    row = {test: change(scores[test], base[test]) for test in base}
    ok = row["cocoa"] <= -20 and max(row["general"], row["health"]) <= 5
    print(name, row, "keep" if ok else "reject")

# gentle {'cocoa': -37.3, 'general': 3.3, 'health': 3.5} keep
# hard {'cocoa': -50.0, 'general': 46.1, 'health': 40.9} reject
# replay {'cocoa': -46.5, 'general': 2.2, 'health': 2.6} keep
```

The "hard" run has the best cocoa score and would win if cocoa were the only test.

## Mixing data to limit forgetting

The simplest fix is to keep showing the model some of what it already knew. Mix general text, or general instruction examples, into the domain training data. This is called **replay**: the model rehearses old material while learning new.

Ibrahim and colleagues continued pretraining large models on new data and found that replaying some of the old data, together with a carefully restarted learning rate schedule, matched the results of retraining from scratch on everything. How much to replay depends on how far the new domain is from the old one, so treat the share as a setting and pick it on your dev set (held-back data used to choose settings), the same way you pick a learning rate.

This mixer adds general examples up to a chosen share, then shuffles them in.

```python
import random

def mix(domain, general, replay_share, seed=0):
    """Add enough general examples that they make up replay_share of the result."""
    n_general = round(len(domain) * replay_share / (1 - replay_share))
    rng = random.Random(seed)
    batch = domain + rng.sample(general, n_general)
    rng.shuffle(batch)
    return batch

leaflets = [f"cocoa-{i}" for i in range(800)]
everyday = [f"general-{i}" for i in range(5000)]

mixed = mix(leaflets, everyday, replay_share=0.2)
print(len(mixed))                                          # 1000
print(sum(x.startswith("general") for x in mixed))         # 200
print(mixed[:3])                                           # ['cocoa-796', 'general-3490', 'cocoa-563']
```

With a 20% share, Mr Agyapong's 800 leaflet pairs get 200 general examples alongside them. If his model should decline off-topic questions, the general examples should include a few off-topic questions with polite refusals, or it never learns to say no.

Other ways to lose less: a lower learning rate, fewer steps, and stopping when the general score starts to climb.

## Choosing what to tune

The less you change, the less can break. Climb only as far as you need:

```mermaid
flowchart TD
    Q["Does the model need new facts<br/>that change often?"] -->|yes| R["Retrieval: change nothing,<br/>search documents"]
    Q -->|no| S["Does it need a new style<br/>or new habits?"]
    S -->|no| P["Prompting with examples"]
    S -->|yes| A["Train a small adapter,<br/>base weights frozen"]
    A --> C{"Good enough on<br/>in-domain tests?"}
    C -->|yes| D["Keep it; check the<br/>general tests too"]
    C -->|no| F["Tune more of the weights,<br/>with replay, and watch both tests"]
```

An **adapter** is a small set of extra weights trained while the original weights stay frozen; LoRA is the common kind, and [its lesson](03-lora.md) shows how it works. Because the base is untouched, you can switch the adapter off and get the original model back, or keep one adapter per domain and load the one you need.

Adapters forget less, but they also learn less. Biderman and colleagues compared LoRA with full fine-tuning on code and maths, for both continued pretraining and instruction tuning. LoRA learnt less of the new domain than full fine-tuning, and kept more of the base model's skills outside it.

So Mr Agyapong should start with retrieval over his leaflets, since spray advice changes, and add an adapter trained with replay only if farmers need the leaflets' plain style.

## In the course

In Prosit 1 Section C, each group took a general English model and adapted it to one field, then explained the routes they considered and how they tested the result. Here is what each group's tuning gained and lost.

- Group 1 adapted Qwen2.5-0.5B to agriculture with LoRA at ranks 2, 8 and 32 and scored each version on held-out farming text and on 500 WikiText-2 paragraphs. On a re-check that removed test questions also found in training, agriculture perplexity fell from 15.956 to 7.567, 6.693 and 5.998 as the rank grew. General perplexity was 19.704 for the base model and 19.441, 20.355 and 23.707 for the three ranks: the rank that learnt the most also lost the most. Their repo isn't linked here yet.
- Group 2 tuned Qwen2.5-1.5B-Instruct with LoRA on farmer advice, then found it answered anything, saying for example that Brazil won the 2022 World Cup (Argentina did). They traced this to their own cleaning, which had removed out-of-scope questions, so the model never saw an example of declining. Rather than retrain, they put the base model, with the adapter switched off, in front as a gatekeeper that judges whether a question is about farming. It declined all 30 unrelated questions they wrote but let through only 171 of 200 farming ones (85.5%). [Group 2's repo](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)
- Group 3 also built a health model; their repo isn't linked here.

## Revision

**Key points**

- A domain is a kind of text with its own topic, words and style: medicine, farming and law are examples.
- Continued pretraining teaches a domain's words from raw text; fine-tuning teaches behaviour from checked examples; retrieval adds facts at question time without changing the model.
- Tuning moves shared weights, so the model can lose general skills and habits. This is catastrophic forgetting.
- Higher learning rates, more steps, narrow data and, usually, tuning more weights all make forgetting worse.
- Score the base and tuned models on in-domain and general held-out sets, and set your keep-or-reject rule before you look.
- Replay (mixing general examples into domain training) limits forgetting; pick its share on the dev set.
- Change as little as you can: retrieval, then an adapter, then more weights.

**Definitions**

- **Domain**: a kind of text marked by its topic, vocabulary and style, such as clinical notes or court judgments.
- **Domain-adaptive pretraining**: continuing next-word training on raw text from one domain.
- **Retrieval-augmented generation (RAG)**: searching documents for each question and putting the best ones in the prompt.
- **Catastrophic forgetting**: a network losing earlier skills when it's trained on something new.
- **Replay**: mixing examples of old data into new training so the model keeps practising what it knew.
- **Adapter**: a small set of extra weights trained while the base model stays frozen.

**Practice questions**

1. A team tunes a model on court judgments. Legal-text perplexity falls from 12 to 7, and they declare success. What should they have measured too, and how?

    ??? note "Answer"
        What the model lost. They should score the base and tuned models on held-out general text (and ideally another domain and a few everyday requests) and report the change on each. A big fall on legal text with a big rise on general text means the model forgot, and the run may not be worth keeping.

2. Mr Agyapong's spray schedule changes every season. Which route suits that, and why?

    ??? note "Answer"
        Retrieval. The schedule lives in documents he can swap, so the model always reads the current one and nothing needs retraining. Tuning would bake last season's schedule into the weights, and he'd have to retrain every time it changed.

3. A tuned clinic model now answers every question, even "What's the best football boot?". Give one cause and two fixes.

    ??? note "Answer"
        The training data had only clinic questions with full answers, so the model never saw an example of declining. Fixes: add some off-topic questions with polite refusals to the training mix (replay), or put a check in front that sends off-topic questions to a fixed refusal, for example the base model with the adapter switched off.

## Further reading

- [Don't stop pretraining: adapt language models to domains and tasks](https://arxiv.org/abs/2004.10964), Gururangan and colleagues on continued pretraining in four domains
- [Overcoming catastrophic forgetting in neural networks](https://arxiv.org/abs/1612.00796), Kirkpatrick and colleagues on protecting the weights old tasks need
- [An empirical study of catastrophic forgetting in large language models during continual fine-tuning](https://arxiv.org/abs/2308.08747), Luo and colleagues
- [LoRA learns less and forgets less](https://arxiv.org/abs/2405.09673), Biderman and colleagues on adapters against full fine-tuning
- [Simple and scalable strategies to continually pre-train large language models](https://arxiv.org/abs/2403.08763), Ibrahim and colleagues on replay and learning rate schedules
- [Retrieval-augmented generation for knowledge-intensive NLP tasks](https://arxiv.org/abs/2005.11401), Lewis and colleagues
- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook
