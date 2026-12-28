---
title: Attention and the transformer
course: natural-language-processing
topic: transformers-and-llms
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (00:55 to 19:03, 27:46 to 32:44, 48:45 to 55:07)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 1.md (122:22 to 125:39)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section B question 2)
  - School/Natural Language Processing/Quiz 3 Quiding Questions.pdf (question 13)
  - Vaswani et al. 2017, Attention is all you need, sections 3.1 to 3.5, 4, Tables 1 and 3
  - SLP3 chapter 7 (Transformers and Pretraining), masking, multi-head attention and the quadratic cost
  - Radford et al. 2019, Language models are unsupervised multitask learners (GPT-2), section 2.3
  - Xiong et al. 2020, On layer normalization in the transformer architecture
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 stage4_neural.py (line 25)
---

# Attention and the transformer

## What you'll learn

Why recurrent networks lost track of long sentences, and how attention lets every token look back at every earlier token in one step. You'll work a small attention sum by hand, see the mask that stops a language model peeking at the next word, and see why long inputs get expensive.

## Before you start

Machine Learning Essentials has [Recurrent neural networks](../../machine-learning-essentials/07-beyond-cnns/01-recurrent-neural-networks.md) and [Transformers and attention](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md). The second works the attention maths through in full on three words; this lesson uses a new example and stays with a model that predicts the next word. You should also know what a language model is ([What a language model does](../02-n-gram-language-models/01-predicting-the-next-word.md)) and what a token is ([Tokens, tokenisers and word vectors](../01-language-and-computers/02-tokens-and-word-vectors.md)).

## A message that's too long

Kwadwo sells cement and roofing sheets in Mampong. Builders order through a chat app, and he wants it to suggest the next word as they type. A friend trains him a recurrent neural network on old messages, and it does well on short ones.

Then a builder types this:

> The sheets my brother bought on Monday from the shop near the station were good, so send me ten more ...

The app suggests "minutes". The right word is "sheets", the product named right at the start of the message. The model has kept hold of the last few words and lost the first ones.

How does a model keep hold of a word from far back, and why does the fix cost so much when the text gets long?

## Why recurrent networks struggled

A recurrent neural network (RNN) reads one token at a time and updates its **hidden state**, a fixed-length list of numbers meant to hold everything read so far. When it guesses the next word, that's all it has.

So the whole message has to squeeze into one list of numbers, and "sheets" gets mixed in with a dozen later words. In training, the error has to flow back through every step to reach "sheets", and over many steps that signal fades. LSTMs (RNNs with gates that decide what to keep) help, but the information still travels the whole way.

It's also slow to train. Step 8 can't start until step 7 has finished, so a graphics card (GPU), which is fast because it does thousands of sums at once, sits waiting.

The 2017 paper that introduced the transformer, "Attention is all you need" (Vaswani and others, a team mostly at Google), fixed both. With attention, any token reaches any other in one step, and all positions are worked out at the same time.

## Attention: a weighted look back

In attention, every token gets three vectors (lists of numbers), made from its embedding (the learned vector that stands for the token) by three learned weight tables:

- a query: what this token is looking for;
- a key: what this token offers to be matched on;
- a value: what this token passes on if it's chosen.

A token's output is a blend of the values it may see, weighted by how well its query matches each key. The paper's formula does it for all tokens at once, with queries, keys and values stacked as rows of \(Q\), \(K\) and \(V\):

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^\top}{\sqrt{d}}\right)V$$

Here \(d\) is how many numbers are in each key.

## A small worked example

Take four tokens shaped like Kwadwo's message: "sheets near the station". Pretend "station" is the last token, so its output is used to guess the next word. These queries, keys and values are made up so the sums are easy. Keys are 4 numbers long, so \(d = 4\). Each value has two numbers, which you can read as "is this a product?" and "is this a place?".

| Token | Query | Key | Value |
|---|---|---|---|
| sheets | [1, 0, 0, 0] | [1, 0, 1, 0] | [1, 0] |
| near | [1, 1, 0, 0] | [0, 1, 0, 0] | [0, 0] |
| the | [0, 0, 0, 2] | [0, 0, 0, 1] | [0, 0] |
| station | [2, 0, 2, 0] | [1, 0, 0, 0] | [0, 1] |

Work out what "station" takes. Its query is \([2, 0, 2, 0]\).

Step 1, score it against each key with the dot product (multiply number by number, then add up): sheets \(2 \times 1 + 2 \times 1 = 4\), near 0, the 0, station \(2 \times 1 = 2\).

Step 2, divide by \(\sqrt{d} = 2\), so long vectors don't give huge scores: 2, 0, 0 and 1.

Step 3, softmax, which turns scores into weights between 0 and 1 that add up to 1. \(e^2 \approx 7.39\), \(e^0 = 1\), \(e^0 = 1\) and \(e^1 \approx 2.72\) add up to 12.11, and dividing each by the total gives 0.61, 0.08, 0.08 and 0.22.

Step 4, mix the values:

$$0.61 \times [1, 0] + 0.08 \times [0, 0] + 0.08 \times [0, 0] + 0.22 \times [0, 1] = [0.61, 0.22]$$

