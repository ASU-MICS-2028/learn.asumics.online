---
title: "Unseen words and smoothing"
course: natural-language-processing
topic: n-gram-language-models
order: 3
video: {type: animation, youtube: null}
sources:
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A, question 4)
  - School/lessons/nlp-outline.md (row 02-03, ruling 1) and nlp-taught.md (section B)
  - SLP3 chapter 3, N-gram Language Models (web.stanford.edu/~jurafsky/slp3/3.pdf, draft of 19 August 2026)
  - "SLP3 chapter 3, older draft of 7 January 2023 (web.stanford.edu/~jurafsky/slp3/old_jan23/3.pdf), for <UNK>, Katz backoff with Good-Turing, Kneser-Ney (discount about 0.75, continuation counts) and modified Kneser-Ney's three discounts"
  - "Chen and Goodman (1998), An Empirical Study of Smoothing Techniques for Language Modeling, Harvard TR-10-98 (people.eecs.berkeley.edu/~klein/cs294-5/chen_goodman.pdf), for Kneser-Ney doing best in their tests and modified Kneser-Ney"
  - Brants et al. (2007), Large Language Models in Machine Translation (aclanthology.org/D07-1090)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 (README.md, results/stage3_smoothing.md, stage3_smoothing.py)
---

# Unseen words and smoothing

## What you'll learn

Why a counting model gives zero probability to normal sentences, and how to fix it: the `<UNK>` token for unknown words, add-one and add-k smoothing, backoff and interpolation, and Kneser-Ney in plain words. Then how to pick between them with perplexity on held-out sentences.

## Before you start

You need the bigram model from [What a language model does](01-predicting-the-next-word.md): the chance of a word given the word before it, worked out by counting. You also need perplexity from [How to tell if a language model is any good](02-perplexity.md): lower is better, and it comes from the probabilities the model gives to held-out sentences.

## One new word breaks everything

A chop bar in Dunkwa takes orders by text message. The owner's nephew wants the phone to suggest the next word as customers type, so he trains a bigram model on last month's twelve orders. They look like this:

```text
i want rice and stew
please send banku and okro stew
send two rice and chicken please
```

On the first day, a customer types "i want kenkey and tilapia". "Kenkey" never appeared last month, so the count of "want kenkey" is 0, its probability is 0, and so is the probability of the whole order (all the word chances multiplied together).

Another customer types "send fufu and egg please". Every word is known. But "egg" was always the last word of an order, so the pair "egg please" was never seen. Its probability is 0 too.

Perplexity is one over the average word probability, so a single zero makes it infinite. One unseen pair wipes out the score for the whole test set. How do you build a model that copes with things it hasn't counted?

In Natural Language Processing this had no lecture. It was question 4 of Section A in the first prosit: every student explained in writing how to deal with missing words when the model is in use, then defended it in the viva. This lesson works through that answer with numbers.

## Two different problems

The two orders fail for different reasons. "Kenkey" is an out-of-vocabulary (OOV) word: it isn't in the vocabulary, the list of words the model knows. "Egg please" is two known words never seen together, a zero count. The first needs a change to the vocabulary; the second needs smoothing, a change to how probabilities are worked out.

## Unknown words and `<UNK>`

The usual fix is to add one extra word, `<UNK>` (short for unknown), and send every unfamiliar word to it.

But `<UNK>` needs a count, or it's just another zero. So before training, you replace rare words in the training text with `<UNK>`. A common rule is that any word seen only once becomes `<UNK>`. Another is to keep only the most common few thousand words.

In the chop bar's orders, "two" and "tilapia" appear only once, so they become `<UNK>`. Now the model has seen `<UNK>` twice, in pairs like "and `<UNK>`", and it has a rough idea how often a new word turns up and where. When the customer types "kenkey", the model reads it as `<UNK>` and uses those counts.

One warning. A big `<UNK>` share makes perplexity look better than it is, because predicting "some unknown word" is easy. Only compare perplexities between models with the same vocabulary.

## Add-one smoothing: give everything one extra

Now the zero counts. The oldest fix is **add-one smoothing**, also called Laplace smoothing: pretend you saw every possible pair once more than you did.

The plain counting estimate for a bigram is

$$
P(w \mid v) = \frac{C(v\,w)}{C(v)}
$$

