---
title: Encoders, decoders and how they learn
course: natural-language-processing
topic: transformers-and-llms
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 3 part 2.md (17:29 to 43:11, 50:46 to 75:50; masked language modelling at 64:18 to 64:58)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (64:02, masking as pretraining)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A question 6)
  - SLP3 chapter 7 (Transformers and pretraining, teacher forcing), chapter 9 (Masked language models), chapter 13 (Machine translation)
  - Devlin et al. 2018, BERT paper; Radford et al. 2022, Whisper paper (both on arXiv)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 README.md (How it works, step 2)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-3 report/full-draft.md (lines 137 to 139)
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr README.md (stage table), docs/model_card.md, src/csasr/mt.py
---

# Encoders, decoders and how they learn

## What you'll learn

What an encoder and a decoder do, the three ways they're put together (encoder-only, decoder-only and encoder-decoder) and which jobs each suits. Then how a language model learns at all: guessing the next token, scoring the guess with cross-entropy, teacher forcing, and the fill-in-the-blank game behind BERT.

## Before you start

You should know that text is cut into tokens and each token becomes a vector of numbers ([Tokens, tokenisers and word vectors](../01-language-and-computers/02-tokens-and-word-vectors.md)), and what perplexity measures ([perplexity](../02-n-gram-language-models/02-perplexity.md)).

This lesson stays on the language side. For the maths inside the networks, Machine Learning Essentials covers [backpropagation](../../machine-learning-essentials/06-neural-networks/02-backpropagation.md), [gradient descent](../../machine-learning-essentials/03-supervised-learning/02-gradient-descent.md), [recurrent neural networks](../../machine-learning-essentials/07-beyond-cnns/01-recurrent-neural-networks.md) and [transformers](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md).

## Three jobs at a phone shop in Agona Swedru

Efua repairs phones in Agona Swedru. Her customers reach her on WhatsApp, and she can't keep up. She wants software for three jobs:

1. Sort each new message: repair booking, complaint or price question?
2. Draft a polite reply she can check and send.
3. Turn customers' voice notes into text she can read on the trotro.

Her cousin says, "Just use one of those chat models for everything." That would sort of work, but each job wants a different shape of model.

So what are those shapes, and how does any of them learn to read and write?

## Encoding: from words to numbers

An **encoder** reads a piece of text and turns it into vectors that carry what the text means.

It starts with one vector per token, then mixes them so each token's vector picks up information from the tokens around it. In "my phone screen is cracked", by the end the vector for "screen" carries something of "phone" and "cracked" as well. These in-between vectors are called **hidden states**.

A recurrent network (RNN) does the mixing left to right, carrying one hidden state forward; a transformer lets every token look at the others directly (see the [attention lesson](02-attention-and-transformers.md)). Here only the job matters: text in, meaningful vectors out.

## Decoding: from numbers back to words

A **decoder** goes the other way: vectors in, text out.

It gives a probability to every token in its vocabulary: say 0.40 for "cracked", 0.25 for "broken", 0.0001 for "banana", all adding up to 1. One token is picked (the [decoding lesson](04-decoding.md) covers how) and added to the text, and the decoder goes again with the longer text until it picks a special end token.

## Three ways to put them together

Encoders and decoders can be used alone or joined, which gives three families of model.

```mermaid
flowchart LR
    subgraph A["Encoder-only (BERT style)"]
        a1["whole message"] --> a2["encoder"] --> a3["one label<br/>e.g. complaint"]
    end
    subgraph B["Decoder-only (GPT style)"]
        b1["text so far"] --> b2["decoder"] --> b3["next token"]
        b3 -. "added to the text,<br/>then repeat" .-> b1
    end
    subgraph C["Encoder-decoder"]
        c1["input: English text<br/>or audio"] --> c2["encoder"] --> c3["decoder"] --> c4["output text,<br/>token by token"]
    end
```

### Encoder-only: read and judge

An encoder-only model reads the whole input, builds its vectors, and a small extra layer turns them into an answer. There's no writing step. The best-known one is **BERT** (Devlin et al., 2018).