The "product" signal is the bigger number. "station" has pulled it from "sheets" in one step, however many words sat between them.

## The causal mask: no peeking

In training, Kwadwo's model sees whole messages at once and guesses the next word at every position in parallel. But if the token at position 2 could attend to position 3, it could just read the answer.

So a language model like this uses a **causal mask**. Before softmax, every score where a token would look at a later token is set to minus infinity. \(e^{-\infty} = 0\), so those weights come out as exactly 0. Each token can only look at itself and earlier tokens. The 2017 paper does this in its decoder (the half that writes the output), and next-word models like the GPT family use it in every layer.

The code below runs the example with and without the mask. It needs numpy: run it with `uv run --with numpy python3 attention.py`.

```python
import numpy as np

def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def attention(Q, K, V, causal=False):
    scores = Q @ K.T / np.sqrt(K.shape[1])     # every query against every key
    if causal:
        n = len(Q)
        later = np.triu(np.ones((n, n)), k=1) == 1
        scores[later] = -np.inf                # hide every later token
    weights = softmax(scores)                  # each row adds up to 1
    return weights @ V, weights

tokens = ["sheets", "near", "the", "station"]
# one row per token; a real model makes these from learned weights
Q = np.array([[1, 0, 0, 0], [1, 1, 0, 0], [0, 0, 0, 2], [2, 0, 2, 0]], float)
K = np.array([[1, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1], [1, 0, 0, 0]], float)
V = np.array([[1, 0], [0, 0], [0, 0], [0, 1]], float)  # [product?, place?]

out, w = attention(Q, K, V, causal=True)
for t, row in zip(tokens, w):
    print(f"{t:8}", row.round(2).tolist())
# sheets   [1.0, 0.0, 0.0, 0.0]
# near     [0.5, 0.5, 0.0, 0.0]
# the      [0.21, 0.21, 0.58, 0.0]
# station  [0.61, 0.08, 0.08, 0.22]
print("station takes away", out[3].round(2).tolist())
# station takes away [0.61, 0.22]

_, w_open = attention(Q, K, V, causal=False)
print("sheets, no mask", w_open[0].round(2).tolist())
# sheets, no mask [0.31, 0.19, 0.19, 0.31]
```

Everything above the diagonal is 0, so the weights form a triangle, and "sheets" can only look at itself. Without the mask, "sheets" also looks at "station", which hasn't been typed yet when the model guesses the word after "sheets". Train like that and the model learns to copy the future.

## Self-attention, and several heads at once

When the queries, keys and values all come from the same text, as here, it's called **self-attention**. (The 2017 transformer also lets a decoder look at an encoder's output; [Encoders, decoders and how they learn](01-encoders-and-decoders.md) covers that.)

A token often needs several things at once. "station" needs the product from "sheets", and it might also want "near" to know it's describing a place. One blend smears those together. So a transformer runs several attention calculations side by side, each with its own weight tables. Each is a **head**, and the whole thing is **multi-head attention**. The heads' outputs are joined end to end and mixed by one more weight table.

The heads split the token's vector between them. The base model in the 2017 paper had vectors 512 numbers wide and 8 heads, so each head worked with 64 numbers.

## Telling the model where each token sits

Nothing in the attention sum says which token came first. Swap "sheets" and "station" and each gets the same scores from the same query, so a transformer reads a sentence as a bag of tokens. An RNN read in order, so it never had this problem.

The fix is to add a **position vector** to each token's embedding before the first block. The 2017 paper built these from sine and cosine waves ([the ML lesson](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md) shows them in code); it also tried learned position vectors and got nearly the same results. A learned table has a hard limit: with rows for 1,024 positions, the model has nothing to give position 1,025. That's one reason a model has a maximum **context length**, the most tokens it can read at once.

## The transformer block

A transformer is one block, repeated. Each block has two parts:

1. multi-head self-attention, where each token gathers what it needs from the tokens it may see;
2. a feed-forward network, a small two-layer network that works on each token on its own (in the 2017 base model it widened each 512-number vector to 2,048, then back to 512).

Two more pieces wrap each part. A **residual connection** adds the part's input back to its output, so each part only learns a change, and the training signal has a short path back through a deep stack. **Layer normalisation** rescales each token's vector so its numbers stay in a steady range. The 2017 paper did this after adding the input back. Later models such as GPT-2 (Radford and others, 2019) moved it before each part, which Xiong and others (2020) found trains without the careful warm-up the original needed.

The diagram shows this pre-norm, next-word version.

```mermaid
flowchart TD
    A[Token embedding + position vector] --> B[Layer norm]
    B --> C[Masked multi-head self-attention]
    C --> D[Add the input back]
    D --> E[Layer norm]
    E --> F[Feed-forward network, each token alone]
    F --> G[Add the input back]
    G --> H{More blocks?}
    H -- yes --> B
    H -- no --> J[Final layer norm]
    J --> I[Scores for every word in the vocabulary]
```

After the last block, softmax turns each position's scores into a probability for the next token. How the model picks one is [decoding](04-decoding.md).

## The cost: length times length

