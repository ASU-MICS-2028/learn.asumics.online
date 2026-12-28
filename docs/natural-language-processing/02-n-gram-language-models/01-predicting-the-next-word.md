---
title: "What a language model does: n-grams and the Markov assumption"
course: natural-language-processing
topic: n-gram-language-models
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 2 part 1.md (43:51 to 59:15)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 1.md (143:00 to 144:24)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A questions 1 and 2, Section B)
  - KB/ashesi/notes/Natural Language Processing/Prosit 1/Prosit 1.md
  - SLP3 chapter 3, N-gram Language Models (web.stanford.edu/~jurafsky/slp3/3.pdf)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 (README.md; report/latex/main.tex, Section B3, Figure B2 and Section B5)
---

# What a language model does: n-grams and the Markov assumption

## What you'll learn

What a language model is, how it gives a probability to the next word and to a whole sentence, and how the simplest kind (an n-gram model) gets those probabilities by counting. You'll build one by hand from five short messages, run it in Python, use it to make up new sentences, and see why looking further back needs far more text.

## Before you start

It helps to know what a token is: the piece of text (here, a word) a model reads one at a time. [Tokens, tokenisers and word vectors](../01-language-and-computers/02-tokens-and-word-vectors.md) explains it, and [What NLP is](../01-language-and-computers/01-what-is-nlp.md) gives the wider picture. From probability you only need this: a probability is a number between 0 and 1, and the probabilities of everything that could happen next add up to 1.

## Your phone already guesses

Akosua runs a mobile money kiosk by Akim Oda market. Most of her day is spent typing the same few messages to customers: "i will call you", "i will send the money", "call me today". After a few weeks her phone starts finishing them for her. She types "i will" and the keyboard offers "send" before she has touched another key.

Nobody taught the phone English grammar. So how does it know that "send" is a good guess after "i will", and that "banana" is not?

The answer is a **language model**: a program that gives a probability to the next word, given the words before it. That's all it does. The keyboard asks it "after *i will*, how likely is each word I know?", and shows the top few. ChatGPT does the same job with a far bigger model. This lesson builds the smallest version that works.

## Two questions a language model answers

The first question is about the next word. Given "i will", what is the chance the next word is "send"? We write that as \( P(\text{send} \mid \text{i will}) \). Read the bar as "given": the probability of "send", given that "i will" came just before.

The second question is about a whole sentence. How likely is "i will send the money" as a sentence at all? A good model should give it a higher probability than "money the send will i", even though both use the same five words.

The two are linked by a rule from probability called the **chain rule**. The probability of a sentence is the probability of its first word, times the probability of the second word given the first, times the probability of the third given the first two, and so on to the end:

$$
P(w_1, w_2, \ldots, w_n) = P(w_1)\,P(w_2 \mid w_1)\,P(w_3 \mid w_1, w_2) \cdots P(w_n \mid w_1, \ldots, w_{n-1})
$$

Here \( w_1 \) is the first word, \( w_2 \) the second, and \( n \) is the number of words. So if you can predict the next word, you can score a whole sentence: just multiply as you go.

A keyboard uses the next-word guesses. A speech recogniser that hears something between "send the money" and "sent the many" uses sentence probabilities to pick the likelier one. A grammar checker can flag "i will sent the money", because "will sent" never appears in her messages but "will send" does.

## The Markov assumption: only look a little way back

The chain rule is exact, but its last term needs the probability of the last word given *every* word before it. For a 20-word sentence, those exact 19 words have probably never appeared together anywhere, so there is nothing to count. The fix is to pretend that only the last few words matter. Instead of conditioning on everything before, you condition on the last one word, or the last two:

$$
P(w_k \mid w_1, \ldots, w_{k-1}) \approx P(w_k \mid w_{k-1})
$$

The wavy equals sign means "roughly equal". This shortcut is called the **Markov assumption**, after the Russian mathematician Andrey Markov, who studied chains of events where the next step depends only on where you are now, not on how you got there. A language model built this way is a Markov chain over words.

