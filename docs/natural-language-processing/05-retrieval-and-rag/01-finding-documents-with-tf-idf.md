---
title: "Finding documents: term counts and TF-IDF"
course: natural-language-processing
topic: retrieval-and-rag
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 4.md (62:23 to 166:25)
  - KB/ashesi/notes/Natural Language Processing/Discussions/ProSit 2 Quiz Preparation.md (78:39 to 92:47, topic check only)
  - Prosit 2 brief, Section A list (topic check only)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 (nlp-group-2-prosit-1/section_c_agriculture_llm/Agriculture_LLM.ipynb lines 78, 190 and 446)
  - github.com/ASU-MICS-2028/nlp-group-3-prosit-2 (README.md line 195, rag/library.py)
  - Jurafsky and Martin, Speech and Language Processing, 3rd edition draft, chapter 11 (Information Retrieval and RAG)
  - scikit-learn user guide, TF-IDF term weighting
---

# Finding documents: term counts and TF-IDF

## What you'll learn

How to find the right document for a question by counting words, why raw counts pick the wrong one, and how TF-IDF fixes most of that. You'll build a small search engine in plain Python and see what counting can never catch.

## Before you start

[Tokens, tokenisers and word vectors](../01-language-and-computers/02-tokens-and-word-vectors.md) explains vectors and cosine similarity, which this lesson uses. You need logarithms only at the level of "log10 of 100 is 2".

## A folder of notes in Ejura

Kwabena is an agricultural extension officer in Ejura, where a lot of the farming is maize and yam. His office has hundreds of short advice notes. Farmers text him questions, and he wants to type one in and get the right note back first. Here are five notes, cut down to a sentence or two each:

| Note | Text |
|---|---|
| armyworm | Fall armyworm eats the young leaves of maize. Check the maize every week and spray when you see the worms. |
| storage | Dry the maize well before you store it. Keep the bags off the floor so the weevils stay out. |
| fertiliser | Give the maize fertiliser two weeks after planting. Give the maize more at six weeks. Weed the maize field first, or the weeds take the maize fertiliser. |
| yam | Plant yam setts on mounds. Stake the yam vines when they start to climb. |
| tomato | Water tomato seedlings in the evening. Yellow leaves on a tomato plant can mean the soil is too wet. |

A farmer texts "armyworm on my maize". Which note should come back first, and how would a program know?

## The search problem

This is **information retrieval**: given a question, rank the documents by how well they answer it. The farmer's text is the **query**, each note is a **document**, and all the notes together are the **collection**. Kwabena's case, where the notes stay put and new queries keep arriving, is called ad hoc retrieval.

A chatbot that answers from Kwabena's notes needs this step first, to find the right note and hand it over: that is [retrieval-augmented generation](03-retrieval-augmented-generation.md).

## A bag of words

A program can count words. Lower-case every word, drop the punctuation, forget the order, and keep only how many times each word appears. This is a **bag of words**: tip the note's words into a bag, shake it, and count what's inside. The yam note becomes "yam" 2, and "plant", "setts", "on", "mounds" and the rest 1 each.

Line every note's counts up side by side and you get a **term-document matrix**: one row per word (term), one column per document, and each cell says how often that word appears in that document. Five of its rows:

| Word | armyworm | storage | fertiliser | yam | tomato |
|---|---|---|---|---|---|
| maize | 2 | 1 | 4 | 0 | 0 |
| leaves | 1 | 0 | 0 | 0 | 1 |
| yam | 0 | 0 | 0 | 2 | 0 |
| the | 3 | 4 | 5 | 1 | 2 |
| armyworm | 1 | 0 | 0 | 0 | 0 |

Read down a column and you get the note's **document vector**. Five notes use 69 different words, so each note is a list of 69 numbers, most of them 0. With thousands of notes and words, nearly every cell is 0. Vectors that are mostly zeros are called **sparse**, and search built on them is sparse retrieval.

## Counting the obvious way, and where it breaks

The simplest search adds up how often the query's words appear in each note. For "armyworm on my maize":

