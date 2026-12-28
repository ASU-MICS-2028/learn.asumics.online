---
title: "BM25, dense retrieval and how to measure search"
course: natural-language-processing
topic: retrieval-and-rag
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 4.md (97:22 to 99:13 sparse vs dense, TF-IDF and BM25 named, 98:01 dense for projects; 166:25 BM25 left to read)
  - KB/ashesi/notes/Natural Language Processing/Discussions/ProSit 2 Quiz Preparation.md (72:13 to 106:05, evidence the topic was examined, not a fact source)
  - Robertson and Zaragoza 2009, The Probabilistic Relevance Framework (BM25 and Beyond), sections 3.4 to 3.5, equations 3.12 to 3.15, k1 and b ranges
  - lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/similarities/BM25Similarity.html (idf = log(1 + (N - n + 0.5)/(n + 0.5)), k1 = 1.2, b = 0.75)
  - Karpukhin et al. 2020, Dense Passage Retrieval for Open-Domain Question Answering (abstract and retrieval results table)
  - Cormack, Clarke and Buettcher 2009, Reciprocal Rank Fusion (k = 60)
  - huggingface.co/sentence-transformers/all-MiniLM-L6-v2 model card (384-number vectors)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-2 docs/decisions/0037-dense-minilm-search.md, README.md results table, kb/compare.json, kb/questions.json
---

# BM25, dense retrieval and how to measure search

## What you'll learn

How BM25 improves on TF-IDF's counting, how dense retrieval finds a match when the words differ, and how to put a number on a search system with precision@k, recall@k, MRR and nDCG.

## Before you start

You should know how TF-IDF scores a document: [Finding documents: term counts and TF-IDF](./01-finding-documents-with-tf-idf.md). It helps to know word vectors and cosine similarity ([Tokens, tokenisers and word vectors](../01-language-and-computers/02-tokens-and-word-vectors.md)) and precision and recall ([Precision, recall and imbalance](../../machine-learning-essentials/04-evaluating-models/02-precision-recall-and-imbalance.md)).

## The advert that kept winning

Mansa runs a motorbike repair and spare-parts shop at the lorry station in Atebubu. Her apprentices answer customers on WhatsApp from a folder of short notes, and she wants a search box for them. Six of the notes:

| Note | Text |
|---|---|
| 1 | clean dust off the brake pads on the motorbike with a rag |
| 2 | motorbike motorbike motorbike cheap motorbike tyres motorbike helmets motorbike deals |
| 3 | new helmets arrive on friday so order early |
| 4 | replace the brake pads if cleaning does not help |
| 5 | a leaking fuel tank can catch fire so push it outside now |
| 6 | always oil the chain before a long motorbike ride |

Note 2 is a supplier's advert someone pasted in. An apprentice types "motorbike brake pads" into a quick search that multiplies raw counts by idf, with no log and no cosine. It puts the advert first, ahead of note 1, which answers the question exactly.

The advert never mentions brakes. Why does it win, and what should a search engine do instead?

## Counting, length and two missing knobs

Each query word scores "how often it appears in this note" (term frequency, tf) times "how rare it is across the notes" (inverse document frequency, idf, the version defined in the next section), and the scores are added up:

| Note | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Raw count × idf | 2.75 | 4.16 | 0.00 | 2.06 | 0.00 | 0.69 |

Six mentions of "motorbike" count six times as much as one. The TF-IDF lesson's two fixes help: taking a log of the count slows repeats down, and cosine similarity stops long documents winning just by being long. But the log has no ceiling, so a document can always gain by saying a word again, and cosine fixes length in one set way, with no knob to turn it up or down. BM25 gives you a ceiling and a knob.

## BM25

For a query \(q\) and document \(d\), BM25 adds up one score per query word \(w\):

$$\text{BM25}(q, d) = \sum_{w \in q} \text{idf}(w) \cdot \frac{\text{tf}(w, d)\,(k_1 + 1)}{\text{tf}(w, d) + k_1 \left(1 - b + b \,\frac{|d|}{\text{avgdl}}\right)}$$

\(|d|\) is the document's length in words and avgdl is the average length in the collection. \(k_1\) and \(b\) are two settings you choose. For idf, this lesson uses the version in Lucene and Elasticsearch, two widely used search libraries:

$$\text{idf}(w) = \ln\left(1 + \frac{N - n_w + 0.5}{n_w + 0.5}\right)$$