How far back you look gives the model its name. An **n-gram** is a run of \( n \) words in a row.

| Model | Looks back | Predicts with | Markov order |
|---|---|---|---|
| Unigram (1-gram) | no words | \( P(w_k) \) | zero |
| Bigram (2-gram) | 1 word | \( P(w_k \mid w_{k-1}) \) | first |
| Trigram (3-gram) | 2 words | \( P(w_k \mid w_{k-2}, w_{k-1}) \) | second |
| 4-gram | 3 words | \( P(w_k \mid w_{k-3}, w_{k-2}, w_{k-1}) \) | third |

A unigram model ignores context completely: it would suggest the most common word in Akosua's messages whatever she has just typed. An n-gram model always looks back \( n - 1 \) words.

The assumption is wrong. In "the phones i sold to my brother last week have been paid for", whether it's "have" or "has" depends on "phones", seven words back. A bigram only sees "week", so it may pick "has". But the assumption turns an impossible counting job into an easy one, which is why it worked for decades.

## Getting the numbers by counting

Here are Akosua's five messages. This is our whole training text, called a **corpus**.

1. i will call you
2. i will send the money
3. send the money today
4. i will send it today
5. call me today

Before counting, we add two markers to every sentence. `<s>` marks the start and `</s>` marks the end. So message 2 becomes:

`<s> i will send the money </s>`

The start marker gives the first word something to follow, so "i" after `<s>` is just another pair to count (three of the five messages start with "i"). The end marker lets the model learn where sentences stop, and later tells it when to stop writing.

Now count every pair of neighbouring words. To estimate the chance that "send" follows "will", divide the number of times "will send" appears by the number of times "will" appears:

$$
P(w_k \mid w_{k-1}) = \frac{C(w_{k-1}\, w_k)}{C(w_{k-1})}
$$

\( C \) means "count of". This is the **maximum likelihood estimate**, or MLE: the probabilities that make the training text as likely as possible, which turn out to be simply the share of the time something happened.

"will" appears 3 times. It's followed by "send" twice and "call" once. So:

$$
P(\text{send} \mid \text{will}) = \frac{2}{3} \qquad P(\text{call} \mid \text{will}) = \frac{1}{3}
$$

The two add up to 1, as they must. Doing this for every word gives the whole model. Each arrow below is one bigram probability.

```mermaid
flowchart LR
    S(["#lt;s#gt;"]) -->|3/5| I[i]
    S -->|1/5| SEND[send]
    S -->|1/5| CALL[call]
    I -->|1| WILL[will]
    WILL -->|2/3| SEND
    WILL -->|1/3| CALL
    CALL -->|1/2| YOU[you]
    CALL -->|1/2| ME[me]
    SEND -->|2/3| THE[the]
    SEND -->|1/3| IT[it]
    THE -->|1| MONEY[money]
    MONEY -->|1/2| TODAY[today]
    MONEY -->|1/2| E(["#lt;/s#gt;"])
    IT -->|1| TODAY
    ME -->|1| TODAY
    YOU -->|1| E
    TODAY -->|1| E
```

### Scoring a sentence

Now use the chain rule, with the Markov shortcut, to score "i will send the money". Follow the arrows from `<s>` to `</s>` and multiply:

$$
P = \underbrace{\tfrac{3}{5}}_{\text{i} \mid \langle s \rangle} \times \underbrace{1}_{\text{will} \mid \text{i}} \times \underbrace{\tfrac{2}{3}}_{\text{send} \mid \text{will}} \times \underbrace{\tfrac{2}{3}}_{\text{the} \mid \text{send}} \times \underbrace{1}_{\text{money} \mid \text{the}} \times \underbrace{\tfrac{1}{2}}_{\langle /s \rangle \mid \text{money}} = \tfrac{2}{15} \approx 0.133
$$

Try "call you today" instead. "call" after `<s>` is 1/5, "you" after "call" is 1/2, but "today" after "you" never happened. Its count is 0, so the whole product is 0. The model calls a perfectly sensible sentence impossible, and [Unseen words and smoothing](03-smoothing-and-unknown-words.md) is about fixing it.