| Note | armyworm | on | my | maize | Total |
|---|---|---|---|---|---|
| armyworm | 1 | 0 | 0 | 2 | 3 |
| storage | 0 | 0 | 0 | 1 | 1 |
| fertiliser | 0 | 0 | 0 | 4 | **4** |
| yam | 0 | 1 | 0 | 0 | 1 |
| tomato | 0 | 1 | 0 | 0 | 1 |

The fertiliser note wins, because it says "maize" four times. The farmer gets advice on fertiliser while armyworms eat the crop.

Two things went wrong. Saying "maize" four times counted four times as much as saying it once. And "maize" counted as much as "armyworm", though most notes mention maize and only one mentions armyworm. The TF part of TF-IDF fixes the first problem and the IDF part fixes the second.

## Term frequency, squashed with a log

The **term frequency** of a word in a document starts as its count. To stop each extra mention adding as much as the first, squash the count with a logarithm:

$$
\text{tf}(w, d) =
\begin{cases}
1 + \log_{10}(\text{count of } w \text{ in } d) & \text{if the count is above 0} \\
0 & \text{if the count is 0}
\end{cases}
$$

| Count | 1 | 2 | 4 | 10 | 100 |
|---|---|---|---|---|---|
| tf | 1 | 1.30 | 1.60 | 2 | 3 |

A word said 100 times now scores 3, not 100. More mentions still score more, but each extra mention adds less, so repeating a word buys little.

Why two cases? The log of 0 has no value (no power of 10 gives 0), and most cells are 0, so a count of 0 gets a tf of 0 by hand. Some books use \( \log_{10}(\text{count} + 1) \) instead, which gives 0 for a count of 0.

## Inverse document frequency

The **document frequency** of a word, \( \text{df}(w) \), is how many documents contain it at least once. "Maize" is in 3 of the 5 notes, "armyworm" in 1, "the" in all 5. A word in few documents is a good clue, so turn df upside down:

$$
\text{idf}(w) = \log_{10} \frac{N}{\text{df}(w)}
$$

where \( N \) is the number of documents. This is the **inverse document frequency**.

| Word | df | N / df | idf |
|---|---|---|---|
| the | 5 | 1 | 0 |
| maize | 3 | 1.67 | 0.22 |
| leaves | 2 | 2.5 | 0.40 |
| armyworm | 1 | 5 | 0.70 |

"The" scores \( \log_{10} 1 = 0 \) and drops out completely. "Armyworm" gets more than three times the weight of "maize".

The log matters here too. In a folder of 1,000 notes, a word found in just 1 would get a weight of 1,000 without the log and drown out every other query word. With the log it gets 3.

## TF-IDF vectors and cosine similarity

The weight of a word in a document is the two multiplied together:

$$
\text{tf-idf}(w, d) = \text{tf}(w, d) \times \text{idf}(w)
$$

Do this for every cell and each note's column becomes a **TF-IDF vector**. A word weighs most when it is frequent in this note and rare in the collection. The query words in two notes:

| Word | armyworm note | fertiliser note |
|---|---|---|
| maize | 1.30 × 0.22 = 0.29 | 1.60 × 0.22 = 0.35 |
| armyworm | 1 × 0.70 = 0.70 | 0 |

The query gets a TF-IDF vector the same way. Words the collection has never seen, like "my", have no idf and are skipped.

To rank, compare the query vector with each note's vector by **cosine similarity**: multiply slot by slot, add up, and divide by both lengths. 1 means they point the same way; 0 means they share no words. The [tokens lesson](../01-language-and-computers/02-tokens-and-word-vectors.md) works through the formula. Dividing by length stops a long note winning just by having more words.

```mermaid
flowchart LR
    A["Notes"] --> B["Words and counts"]
    B --> C["TF-IDF vector per note"]
    Q["Query"] --> R["Query words and counts"]
    R --> S["Query TF-IDF vector"]
    C --> D["Cosine similarity, one score per note"]
    S --> D
    D --> E["Notes ranked, best first"]
```

## The whole thing in Python

Here is the whole search engine in standard-library Python.

