---
title: Transformers and attention
course: machine-learning-essentials
topic: beyond-cnns
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 10.md (39:49 to 40:31)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 14.md (19:04 to 26:14)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 12 part 1.md (01:18 to 02:01)
  - School/Machine Learning Essentials/lectures/Introduction to Neural Networks.pptx (slide 26)
  - Vaswani et al. 2017, Attention is all you need
  - Dive into Deep Learning, chapter 10 Attention (d2l.ai)
  - github.com/ASU-MICS-2028/mle-group-2-capstone docs/model_selection.md (section 3)
  - github.com/ASU-MICS-2028/mle-group-4-capstone README (row 11), report/paper/sections/05_methods.md
---

# Transformers and attention

## What you'll learn

How attention lets every word in a sentence look at every other word, worked by hand on three words. You'll see what queries, keys and values are, why transformers need to be told where each word sits, and how the pieces fit into the encoder and decoder of the 2017 transformer.

## Before you start

Read [From the perceptron to neural networks](../06-neural-networks/01-perceptron-to-mlp.md) first, especially the part on softmax, because attention uses it at every step. [Recurrent neural networks](01-recurrent-neural-networks.md) helps too: this lesson starts from the problem those networks run into.

## Which word does "it" mean?

Read these two sentences:

- The trotro didn't stop at the junction because it was full.
- The trotro didn't stop at the junction because it was flooded.

You know at once that "it" is the trotro in the first sentence and the junction in the second. One word at the end ("full" or "flooded") changes what a word in the middle points back to.

A translation app has to make the same call: link "it" to a word seven places earlier. This lesson shows how a network learns to make that link. The trick is called attention, and it's the idea inside the transformer.

## The trouble with reading one word at a time

A recurrent neural network (RNN) reads a sentence one word at a time. After each word it updates a **hidden state**, a short list of numbers meant to hold everything read so far. That causes two problems.

The first is memory. By the time the RNN reaches "it", the word "trotro" has been squeezed into the hidden state and then mixed with six more words. Training sends the error back through every step, and over long sentences the training signal fades (see [Recurrent neural networks](01-recurrent-neural-networks.md)). LSTMs and GRUs help, but the distance is still there.

The second is speed. Step 8 can't start until step 7 is done, so a 1,000-word document means 1,000 steps in a row, however many processors you have.

```mermaid
flowchart LR
    subgraph rnn["RNN: one word after another"]
    A1[The] --> A2[trotro] --> A3[...] --> A4[it]
    end
    subgraph att["Attention: every word sees every word"]
    B4[it] -.-> B1[The]
    B4 -.-> B2[trotro]
    B4 -.-> B3[junction]
    end
```

Attention lets "it" look straight back at "trotro" and "junction", and every word does this at the same time.

## Attention is a lookup with soft matches

In your phone contacts, you type a name (the **query**), the phone compares it with every saved name (the **keys**), and an exact match gives you that contact's number (its **value**).

Attention does the same thing with two changes:

1. Queries, keys and values are lists of numbers (vectors), and matches are partial. The query gets a score against every key: a high score for a close match, a low one for a poor match.
2. Instead of returning the single best value, it returns a mix of all the values, weighted by how well each key matched.

The score is the **dot product**: multiply the two vectors entry by entry and add up. Vectors that point the same way give big dot products.

Softmax then turns the scores into weights between 0 and 1 that add up to 1.

## A worked example with three words

Take the sentence "Ama bought kenkey". Each word has its own query, key and value. A real network works these out itself (next section); for now, take them as given. They're 2 numbers long so you can follow the sums:

| Word | Query | Key | Value |
|---|---|---|---|
| Ama | [1, 0] | [2, 0] | [4, 0] |
| bought | [1, 1] | [0, 1] | [0, 2] |
| kenkey | [0, 1] | [1, 2] | [2, 6] |

Let's work out what "bought" takes from the sentence, using its query \([1, 1]\).

Step 1: score the query against every key, including its own.

- Ama: \(1 \times 2 + 1 \times 0 = 2\)
- bought: \(1 \times 0 + 1 \times 1 = 1\)
- kenkey: \(1 \times 1 + 1 \times 2 = 3\)

Step 2: divide each score by the square root of how many numbers are in each key. Here that's 2, so divide by \(\sqrt{2} \approx 1.41\). That gives 1.41, 0.71 and 2.12 (the reason comes shortly).

Step 3: softmax. Raise \(e\) to each score: 4.11, 2.03 and 8.34. They add up to 14.48. Divide each by the total and you get the weights:

- Ama: 0.28
- bought: 0.14
- kenkey: 0.58

So "bought" pays most attention to "kenkey" (what was bought), some to "Ama" (who bought it) and little to itself.

Step 4: mix the values with those weights.

$$0.28 \times [4, 0] + 0.14 \times [0, 2] + 0.58 \times [2, 6] \approx [2.29, 3.74]$$

(If you use the rounded weights you get \([2.28, 3.76]\); the code below keeps all the decimals.)

Every word goes through the same four steps with its own query. Written for all of them at once, with the queries stacked in a table \(Q\), the keys in \(K\) and the values in \(V\), it's one line:

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^\top}{\sqrt{d}}\right) V$$

