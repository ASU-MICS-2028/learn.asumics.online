---
title: "Learning from unlabelled audio: wav2vec 2.0 and HuBERT"
course: natural-language-processing
topic: low-resource-speech
order: 1
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 14.md (86:51 to 90:13)
  - School/Natural Language Processing/Quiz 3 Quiding Questions.pdf (questions 21 to 23)
  - arxiv.org/abs/2006.11477 (Baevski et al. 2020, wav2vec 2.0, abstract, sections 2, 3 and 4)
  - arxiv.org/abs/2106.07447 (Hsu et al. 2021, HuBERT, abstract and section 3)
  - arxiv.org/abs/2111.09296 (Babu et al. 2021, XLS-R, abstract)
  - arxiv.org/abs/2006.13979 (Conneau et al. 2020, XLSR-53)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 (README results table; eval/results/m2-*/run.md and scores.json)
  - nlp-group-2-prosit-3 (report/full-draft.md Table 2; learnings/lessons.md Lesson A), not linked
---

# Learning from unlabelled audio: wav2vec 2.0 and HuBERT

## What you'll learn

Why there's so little transcribed speech for African accents and languages, how a model can learn about speech from audio nobody has written down, how wav2vec 2.0 and HuBERT do it, and how you then turn one of them into a speech recogniser with a small labelled set.

## Before you start

You should know what speech recognition is and how it's scored ([what speech recognition is, and word error rate](../07-speech-recognition/01-what-speech-recognition-is.md)), how audio becomes numbers ([from sound to features](../07-speech-recognition/02-from-sound-to-features.md)) and how CTC turns frame-by-frame guesses into text ([CTC, and adding a language model](../07-speech-recognition/04-ctc-and-language-models.md)). The same idea for text is in [pretraining: learning from raw text at scale](../03-transformers-and-llms/03-pretraining-and-scale.md).

## Twelve years of tapes in Asamankese

Mr Nyarko manages a community radio station in Asamankese. In a back room sit twelve years of recorded morning shows: farmers phoning in about cocoa prices, a nurse answering questions on malaria. Most of it is English with Ghanaian accents, with Twi mixed in. He wants it searchable, so a listener could find every show that talked about school fees.

He tries a free English speech recogniser built from American audiobooks. It turns "Asamankese" into three unrelated words and misses half of what the callers say.

To train a better one the usual way, he'd need hours of audio with the exact words typed out next to it. His two volunteers manage about two hours of transcripts a month. He has thousands of hours with no transcripts at all. Can a model learn anything useful from the untyped tapes?

## Why labelled speech is scarce

A speech recogniser learns from **labelled audio**: recordings paired with transcripts. Transcribing is slow, and slower when the speaker mixes languages, so labelled sets are small, and the big ones are in languages and accents that already had money behind them. LibriSpeech, the set most English models are tested on, has 960 hours of read audiobooks, mostly American English. Whisper was trained on 680,000 hours from the web. For African-accented English, the largest open set we know of is AfriSpeech-200, about 200 hours. For Twi, Ewe, Ga or Dagbani, there's less again.

A model trained on one kind of speech does worse on speech unlike it. This is called **domain shift**.

Unlabelled audio is different. Radio, sermons, phone-in shows and voice notes exist in huge amounts in every language. If a model could learn the sounds of speech from that, a small labelled set would only need to teach it how those sounds map to written words.

## How this was taught

Lecture 14 gave this idea about three and a half minutes near its end: transcribed audio is hard to get, so learn from audio alone first and fine-tune on transcripts after. It named wav2vec as an open model trained this way and pointed to the textbook for HuBERT. The Quiz 3 guiding questions then asked why speech systems need so much data, how self-supervised learning differs from supervised learning for speech, and what the general idea is. The details of masking, quantised targets and the contrastive loss below come from the papers, not the lecture.

## The text trick, and why audio is harder

**Self-supervised learning** makes labels out of the data itself: hide part of the input and ask the model to fill it in. For text this works because text comes cut into tokens: hide a word, and the model must pick it from a fixed list, so you can mark the guess right or wrong.

Audio has no such list. A recording is a stream of numbers, 16,000 a second at the usual rate. Ask a model to rebuild a hidden stretch exactly, and it spends its effort on things that don't matter for words: the studio hum, the exact pitch of the caller's voice.

