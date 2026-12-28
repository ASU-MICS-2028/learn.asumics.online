---
title: Tokens, tokenisers and word vectors
course: natural-language-processing
topic: language-and-computers
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 2 part 1.md (60:26 to 64:39)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 3 part 2.md (00:44 to 13:55)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (20:00 to 32:44)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 9.md (Quiz 1 feedback, 42:16 to 42:32)
  - KB/ashesi/notes/Natural Language Processing/Prosit 1/Prosit 1 Personal Notes.md (BPE, topic check only)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 (bpe.py, README, results/stage3_smoothing.md)
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr (README, src/csasr/lid/char_ngram.py, src/csasr/text.py, docs/model_card.md)
  - Sennrich, Haddow and Birch 2016, Neural machine translation of rare words with subword units
  - Petrov et al. 2023, Language model tokenizers introduce unfairness between languages
  - Jurafsky and Martin, Speech and Language Processing, 3rd edition draft, chapters 2 and 5
  - Token counts for GPT-2 and GPT-4o tokenisers checked with tiktoken (gpt2, o200k_base), 28 Dec 2026
---

# Tokens, tokenisers and word vectors

## What you'll learn

Why text has to be cut into tokens, the usual ways to cut it, and how byte-pair encoding learns its pieces. Then how each token becomes a list of numbers that carries some meaning, and how to tell whether two words are close.

## Before you start

[What NLP is](01-what-is-nlp.md) sets the scene. You need no maths beyond multiplying and adding.

## The same message, two prices

Esi sells carved stools and drums at the craft market in Aburi. She wants a chatbot on her phone that answers customers in English and in Twi, and she pays the chatbot company by the **token**. "How are you?" and the casual Twi greeting "Ɛte sɛn?" are both short, but the Twi one can take twice as many tokens on older tokenisers, so it costs her more.

Nobody charges extra for Twi on purpose. The cost comes from how the model cuts text up before reading it.

## A computer can't read letters

A model only works with numbers, so the first job is to cut text into pieces and give each piece a number, its **ID**. "The stool is ready" might become 812, 7, 305 and 64. The pieces are **tokens**, the program that cuts them is a **tokeniser**, and the list of every token it knows is its **vocabulary**.

One rule matters more than which tokeniser you pick: pick one and never swap it between training and use. Train a model with one way of cutting, feed it text cut another way, and it sees pieces it never learnt.

Choices before cutting matter too. Lower-casing everything makes "Stool" and "stool" one token, which is usually sensible. But it also turns "US" (the country) into "us", and the model can no longer tell them apart.

## Three ways to cut

Take one sentence: "The carver is carving stools."

| Way to cut | Tokens | Count |
|---|---|---|
| Words | `The` `carver` `is` `carving` `stools` `.` | 6 |
| Characters | `T` `h` `e` `␣` `c` `a` `r` `v` `e` `r` ... | 29 |
| Subwords | `The` `carve` `r` `is` `carv` `ing` `stool` `s` `.` | 9 |

(`␣` is a space. Every subword tokeniser learns its own split; this is one example.)

Word tokens are easy to follow, but the vocabulary gets huge. "Carve", "carved", "carver" and "carving" are separate entries, and the model learns nothing about one from the others. A word missing from training (a new name, a typo) gets a catch-all `<UNK>` ("unknown") token, and its meaning is lost.

Character tokens fix that. The vocabulary is a few dozen letters and marks, and nothing is ever unknown. But sequences get long: 29 tokens for five words. Longer sequences cost more time and money, and the model has to look further back to connect words.

Subword tokens sit in between. Common words stay whole, and rare words break into known pieces, so "carvers" can be read as `carve` + `r` + `s` even if it was never seen. Almost every large language model uses subwords, most often learnt with byte-pair encoding.

## Byte-pair encoding

**Byte-pair encoding (BPE)** builds a vocabulary by gluing together the pair of neighbouring symbols that appears most often, then doing it again, and again, until the vocabulary is the size you asked for. The method was first used for compressing files and was brought into NLP by Sennrich and colleagues in 2016.

Learn that sentence. On our first quiz, the feedback was that some answers praised BPE without saying what it actually does.

### A worked example by hand