where \( C(v\,w) \) is how often the pair appeared and \( C(v) \) is how often \( v \) appeared as the earlier word. Add-one adds 1 to every pair count. There are \( V \) possible next words, so the bottom gets \( V \) extra to keep the probabilities adding up to 1:

$$
P_{\text{add-1}}(w \mid v) = \frac{C(v\,w) + 1}{C(v) + V}
$$

Here are the chop bar's numbers. The vocabulary has 17 entries: 15 words seen at least twice, plus `<UNK>` and `</s>` (the end-of-order marker). "And" appears 12 times as the earlier word, and 3 of those are "and stew".

- No smoothing: \( P(\text{stew} \mid \text{and}) = 3/12 = 0.25 \).
- Add-one: \( (3 + 1)/(12 + 17) = 4/29 \approx 0.138 \).

A pair we saw three times lost almost half its probability. After "and", the model saw only 6 different words. The other 11 words in the vocabulary now get \( 1/29 \) each, so together they take \( 11/29 \), about 38% of everything that can follow "and". That includes silly pairs like "and and".

## Add-k: give less than one

**Add-k smoothing** adds a fraction \( k \), like 0.1 or 0.01, instead of 1:

$$
P_{\text{add-}k}(w \mid v) = \frac{C(v\,w) + k}{C(v) + kV}
$$

A smaller \( k \) takes less from the pairs you saw. But the counts can't tell you which \( k \) to use, so you pick it on held-out sentences (more on that below).

Add-k still treats every unseen pair the same. "Egg please" and "egg okro" get the same tiny share, though "please" turns up twice as often as "okro" in the orders.

## Backoff and interpolation: ask a simpler model

You've never seen "egg please", but you do know "please" is fairly common in these orders. A unigram model (one that ignores the previous word and just uses how common each word is) can say how common.

**Backoff** uses the bigram when it has a count, and falls back to the unigram when it doesn't. A trigram model backs off to the bigram, then to the unigram. **Katz backoff** shaves a little off the rarer seen counts to pay for the fallback, so everything still adds up to 1. It decides how much to shave with **Good-Turing**, which looks at how many things were seen exactly once: if lots of pairs turned up only once, new pairs are probably common too. Google's **stupid backoff** (Brants and others, 2007) skips all that and just multiplies the shorter model's score by 0.4. Its scores don't add up to 1, but it was cheap on web-sized text and worked well there.

**Interpolation** mixes the two models every time, not only when the bigram count is zero:

$$
P_{\text{interp}}(w \mid v) = \lambda \, P(w \mid v) + (1 - \lambda) \, P(w)
$$

The weight \( \lambda \) (lambda) is between 0 and 1. With \( \lambda = 0.7 \), the chop bar model gives:

- \( P(\text{stew} \mid \text{and}) = 0.7 \times 3/12 + 0.3 \times 5/77 \approx 0.194 \). ("Stew" is 5 of the 77 words the model had to predict.)
- \( P(\text{please} \mid \text{egg}) = 0.7 \times 0/2 + 0.3 \times 4/77 \approx 0.016 \).

Add-one gave "egg please" \( 1/19 \approx 0.053 \), and the same \( 1/19 \) to "egg and" and "egg chicken". Interpolation gives each unseen pair a share that depends on how common its second word is.

## Kneser-Ney in plain words

**Kneser-Ney** smoothing came out on top when Chen and Goodman tested smoothing methods side by side in the late 1990s, and a version of it became the standard for n-gram models. It makes two changes to interpolation.

First, it takes the same amount off every count you saw, called the discount \( D \), often about 0.75. A pair seen 3 times counts as 2.25, and a pair seen once counts as 0.25. What's saved goes to the shorter model. The thinking is that small counts in your training text are partly luck.

Second, it changes the question the shorter model answers. Plain interpolation asks "how common is this word?" Kneser-Ney asks "after how many different words has this word appeared?"

Imagine a pile of text messages from Dunkwa, which sits on the Offin river. People there write "river Offin" all the time, so "Offin" has a big count, but nearly always after "river". Now someone types "I lost my ___". "My Offin" was never seen, so the model leans on the shorter model. Plain counting says "Offin" is common, so it gets a decent share. Kneser-Ney sees that "Offin" has only ever followed one word, so it gets very little. "Phone" has followed "my", "new", "the", "your" and many more, so it gets a lot.