A trigram model works the same way: pad with two start markers (`<s> <s> i will ...`) and divide the count of each three-word run by the count of its first two words.

## The same model in Python

Here is the bigram model in plain Python, no libraries needed.

```python
import random
from collections import Counter

texts = [
    "i will call you",
    "i will send the money",
    "send the money today",
    "i will send it today",
    "call me today",
]

# Count every word pair, with start and end markers added
pairs = Counter()
for text in texts:
    words = ["<s>"] + text.split() + ["</s>"]
    pairs.update(zip(words, words[1:]))
firsts = Counter()          # how often each word starts a pair
for (w1, w2), c in pairs.items():
    firsts[w1] += c

def p(w2, w1):
    """Maximum likelihood estimate of P(w2 | w1)."""
    return pairs[(w1, w2)] / firsts[w1]

print(round(p("send", "will"), 3))  # 0.667
print(p("today", "money"))           # 0.5

def sentence_prob(text):
    words = ["<s>"] + text.split() + ["</s>"]
    prob = 1.0
    for w1, w2 in zip(words, words[1:]):
        prob *= p(w2, w1)
    return prob

print(round(sentence_prob("i will send the money"), 4))  # 0.1333
print(sentence_prob("call you today"))                   # 0.0

def generate(rng):
    word, out = "<s>", []
    while True:
        options = [(w2, c) for (w1, w2), c in pairs.items() if w1 == word]
        word = rng.choices([w for w, _ in options], [c for _, c in options])[0]
        if word == "</s>":
            return " ".join(out)
        out.append(word)

rng = random.Random(9)
for _ in range(5):
    print(generate(rng))
# i will call me today
# call you
# send the money today
# send the money
# i will send it today
```

`Counter` is a dictionary that counts things. `zip(words, words[1:])` pairs each word with the one after it. Training is one pass of counting: no learning rate, no repeated passes.

## Making up sentences by sampling

The last part of the code uses the model to write. Start at `<s>` and pick one of the words that followed it, at random, weighted by its count: "i" 3 times in 5, "send" and "call" once in 5 each. Then do the same from the word you picked, and keep going until you draw `</s>`. Picking at random by probability like this is called **sampling**.

When we met n-grams in class, during a Prosit 1 check-in, the lecturer described it as a bag of blocks with words written on them. With one word per block, you pull blocks out blind and get word salad. With two words per block, you only reach for blocks whose first word matches the last word you put down. More words per block, more fluent sentences.

Look at what our model wrote. "call you" and "send the money" are not among Akosua's messages: the model stitched them together from pairs it had seen.

Now look at the first one: "i will call me today". Every pair in it is fine ("will call", "call me", "me today"), but the sentence is wrong. The bigram model only remembers one word, so after "call" it has forgotten the "i will" that makes "me" odd.

A trigram model fixes this case. It would look for runs starting "will call", and in Akosua's messages the only one is "will call you". "will call me" would never come out. Looking further back helps. So why not look back ten words?

## Why bigger n runs out of data

Every extra word of context makes each n-gram rarer. With a vocabulary of \( V \) words there are \( V^2 \) possible pairs, \( V^3 \) possible triples, and so on. A modest vocabulary of 10,000 words has 100 million possible pairs and a million million possible triples. No corpus comes close. So as \( n \) grows, the model gets more context, but more of the n-grams it needs have a count of 0 (nothing to go on) or 1 (sure of something it saw once).

Past a certain \( n \), adding context stops paying off, and the only fix is more text. How to measure "stops paying off" is the job of [perplexity](02-perplexity.md), and how to make zero counts less harmful is the job of [smoothing](03-smoothing-and-unknown-words.md).

## In the course

In Prosit 1, each group had to build a language model for a low-resource African language (every group chose a Ghanaian one) using n-grams (the brief's reasoning was that such a language won't have much text), and also tune an English model to one field. The theory questions at the start asked every one of us to explain in writing what language models are and how n-grams work.