Here \(d\) is how many numbers are in each key, and \(K^\top\) means \(K\) turned on its side so that \(QK^\top\) gives every query's score against every key.

The \(\sqrt{d}\) step matters because real models use keys hundreds of numbers long, and dot products of long vectors get large. Large scores push softmax to give one word nearly all the weight, and then training barely changes anything. Dividing by \(\sqrt{d}\) keeps the scores in range.

```python
import numpy as np

def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def attention(Q, K, V):
    scores = Q @ K.T / np.sqrt(K.shape[1])   # every query against every key
    weights = softmax(scores)                # each row adds up to 1
    return weights @ V, weights

# one row per word: Ama, bought, kenkey
Q = np.array([[1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
K = np.array([[2.0, 0.0], [0.0, 1.0], [1.0, 2.0]])
V = np.array([[4.0, 0.0], [0.0, 2.0], [2.0, 6.0]])

out, w = attention(Q, K, V)
print(w[1].round(2).tolist())     # [0.28, 0.14, 0.58]  weights for "bought"
print(out[1].round(2).tolist())   # [2.29, 3.74]  what "bought" takes away
print(w.round(2).tolist())        # all three words at once
# [[0.58, 0.14, 0.28], [0.28, 0.14, 0.58], [0.14, 0.28, 0.58]]
```

## Self-attention: where the queries come from

In a transformer, the queries, keys and values all come from the same sentence. Each word starts as a vector of numbers (its **embedding**, learned in training), which is multiplied by three weight tables, \(W_Q\), \(W_K\) and \(W_V\), to get the word's query, key and value.

Because the sentence attends to itself, this is called **self-attention**. Over millions of sentences, training adjusts the weight tables so that the query for "it" matches the key for the right noun.

There's a price. Every word scores against every other word, so a sentence of \(n\) words needs \(n \times n\) scores. Double the length and the work goes up four times.

## Several heads at once

"bought" relates to "Ama" as the buyer and to "kenkey" as the thing bought, and one weighted mix blurs those together. So a transformer runs several attention calculations side by side, each with its own \(W_Q\), \(W_K\) and \(W_V\). Each one is called a **head**. One head might learn to link verbs to their subjects, another pronouns to nouns. Their outputs are joined end to end and mixed by one more weight table. The base version of the original transformer used 8 heads, each working with vectors 64 numbers long, which together make up the 512 numbers it used for each word.

## Where is each word?

Nothing in the attention sums says which word came first. So "Kofi paid Ama" and "Ama paid Kofi" look the same to it, even though they mean opposite things for Kofi's wallet.

The code below runs self-attention with made-up weight tables (random numbers standing in for learned ones) and prints the output for "Kofi" in both sentences:

```python
import numpy as np

def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def self_attention(X, Wq, Wk, Wv):
    Q, K, V = X @ Wq, X @ Wk, X @ Wv
    w = softmax(Q @ K.T / np.sqrt(K.shape[1]))
    return w @ V

rng = np.random.default_rng(0)
Wq, Wk, Wv = rng.normal(size=(3, 4, 4))   # stand-ins for learned weights
word = {"Kofi": rng.normal(size=4), "paid": rng.normal(size=4),
        "Ama": rng.normal(size=4)}

def kofi_output(sentence, positions=None):
    X = np.array([word[t] for t in sentence])
    if positions is not None:
        X = X + positions                   # add a "where am I" vector
    out = self_attention(X, Wq, Wk, Wv)
    return out[sentence.index("Kofi")].round(2).tolist()

a, b = ["Kofi", "paid", "Ama"], ["Ama", "paid", "Kofi"]
print(kofi_output(a))   # [-0.76, 0.37, -0.72, -0.11]
print(kofi_output(b))   # [-0.76, 0.37, -0.72, -0.11]  same: order is invisible

def position(p, d=4):
    # sine and cosine waves of different speeds, as in the 2017 paper
    i = np.arange(d) // 2
    angle = p / 10000 ** (2 * i / d)
    return np.where(np.arange(d) % 2 == 0, np.sin(angle), np.cos(angle))

P = np.array([position(p) for p in range(3)])
print(kofi_output(a, P))   # [1.09, -1.15, -0.47, 0.77]
print(kofi_output(b, P))   # [-1.22, 1.4, 1.38, 2.3]  now they differ
```

The fix is to add a **positional encoding** to each word's embedding before attention: a vector that depends only on where the word sits. The 2017 paper built it from sine and cosine waves of different speeds, so every position gets its own pattern. Many later models learn their position vectors instead.

## Building a transformer from these parts

A transformer stacks the same block many times. Each block has two parts:

1. Multi-head self-attention, where each word gathers information from the others.
2. A small feed-forward network (the kind from the [perceptron lesson](../06-neural-networks/01-perceptron-to-mlp.md)) applied to each word on its own.

Around each part, a skip connection adds the part's input back to its output, the trick that let [ResNet](../06-neural-networks/05-cnn-architectures.md) go deep. Then layer normalisation rescales each word's vector so the numbers stay in a steady range.