where \(N\) is the number of documents and \(n_w\) is how many contain \(w\). The "1 +" keeps it above zero even for a word found in most documents.

### Saturation: \(k_1\)

In a document of average length the bracket is 1, and the fraction becomes \(\text{tf}(k_1 + 1) / (\text{tf} + k_1)\). With \(k_1 = 1.2\):

| Count of the word | 1 | 2 | 5 | 10 | 50 |
|---|---|---|---|---|---|
| Score before idf | 1.00 | 1.38 | 1.77 | 1.96 | 2.15 |

Each extra mention adds less, and the score can never pass \(k_1 + 1 = 2.2\). This ceiling is **saturation**.

### Length: \(b\)

The bracket \(1 - b + b\,|d|/\text{avgdl}\) is above 1 for a longer-than-average document and below 1 for a shorter one, and a bigger bracket shrinks the score. So a word counts for less in a long document, where it was more likely to turn up by chance. \(b = 0\) ignores length; \(b = 1\) scales fully by it. Robertson and Zaragoza's survey reports that \(k_1\) between 1.2 and 2 and \(b\) between 0.5 and 0.8 work well in many settings, and Lucene and Elasticsearch default to \(k_1 = 1.2\), \(b = 0.75\).

### The advert, by hand

"motorbike" is in notes 1, 2 and 6, so \(N = 6\), \(n_w = 3\), and

$$\text{idf}(\text{motorbike}) = \ln\left(1 + \frac{3.5}{3.5}\right) = \ln 2 \approx 0.693$$

The average note length is 10 words.

- Note 2 has 10 words, so its bracket is 1. Six mentions: \(6 \times 2.2 / (6 + 1.2) \approx 1.833\), times 0.693 gives 1.27.
- Note 1 has 12 words, so its bracket is \(0.25 + 0.75 \times 1.2 = 1.15\), and \(k_1\) times that is 1.38. One mention: \(2.2 / (1 + 1.38) \approx 0.924\), times 0.693 gives 0.64.

With raw counts the advert got 6 times note 1's score for "motorbike". Under BM25 it gets just under 2 times. Note 1 also matches "brake" and "pads", so now it wins.

## Try BM25 in Python

This script scores the six notes both ways.

```python
import math
from collections import Counter

docs = [
    "clean dust off the brake pads on the motorbike with a rag",
    "motorbike motorbike motorbike cheap motorbike tyres motorbike helmets motorbike deals",
    "new helmets arrive on friday so order early",
    "replace the brake pads if cleaning does not help",
    "a leaking fuel tank can catch fire so push it outside now",
    "always oil the chain before a long motorbike ride",
]
bags = [Counter(d.split()) for d in docs]
N = len(docs)
avgdl = sum(sum(b.values()) for b in bags) / N

def idf(word):
    n = sum(1 for b in bags if word in b)       # how many documents have the word
    return math.log(1 + (N - n + 0.5) / (n + 0.5))

def bm25(query, k1=1.2, b=0.75):
    scores = []
    for bag in bags:
        dl = sum(bag.values())
        s = 0.0
        for w in query.split():
            tf = bag[w]
            s += idf(w) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avgdl))
        scores.append(s)
    return scores

def tfidf(query):                               # raw count times idf, the wrong way
    return [sum(bag[w] * idf(w) for w in query.split()) for bag in bags]

def ranking(scores):
    return [i + 1 for i in sorted(range(N), key=lambda i: -scores[i]) if scores[i] > 0]

q = "motorbike brake pads"
print("avgdl", round(avgdl, 2))
print("TF-IDF", [round(s, 2) for s in tfidf(q)], ranking(tfidf(q)))
print("BM25  ", [round(s, 2) for s in bm25(q)], ranking(bm25(q)))
print("BM25  ", ranking(bm25("leaking tank")), bm25("bike wont stop"))
# avgdl 10.0
# TF-IDF [2.75, 4.16, 0.0, 2.06, 0.0, 0.69] [2, 1, 4, 6]
# BM25   [2.54, 1.27, 0.0, 2.15, 0.0, 0.72] [1, 4, 2, 6]
# BM25   [5] [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
```

BM25 drops the advert from first to third, behind both brake-pad notes.

## When the words don't match

In the last line, a customer writes "bike wont stop" and every note scores 0. Notes 1 and 4 are what he needs, but he said "bike" where they say "motorbike", and "wont stop" where they say "brake".