**Modified Kneser-Ney** (also from Chen and Goodman) uses three discounts instead of one: for pairs seen once, twice, and three or more times. It's what n-gram toolkits like KenLM build.

## Picking a method: perplexity on held-out sentences

Most of these methods have a setting: \( k \) for add-k, \( \lambda \) for interpolation, \( D \) for Kneser-Ney. You can't pick it on the training text, because the training text has no unseen pairs, so it always prefers no smoothing at all.

So you split your text three ways:

1. Training sentences, for the counts.
2. Development (dev) sentences, also called held-out sentences, for trying settings. Keep the one with the lowest dev perplexity.
3. Test sentences, scored once at the end.

This code does all of it for the chop bar, using only Python's standard library. Save it as `smooth.py` and run `python3 smooth.py`.

```python
import math
from collections import Counter

train = """i want rice and stew
i want rice and chicken
i want waakye and egg
i want banku and tilapia
please send rice and stew
please send banku and okro stew
i want waakye and stew
send two rice and chicken please
i want fufu and light soup
please send fufu and light soup
i want banku and okro stew
i want rice and egg""".splitlines()
dev = ["send waakye and light soup", "i want gari and chicken please"]
test = ["i want kenkey and tilapia", "please send banku and egg", "send fufu and egg please"]

# Words seen only once in training become <UNK>
seen = Counter(w for s in train for w in s.split())
vocab = {w for w, c in seen.items() if c >= 2} | {"<UNK>", "</s>"}

def tokens(s):
    return ["<s>"] + [w if w in vocab else "<UNK>" for w in s.split()] + ["</s>"]

uni, bi, ctx = Counter(), Counter(), Counter()
for s in train:
    t = tokens(s)
    uni.update(t[1:])          # every word the model has to predict
    bi.update(zip(t, t[1:]))   # every pair of neighbours
    ctx.update(t[:-1])         # every word used as the "previous word"
N, V = sum(uni.values()), len(vocab)

def p_mle(a, b):
    return bi[a, b] / ctx[a]

def p_addk(a, b, k):
    return (bi[a, b] + k) / (ctx[a] + k * V)

def p_interp(a, b, lam):
    return lam * bi[a, b] / ctx[a] + (1 - lam) * uni[b] / N

def perplexity(sents, p):
    logs = []
    for s in sents:
        t = tokens(s)
        for a, b in zip(t, t[1:]):
            q = p(a, b)
            if q == 0:
                return math.inf
            logs.append(math.log(q))
    return math.exp(-sum(logs) / len(logs))

print("vocabulary size:", V)                      # 17
print("times we saw 'egg please':", bi["egg", "please"])   # 0
print("no smoothing, test:", perplexity(test, p_mle))      # inf

# Try each setting on the dev sentences, keep the best, then score the test sentences once
for name, p, grid in [("add-k", p_addk, [1, 0.5, 0.1, 0.05, 0.01]),
                      ("interpolation", p_interp, [0.5, 0.6, 0.7, 0.8, 0.9])]:
    dev_pp = {x: round(perplexity(dev, lambda a, b: p(a, b, x)), 2) for x in grid}
    best = min(dev_pp, key=dev_pp.get)
    print(name, "dev:", dev_pp)
    print(name, "best:", best, "test:", round(perplexity(test, lambda a, b: p(a, b, best)), 2))
print("add-one, test:", round(perplexity(test, lambda a, b: p_addk(a, b, 1)), 2))

# add-k dev: {1: 9.13, 0.5: 7.68, 0.1: 6.22, 0.05: 6.36, 0.01: 8.02}
# add-k best: 0.1 test: 5.62
# interpolation dev: {0.5: 6.74, 0.6: 6.45, 0.7: 6.33, 0.8: 6.45, 0.9: 7.07}
# interpolation best: 0.7 test: 5.77
# add-one, test: 8.94
```

Look at the dev rows. A \( k \) of 1 gives too much to unseen pairs and 0.01 gives too little; 0.1 sits in between. Interpolation has the same shape, with its best weight at 0.7.

On the test orders, add-one scores 8.94, interpolation 5.77 and tuned add-k 5.62. With 17 words, a well-chosen \( k \) keeps up with interpolation. On a real corpus the gap is huge, as the next section shows. The code leaves out Kneser-Ney; KenLM and NLTK have it built in.