Group 2 built theirs for Twi and trained orders 1 to 5 on the same data. Then they checked how often a full n-gram in their validation text (sentences kept aside for checking) had never appeared in training: 9.3% for bigrams, 33.2% for trigrams, 57.0% for 4-grams and 71.2% for 5-grams. So a 5-gram model usually had no direct evidence and had to fall back on shorter contexts. Their report says the amount of data, not the method, sets the limit, and that longer contexts need more Twi text. [Group 2's Prosit 1](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)

Groups 1 and 3 built n-gram models for Ewe; [Unseen words and smoothing](03-smoothing-and-unknown-words.md) covers Group 1's smoothing and [Building a language model when you have little text](04-a-model-for-a-low-resource-language.md) the rest.

## Revision

**Key points**

- A language model gives a probability to the next word given the words before it. By the chain rule, multiplying those next-word probabilities gives the probability of a whole sentence.
- The exact chain rule needs counts of very long word sequences you'll never see. The Markov assumption keeps only the last \( n - 1 \) words.
- Unigram, bigram and trigram models look back 0, 1 and 2 words.
- Maximum likelihood estimates come straight from counts: the count of the n-gram divided by the count of its first \( n - 1 \) words.
- Start and end markers let the model predict the first word and learn where sentences stop. Sampling word by word from the model generates new text, including sentences it never saw.
- Bigger \( n \) gives more context but most long n-grams never appear in training, so the model runs out of data.

**Definitions**

- **Language model**: a model that gives a probability to the next word (or token) given the ones before it, and so to whole sentences.
- **Chain rule**: the rule that a sentence's probability is the product of each word's probability given all the words before it.
- **Markov assumption**: the shortcut that the next word depends only on the last few words, not the whole history.
- **N-gram**: a run of \( n \) words in a row; an n-gram model predicts each word from the \( n - 1 \) words before it.
- **Maximum likelihood estimate (MLE)**: the probability taken straight from counts, as the share of times something happened in the training text.
- **Sampling**: picking the next word at random, weighted by the model's probabilities.

**Practice questions**

1. Add a sixth message to Akosua's corpus: "i will call today". Using bigram MLE, what are \( P(\text{call} \mid \text{will}) \) and \( P(\text{today} \mid \text{call}) \) now?

    ??? note "Answer"
        "will" now appears 4 times: followed by "send" twice and "call" twice, so \( P(\text{call} \mid \text{will}) = 2/4 = 0.5 \). "call" now appears 3 times: followed by "you", "me" and "today" once each, so \( P(\text{today} \mid \text{call}) = 1/3 \).

2. Using the original five messages, what probability does the bigram model give to "call me today"? Show each step.

    ??? note "Answer"
        Pad it: `<s> call me today </s>`. \( P(\text{call} \mid \langle s \rangle) = 1/5 \), \( P(\text{me} \mid \text{call}) = 1/2 \), \( P(\text{today} \mid \text{me}) = 1 \), \( P(\langle /s \rangle \mid \text{today}) = 1 \). Multiply: \( 1/5 \times 1/2 \times 1 \times 1 = 1/10 = 0.1 \).

3. A friend says: "A 6-gram model will always beat a trigram, because it sees more context." Why might that be wrong on a corpus of a million words?

    ??? note "Answer"
        Most 6-word runs in new text will never have appeared in a million words of training text, so their counts are 0 (or 1, which is too few to trust). The 6-gram model then has no evidence for most of what it's asked to predict. Group 2's Twi model shows the trend: the share of validation n-grams never seen in training went from 9.3% for bigrams to 71.2% for 5-grams. Past some \( n \), more context only helps if you also have more text.

## Further reading

- [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), chapter 3 of Jurafsky and Martin's free textbook *Speech and Language Processing*, the standard introduction, with worked examples
- [A Mathematical Theory of Communication](https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf), Claude Shannon's 1948 paper; section 3 generates English text from first- and second-order word models, the same sampling idea as above