Here's a tiny **corpus** (a collection of text to learn from) from Esi's shop, with word counts:

| Word | Times |
|---|---|
| carve | 5 |
| carver | 3 |
| carving | 4 |
| craft | 2 |
| crafts | 2 |

Split every word into letters, with `_` marking the end, so `carve` is `c a r v e _`. Then count every pair of neighbours, weighted by how often the word appears. The pair `c a` appears in carve (5 times), carver (3) and carving (4), so it scores 5 + 3 + 4 = 12. The pair `r a` only appears in craft and crafts, so it scores 2 + 2 = 4. Several pairs tie at 12 (`a r` and `r v` as well), and we take the first one we met, `c a`.

Merge 1 glues `c` and `a` into a new symbol `ca`, so the three carve words now start `ca r v`. Count again: `ca r` scores 12, so merge 2 makes `car`, and merge 3 makes `carv`. Merge 4 is different. `carv e` appears in carve and carver but not carving, so it scores 5 + 3 = 8.

```mermaid
flowchart LR
    A["c a r v e r _"] -->|"merge 1: c + a"| B["ca r v e r _"]
    B -->|"merge 2: ca + r"| C["car v e r _"]
    C -->|"merge 3: car + v"| D["carv e r _"]
    D -->|"merge 4: carv + e"| E["carve r _"]
```

### The same thing in Python

```python
from collections import Counter

# A tiny corpus: how often each word appears. "_" marks the end of a word.
corpus = {"carve": 5, "carver": 3, "carving": 4, "craft": 2, "crafts": 2}
words = {tuple(w) + ("_",): n for w, n in corpus.items()}

def count_pairs(words):
    pairs = Counter()
    for symbols, n in words.items():
        for a, b in zip(symbols, symbols[1:]):
            pairs[a, b] += n
    return pairs

def merge(words, pair):
    new = {}
    for symbols, n in words.items():
        out, i = [], 0
        while i < len(symbols):
            if symbols[i:i + 2] == pair:
                out.append(symbols[i] + symbols[i + 1])
                i += 2
            else:
                out.append(symbols[i])
                i += 1
        new[tuple(out)] = n
    return new

merges = []
for step in range(1, 7):
    pair, n = count_pairs(words).most_common(1)[0]
    words = merge(words, pair)
    merges.append(pair)
    print(step, pair, n)
# 1 ('c', 'a') 12
# 2 ('ca', 'r') 12
# 3 ('car', 'v') 12
# 4 ('carv', 'e') 8
# 5 ('carve', '_') 5
# 6 ('carv', 'i') 4

for symbols in words:
    print(" ".join(symbols))
# carve_
# carve r _
# carvi n g _
# c r a f t _
# c r a f t s _

def tokenise(word):
    symbols = tuple(word) + ("_",)
    for pair in merges:                      # replay the merges in the order learnt
        symbols = tuple(merge({symbols: 1}, pair))[0]
    return list(symbols)

print(tokenise("carvers"))   # ['carve', 'r', 's', '_']
print(tokenise("crave"))     # ['c', 'r', 'a', 'v', 'e', '_']
```

(`most_common` keeps the pair it met first when two tie, the same rule we used by hand.)

"Carvers" was never in the corpus, but it comes out as `carve` + `r` + `s`. "Crave" has the same letters in another order and gets no help: every letter stays alone. Real tokenisers run tens of thousands of merges, and you choose how many, since each merge adds one token to the vocabulary.

## Why Twi costs more

Back to Esi's bill. A tokeniser learns its merges from its training text. If that text is mostly English, English words get merged into single tokens and other languages are left in small bits.

Many modern tokenisers, including the two below, work on **bytes** (the units a computer stores text in) rather than letters. An English letter is one byte. The Twi letter "ɛ" takes two bytes, which you can check in Python:

```python
print(len("e".encode("utf-8")), len("ɛ".encode("utf-8")))   # 1 2
```

If the tokeniser rarely saw "ɛ" in training, it never learnt to merge its two bytes, so each "ɛ" costs two tokens. We ran a few greetings through two real tokenisers with OpenAI's open [tiktoken](https://github.com/openai/tiktoken) library:

| Text | GPT-2's tokeniser (2019) | GPT-4o's tokeniser (2024) |
|---|---|---|
| How are you? | 4 tokens | 4 tokens |
| Ɛte sɛn? | 8 tokens | 5 tokens |
| thank you | 2 tokens | 2 tokens |
| medaase (Twi for "thank you") | 3 tokens | 3 tokens |

GPT-2 split each "ɛ" into two meaningless byte pieces. The newer tokeniser has a much bigger vocabulary (about 200,000 tokens against GPT-2's 50,257) and does better, but the Twi greeting still costs more than the English one. Petrov and colleagues measured this across many languages in 2023 and found the same text could take up to 15 times as many tokens in one language as in another.

Companies charge per token, so the same message costs more. A model reads a fixed number of tokens at once, so less Twi fits. And pieces that small carry little meaning, which makes the language harder to learn.

## From IDs to vectors

An ID like 46 tells the model nothing. Nothing about it says "stool" is closer to "chair" than to "mango". IDs name things; we need numbers that describe them.

### One-hot vectors

The simplest step up is a **one-hot vector**: a list as long as the vocabulary, all zeros except a single 1 in the word's own slot. With a vocabulary of four words, "stool" is [1, 0, 0, 0] and "chair" is [0, 0, 1, 0].

Every word is then equally far from every other, and with a vocabulary of 50,000, each word is 50,000 numbers, nearly all zero.

### Word vectors

A **word vector** (or **embedding**) is a short list of numbers, often a few hundred, where words used in similar ways get similar numbers. Think of each number as a score on some quality, though real models learn qualities without tidy names.

Here's a made-up version with three qualities: made of wood, you sit on it, you eat it.

| Word | Wood | Sit on it | Eat it |
|---|---|---|---|
| stool | 0.9 | 0.8 | 0.0 |
| chair | 0.8 | 0.9 | 0.1 |
| drum | 0.8 | 0.1 | 0.0 |
| mango | 0.1 | 0.0 | 0.9 |

Real vectors are learnt, not typed in. A model reads millions of sentences and nudges each word's numbers to better predict the words around it, so words that fill the same gaps ("I sat on the ___") end up close. The best-known early version, word2vec (Mikolov and colleagues, 2013), showed vectors could capture relations: "king" minus "man" plus "woman" lands near "queen". Some directions also track grammar, such as plural against singular.

### Measuring closeness with cosine similarity

**Cosine similarity** measures the angle between two vectors: pointing the same way gives 1, at right angles gives 0.

$$
\cos(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\lVert \mathbf{u} \rVert \, \lVert \mathbf{v} \rVert}
$$

The top, \( \mathbf{u} \cdot \mathbf{v} \), multiplies the lists slot by slot and adds up. The bottom divides by each vector's length, so only direction counts.

```python
import math

def cosine(u, v):
    dot = sum(a * b for a, b in zip(u, v))
    return dot / (math.sqrt(sum(a * a for a in u)) * math.sqrt(sum(b * b for b in v)))

# One-hot: a vocabulary of four words, one slot each
one_hot = {"stool": [1, 0, 0, 0], "drum": [0, 1, 0, 0],
           "chair": [0, 0, 1, 0], "mango": [0, 0, 0, 1]}
print(cosine(one_hot["stool"], one_hot["chair"]))   # 0.0
print(cosine(one_hot["stool"], one_hot["mango"]))   # 0.0

# Made-up 3-number word vectors: (made of wood, you sit on it, you eat it)
vec = {"stool": [0.9, 0.8, 0.0], "drum": [0.8, 0.1, 0.0],
       "chair": [0.8, 0.9, 0.1], "mango": [0.1, 0.0, 0.9]}
for other in ["chair", "drum", "mango"]:
    print(other, round(cosine(vec["stool"], vec[other]), 2))
# chair 0.99
# drum 0.82
# mango 0.08
```

## One word, many meanings

Vectors like these are **static**: one per word, fixed for good. That breaks on words with two meanings. "Cell" in "the police locked him in a cell" and in "a blood cell under the microscope" gets the same numbers.

Modern language models build **contextual vectors** instead: they start from each token's static vector and adjust it using the words around it. Next to "police", "cell" is pulled towards prisons; next to "blood", towards biology. The adjusting is done by attention, which has its own lesson in the transformers topic.

## In the course

This topic came to us in pieces: words to IDs to vectors in a Prosit 1 check-in, then vectors in one lecture and static against contextual vectors in another. BPE never had a lecture; it turned up on the first quiz. In the first prosit, each group built a language model for a Ghanaian language with little written text, so how to cut the text was an early decision.

- Group 1 learnt their BPE tokenisers from their training split only, and tried eight vocabulary sizes from 1,000 to 16,000, sweeping the 1,000 to 4,000 range finely to find the best size.
- For the final project, Group 3 built speech recognition for clinic talk mixing English with Twi, Ewe or Ga, and labelled each word's language. Their tagger cuts every word, padded with `<` and `>`, into chunks of one to three characters, so "the" becomes `<`, `t`, `h`, `e`, `>`, `<t`, `th`, `he`, `e>`, `<th`, `the`, `he>`. [Group 3's code-switching repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)