BM25 and TF-IDF are **sparse retrieval**: each document is a vector with one slot per vocabulary word, nearly all zeros, and two texts only meet where they share a word. That makes sparse search very good at exact strings, such as a part number, and blind to two words that mean the same thing.

## Dense retrieval

**Dense retrieval** turns every text into a short list of numbers, an **embedding**, made by a neural network trained so that texts with similar meanings get nearby vectors. "bike wont stop" and "replace the brake pads" share no words, but a good model puts them close together.

Search has two steps:

1. Ahead of time, run every document through the model and store its vector.
2. When a query arrives, turn it into a vector the same way and find the stored vectors nearest to it, usually by cosine similarity. This is **nearest-neighbour search**.

```mermaid
flowchart LR
    D[Each note] --> E1[Document encoder] --> V[(Stored vectors)]
    Q[Query] --> E2[Query encoder] --> QV[Query vector]
    QV --> S{Nearest neighbours}
    V --> S
    S --> R[Top k notes]
```

Encoding the query and each document separately like this is called a **bi-encoder**. Documents are encoded once, not again for every query, which makes it fast. Dense Passage Retrieval (DPR), by Karpukhin and colleagues in 2020, trained two [BERT encoders](../03-transformers-and-llms/01-encoders-and-decoders.md), one for questions and one for passages. On four of the five datasets they tried, it found a passage holding the answer in its top 20 results 9 to 19 points more often than a strong BM25 system. On the fifth, SQuAD, BM25 still won.

Small ready-made models do well: all-MiniLM-L6-v2 from sentence-transformers turns a sentence into 384 numbers. With millions of documents, a **vector database** (or a library such as FAISS) stores the vectors and searches them approximately, checking only a likely part of them.

## Hybrid search and re-ranking

Sparse and dense miss different things: a dense model can place a part number it rarely saw in training almost anywhere. So many systems run both and merge the lists. Their scores aren't on the same scale, so a common trick uses only the positions. **Reciprocal rank fusion** (RRF) gives each document

$$\text{RRF}(d) = \sum_{\text{lists}} \frac{1}{60 + \text{rank of } d \text{ in that list}}$$

(60 is the constant from the paper that proposed it) and sorts by the total.

An apprentice searches "leaking tank". BM25 returns only note 5. Say a dense model returns notes 6, 5, 1, in that order. Fused:

- note 5: \(1/61 + 1/62 \approx 0.0325\)
- note 6: \(1/61 \approx 0.0164\)
- note 1: \(1/63 \approx 0.0159\)

Note 5 is in both lists, so it goes to the top.

A **cross-encoder** reads the query and one document together and gives a single relevance score, which is more accurate than a bi-encoder but far too slow to run on every document. So systems **re-rank**: a fast retriever picks the top 50 or 100, and the cross-encoder reorders just those.

## How to measure search

To choose, Mansa needs a test. Write down real questions, and for each mark the notes that answer it (these marks are **relevance judgements**). Run each system and look at its top \(k\).

Three questions. BM25's lists come from the script; the dense lists are made up.

| Question | Right notes | BM25 top 3 | Dense top 3 |
|---|---|---|---|
| motorbike brake pads | 1, 4 | 1, 4, 2 | 4, 2, 1 |
| leaking tank | 5 | 5 | 6, 5, 1 |
| bike wont stop | 1, 4 | (nothing) | 4, 2, 1 |

**Precision@k** is the share of the top \(k\) that are right. Divide by \(k\) even if fewer came back. Dense on the first question: 2 of 3, so \(2/3\).

**Recall@k** is the share of all the right notes that reached the top \(k\). Dense on the first question: \(2/2 = 1\). BM25 on the third: \(0/2 = 0\).

**MRR** (mean reciprocal rank) looks at where the first right answer sits. Score each question 1 divided by that position (0 if none), then average. Dense: \(1\), \(1/2\), \(1\), so MRR \(= 2.5/3 \approx 0.833\).

**nDCG** (normalised discounted cumulative gain) gives credit for each right result, shrunk the further down it sits, then divides by the best possible so a perfect list scores 1:

$$\text{DCG@}k = \sum_{i=1}^{k} \frac{\text{rel}_i}{\log_2(i + 1)} \qquad \text{nDCG@}k = \frac{\text{DCG@}k}{\text{best possible DCG@}k}$$

\(\text{rel}_i\) is 1 if the result at position \(i\) is right, 0 if not. Dense on the first question has right notes at positions 1 and 3: \(1 + 1/\log_2 4 = 1.5\). The best list puts them at 1 and 2: \(1 + 1/\log_2 3 \approx 1.631\). So nDCG@3 \(\approx 0.920\).