The HuBERT paper puts it this way: a recording holds many sound units, nobody hands you a list of them, and they have no clear edges. wav2vec 2.0 and HuBERT get round this in two ways.

## wav2vec 2.0: guess the hidden sound from a short list

Baevski and colleagues at Facebook AI published wav2vec 2.0 in 2020. Here's how it trains.

```mermaid
flowchart LR
    A["Raw audio<br/>(16,000 numbers a second)"] --> B["CNN feature encoder"]
    B --> C["One vector every 20 ms"]
    C --> D["Mask some spans"]
    D --> E["Transformer"]
    E --> F["Context vector<br/>at each hidden spot"]
    C --> G["Quantiser:<br/>pick one code<br/>from each codebook"]
    G --> H["Target code<br/>at each hidden spot"]
    F --> I["Contrastive loss:<br/>pick the true code<br/>from distractors"]
    H --> I
```

### 1. Raw audio in, a vector every 20 ms out

wav2vec 2.0 reads the raw waveform, not a spectrogram. A stack of convolutional layers (a CNN) slides along the numbers and outputs one vector for every 20 ms of sound. These are learned features, in place of hand-built ones such as MFCCs.

### 2. Mask spans, then fill them in from context

Next, some vectors are hidden. The model picks random starting points and hides each one plus the nine after it, a run of 200 ms. Runs overlap, and in the paper's set-up about half of all steps end up hidden.

Everything goes into a transformer, which looks at the whole recording at once. At each hidden spot it outputs a **context vector**: its guess at what was there, from the sound on both sides. Hide one 20 ms step and the model could smooth between its neighbours. Hide 200 ms, roughly a syllable, and it has to know how speech goes.

### 3. Quantised targets: a fixed list of sound codes

Now the model needs a right answer to compare against. Before masking, each 20 ms vector is also sent to a **quantiser**. Quantising means snapping a value to the nearest item on a fixed list, the way prices are rounded to the nearest pesewa. The quantiser scores every entry in each of two codebooks of 320 entries, takes the highest-scoring one from each, and joins the two. The codebooks are learned along with everything else.

So every 20 ms of audio gets a code from a fixed set, its **quantised target**, so the target is a choice from a fixed list, not an exact sound.

### 4. The contrastive loss: pick the real one

The model doesn't rebuild the hidden audio, it only has to recognise it. At each hidden spot it's shown the true code for that spot, mixed in with 100 **distractors**: codes taken from other hidden spots in the same recording. It has to say which one is real.

This is a **contrastive loss**. It scores how similar the context vector is to each candidate, turns the scores into shares that add to 1 (a softmax), and charges the model for the share the true code didn't get:

$$\mathcal{L} = -\log \frac{\exp\big(\text{sim}(c_t, q_t)/\kappa\big)}{\sum_{\tilde{q}} \exp\big(\text{sim}(c_t, \tilde{q})/\kappa\big)}$$

Here \( c_t \) is the context vector at hidden spot \( t \), \( q_t \) the true code, the sum runs over the true code and the distractors, "sim" is cosine similarity (how closely two vectors point the same way) and \( \kappa \) is a temperature, 0.1 in the paper, which makes small differences in similarity count for a lot.

Here it is with three distractors and three-number vectors.

```python
import math

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

def contrastive_loss(guess, true_code, distractors, temperature=0.1):
    candidates = [true_code] + distractors
    scores = [math.exp(cosine(guess, c) / temperature) for c in candidates]
    share = scores[0] / sum(scores)  # how much of the vote the true code gets
    return share, -math.log(share)

true_code = [0.9, 0.1, 0.3]           # the code for the hidden 20 ms of audio
distractors = [[0.1, 0.8, 0.2],       # codes taken from other hidden spots
               [0.2, 0.3, 0.9],       # in the same recording
               [0.7, 0.6, 0.1]]

for name, guess in [("good guess", [0.8, 0.2, 0.3]),
                    ("poor guess", [0.3, 0.7, 0.4])]:
    share, loss = contrastive_loss(guess, true_code, distractors)
    print(f"{name}: true code gets {share:.0%} of the vote, loss {loss:.2f}")

# good guess: true code gets 76% of the vote, loss 0.28
# poor guess: true code gets 1% of the vote, loss 4.22
```