```python
import math
import re
from collections import Counter

notes = {
    "armyworm": "Fall armyworm eats the young leaves of maize. Check the maize every week "
                "and spray when you see the worms.",
    "storage": "Dry the maize well before you store it. Keep the bags off the floor "
               "so the weevils stay out.",
    "fertiliser": "Give the maize fertiliser two weeks after planting. Give the maize more "
                  "at six weeks. Weed the maize field first, or the weeds take the maize fertiliser.",
    "yam": "Plant yam setts on mounds. Stake the yam vines when they start to climb.",
    "tomato": "Water tomato seedlings in the evening. Yellow leaves on a tomato plant "
              "can mean the soil is too wet.",
}

def words(text):
    return re.findall(r"[a-z]+", text.lower())   # lower-case words, punctuation dropped

counts = {name: Counter(words(text)) for name, text in notes.items()}   # bags of words

N = len(notes)
df = Counter(w for c in counts.values() for w in c)          # how many notes have each word
idf = {w: math.log10(N / n) for w, n in df.items()}

def tf(count):
    return 1 + math.log10(count) if count > 0 else 0

def vector(c):
    return {w: tf(n) * idf[w] for w, n in c.items() if w in idf}   # unknown words are skipped

def cosine(u, v):
    dot = sum(x * v.get(w, 0) for w, x in u.items())
    lu = math.sqrt(sum(x * x for x in u.values()))
    lv = math.sqrt(sum(x * x for x in v.values()))
    return dot / (lu * lv) if lu and lv else 0.0

doc_vectors = {name: vector(c) for name, c in counts.items()}

def search(q):
    qv = vector(Counter(words(q)))
    scores = {name: round(cosine(qv, dv), 2) for name, dv in doc_vectors.items()}
    return sorted(scores.items(), key=lambda pair: -pair[1])

print(search("armyworm on my maize"))
# [('armyworm', 0.26), ('yam', 0.08), ('tomato', 0.07), ('fertiliser', 0.03), ('storage', 0.02)]
print(search("armyworm maize"))
# [('armyworm', 0.3), ('fertiliser', 0.04), ('storage', 0.03), ('yam', 0.0), ('tomato', 0.0)]
print(search("maize after yam"))
# [('yam', 0.27), ('fertiliser', 0.19), ('armyworm', 0.02), ('storage', 0.02), ('tomato', 0.0)]
print(search("yam after maize"))
# [('yam', 0.27), ('fertiliser', 0.19), ('armyworm', 0.02), ('storage', 0.02), ('tomato', 0.0)]
print(search("corn pests"))
# [('armyworm', 0.0), ('storage', 0.0), ('fertiliser', 0.0), ('yam', 0.0), ('tomato', 0.0)]
```

The armyworm note now comes first and the fertiliser note fourth. The last three searches come up below.

A real search engine keeps an **inverted index**: for each word, the list of documents containing it. A query then only touches the documents on its words' lists, so the scores are the same but come back much faster.

## Stop words, and why IDF mostly handles them

In the first search, the yam and tomato notes came second and third only because they contain "on". In five notes "on" is in just 2, so IDF scores it 0.40, like "leaves".

**Stop words** are very common words like "the", "on" and "my"; a stop list removes them before counting. But IDF does most of this alone. "The" is in every note, so its idf is 0. In a big collection, "on" and "of" are in a large share of them, so their idf sinks low. Stop lists can also harm: drop "not" and "do not spray before rain" becomes "spray before rain".

## What counting can't see

Bag-of-words search compares spellings, not meanings, and it throws away order. Every blind spot comes from that.

Different words for the same thing. "Corn pests" scored 0 against every note, though the armyworm note is what the farmer wants. Corn is maize and armyworms are pests, but no word matches, so there's nothing to count.

Forms of one word. The armyworm note says "worms", and a query for "worm" doesn't match it. **Stemming** cuts words to a rough root ("worms" to "worm", "planting" to "plant") before counting. It fixes word forms, not synonyms.

Word order. "Maize after yam" and "yam after maize" are opposite advice, but they hold the same bag of words and got identical scores.

The [next lesson](02-bm25-and-dense-retrieval.md) covers the usual next steps: BM25, which tunes the counting, and dense retrieval, which compares meanings with learnt vectors.