```mermaid
flowchart TD
    A[Words as embeddings] --> B[Add positional encoding]
    B --> C[Multi-head self-attention]
    C --> D[Add input back, then normalise]
    D --> E[Feed-forward network on each word]
    E --> F[Add input back, then normalise]
    F --> G{More blocks?}
    G -- yes --> C
    G -- no --> H[Output]
```

## Encoder and decoder

The 2017 paper built the transformer for translation (English to German and French in the paper; think English to Twi). It has two halves.

The **encoder** reads the whole English sentence at once. Its 6 blocks turn each English word into a vector that carries its meaning in that sentence: "it" comes out knowing it means the trotro.

The **decoder** writes the Twi sentence one word at a time. It also has 6 blocks, with two changes:

- Its self-attention is masked: when it's choosing the fourth word, it can only attend to the three words it has already written. Otherwise, during training, it could peek at the answer. The mask also means training doesn't wait for each word: every position in a training sentence learns at once.
- It has an extra attention step where its queries come from the Twi words written so far and its keys and values come from the encoder's output. This is how each new Twi word looks back at the English sentence.

At the end, a softmax over the whole vocabulary picks the next word, and the decoder repeats until it writes an end marker.

Later models kept one half. Encoder-only models (like BERT) read text, for jobs such as sorting messages. Decoder-only models (like the GPT family behind many chatbots) write by predicting the next word again and again. A vision transformer treats small squares of an image as words; [lesson 05](../06-neural-networks/05-cnn-architectures.md#2020-vision-transformers) covers it.

## In the course

Transformers came up only briefly in class. The introduction to neural networks described them as using attention to find how the inputs relate, processing the whole sequence at once, for jobs like translation. A later session discussed the vision transformer paper and why attention gets costly on large images. Another mentioned state-space models, a newer kind of network that promises similar results at lower cost.

None of the groups built a transformer of their own. Two capstones made a choice about sequence models:

- Group 2 ruled out LSTMs and transformers for their monthly crop prices: with so few months per series, they judged these models would overfit (more in [Recurrent neural networks](01-recurrent-neural-networks.md)). [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 4 ranked Accra areas by outage risk. Alongside a GRU and an LSTM (see [Recurrent neural networks](01-recurrent-neural-networks.md)), they ran two Chronos models (pretrained transformers for time series) without retraining them. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- RNNs pass one memory along a chain, so distant words fade and the steps can't run in parallel.
- Attention scores a query against every key, turns the scores into weights with softmax, and returns a weighted mix of the values.
- In self-attention, each word's query, key and value come from its own embedding, multiplied by three learned weight tables.
- Attention can't see word order, so a positional encoding is added to each embedding.
- Attention's cost grows with the square of the sequence length.
- The original transformer has an encoder that reads the input and a decoder that writes the output one word at a time.

**Definitions**

- **Attention**: a weighted mix of values, where the weights come from how well a query matches each key.
- **Query, key, value**: the three vectors made from each word: what it's looking for, what it offers to be matched on, and what it passes on.
- **Self-attention**: attention where the queries, keys and values all come from the same sequence.
- **Head**: one attention calculation with its own weight tables. Multi-head attention runs several side by side.
- **Positional encoding**: a vector added to each word's embedding to say where in the sequence it sits.
- **Encoder and decoder**: the half of a transformer that reads the input, and the half that writes the output.

**Practice questions**

1. In the "Ama bought kenkey" example, work out the attention weights for "kenkey", whose query is \([0, 1]\).

    ??? note "Answer"
        Scores against the keys: Ama \(0 \times 2 + 1 \times 0 = 0\), bought \(0 \times 0 + 1 \times 1 = 1\), kenkey \(0 \times 1 + 1 \times 2 = 2\). Divide by 1.41: 0, 0.71, 1.41. Raise \(e\) to each: 1, 2.03, 4.11, which add up to 7.14. Weights: about 0.14, 0.28 and 0.58, matching the last row the code printed.

2. The code printed "Ama"'s weights as [0.58, 0.14, 0.28]. Use them to work out the vector "Ama" carries forward.

    ??? note "Answer"
        \(0.58 \times [4, 0] + 0.14 \times [0, 2] + 0.28 \times [2, 6] = [2.32 + 0.56,\ 0.28 + 1.68] \approx [2.88, 1.96]\). Keeping all the decimals gives \([2.87, 1.98]\). Most of it comes from Ama's own value, with some of kenkey's.

3. A translation model is trained without the decoder's mask. Its training scores look excellent, but its translations of new sentences are poor. Why?

    ??? note "Answer"
        In training the whole correct Twi sentence goes in at once. Without the mask, the decoder can attend to the word it's meant to predict, so it learns to copy it. On a new sentence the later words don't exist yet, so there's nothing to copy.

## Further reading

- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/), Jay Alammar, a picture-by-picture walk through the same steps
- [Attention](https://d2l.ai/chapter_attention-mechanisms-and-transformers/index.html), chapter 10 of the free textbook *Dive into Deep Learning*, with code
- [Attention is all you need](https://arxiv.org/abs/1706.03762), Vaswani and others, the open 2017 paper that introduced the transformer