Distractors come from the same recording on purpose: they share the speaker and the room, so only the speech can tell them apart.

### What it bought: ten minutes of transcripts

The paper's headline result: pretrained on 53,000 hours of unlabelled audiobooks, then fine-tuned on just ten minutes of transcribed speech, the large model scored a WER of 4.8% on LibriSpeech's clean test set and 8.2% on its harder "other" test set (with a language model helping at decoding). Ten minutes is a few dozen sentences, an afternoon's work for Mr Nyarko's volunteers. One caution: the test set was read audiobooks, the same kind of audio as the pretraining set, which helps.

## HuBERT: make the labels first, then predict them

Hsu and colleagues, also at Facebook AI, published HuBERT ("hidden-unit BERT") in 2021. It keeps wav2vec 2.0's masking and CNN-plus-transformer body but gets its targets differently.

Instead of learning a codebook while training, HuBERT makes its labels beforehand, **offline**, with k-means: a method that sorts a pile of vectors into k groups of close neighbours. Each group's number becomes a label.

The first round clusters plain MFCC features into 100 groups. These labels are crude: they mix up some sounds and split others. HuBERT learns to predict the cluster number of each hidden frame, like BERT predicting a hidden word, and in the paper's main set-up the loss counts only hidden frames, so it can't score by copying what it can see.

Then it improves its own labels. The trained model's inner features are better than MFCCs, so you cluster those (into 500 groups for the base model) and train again.

On LibriSpeech and the larger Libri-light set, HuBERT matched or beat wav2vec 2.0 at every amount of fine-tuning data the paper tried. Its largest version, with a billion weights, cut WER by up to 19% (relative) on LibriSpeech's dev-other set and 13% on test-other.

## Fine-tuning with a CTC head

After pretraining, neither model writes text: each turns audio into one vector per 20 ms. To make a recogniser you add a **CTC head**: one small layer on top that turns each vector into a score for every letter, a space and the CTC blank. Then you train on labelled audio with the CTC loss from [CTC, and adding a language model](../07-speech-recognition/04-ctc-and-language-models.md).

In the wav2vec 2.0 paper the CNN stays frozen, the transformer is fine-tuned along with the new head, and masking stays on so the model doesn't memorise the small labelled set.

A new head starts with random weights, and CTC has a trap: early on, the cheapest way to lower the loss is to output the blank almost everywhere, and a model that settles there writes nothing. On Hugging Face, `facebook/wav2vec2-base` is pretrained only; `facebook/wav2vec2-base-960h` already has a CTC head trained on LibriSpeech's 960 labelled hours.

## Many languages at once: XLSR and XLS-R

Pretraining doesn't care what language the audio is in, so XLSR-53 (Conneau and colleagues, 2020) pooled 53 languages and XLS-R (Babu and colleagues, 2021) 128, with nearly half a million hours and up to 2 billion weights. Sounds learnt in one language can carry over to related ones, as with text in [pretraining: learning from raw text at scale](../03-transformers-and-llms/03-pretraining-and-scale.md), but check which languages were in its pretraining data before you pick one.

## In the course

In the third prosit, each group built dictation for hospital doctors who speak English with African accents, and had to say whether a recurrent network trained from scratch was the right choice.

- Group 1 swapped `wav2vec2-base-960h`'s trained letter layer for a new one so it could write digits. The model wrote only blanks, and its WER on 200 dev clips stayed at 1.000. Keeping the model's own letter layer fixed it. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- Group 2 read the AfriSpeech-200 paper before choosing a model. The numbers they quote from it: `wav2vec2-large-960h`, trained only on LibriSpeech audiobooks, scores a WER of 0.062 on LibriSpeech but 0.717 on AfriSpeech, while Whisper-small goes from 0.167 to 0.391. (Group 2's prosit repo isn't public yet.)