This fits Efua's first job. The encoder reads the message, and the last layer gives three probabilities: booking, complaint, price question, in one pass. The same shape suits spam filters, answering a question by pointing to the right part of a passage, and turning a sentence into one vector for search.

Because an encoder reads the whole input before deciding, each token's vector can use the words after it as well as before. In "the screen is cracked, not the battery", the vector for "screen" can take in "cracked". BERT's B stands for bidirectional for this reason.

Looking both ways isn't what makes something an encoder, though: you could build one that reads left to right, but BERT's makers found training on both sides worked better.

### Decoder-only: keep writing

A decoder-only model has no separate encoder. It takes the text so far, the **context**, and predicts the next token, adds it to the context and predicts again. Your prompt is just the start of the text it continues.

The GPT models work this way, and so do most chat models you can use today. This fits Efua's second job: give it the customer's message followed by "Reply politely:" and it continues with a reply.

A decoder-only model reads strictly left to right. When it builds the vector for one token, it may look only at the tokens before it. That's on purpose: when you're writing, the later words don't exist yet.

It can sort messages too, if you ask for a one-word answer, so Efua's cousin isn't wrong.

### Encoder-decoder: turn one thing into another

An encoder-decoder model uses both halves. The encoder reads the whole input. The decoder writes the output token by token, and at every step it looks back at the encoder's vectors as well as at what it has written so far.

This shape suits jobs where the input and output are different things of different lengths. Translation is the classic case: encode an English sentence, decode it as Twi. Summarising a long report works the same way.

The input doesn't even have to be text. **Whisper** (Radford et al., 2022), a speech recogniser, is an encoder-decoder: the encoder reads the audio as a spectrogram (a picture of how loud each pitch is over time), the decoder writes the words. That's Efua's third job. The speech lessons later in the course show how Whisper hears.

### Side by side

| Family | Reads | Writes | Good at | Examples |
|---|---|---|---|---|
| Encoder-only | the whole input, both directions | a label or a vector, no text | sorting, question answering over a passage, search | BERT |
| Decoder-only | the text so far, left to right | the next token, again and again | chat, writing, answering | GPT models |
| Encoder-decoder | the whole input (text or audio) | a new text, token by token | translation, speech to text, summaries | Whisper, translation models |

## How a language model learns

Every model starts as a pile of random numbers, the **weights**, so its first probabilities are useless. For a language model, the training task that fixes them is simple: guess the next token.

Show the model "my phone screen is" and it gives a probability to every token in its vocabulary. We know the true next word is "cracked", so we look at the probability it gave "cracked". A good model gives the right answer a high probability. Choosing weights that make the real text as likely as possible is called **maximum likelihood**.

### Scoring a guess with cross-entropy

Training needs a number that's big when the model is wrong and small when it's right. That's the **cross-entropy loss**, and for one guess it's

$$\text{loss} = -\ln P(\text{true next token})$$

If the model gave "cracked" a probability of 0.02, the loss is \(-\ln 0.02 \approx 3.91\). At 0.70 it's about 0.36, and at 0.99 about 0.01. A certain, correct guess scores 0.

Only the true token counts because cross-entropy compares the model's guesses with the truth, and the truth puts all its weight on "cracked" and 0 on every other token, so every other term drops out.

The log also punishes confident mistakes hard. Halving the right word's probability, from 0.5 to 0.25 or from 0.02 to 0.01, adds the same 0.69 each time, and a probability near 0 sends the loss towards infinity.

### Changing the weights

With a loss in hand, **backpropagation** works out how much the loss would change if each weight moved, and **gradient descent** nudges every weight the downhill way.

Why next-token training over huge amounts of text gives such useful models is the subject of the [pretraining lesson](03-pretraining-and-scale.md).

### Teacher forcing: practise with the right answers

A sentence gives a guess at every position. "my phone screen is cracked" gives five: after "my", after "my phone", and so on up to the end token. The sentence's loss is the average of the five.