Averaged over the three questions:

| System | P@3 | R@3 | MRR | nDCG@3 |
|---|---|---|---|---|
| BM25 | 0.333 | 0.667 | 0.667 | 0.667 |
| Dense | 0.556 | 1.0 | 0.833 | 0.823 |

BM25 found every right note for the first two questions. The one with no shared words cost it a third of its recall, MRR and nDCG.

Three questions is far too few to choose a system on.

## In the course

The lecture on retrieval built up to TF-IDF. It named sparse and dense retrieval and BM25, said that for our projects we would most likely use dense retrieval, and left BM25 for us to read up on. The measures in this lesson were never lectured. We met all of it in the second prosit, whose written theory questions covered retrieval for RAG, and we revised them ourselves before the quiz. In that prosit each group built an agent that turns a plain-language request into a working backend API.

- Group 1's agent looks up short "recipes" (worked code examples) before writing code, so they measured how best to find them. On 111 labelled questions (101 had a right recipe to find), BM25 put a right recipe first 58% of the time and in the top 3 74% of the time. Dense search with all-MiniLM-L6-v2 scored 68% and 95%, and a BM25 plus MiniLM hybrid 72% and 87%. So the hybrid was best when only the first result counts, and dense was best in the top 3. Their agent reads 3 recipes, so they chose dense. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-2)

## Revision

**Key points**

- Raw counts let a document win by repeating a word. A log slows that with no ceiling; BM25 adds a ceiling (\(k_1\)) and a length knob (\(b\)).
- Sparse retrieval only matches shared words: good for exact part numbers and names, blind to synonyms. Dense retrieval matches meaning but can fumble rare strings.
- Hybrid search merges the two lists; re-ranking runs a slower cross-encoder on just the top few.
- Pick the measure that matches how the results will be used.

**Definitions**

- **BM25**: a sparse ranking function that adds up, over the query words, idf times a saturating, length-scaled term frequency.
- **Saturation**: extra repeats of a word add less and less, up to a ceiling of \(k_1 + 1\) times the idf.
- **Dense retrieval**: search by comparing embeddings of the query and the documents, usually with cosine similarity.
- **Bi-encoder**: a set-up that turns the query and each document into vectors separately, so document vectors can be stored ahead of time.
- **Reciprocal rank fusion**: merging ranked lists by adding \(1/(60 + \text{rank})\) from each list a document appears in.
- **MRR**: the average over questions of 1 divided by the position of the first relevant result.
- **nDCG@k**: discounted credit for relevant results in the top \(k\), divided by the best possible, so 1 is perfect.

**Practice questions**

1. With \(k_1 = 1.2\) and \(b = 0.75\), work out the score before idf for a word that appears once in a 20-word document when the average length is 10. Compare it with one mention in an average-length document.

    ??? note "Answer"
        The bracket is \(0.25 + 0.75 \times 20/10 = 1.75\), so \(k_1\) times it is 2.1, and the score is \(2.2 / (1 + 2.1) \approx 0.71\). In an average-length document it's \(2.2 / 2.2 = 1\).

2. Mansa's apprentices only ever read the top result. Which of the four measures should she use to choose a system, and why?

    ??? note "Answer"
        MRR, or precision@1. Both care about what sits in first place. Recall@3 and nDCG@3 give credit for right notes in second and third place, which her apprentices never read. Precision@1 asks only whether the top note is right. MRR also gives full credit for a right top note, and little for one further down.

3. A system's top 5 for one question is: wrong, right, wrong, wrong, right. The collection holds 3 right documents. Work out precision@5, recall@5 and the reciprocal rank.

    ??? note "Answer"
        Precision@5 is \(2/5 = 0.4\). Recall@5 is \(2/3 \approx 0.667\), since one right document never showed up. The first right result is at position 2, so the reciprocal rank is \(1/2 = 0.5\).

## Further reading

- [Speech and Language Processing, chapter 11: Information Retrieval and RAG](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook draft, on BM25 and dense retrieval
- [The Probabilistic Relevance Framework: BM25 and Beyond](https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf), Robertson and Zaragoza's survey of where BM25 comes from and how to set it
- [Dense Passage Retrieval for Open-Domain Question Answering](https://arxiv.org/abs/2004.04906), the DPR paper
- [Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf), the short paper behind RRF