[AfriSpeech-200](https://huggingface.co/datasets/intronhealth/afrispeech-200) is the accented English dataset all three groups used. Its licence allows only non-commercial use.

## Revision

**Key points**

- Transcribed speech is scarce, most of all for African accents and languages; untranscribed audio is everywhere.
- Self-supervised speech models hide spans of audio and learn to fill them in. Audio has no word list, so each model makes its own targets.
- wav2vec 2.0 reads raw audio with a CNN (a vector every 20 ms), masks runs of 10 steps, and uses a contrastive loss: pick the true quantised code for each hidden spot from 100 distractors from the same recording.
- With 53,000 unlabelled hours and only ten minutes of transcripts, wav2vec 2.0 reached 4.8% and 8.2% WER on LibriSpeech's two test sets.
- HuBERT makes its targets offline with k-means (first on MFCCs, then on its own features) and predicts the cluster of each hidden frame, counting the loss on hidden frames only.
- To make a recogniser, add a CTC head and fine-tune on labelled audio, usually with the CNN frozen. Watch for a new head stuck on blanks.
- XLSR-53 and XLS-R pretrain across many languages.

**Definitions**

- **Self-supervised learning**: learning from unlabelled data by hiding part of it and predicting the hidden part.
- **Quantiser**: the part of wav2vec 2.0 that picks one entry from each of two learned codebooks for every 20 ms vector, giving a code from a fixed set.
- **Contrastive loss**: a loss that rewards the model for picking the true target out of a set of distractors.
- **Offline clustering**: grouping all the frames with k-means before training, so each frame's cluster number can be used as its label.
- **CTC head**: a small layer added on top of a pretrained speech encoder that scores each letter and the blank for every frame, trained with the CTC loss.
- **Domain shift**: a model doing worse on data unlike what it was trained on.

**Practice questions**

1. In the code above, the true code is `[0.9, 0.1, 0.3]`. Without running anything, which of the three distractors would you expect to be the hardest one for the model to rule out, and why does wav2vec 2.0 take its distractors from the same recording rather than from other speakers?

    ??? note "Answer"
        `[0.7, 0.6, 0.1]`, because it points in the most similar direction to the true code (both have a large first number). Distractors from other speakers could be ruled out just by the voice or the background, so the model wouldn't have to learn anything about the speech sounds.

2. A classmate says HuBERT's first round of labels, from k-means on MFCCs, are too crude to be useful, so the whole method can't work. What would you tell them?

    ??? note "Answer"
        The first labels only need to be consistent enough to give the model something to predict. Predicting them from masked context still teaches it about speech, and its inner features end up better than MFCCs. HuBERT then clusters those features and trains again, so each round improves the labels.

3. Mr Nyarko has thousands of hours of untranscribed shows and two hours of transcripts. Plan how he could use them with a self-supervised model, and say one thing that could go wrong.

    ??? note "Answer"
        Start from a multilingual checkpoint such as XLS-R. If he has the computing, continue its self-supervised pretraining on his own tapes. Then add a CTC head and fine-tune on the two hours of transcripts with the CNN frozen, keeping some aside to measure WER. One risk: a new CTC head can get stuck writing only blanks, so he should check early that it writes something.

## Further reading

- [wav2vec 2.0: a framework for self-supervised learning of speech representations](https://arxiv.org/abs/2006.11477), Baevski and colleagues, 2020
- [HuBERT: self-supervised speech representation learning by masked prediction of hidden units](https://arxiv.org/abs/2106.07447), Hsu and colleagues, 2021
- [Unsupervised cross-lingual representation learning for speech recognition](https://arxiv.org/abs/2006.13979), Conneau and colleagues, 2020 (XLSR-53)
- [XLS-R: self-supervised cross-lingual speech representation learning at scale](https://arxiv.org/abs/2111.09296), Babu and colleagues, 2021
- [Speech and Language Processing, chapter 16: automatic speech recognition](https://web.stanford.edu/~jurafsky/slp3/16.pdf), Jurafsky and Martin's free textbook chapter
- [AfriSpeech-200: Pan-African accented speech dataset](https://arxiv.org/abs/2310.00274), Olatunji and colleagues, 2023
- [Fine-tuning wav2vec 2.0 for English speech recognition](https://huggingface.co/blog/fine-tune-wav2vec2-english), a Hugging Face walk-through with a CTC head
- [Fine-tuning XLS-R for multilingual speech recognition](https://huggingface.co/blog/fine-tune-xlsr-wav2vec2), the same for many languages