For \(n\) tokens, each head in each layer works out a score for every pair: an \(n \times n\) table. Even with the mask, you still fill the triangle, which is about half the table. So the work and memory for attention grow with \(n^2\).

- 128 tokens: \(128 \times 128 = 16{,}384\) scores per head per layer.
- 1,024 tokens: \(1{,}024 \times 1{,}024 = 1{,}048{,}576\) scores.

Eight times the length, sixty-four times the scores. The 2017 paper puts self-attention at about \(n^2 \times d\) operations per layer against \(n \times d^2\) for an RNN, so attention is cheaper only while the text is shorter than the vector width \(d\). For long documents it isn't, which is why long context is expensive and why teams cut training text to a fixed length.

## In the course

Lecture 1 placed the transformer's invention at Google in 2017 (the "T" in GPT). Lecture 5 explained attention in words with a pronoun example, and explained that the transformer works on all tokens in parallel, which suits GPUs but loses word order, so a position embedding is added to each token. The lectures didn't work through the sums or cover the mask, the heads or the cost of long inputs; those parts of this lesson come from the 2017 paper and chapter 7 of SLP3. Attention came back in the speech quiz of the third prosit, which asked how it helps an encoder-decoder model.

In our first prosit, each group built a language model for a low-resource Ghanaian language and an English model tuned to one field. The brief asked whether n-gram models beat neural models when there's little text.

- Group 1 trained a small transformer from scratch next to their n-gram and LSTM models, and ran straight into the cost of attention: their code cuts training sentences at 128 tokens "to bound memory; evaluation never cuts". (Group 1's Prosit 1 repo, `stage4_neural.py`. [Perplexity](../02-n-gram-language-models/02-perplexity.md) covers how the models compared.)

## Revision

**Key points**

- An RNN squeezes everything into one hidden state and reads in order, so far-back words fade and training can't run in parallel.
- Attention scores a token's query against the keys it may see, scales by \(\sqrt{d}\), applies softmax and takes a weighted mix of the values, reaching any token in one step.
- A causal mask sets scores for later tokens to minus infinity, so a next-word model can't peek at the answer during training.
- Multi-head attention runs several smaller attention calculations side by side.
- Attention ignores order, so a position vector is added to each token's embedding.
- A transformer block is masked multi-head self-attention then a per-token feed-forward network, each wrapped in a residual connection and layer normalisation.
- Attention's work and memory grow with the square of the number of tokens.

**Definitions**

- **Hidden state**: the fixed-length vector an RNN carries from one token to the next.
- **Query, key, value**: three vectors made from each token: what it's looking for, what it offers to be matched on, and what it passes on.
- **Self-attention**: attention where the queries, keys and values all come from the same text.
- **Causal mask**: setting the attention scores for later tokens to minus infinity, so each token only sees itself and earlier tokens.
- **Multi-head attention**: several attention heads, each with its own weights, run side by side and then joined.
- **Position vector**: a vector added to a token's embedding to say where it sits; fixed sine and cosine waves, or learned.
- **Context length**: the most tokens a model can read at once.
- **Residual connection**: adding a part's input back to its output.
- **Layer normalisation**: rescaling each token's vector so its numbers stay in a steady range.

**Practice questions**

1. Using the table in the worked example, work out the attention weights for "near" with the causal mask, and the vector it takes away.

    ??? note "Answer"
        "near" may only see "sheets" and itself. Its query \([1, 1, 0, 0]\) scores 1 against the key of "sheets" (\([1, 0, 1, 0]\)) and 1 against its own key (\([0, 1, 0, 0]\)). Divided by 2, both are 0.5. Equal scores give equal weights after softmax: 0.5 and 0.5, which matches the code. The output is \(0.5 \times [1, 0] + 0.5 \times [0, 0] = [0.5, 0]\).

2. A model reads 512 tokens at a time. A team wants it to read 4,096. How many times more attention scores does each head in each layer work out? If the model uses a learned position table with 512 rows, what else must change?

    ??? note "Answer"
        4,096 is 8 times 512, so the scores grow \(8^2 = 64\) times (from 262,144 to 16,777,216). The position table has no rows beyond 512, so it needs more rows, trained on longer text.

3. Someone builds a next-word model and forgets the causal mask. Training loss drops fast and looks excellent, but the model writes nonsense in the app. Explain what went wrong.

    ??? note "Answer"
        In training the whole sentence goes in at once and every position guesses the next token. Without the mask, each position can attend to the very token it's meant to predict and simply copy it, so training loss is low. In the app the next token hasn't been written yet, so there's nothing to copy, and the model never learned to predict.

## Further reading

- [Attention is all you need](https://arxiv.org/abs/1706.03762), Vaswani and others, the open 2017 paper; section 3 describes the block, the mask and the heads, and Table 1 compares the cost with RNNs
- [Speech and Language Processing, chapter 7: Transformers and pretraining](https://web.stanford.edu/~jurafsky/slp3/7.pdf), Jurafsky and Martin's free textbook draft, on attention and transformer language models
- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/), Jay Alammar, a picture-by-picture walk through the same steps
- [How do transformers work?](https://huggingface.co/learn/llm-course/chapter1/4), part of the free Hugging Face course
