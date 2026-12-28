---
title: "How to tell if a language model is any good: perplexity"
course: natural-language-processing
topic: n-gram-language-models
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 2 part 1.md (40:03 to 40:23)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 4.md (35:20)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A question 3)
  - SLP3 chapter 3 (N-gram Language Models), section on evaluating language models
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 main.ipynb (cells 92 to 94, 112), results/stage4_scaling.json, stage4_neural.py
---

# How to tell if a language model is any good: perplexity

## What you'll learn

How to score a language model with one number, perplexity, without asking a single person to read its output. You'll work one out by hand, see what the number means, and learn the traps that make two perplexities impossible to compare.

## Before you start

You should know what an n-gram language model is: a model that guesses the next word from the one or two words before it, using counts. [What a language model does](01-predicting-the-next-word.md) builds one from scratch.

## Two models in Obuasi

Serwaa runs a trotro booking app in Obuasi. Passengers send drivers short messages through it, and she wants the message box to suggest the next word as they type. She has two language models: one looks back one word, the other just suggests common words.

She types in some of the sentences she trained them on to see which model likes them more. The one-word-back model wins by a mile, and she's about to ship it.

That test is broken. So how do you give a language model a fair score, and what does that score mean?

## Test on text the model has never seen

If you test a language model on its own training text, you're checking its memory. A model that stored every training sentence word for word would score perfectly and still be useless on the next customer's message.

So before you train anything, set some text aside. This is the **held-out test set**: sentences the model never sees while it learns. You only use them to score.

Most projects split the text three ways:

- a **training set** to count from (or to learn weights from);
- a **development set** (also called a validation set) to make choices on, like whether to use bigrams or trigrams;
- a **test set** you touch once, at the end, to report the final score.

Each setting you keep because it scored best tunes you a little to the development set, so its score ends up too kind. The test set, used once, stays honest.

Also watch for copies. Messages like "I'm coming" repeat all the time in real chats, and a sentence in both training and test isn't held out. Remove exact duplicates before you split, and keep near-copies on the same side.

## What a good model does to test text

A good language model isn't surprised by real text: it gives the test sentences a high probability. You could just multiply out the probability each model gives the whole test set and pick the bigger one. But that number shrinks with every word you add, so a longer test set gives a tinier number for the same model, and nobody can feel the difference between 0.0000003 and 0.0000002.

Perplexity fixes both problems: it turns that probability upside down so lower is better, and averages it per word so length doesn't matter.

## The formula

Say the test text has \(N\) words \(w_1, w_2, \ldots, w_N\). The **perplexity** of a model on it is

$$\text{PP} = P(w_1 w_2 \ldots w_N)^{-1/N} = \sqrt[N]{\frac{1}{P(w_1 w_2 \ldots w_N)}}$$

Read it from the inside out:

- \(P(w_1 \ldots w_N)\) is the probability the model gives the whole test text.
- \(1 / P\) turns it upside down, so a model that finds the text likely gets a small number.
- The \(N\)th root is a geometric mean: it shares the result out evenly over the \(N\) words.

For a bigram model, the probability of the text is the product of one guess per word, each made from the word before:

$$\text{PP} = \sqrt[N]{\prod_{i=1}^{N} \frac{1}{P(w_i \mid w_{i-1})}}$$

Two small rules make the count of \(N\) work:

- A start marker `<s>` before each sentence gives the model something to look back at. It's never predicted, so it isn't counted in \(N\).
- An end marker `</s>` after each sentence has to be predicted, so it counts in \(N\).

## A worked example by hand

Serwaa's training text is four sentences:

- the bus is late
- the bus is full
- the taxi is late
- the bus is late

Her test sentence, which isn't in the training text, is "the taxi is late".

For the bigram model, count each pair of words in the training text and divide by how often the first word starts a pair:

| Step | Pair | Count | Probability |
|---|---|---|---|
| 1 | `<s>` the | 4 of 4 | 1 |
| 2 | the taxi | 1 of 4 | 1/4 |
| 3 | taxi is | 1 of 1 | 1 |
| 4 | is late | 3 of 4 | 3/4 |
| 5 | late `</s>` | 3 of 3 | 1 |

There are 5 predictions, so \(N = 5\). Multiply the probabilities:

$$P = 1 \times \frac{1}{4} \times 1 \times \frac{3}{4} \times 1 = \frac{3}{16}$$

$$\text{PP} = \left(\frac{16}{3}\right)^{1/5} \approx 1.40$$

The unigram model ignores the previous word. It counts every word in the training text, including `</s>` but not `<s>`. That's 20 words: "the" 4, "bus" 3, "taxi" 1, "is" 4, "late" 3, "full" 1, `</s>` 4. Each word's probability is its count over 20:

$$P = \frac{4}{20} \times \frac{1}{20} \times \frac{4}{20} \times \frac{3}{20} \times \frac{4}{20} = \frac{192}{3{,}200{,}000}$$

$$\text{PP} = \left(\frac{3{,}200{,}000}{192}\right)^{1/5} \approx 6.99$$

The bigram model scores 1.40 and the unigram model 6.99. Lower is better, so the bigram model wins, and this time it's a fair win: "the taxi is late" was never in its training text.

Now Serwaa's broken test. Score the bigram model on "the bus is late", a training sentence. The probability is \(1 \times \frac{3}{4} \times 1 \times \frac{3}{4} \times 1 = \frac{9}{16}\), and the perplexity is \((16/9)^{1/5} \approx 1.12\). It looks better than 1.40 only because the model has seen that sentence three times.

## The log form, and cross-entropy

Multiplying thousands of small probabilities on a computer gives a number so close to zero that it rounds to 0. So in practice you add logarithms instead. Taking \(\log_2\) of the perplexity formula gives:

$$H = -\frac{1}{N} \sum_{i=1}^{N} \log_2 P(w_i \mid w_{i-1}) \qquad \text{PP} = 2^{H}$$

\(H\) is the average number of **bits** the model needs per word, and it's the usual estimate of the **cross-entropy** between the test text and the model. Perplexity is just 2 to the power of the cross-entropy. The two always rank models the same way. They're the same score on different scales.

Back to the bigram example. The logs of the five probabilities are \(0, -2, 0, -0.415, 0\), which add up to \(-2.415\):

$$H = \frac{2.415}{5} = 0.483 \text{ bits per word} \qquad \text{PP} = 2^{0.483} \approx 1.40$$

You'll meet this again with neural models. They're trained to make the cross-entropy loss small, usually measured with the natural log (\(\ln\)) instead of \(\log_2\). In that case perplexity is \(e^{\text{loss}}\).

## What a perplexity of N means

Imagine a model that knows nothing. Serwaa's training text has 7 different words if you count `</s>`. A model that gives each of them a probability of \(1/7\), every time, has a perplexity of

$$\left(\frac{1}{(1/7)^N}\right)^{1/N} = 7$$

That's the key to reading the number. A perplexity of \(k\) means the model is as unsure, on average, as if it were picking among \(k\) equally likely words at every step.

- The bigram model's 1.40 means it was usually close to certain. Its only doubts were "bus" or "taxi", and "late" or "full".
- A perplexity of 1 is perfect: the model gave every word probability 1. There's no upper limit.