## In the course

Retrieval got the second half of one long lecture, from a second instructor: the term-document matrix, weighting terms, squashing counts with log10 and adding one to avoid the log of 0, and the TF part of TF-IDF. Time ran out before IDF, so the instructor left IDF and BM25 for us to read up on, and cosine similarity was only named at the end. We went through TF-IDF again briefly in our own study session before the Prosit 2 quiz. Retrieval-augmented generation was one of the second prosit's written questions, in a project where each group built a platform for non-developers to make backend APIs with agents.

- Group 1 compared BM25 with dense search rather than TF-IDF; the [next lesson](02-bm25-and-dense-retrieval.md) has their Prosit 2 numbers.
- Group 2 used TF-IDF for something other than search. In the first prosit they tuned a model on farming questions. To split the data, they compared questions with TF-IDF cosine similarity, put any two scoring 0.90 or above in one group, and sent whole groups to training, validation or test, so a question and its rewording never sit on both sides. Their notebook prints 19,293 groups, the largest holding 4 questions. [Group 2's Prosit 1 repo](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)
- Group 3's coder agent searches a library of worked examples and FastAPI documentation with TF-IDF vectors and cosine similarity. Their README says why they chose it over a neural embedding model: the library is small and full of exact names (`HTTPException`, `lastrowid`, `409`) that word matching finds reliably, and the same query always gives the same result, so the search can be tested automatically. [Group 3's Prosit 2 repo](https://github.com/ASU-MICS-2028/nlp-group-3-prosit-2)

## Revision

**Key points**

- A bag of words keeps only word counts; side by side they make the term-document matrix, whose columns are sparse document vectors.
- TF squashes counts with a log; IDF, \( \log_{10}(N / \text{df}) \), gives 0 to a word in every document and the most to a word in one.
- A TF-IDF weight is tf times idf. Documents and query become TF-IDF vectors, ranked by cosine similarity. IDF turns most stop words down by itself.
- Counting can't match synonyms or see word order.

**Definitions**

- **Bag of words**: a document reduced to its word counts, with order thrown away.
- **Term-document matrix**: word counts with one row per word and one column per document.
- **Term frequency (tf)**: how often a word appears in one document, usually squashed with a log.
- **Document frequency (df)**: how many documents in the collection contain a word.
- **Inverse document frequency (idf)**: \( \log_{10}(N / \text{df}) \), high for rare words and 0 for words in every document.
- **TF-IDF**: a word's weight in a document, tf times idf.
- **Stop words**: very common words such as "the" and "of" that carry little meaning alone.

**Practice questions**

1. Kwabena adds a sixth note: "Spray maize against armyworm in the early morning." Without running any code, what happens to the idf of "armyworm" and of "maize"?

    ??? note "Answer"
        N becomes 6. "Armyworm" is in 2 notes, so its idf falls from 0.70 to \( \log_{10}(6/2) = 0.48 \). "Maize" is in 4, so it falls from 0.22 to \( \log_{10}(6/4) = 0.18 \). Both are now in a bigger share of the collection.

2. A word appears 500 times in one long report. What is its term frequency with the formula in this lesson, and why is that better than 500?

    ??? note "Answer"
        \( 1 + \log_{10} 500 \approx 1 + 2.70 = 3.70 \). More mentions still score more (500 beats 10, which scores 2), but each extra mention adds less, so repeating a word buys little.

3. A farmer searches Kwabena's five notes for "how to keep corn from going bad". The yam note comes first (0.22) and the storage note second (0.19), though only the storage note answers the question. Why, and what one change would help?

    ??? note "Answer"
        "Corn" isn't "maize" and "going bad" shares no words with the storage note, so only small words match. "To" is in only the yam note, so IDF thinks it's rare. A stop list would drop it; dense retrieval would link corn and maize.

## Further reading

- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free draft textbook, chapter 11 (Information Retrieval and RAG)
- [TF-IDF term weighting](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting) in the scikit-learn user guide
- [Tf-idf on Wikipedia](https://en.wikipedia.org/wiki/Tf%E2%80%93idf), with the common variants of tf and idf