## Revision

**Key points**

- Text is cut into tokens and each token gets an ID. Use the same tokeniser for training and for use.
- Word tokens mean huge vocabularies and unknown words; characters mean long sequences; subwords sit between.
- BPE starts from single symbols and keeps merging the most frequent neighbouring pair until the vocabulary is the size you want. New text is cut by replaying the merges in order.
- A tokeniser learnt mostly from English leaves other languages in small pieces, so the same message takes more tokens, costs more and fits less into the model.
- IDs carry no meaning. One-hot vectors make every word equally far apart. Word vectors put similar words close, and cosine similarity measures how close.
- Static vectors give a word one meaning; contextual vectors change with the surrounding words.

**Definitions**

- **Token**: one piece of text (a word, part of a word, a character or a byte) that a model treats as a unit.
- **Tokeniser**: the program that cuts text into tokens and maps them to IDs.
- **Byte-pair encoding (BPE)**: a way to learn subword tokens by repeatedly merging the most frequent pair of neighbouring symbols until the vocabulary reaches a chosen size.
- **One-hot vector**: a vector as long as the vocabulary, all zeros except a 1 in the word's own slot.
- **Word vector (embedding)**: a short list of learnt numbers for a token, placed so that tokens used in similar ways are close together.
- **Cosine similarity**: the dot product of two vectors divided by their lengths; 1 means they point the same way, 0 means they share nothing (at right angles).
- **Contextual vector**: a token's vector after it has been adjusted by the other words in its sentence.

**Practice questions**

1. Explain byte-pair encoding to someone in three sentences, without the words "better" or "smarter".

    ??? note "Answer"
        Start by splitting every word in the training text into single characters (or bytes). Count every pair of neighbouring symbols across the text and glue the most frequent pair into one new symbol. Repeat until the vocabulary reaches the size you chose; to cut new text, replay the same merges in the same order.

2. Using the corpus in the worked example, why did merge 4 (`carv` + `e`) score 8 and not 12?

    ??? note "Answer"
        All three carve words start with `carv`, but only "carve" (5 times) and "carver" (3 times) have an `e` next. "Carving" has `i`, so 5 + 3 = 8.

3. A chatbot company says its model "supports Twi". Esi finds Twi messages cost more than English ones and the answers are worse. Give one reason based on tokens, and one thing she could check.

    ??? note "Answer"
        The tokeniser was probably trained mostly on English, so Twi words and letters like "ɛ" are cut into many small pieces: more tokens per message, less Twi fits into the model at once, and the pieces carry little meaning. She could run the same message in both languages through the company's token counter and compare.

## Further reading

- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free draft textbook: chapter 2 (Words and Tokens) covers BPE, chapter 5 covers embeddings
- [Byte-Pair Encoding tokenization](https://huggingface.co/learn/llm-course/chapter6/5), the Hugging Face course's walk-through with code
- [Neural machine translation of rare words with subword units](https://arxiv.org/abs/1508.07909), the 2016 paper that brought BPE into NLP
- [Language model tokenizers introduce unfairness between languages](https://arxiv.org/abs/2305.15425), Petrov and colleagues' 2023 study of token costs across languages