That last point has a sharp edge. If the test text contains one pair the model gave probability 0 (say "the trotro", which never appears in Serwaa's training text), the whole product is 0, and the perplexity is infinite. One unseen pair sinks the score. That's what [smoothing](03-smoothing-and-unknown-words.md) is for.

## Try it in Python

This script trains both models on Serwaa's four sentences, adds the know-nothing model for comparison, and scores them all on the held-out sentence. It uses only the standard library.

```python
import math
from collections import Counter

train = ["the bus is late", "the bus is full", "the taxi is late", "the bus is late"]
test = ["the taxi is late"]

def tokens(s):
    return ["<s>"] + s.split() + ["</s>"]

# Count single words and pairs of words in the training sentences
uni, bi = Counter(), Counter()
for s in train:
    t = tokens(s)
    uni.update(t[1:])            # <s> is never predicted, so don't count it
    bi.update(zip(t, t[1:]))
context = Counter(w for (w, _) in bi.elements())   # how often each word starts a pair
total = sum(uni.values())

def p_unigram(prev, w):
    return uni[w] / total

def p_bigram(prev, w):
    return bi[(prev, w)] / context[prev]

def p_uniform(prev, w):
    return 1 / len(uni)

def perplexity(model, sentences):
    log_sum, n = 0.0, 0
    for s in sentences:
        t = tokens(s)
        for prev, w in zip(t, t[1:]):
            log_sum += math.log2(model(prev, w))
            n += 1
    bits = -log_sum / n           # cross-entropy, in bits per word
    return bits, 2 ** bits

for name, model in [("uniform", p_uniform), ("unigram", p_unigram), ("bigram", p_bigram)]:
    bits, pp = perplexity(model, test)
    print(f"{name:8} {bits:.3f} bits per word, perplexity {pp:.2f}")
# uniform  2.807 bits per word, perplexity 7.00
# unigram  2.805 bits per word, perplexity 6.99
# bigram   0.483 bits per word, perplexity 1.40

bits, pp = perplexity(p_bigram, ["the bus is late"])
print(f"bigram on a training sentence: perplexity {pp:.2f}")
# bigram on a training sentence: perplexity 1.12
```

Add "the trotro is late" to `test` and `math.log2` will fail on a probability of 0. That's the infinite perplexity from the last section, showing up as a crash.

## Only compare like with like

Perplexity is an average per word, over one test set, with one way of splitting text into words. Change any of those and the number moves, even if the model doesn't.

### A different test set

Some text is easier to predict than other text. A model scored on short, repetitive bus-stop chat will get a lower perplexity than the same model scored on newspaper articles. If model A was tested on one set and model B on another, their perplexities tell you about the test sets as much as the models.

### A different way of splitting the text

The "words" in \(N\) are whatever your **tokeniser** (the step that cuts text into pieces) produces. Cut "the taxi is late" into words and the model makes 5 predictions. Cut it into single characters and it makes 17 (16 characters, counting spaces, plus the end). Suppose both models give the sentence the same probability, \(3/16\). Then:

- the word model's perplexity is \((16/3)^{1/5} \approx 1.40\);
- the character model's is \((16/3)^{1/17} \approx 1.10\).

Neither model is better. The character model looks better only because each of its guesses is easier (choosing a letter, not a word) and it shares the surprise over more of them.

When tokenisers differ, compare a score per character instead. Add up the total bits for the text and divide by the number of characters. Here both models need \(\log_2(16/3) \approx 2.415\) bits for the sentence, which is \(2.415 / 16 \approx 0.151\) bits per character for both.

### A different vocabulary

A model that turns every rare word into one "unknown" token has an easier job than one that must predict each rare word exactly, so its perplexity drops without it getting any smarter.

### The rule

Same rule every time: same test text, same tokeniser, same vocabulary. Otherwise use a per-character score, or don't compare.

## What perplexity doesn't tell you

A low perplexity means the model predicts real text well. It doesn't mean the model is useful.

- It isn't your task. Serwaa cares about how many taps her message box saves passengers. A model with slightly better perplexity could make worse suggestions in practice, for example if it's better at predicting `</s>` but no better at the next word people want. When you can, measure the task itself too.
- A leaky test set lies. If test sentences slipped into training, perplexity drops and you'll believe it. Serwaa's 1.12 is the small version of this.

Use perplexity as a quick check while you build (is this change helping the model predict held-out text?), then check the thing you actually care about.

## In the course

In our first prosit, each group built a language model for a low-resource African language (every group chose a Ghanaian one) and an English model tuned to one field. The lectures only named perplexity; the prosit asked each of us to explain in writing how language models are evaluated, and every group reported perplexity for its models.

- Group 1 compared their n-gram model with an LSTM and a small transformer trained from scratch on their Ewe text, at five training sizes from 1,000 to 100,000 sentences. All three read text cut by the same 4,000-token BPE tokeniser and were scored on the same tokens of their development set, and their code stops with an error if any model is graded on a different number of tokens. Each model's settings (the n-gram's order, when to stop training the neural models) were picked on that set too, so these are development scores, not final test scores. With 1,000 training sentences the n-gram won easily (perplexity 353.0, against 843.3 for the LSTM and 1,862.4 for the transformer). The LSTM overtook the n-gram at 10,000 sentences (144.6 against 151.4), and at 100,000 sentences all three were close: 55.6 for the n-gram, 56.8 for the LSTM and 50.7 for the transformer. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-1)