When the model guesses the word after "my phone", it could be shown its own earlier guesses or the true words. In training, you show it the true words. This is **teacher forcing**. If the model wrongly guessed "my phone battery", you don't feed "battery" in at the next step. You feed in "screen", the real word, and ask for the one after.

Early on, the model's guesses are rubbish, and feeding them back would spoil every later guess. And because the true sentence is known in advance, a transformer can make all five guesses at once, which makes training much faster. The catch is that at use time there's no teacher: the model reads its own earlier tokens, mistakes included, which it never practised with.

## Try it in Python

This script works out the loss for one guess, then scores a whole sentence with teacher forcing. The probabilities are made up; a real model would produce them. It uses only the standard library.

```python
import math

# The model's guesses for the word after "my phone screen is", over a tiny vocabulary
guess = {"cracked": 0.02, "fine": 0.50, "black": 0.30, "new": 0.18}

def cross_entropy(probs, correct):
    return -math.log(probs[correct])   # only the correct word's probability counts

print(f"loss if the true word is 'cracked': {cross_entropy(guess, 'cracked'):.2f}")
print(f"loss if the true word is 'fine':    {cross_entropy(guess, 'fine'):.2f}")
# loss if the true word is 'cracked': 3.91
# loss if the true word is 'fine':    0.69

# Score a whole sentence: one guess per position, each given the true words before it.
# Average the losses.
sentence = ["my", "phone", "screen", "is", "cracked", "</s>"]
p_true_next = [0.30, 0.60, 0.40, 0.25, 0.90]   # made-up model probabilities
losses = [-math.log(p) for p in p_true_next]
for i, loss in enumerate(losses, start=1):
    seen = " ".join(sentence[:i])
    print(f"{seen:26} -> {sentence[i]:8} loss {loss:.2f}")
mean = sum(losses) / len(losses)
print(f"average loss {mean:.3f}, perplexity {math.exp(mean):.2f}")
# my                         -> phone    loss 1.20
# my phone                   -> screen   loss 0.51
# my phone screen            -> is       loss 0.92
# my phone screen is         -> cracked  loss 1.39
# my phone screen is cracked -> </s>     loss 0.11
# average loss 0.825, perplexity 2.28
```

The last line ties back to perplexity: with the natural log, perplexity is \(e\) to the power of the average loss, so lowering one lowers the other.

## Masked language modelling: how BERT learns

Next-token guessing won't work for BERT. Its tokens can see the tokens after them, so the "next token" is already in the input and the model could just copy it.

So BERT plays fill-in-the-blank instead, called **masked language modelling**. Hide some tokens behind a special `[MASK]` token and ask the model what was there:

> my phone `[MASK]` is cracked, can you fix it today

To guess "screen", the model can use "my phone" on the left and "is cracked" on the right. The loss is the same cross-entropy, counted only at the hidden positions. BERT picked about 15% of the tokens in each training example. Most of those (80%) became `[MASK]`; the rest were swapped for a random token or left alone, so the model couldn't count on seeing `[MASK]`.

So the training task follows the family. Decoder-only models learn by next-token prediction, which teaches them to write; encoder-only models learn by masking, which teaches them to read a token from both sides but not to write long text. Encoder-decoder models usually learn from pairs (Whisper from audio with its transcript), with teacher forcing on the decoder side.

## In the course

The lecture on vectors and encoders built a small encoder and decoder on the board, walked through a wrong next-word guess, its cross-entropy loss and how backpropagation fixes the weights, then compared BERT (sorting sentences by sentiment), GPT-style models and translation models. Masked language modelling came up when a classmate read out BERT's description in class, and the lecturer came back to masking as a way to pretrain in a later lecture. Teacher forcing wasn't covered in the lecture; SLP3 chapter 7 explains it. The first prosit asked each of us to describe the usual LLM architectures in writing.

In the projects, each group's choice of family followed from the job:

- In the dictation prosit, Group 1 ran two kinds of pretrained speech model side by side: wav2vec 2.0, which their README calls "a self-supervised speech encoder with a CTC letter layer" (an encoder with a small output layer on top, as BERT has), and Whisper, "an encoder-decoder that writes text token by token". [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- In the same prosit, Group 2's report notes that Whisper, a transformer encoder-decoder, "writes punctuated, cased text directly", which matters when the output is a doctor's note.
- Group 3's code-switching project uses encoder-decoders twice: Whisper-small turns clinic speech into text, then a translation model turns the mixed transcript into English (Meta's NLLB-200 for Twi and Ewe, OPUS-MT for Ga, which NLLB lacks). [Group 3's repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)

## Revision

**Key points**

- An encoder turns text (or audio) into vectors. A decoder turns vectors back into text, one token at a time, by giving a probability to every token.
- Language models learn by guessing the next token. The loss for one guess is \(-\ln P(\text{true token})\), lowered by backpropagation and gradient descent.
- Teacher forcing feeds the true previous tokens during training, so every position can be graded at once.
- BERT learns by masked language modelling: hide about 15% of the tokens in each example and guess them from both sides.

**Definitions**

- **Encoder**: the part of a model that turns an input into vectors (hidden states) that carry its meaning.
- **Decoder**: the part of a model that turns vectors into output text, one token at a time.
- **Encoder-only model**: an encoder plus a small output layer, used to label or compare text (BERT).
- **Decoder-only model**: a model that predicts the next token from the tokens before it, over and over (GPT).
- **Encoder-decoder model**: a model whose decoder writes an output while looking at the encoder's vectors for the input (Whisper, translation models).
- **Maximum likelihood**: choosing the weights that give the real training text the highest probability.
- **Cross-entropy loss**: for one guess, minus the log of the probability the model gave the true token; averaged over all guesses.
- **Teacher forcing**: in training, feeding the model the true previous tokens instead of its own guesses.
- **Masked language modelling**: training an encoder by hiding some tokens and asking it to guess them from both sides.

**Practice questions**

1. Which family fits each job best, and why? (a) Flagging mobile money messages that look like scams. (b) Turning a doctor's spoken notes into text. (c) A chat assistant that answers farmers' questions.

    ??? note "Answer"
        (a) Encoder-only. The job is one label for the whole message, so a model that reads it once and gives a probability is enough, and cheaper than writing an answer. (b) Encoder-decoder. The input is audio and the output is text of a different length, so an encoder reads the sound and a decoder writes the words, as Whisper does. (c) Decoder-only. The job is writing open-ended answers, which is what next-token prediction trains a model to do.

2. A model gives the true next token a probability of 0.5 at one step and 0.05 at the next. What's the cross-entropy loss at each step, and the average?

    ??? note "Answer"
        \(-\ln 0.5 \approx 0.693\) and \(-\ln 0.05 \approx 2.996\), so the average is about \((0.693 + 2.996)/2 \approx 1.84\). The second step makes up most of the loss, because the model gave the true token so little probability there.

3. Why can't you train BERT by asking it to predict the next token, and what does it do instead?

    ??? note "Answer"
        Every token in BERT can see the tokens on both sides. Asked for the next token, it could copy it from its own input and learn nothing. So BERT uses masked language modelling: it hides about 15% of the tokens in each example and learns to guess them from the words on both sides.

## Further reading

- [Speech and Language Processing, chapter 7: Transformers and pretraining](https://web.stanford.edu/~jurafsky/slp3/7.pdf), Jurafsky and Martin's free textbook draft; covers next-token training, cross-entropy and teacher forcing
- [Speech and Language Processing, chapter 9: Masked language models](https://web.stanford.edu/~jurafsky/slp3/9.pdf), on BERT and how masking works
- [Speech and Language Processing, chapter 13: Machine translation](https://web.stanford.edu/~jurafsky/slp3/13.pdf), on encoder-decoder models for translation
- [Transformer architectures](https://huggingface.co/learn/llm-course/chapter1/6), Hugging Face's free course page on the three families
- [The BERT paper](https://arxiv.org/abs/1810.04805) (Devlin et al., 2018)
- [The Whisper paper](https://arxiv.org/abs/2212.04356) (Radford et al., 2022)
