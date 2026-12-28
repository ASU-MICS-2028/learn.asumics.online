---
title: "CTC, and adding a language model"
course: natural-language-processing
topic: speech-recognition
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 14.md (37:10 to 58:24 alignment and CTC; 66:45 to 84:44 acoustic and language model, rescoring)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 16.md (15:01 to 17:15, Group 1's 4-gram at decode time)
  - School/Natural Language Processing/Quiz 3 Quiding Questions.pdf (questions 16 to 20)
  - Graves, Fernández, Gomez and Schmidhuber 2006, Connectionist Temporal Classification (ICML), sections 3 and 4
  - SLP3 chapter 16 (draft of 19 Aug 2026), sections 16.3.2 (n-best rescoring) and 16.5 (CTC, its independence assumption, LM interpolation)
  - Hannun 2017, Sequence Modeling with CTC (Distill)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 (README.md results table; eval/results/m1-bilstm4-h512-lm4/run.md and summary.json; learnings/m1-a-word-language-model-cuts-rnn-wer-by-a-third.md)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-3 (report/full-draft.md lines 102 to 110; learnings/models.md lines 51 to 67), cited without a link
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr (README.md stage 3 and "How n-best rescoring works"; docs/experiments.md; docs/worklog.md results table and LM rescoring line)
---

# CTC, and adding a language model

## What you'll learn

How CTC (connectionist temporal classification) turns one guess per slice of audio into a short line of text. You'll collapse frames into letters by hand and in Python, see why CTC on its own spells words the way they sound, and fix that with the n-gram language model from earlier in the course.

## Before you start

You'll need frames ([From sound to numbers](02-from-sound-to-features.md)), a recurrent network that gives one output per frame ([RNNs and CNNs for speech](03-rnns-and-cnns-for-speech.md)), n-gram language models ([What a language model does](../02-n-gram-language-models/01-predicting-the-next-word.md)), beam search ([Decoding](../03-transformers-and-llms/04-decoding.md)) and word error rate ([What speech recognition is](01-what-speech-recognition-is.md)).

## Yaa's stock book

Yaa runs a chemist shop in Konongo. At closing time she reads her stock count into her phone, and a small speech model types it into her stock book. One evening the book says:

"too packs of parasetamol"

Read it aloud and it's exactly what she said. But "too" is wrong and "parasetamol" isn't a word. How does a model that hears hundreds of tiny slices of audio settle on a couple of dozen letters? And why does it spell like a child sounding words out?

## Many frames, few letters

With a frame every 10 milliseconds, Yaa's two seconds of speech become about 200 frames, and a recurrent network gives one output per frame. Her sentence, "two packs of paracetamol", has 24 characters counting the spaces. The training transcripts say what was said, not when each letter was said.

This is the **alignment problem**: the input is much longer than the output, and nobody has marked which part of the input goes with which part of the output.

The other main answer, the encoder-decoder, has its own lesson ([Encoder-decoder speech models and Whisper](05-encoder-decoder-and-whisper.md)). This one is about CTC.

## One guess per frame, then collapse

CTC comes from a 2006 paper by Alex Graves and colleagues. The network guesses one symbol per frame, then the guesses are squeezed down.

Say Yaa says "pill". With eight frames the model might guess:

`p p i i l l l l`

A first try at squeezing: when the same symbol appears in a row, keep one. That gives "pil". The rule just ate the real double letter. Silence causes trouble too: a pause has no letter to give it.

CTC fixes both with one extra symbol, the **blank**, written here as `-`. The blank means "no new letter here". The network learns to output it during silence and between two copies of the same letter. The collapse rule then has two steps:

1. Merge repeats that sit next to each other.
2. Remove every blank.

With a few more frames, the network can say:

`- - p p i - l l - l - -`

Step 1 merges `p p` and `l l`, giving `- p i - l - l -` (the blanks at each end merge too). Step 2 drops the blanks and leaves "pill". The blank between the two groups of `l` stopped them from merging.

```mermaid
flowchart LR
    A["One guess per frame<br/>- - p p i - l l - l - -"] --> B["Merge repeats<br/>- p i - l - l -"]
    B --> C["Drop blanks<br/>pill"]
```

SLP3 calls this the collapsing function. It's many-to-one: `p i l - l`, `p p i l - l`, `- p i i l l - l` and many more all give "pill".

## Training without knowing where the letters sit

That many-to-one rule solves the alignment problem. In training we know the right text but not where each letter sits, so CTC doesn't pick one alignment. It adds up the probability of every frame-by-frame path that collapses to the right text, and training pushes that total up. There are far too many paths to list, so Graves and colleagues add them up with dynamic programming (a forward-backward algorithm, like the one for hidden Markov models). PyTorch has it built in as `CTCLoss`. So you can train on audio and plain transcripts, with no frame labels.

## Greedy decoding

The simplest way to read a trained model's answer is **greedy decoding** (Graves and colleagues call it best path decoding): in each frame take the most likely symbol, then collapse.

```python
from itertools import product

BLANK = "-"

def collapse(frames):
    """CTC rule: merge repeats that sit next to each other, then drop blanks."""
    out, previous = [], None
    for symbol in frames:
        if symbol != previous and symbol != BLANK:
            out.append(symbol)
        previous = symbol
    return "".join(out)

print(collapse("--ppi-ll-l--"))   # with a blank between the two l's
print(collapse("--ppiilll---"))   # no blank, so the l's merge

# Greedy decoding. Each row is one frame: the model's probability for each symbol.
frames = [
    {"-": 0.5, "i": 0.1, "l": 0.4},
    {"-": 0.1, "i": 0.5, "l": 0.4},
    {"-": 0.1, "i": 0.1, "l": 0.8},
]
best_path = "".join(max(f, key=f.get) for f in frames)
print(best_path, "->", collapse(best_path))

# The proper answer adds up every path that collapses to the same text.
totals = {}
for path in product("-il", repeat=len(frames)):
    p = 1.0
    for f, symbol in zip(frames, path):
        p *= f[symbol]
    text = collapse(path)
    totals[text] = totals.get(text, 0) + p
for text, p in sorted(totals.items(), key=lambda kv: -kv[1])[:3]:
    print(repr(text), round(p, 3))
# pill
# pil
# -il -> il
# 'l' 0.368
# 'il' 0.284
# 'lil' 0.16
```

The last part is a toy with three frames. Greedy picks the single best path, `- i l`, so it says "il". But "l" wins once you add up all its paths (`- l l`, `l l l`, `- - l` and more). Greedy finds the best path, not always the best text. A **CTC beam search** keeps several growing texts at once and merges paths that collapse to the same one. It's slower, and it pays off most once a language model joins in.

## Why CTC alone misspells

CTC makes one strong simplification. Given the audio, it treats the guess in each frame as independent of the guesses in every other frame. The network hears the sound around each frame, but when it picks a letter it doesn't look at the letters it has already written. Graves and colleagues state this assumption openly. It's also what makes the sum over paths cheap.

The cost is that nothing checks the spelling. The "c" in "paracetamol" sounds just like an "s", and "two", "too" and "to" sound identical, so the audio alone can't choose. The model writes what it hears.

In class we heard that a speech model picks up an implicit language model from its training transcripts, but usually not enough of one. SLP3 goes further for CTC: because of the independence assumption, it says CTC doesn't learn a language model at all, unlike encoder-decoders. (Our way of squaring the two: the network can still learn which sounds tend to come together, but its letter choices never check each other.) Either way, the fix is to add an explicit one.

## Adding a language model

You already know a model that can tell "two packs of" from "too packs of": the n-gram language model from [What a language model does](../02-n-gram-language-models/01-predicting-the-next-word.md). It knows nothing about sound, only which word sequences are common in the text it counted. CTC knows only sound. So we score each candidate text with both:

$$\text{score}(Y) = \log P_{\text{CTC}}(Y \mid X) + \alpha \log P_{\text{LM}}(Y) + \beta \cdot \text{words}(Y)$$

Here \( X \) is the audio and \( Y \) a candidate text. The first term is how well \( Y \) matches the sound. The second is how normal \( Y \) looks as text, and \( \alpha \) (the **LM weight**) says how much to trust it. Every extra word lowers a language model's probability, so the last term gives a bonus \( \beta \) per word to stop the score drifting towards short outputs. SLP3 writes the same score with \( \lambda \) for the weights.

There are two common ways to use this score.

- In **shallow fusion**, the language model scores partial texts during the beam search, so bad spellings fall out of the beam early. `pyctcdecode`, a free Python CTC beam search decoder, works this way with an n-gram built by KenLM, a free toolkit for building and querying n-gram models.
- In **n-best rescoring**, you run the beam search without the language model, keep the top few finished texts (the n-best list), then rescore those. It's easier to bolt on, but can only choose among what the beam found.

Here is Yaa's evening with n-best rescoring. The language model is a bigram counted from five lines of her old stock book, with add-one smoothing so unseen words like "parasetamol" still get a small probability.

```python
import math
from collections import Counter

# A few lines from Yaa's old stock book: the text the language model learns from
notes = [
    "two packs of paracetamol",
    "one pack of paracetamol",
    "two packs of amoxicillin",
    "three bottles of cough syrup",
    "two bottles of paracetamol syrup",
]
pairs, firsts = Counter(), Counter()
for line in notes:
    words = ["<s>"] + line.split() + ["</s>"]
    firsts.update(words[:-1])
    pairs.update(zip(words, words[1:]))
vocab_size = len(set(w for line in notes for w in line.split())) + 2

def lm_logprob(sentence):
    """Bigram log probability with add-one smoothing, so unseen words still get a little."""
    words = ["<s>"] + sentence.split() + ["</s>"]
    return sum(math.log((pairs[(a, b)] + 1) / (firsts[a] + vocab_size))
               for a, b in zip(words, words[1:]))

# What the beam search heard, with the CTC model's own log probability for each
candidates = {
    "too packs of parasetamol": -3.0,
    "two packs of paracetamol": -3.4,
    "to packs of paracetamol": -3.6,
    "two packs": -7.0,
}

def pick(alpha, beta=0.0):
    score = lambda s: candidates[s] + alpha * lm_logprob(s) + beta * len(s.split())
    return max(candidates, key=score)

for s in candidates:
    print(f"{s:26} CTC {candidates[s]:5.1f}   LM {lm_logprob(s):6.2f}")
for alpha, beta in [(0, 0), (0.5, 0), (2, 0), (2, 3)]:
    print(f"alpha {alpha}, beta {beta}: {pick(alpha, beta)}")
# too packs of parasetamol   CTC  -3.0   LM -12.52
# two packs of paracetamol   CTC  -3.4   LM  -7.97
# to packs of paracetamol    CTC  -3.6   LM -10.24
# two packs                  CTC  -7.0   LM  -5.89
# alpha 0, beta 0: too packs of parasetamol
# alpha 0.5, beta 0: two packs of paracetamol
# alpha 2, beta 0: two packs
# alpha 2, beta 3: two packs of paracetamol
```

With \( \alpha = 0 \) you get plain CTC and its spelling. At 0.5 the right sentence wins: it sounded a little less likely but reads far more normally. At 2 the language model takes over and picks "two packs", which the audio barely supports, because short text scores well. A word bonus of 3 pulls it back. Too little weight and the spelling mistakes stay; too much and the model writes what's common instead of what was said. So tune \( \alpha \) and \( \beta \) on a dev set, never the test set.

## What you trade

- A beam search with language-model lookups is slower than greedy, and adds two weights to tune.
- A language model can push a rare word, such as a new drug name, towards a common one.
- The language model only helps if its text looks like the speech: stock books and prescriptions for Yaa, not news. Plain text is much easier to find than transcribed speech, so this is cheap to add.
- It can only fix words the acoustic model nearly heard. If the audio gave the wrong sounds, there's no good candidate to prefer.

## In the course

One lecture, on the speech pipeline, built CTC step by step (one letter per frame, collapse, watch double letters and silence break it, add the blank) and then covered rescoring candidate texts with a language model trained on local text. Quiz 3 asked us to explain the blank, how frame guesses become text and why CTC gains from a language model. In Prosit 3, dictation for hospital doctors with African accents, every group trained a recurrent network with CTC from scratch.

- Group 1 decoded their BiLSTM greedily and got a word error rate of 0.496 on 1,000 test clips from [AfriSpeech-200](https://huggingface.co/datasets/intronhealth/afrispeech-200). Without retraining, they decoded it again with beam search and a KenLM word 4-gram built from the training transcripts only: 0.342. Some test sentences also appeared in that text, but the gain held on the rest. Badly heard drug names stayed wrong. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- Group 2's report names the same weak spot: CTC treats the letters as independent given the audio, so fluent text usually needs a separate language model. Their own BiLSTM with CTC decoded greedily, and their notes list a language model as not tested.
- Group 3's final project recognises clinic talk that mixes English with Twi, Ewe and Ga. Their model is Whisper-small, so they used n-best rescoring: a word trigram model re-ranks Whisper's top five guesses, with \( \alpha \) and \( \beta \) tuned on dev. For their fully fine-tuned model (the same full fine-tune that [Fine-tuning Whisper](../08-low-resource-speech/02-fine-tuning-whisper.md) compares with LoRA), rescoring cut word error rate on the English-Twi test set from 15.4% to 13.4%. But on their own 25 English-Ga recordings (one speaker), it went from 58.0% to 61.1%, though on the same clips it helped their zero-shot model and left their LoRA model unchanged. [Group 3's repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)

## Revision

**Key points**

- CTC guesses one symbol per frame, including a blank, then merges repeats and drops blanks. Training adds up every path that collapses to the right text, so no frame labels are needed.
- Greedy CTC decoding is fast but finds the best path, not always the best text, and it spells by sound.
- An n-gram language model, added with weights \( \alpha \) and \( \beta \) tuned on dev data, fixes many spelling mistakes. Too much weight writes what's common, not what was said.

**Definitions**

- **Alignment problem**: not knowing which frames of audio go with which letters of the transcript.
- **CTC (connectionist temporal classification)**: a way to train and read a model that gives one output per frame, by summing over every frame-by-frame path that collapses to the right text.
- **Blank**: CTC's extra symbol meaning "no new letter here", used for silence and between repeated letters.
- **Shallow fusion**: adding a language model's score inside the beam search, while texts are still growing.
- **N-best rescoring**: rescoring a finished list of the top candidate texts with a language model.
- **LM weight**: the number \( \alpha \) that sets how much the language model's score counts against the acoustic score.

**Practice questions**

1. Collapse the frame guesses `- - b b - o o - o - k k - -` with the CTC rule. Then collapse `b b o o o o k k`. Why do they differ?

    ??? note "Answer"
        The first gives "book": merging repeats gives `- b - o - o - k -`, and dropping blanks leaves "book". The second gives "bok": the four o's sit together and merge. The blank between the two groups of o kept the double letter.

2. A beam gives two candidates. "two tablets daily" has CTC log probability −2.0 and LM log probability −6.0. "too tablets daily" has CTC −1.5 and LM −9.0. With \( \beta = 0 \), which wins at \( \alpha = 0 \), and which at \( \alpha = 0.5 \)?

    ??? note "Answer"
        At \( \alpha = 0 \) only the CTC score counts, so "too tablets daily" wins (−1.5 beats −2.0). At \( \alpha = 0.5 \): "two tablets daily" scores −2.0 + 0.5 × (−6.0) = −5.0, and "too tablets daily" scores −1.5 + 0.5 × (−9.0) = −6.0. Now "two tablets daily" wins.

3. A friend tunes \( \alpha \) by trying values on the test set and reports the best word error rate. Another friend's language model is built from newspaper text for a clinic dictation system. What's wrong in each case?

    ??? note "Answer"
        The first number is too good: the setting was picked for doing well on those very clips. Tune on a dev set and run the test set once. The second friend's language model knows which words are common in the news, not in clinic notes, so it may push drug names towards everyday words.

## Further reading

- [Connectionist Temporal Classification](https://www.cs.toronto.edu/~graves/icml_2006.pdf), the 2006 paper by Graves, Fernández, Gomez and Schmidhuber that introduced CTC and the blank
- [Sequence Modeling with CTC](https://distill.pub/2017/ctc/), Awni Hannun's illustrated explanation, including beam search with a language model
- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook; the speech recognition chapter covers CTC and rescoring
- [pyctcdecode](https://github.com/kensho-technologies/pyctcdecode) and [KenLM](https://kheafield.com/code/kenlm/), the free tools for CTC beam search with an n-gram model