## Revision

**Key points**

- Score a language model on held-out text it never saw in training. Testing on training text checks memory.
- Perplexity is the probability of the test text, turned upside down and averaged per word with an \(N\)th root. Lower is better, and 1 is perfect.
- Perplexity is 2 to the power of the cross-entropy in bits per word.
- A perplexity of \(k\) means the model is as unsure as picking among \(k\) equally likely words at each step.
- Only compare perplexities on the same test text, tokeniser and vocabulary. Across tokenisers, use bits per character.
- Low perplexity means good prediction, not truth or usefulness for your task.

**Definitions**

- **Held-out test set**: text kept away from training and used only to score the finished model.
- **Development set**: held-out text used to choose settings, kept separate from the test set.
- **Perplexity**: \(P(w_1 \ldots w_N)^{-1/N}\), the inverse probability of the test text normalised by its length.
- **Cross-entropy**: the average number of bits per word a model needs for the test text, \(-\frac{1}{N}\sum \log_2 P(w_i \mid \text{history})\).
- **Bits per character**: the total bits for a text divided by its number of characters, a score that stays fair across tokenisers.

**Practice questions**

1. Using Serwaa's bigram model from the worked example, work out the perplexity of the test sentence "the bus is full".

    ??? note "Answer"
        The pairs are `<s>` the (1), the bus (3/4), bus is (1), is full (1/4), full `</s>` (1). The product is \(3/16\), with \(N = 5\), so the perplexity is \((16/3)^{1/5} \approx 1.40\), the same as "the taxi is late". Both sentences hold one 3/4 choice and one 1/4 choice.

2. A model's average test loss is 2.0 bits per word. Another team reports a perplexity of 5 for their model on the same test set with the same tokeniser. Which model is better?

    ??? note "Answer"
        The first model's perplexity is \(2^{2.0} = 4\). That's lower than 5, so the first model is better: it's as unsure as choosing among 4 words per step, against 5. The comparison is fair only because the test set and tokeniser match.

3. A classmate says their character-level model has a perplexity of 3, so it beats your word-level model with a perplexity of 90. What do you ask before you believe them?

    ??? note "Answer"
        Ask whether both were scored on the same test text. Then point out that the tokenisers differ, so the perplexities can't be compared at all. Each character guess is far easier than each word guess, and there are many more of them. Ask for bits per character on the same test text from both models instead.

## Further reading

- [Speech and Language Processing, chapter 3: N-gram language models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Jurafsky and Martin's free textbook draft; the section on evaluating language models covers perplexity and its link to entropy
- [Perplexity of fixed-length models](https://huggingface.co/docs/transformers/perplexity), Hugging Face's guide to working out perplexity for a transformer
- [Understanding evaluation metrics for language models](https://thegradient.pub/understanding-evaluation-metrics-for-language-models/), an open article on perplexity, cross-entropy and bits per character