## In the course

The first prosit asked each group to build a language model for a low-resource Ghanaian language (one with little text online) and an English model tuned to one field. Section A asked every student how to deal with missing words, and the n-gram builds had to deal with them in practice.

- Group 1 wrote six smoothing methods for their Ewe n-gram model: add-k, Good-Turing, interpolation, Katz backoff, Kneser-Ney and modified Kneser-Ney. On their development sentences, an order-5 model (one that looks four words back) scored a perplexity of 88,754.1 with plain add-one, and with tuned settings 14,578.5 with add-k, 127.5 with interpolation and 100.4 with Kneser-Ney. Their final model used modified Kneser-Ney at order 5, though plain Kneser-Ney scored a touch better on those sentences (100.4 against 100.8). [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-1)
- Group 2's Twi model is in [Building a language model when you have little text](04-a-model-for-a-low-resource-language.md).

## Revision

**Key points**

- One unseen word or pair gets probability zero and makes perplexity infinite.
- `<UNK>` handles unknown words, once rare training words are replaced with it. Smoothing handles unseen pairs.
- Add-one takes far too much from seen pairs. Add-k takes less, but treats every unseen pair the same.
- Backoff and interpolation lean on a shorter model. Kneser-Ney also discounts every seen count and asks how many different words a word has followed.
- Choose the method and its setting by dev perplexity, then score the test set once.

**Definitions**

- **Out-of-vocabulary (OOV) word**: a word that isn't in the model's list of known words.
- **`<UNK>`**: one extra vocabulary entry that stands for every unknown word.
- **Smoothing**: moving a little probability from things you saw to things you didn't, so nothing gets exactly zero.
- **Add-one (Laplace) and add-k smoothing**: adding 1, or a fraction \( k \), to every count before dividing.
- **Backoff**: using a simpler, shorter-history model only when the longer one has no count.
- **Interpolation**: always mixing models of different lengths, with weights that add up to 1.
- **Kneser-Ney smoothing**: interpolation with a fixed discount on seen counts, where the shorter model counts how many different words come before each word.
- **Held-out (dev) set**: sentences kept out of training and used to choose settings like \( k \) or \( \lambda \).

**Practice questions**

1. A bigram model has a vocabulary of 1,000 words. The word "chop" appeared 20 times as the earlier word, and "chop bar" 15 of those times. What is \( P(\text{bar} \mid \text{chop}) \) with no smoothing, and with add-one?

    ??? note "Answer"
        No smoothing: \( 15/20 = 0.75 \). Add-one: \( (15 + 1)/(20 + 1000) = 16/1020 \approx 0.016 \). A pair seen 15 times out of 20 drops from 75% to under 2%, because the other 999 words each get a share.

2. Your trigram model never saw "light soup please", but it did see "soup please" several times. Explain how backoff and interpolation each give this trigram a probability.

    ??? note "Answer"
        Backoff sees the trigram count is zero, so it drops to the bigram "soup please" and uses that, scaled down so the total still adds up to 1. Interpolation always mixes trigram, bigram and unigram with weights. The trigram part is zero here, but the bigram and unigram parts still give it a probability. Backoff uses the shorter model only when the longer one has nothing; interpolation uses all of them every time.

3. A classmate tunes \( \lambda \) by picking the value that gives the lowest perplexity on the training sentences. What will they get, and what should they do instead?

    ??? note "Answer"
        Every pair in the training sentences has been seen, so the lowest training perplexity comes from \( \lambda = 1 \): no smoothing at all, and zero for every new pair. They should keep dev sentences out of training, try several values of \( \lambda \) on those, keep the one with the lowest dev perplexity, and only then score the test set once.

## Further reading

- [Speech and Language Processing, chapter 3: N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Jurafsky and Martin's free textbook chapter
- [An Empirical Study of Smoothing Techniques for Language Modeling](https://people.eecs.berkeley.edu/~klein/cs294-5/chen_goodman.pdf), Chen and Goodman's 1998 report, where modified Kneser-Ney comes from
- [Large Language Models in Machine Translation](https://aclanthology.org/D07-1090/), the stupid backoff paper
- [KenLM](https://kheafield.com/code/kenlm/), a free n-gram toolkit
