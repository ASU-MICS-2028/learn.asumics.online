---
title: RNNs and CNNs for speech
course: natural-language-processing
topic: speech-recognition
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 12.md (21:20 to 25:36, 36:40 to 40:27)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 14.md (32:47 to 35:12, 37:10 to 40:47, 96:20 to 98:20)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 16.md (29:48 to 30:20, 77:04)
  - School/Natural Language Processing/Grad NLP Prosit 3.docx (1).pdf (questions 1 to 3)
  - School/Natural Language Processing/Quiz 3 Quiding Questions.pdf (questions 8 to 11)
  - Amodei et al. 2015, Deep Speech 2; Gulati et al. 2020, Conformer; Radford et al. 2022, Whisper (all arXiv)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 models/rnn_ctc/model.py (docstring), models/rnn_ctc/README.md
  - nlp-group-2-prosit-3 src/models/rnn_ctc.py (docstring, RnnCtc), report/full-draft.md (lines 331 to 333), evidence/s1-rnn-d1.run-info.txt
  - github.com/ASU-MICS-2028/nlp-group-3-prosit-3 src/ayamra_asr/models/rnn_ctc.py, configs/rnn_base.yaml, docs/report/sections.md (lines 134 to 138)
---

# RNNs and CNNs for speech

## What you'll learn

Why speech suits models that read a sequence in order, what recurrent networks (RNNs, LSTMs, GRUs and the two-way kind) do with sound, why a convolution layer usually goes first to shorten the sequence, and when a transformer beats both.

## Before you start

You should know how a recording becomes a list of frames, one small vector every 10 milliseconds, from [From sound to numbers](02-from-sound-to-features.md). The maths of recurrent networks, the LSTM and the GRU is in Machine Learning Essentials' [Recurrent neural networks](../../machine-learning-essentials/07-beyond-cnns/01-recurrent-neural-networks.md), and convolution on images is in its [Convolutional neural networks](../../machine-learning-essentials/06-neural-networks/03-convolutional-neural-networks.md). This lesson stays on the speech side and needs no equations.

## A voice note with 300 frames and 22 letters

Agyeiwaa runs an orange-buying co-operative in Begoro. In the harvest season her farmers send WhatsApp voice notes like "forty crates on Friday". She wants each note typed out so she can plan the trucks, and her nephew, who's studying computing, offers to build it. A friend of his says: "Use an RNN. Speech is a sequence, RNNs are for sequences."

"forty crates on Friday" takes about three seconds to say. At one frame every 10 ms, that's 300 frames going in, and only 22 characters (counting the spaces) coming out. Something has to read 300 frames in order, remember what it heard, and turn it into a much shorter string of letters.

Is an RNN the right choice for this job? Our third prosit asked us the same question.

## Why speech is a sequence problem

A frame on its own says very little. It covers 25 ms of sound, shorter than most letters take to say. The sound "k" at the start of "crates" only makes sense next to the frames before and after it: the silence, the burst of air, the "r" that follows.

Order matters too. The same frames shuffled are noise. And the length changes: the note said slowly might be 400 frames, said fast 250, but it's still the same 22 characters.

So a speech model has to read the frames in order, carry what it heard earlier forward, and cope with any length of input. A plain feed-forward network takes one fixed-size input and has no memory between inputs, so it doesn't fit. A recurrent network was built for this.

## What a recurrent network does with frames

A **recurrent neural network** (RNN) reads one frame at a time. At each step it takes two things in: the new frame, and its own **hidden state**, a vector that sums up everything it has heard so far. It mixes them with the same weights every time and gives out a new hidden state. Then it moves to the next frame.

```mermaid
flowchart LR
    F1["frame 1"] --> R1["RNN step"]
    F2["frame 2"] --> R2["RNN step"]
    F3["frame 3"] --> R3["RNN step"]
    R1 -- "memory" --> R2
    R2 -- "memory" --> R3
    R1 --> O1["scores for<br/>each letter"]
    R2 --> O2["scores for<br/>each letter"]
    R3 --> O3["scores for<br/>each letter"]
```

For speech recognition, each step also gives out a score for every possible character (a to z, space, apostrophe and so on). Frame 120 might say "probably c". A later step called CTC turns those per-frame guesses into "forty crates"; that's the [next lesson](04-ctc-and-language-models.md).

Because the same weights are used at every step, the network works on a 250-frame note and a 400-frame note alike.

### Why plain RNNs forget, and LSTMs and GRUs

A plain RNN rewrites its whole memory at every step. After a hundred steps, what it heard at the start has been rewritten a hundred times, and during training the signal that should teach it about those early frames shrinks towards nothing. This is called the **vanishing gradient** problem. For speech, where a second is 100 frames, it bites quickly.

The fix is a **gate**: a small learned switch, between 0 and 1, that decides how much of the old memory to keep and how much new sound to write in. Two gated designs are used everywhere:

- The **LSTM** (long short-term memory) keeps a separate memory track with three gates: forget, input and output.
- The **GRU** (gated recurrent unit) is a simpler version with two gates and no separate track, so it has fewer weights.

On most speech tasks the two do about as well, so teams often try both. When people say "an RNN for speech" today, they nearly always mean LSTMs or GRUs, not the plain kind.

### Reading both ways

Think about the "c" in "crates". The frames after it (the "r", the "ay") help as much as the ones before it. A normal RNN reading left to right hasn't heard them yet when it scores the "c".

A **bidirectional RNN** runs two RNNs over the same frames, one from the start and one from the end, and joins their hidden states at each frame. Now every frame's score is based on the whole note.

The catch is that the backward RNN can't start until the note has ended. For Agyeiwaa that's fine: the whole voice note arrives at once. For live captions on a call, where words must appear while someone is still talking, you'd use a one-way RNN and accept a few more errors.

## The problem with 100 frames a second

Feeding the frames straight into an RNN works, but it's slow, and it wastes effort.

An RNN must finish step 1 before it can start step 2, so a 3,000-frame recording (30 seconds) means 3,000 steps one after the other. A GPU can't spread the steps across its cores the way it can with other layers.

The frames are also crowded. One frame every 10 ms is far more often than letters change: a letter takes several frames to say. Neighbouring frames carry nearly the same information.

So nearly every speech model shortens the sequence before the RNN sees it. This is called **subsampling**, and the usual tool for it is a convolution layer.

## What a convolution layer does: a sliding filter

A **convolutional neural network** (CNN) layer slides a small **filter** (also called a **kernel**) along the input. A filter is a short list of learned weights, say three numbers. At each position it lines up with three neighbouring frames, multiplies each pair and adds them up, giving one number. Then it slides along and does the same again.

A big output means "the pattern this filter looks for is here". One filter might learn to fire where sound suddenly gets louder, like the start of "crates". Another might fire on a steady vowel. A real layer has dozens or hundreds of filters, all learned in training.

The **stride** is how far the filter moves each time. With stride 1, it visits every position, so the output is about as long as the input. With stride 2, it skips every other position, so the output is half as long. Stack two stride-2 layers and 100 frames a second become 25.

Here is that in plain Python. The "frames" are just one loudness number each, and the filter is set by hand to `[-1, 0, 1]`, which gives a big number where loudness rises.

```python
# Loudness of one voice note, one number per 10 ms frame (made up)
frames = [0.1, 0.1, 0.1, 0.8, 0.9, 0.9, 0.8, 0.2, 0.1, 0.7, 0.9, 0.8]

# A filter of 3 weights: big output where loudness jumps up
rise = [-1, 0, 1]

def conv1d(seq, filt, stride=1):
    k = len(filt)
    out = []
    for start in range(0, len(seq) - k + 1, stride):
        window = seq[start:start + k]
        out.append(round(sum(w * x for w, x in zip(filt, window)), 2))
    return out

print("frames in:", len(frames))
print("stride 1: ", conv1d(frames, rise, stride=1))
print("stride 2: ", conv1d(frames, rise, stride=2))
# frames in: 12
# stride 1:  [0.0, 0.7, 0.8, 0.1, -0.1, -0.7, -0.7, 0.5, 0.8, 0.1]
# stride 2:  [0.0, 0.8, -0.1, -0.7, 0.8]
```

With stride 1 there are 10 outputs, and the two big ones (0.8) mark the two places where loudness jumps. With stride 2 there are only 5 outputs, and both jumps still show up as 0.8.

Real filters work on all 80 numbers of a frame at once, and the network learns their weights itself.

## The usual stack: CNN first, then RNN

Put the two together and you get the shape Baidu's Deep Speech 2 made popular in 2015:

```mermaid
flowchart LR
    A["Audio"] --> B["Frames<br/>(100 a second)"]
    B --> C["CNN layers, stride 2<br/>local patterns,<br/>shorter sequence"]
    C --> D["Bidirectional<br/>LSTM or GRU layers<br/>context across the note"]
    D --> E["Scores for every<br/>character, per frame"]
    E --> F["CTC turns them<br/>into text"]
```

The CNN looks at a few neighbouring frames at a time, which is enough to spot a burst of air or a vowel, and it cuts the length. The RNN then has fewer steps to walk through, and it ties those local patterns together across the whole note.

## When a transformer beats both

A **transformer** drops the step-by-step reading. Its attention layers let every frame look at every other frame directly, and all frames are worked on at once, which suits a GPU. (Machine Learning Essentials covers how attention works in [Transformers and attention](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md).)

So it trains much faster on the same hardware, and can learn from far more audio in the same time. A word late in a recording can also use a clue from much earlier, without that clue having to survive hundreds of memory rewrites.

Attention has its own cost: every frame compares itself with every other, so doubling the frames makes that part four times the work. So transformers shorten the sequence first too: Whisper starts with a stride-2 convolution that halves its frames (see [Encoder-decoder speech models and Whisper](05-encoder-decoder-and-whisper.md)). The Conformer (2020) goes further and puts a convolution inside every transformer block, attention for long-range links and convolution for local sound patterns.

Big transformer speech models also come **pretrained** on huge amounts of audio, so you can fine-tune one on your own data instead of starting from nothing. An RNN trained from scratch on a few hundred hours is up against a model that has already heard hundreds of thousands. A fair test of RNN against transformer would train both the same way; many real comparisons, including ours, compare a scratch RNN with a pretrained transformer, which tests two approaches rather than two designs.

An RNN still has a place. Its cost per step stays the same however long the recording runs, and a one-way RNN can give out letters as audio comes in. That suits always-on listening on a small, cheap device.

So the friend's RNN would work for Agyeiwaa, but a pretrained transformer fine-tuned on a few hours of her farmers' notes will almost certainly make fewer mistakes for less work.

## In the course

Our third prosit asked us to build dictation for hospital doctors with African accents, using the AfriSpeech-200 dataset. A consultant in the brief had advised an RNN, and the first questions we answered in writing were what an RNN is, whether it's the best approach, and whether we'd recommend it.

The lectures gave RNNs and CNNs an overview: RNNs for sequences, CNNs as feature extractors that feed an RNN, a quick sketch of a sliding filter, and the idea of shortening the long input. A closer look at CNNs was offered, but the class voted to work on our projects instead. So CNNs stayed at the level of intuition, which is what the Quiz 3 guiding questions asked (questions 10 and 11).

Every group built the consultant's RNN and compared it with a transformer. All three used the same CNN-then-bidirectional-RNN shape and made different choices inside it.

- Group 1 used a bidirectional LSTM. Their code walks one 10-second clip through the model: 1,000 log-mel frames go into two stride-2 convolution layers and come out as 250, and they note that 40 ms per output frame is still short enough for one character. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- Group 2 used a single one-dimensional convolution with stride 2, so there's one step every 20 ms instead of every 10 ms, then three bidirectional LSTM layers. The whole model has 4.33 million parameters (learned weights). Their repo isn't linked here yet.
- Group 3 chose GRUs, following Deep Speech 2: two convolution layers that take 100 frames a second down to 25, then a 4-layer bidirectional GRU with 512 units in each direction (the size of the hidden state each way). Of the model's 20.0 million parameters, the convolution front end has 0.25 million and the GRU layers 19.7 million. [Group 3's repo](https://github.com/ASU-MICS-2028/nlp-group-3-prosit-3)

## Revision

**Key points**

- Speech is a sequence: frames only make sense in order and next to their neighbours, and the length varies. RNNs read frames one at a time and carry a memory forward.
- Plain RNNs forget over long sequences. LSTMs and GRUs add gates that keep memory; bidirectional versions also use the frames that come after, if you can wait for the whole recording.
- A CNN layer slides small learned filters along the frames to find local patterns. With stride 2 it halves the sequence, so the RNN has fewer, richer steps. The usual stack is CNN, then bidirectional RNN, then CTC.
- Transformers train faster and link distant frames directly, and pretrained ones beat RNNs trained from scratch. RNNs keep an edge for streaming on small devices.

**Definitions**

- **Recurrent neural network (RNN)**: a network that reads a sequence one step at a time, passing a hidden state from each step to the next.
- **Hidden state**: the vector an RNN carries forward that sums up what it has read so far.
- **LSTM and GRU**: RNN designs with learned gates that decide what to keep and what to overwrite, so they remember over longer sequences.
- **Bidirectional RNN**: two RNNs, one reading forwards and one backwards, whose outputs are joined at every step.
- **Filter (kernel)**: a short list of learned weights that a CNN layer slides along its input, giving a large output where its pattern appears.
- **Stride**: how many positions a filter moves each time. Stride 2 halves the length of the output.

**Practice questions**

1. A clip has 800 frames (8 seconds at one frame every 10 ms). It goes through two convolution layers, each with filter size 3, stride 2 and one zero of padding at each end. How many frames reach the RNN, and how much time does each one cover?

    ??? note "Answer"
        Each layer gives \((n + 2 - 3) // 2 + 1\) frames. The first layer turns 800 into 400, the second turns 400 into 200. 8 seconds over 200 frames is 40 ms per frame.

2. A bus company wants live captions on a screen while the driver speaks into a microphone. Would you use a bidirectional RNN? Why or why not?

    ??? note "Answer"
        No. The backward half of a bidirectional RNN can only start once the recording has ended, so no captions could appear until the driver stops talking. A one-way RNN (or a model built for streaming) can give out letters as the audio comes in, at the cost of a few more errors.

3. Why not just throw away every other frame, instead of using a stride-2 convolution?

    ??? note "Answer"
        Dropping frames loses what was in them. A stride-2 convolution still halves the length, but each output is a learned weighted sum of several neighbouring frames, so nothing is skipped, and each filter learns to pick out a local pattern such as a burst of sound or a steady vowel. The frames that come out are fewer but carry more useful information.

## Further reading

- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook; chapter 16, Automatic Speech Recognition, covers convolution layers, stride and subsampling, and CTC (features are in chapter 15)
- [Deep Speech 2](https://arxiv.org/abs/1512.02595) (Amodei and colleagues, 2015), the paper behind the CNN-then-bidirectional-RNN recipe
- [Conformer](https://arxiv.org/abs/2005.08100) (Gulati and colleagues, 2020), which mixes convolution and attention in each block
- [The Whisper paper](https://arxiv.org/abs/2212.04356) (Radford and colleagues, 2022); section 2.2 describes its convolution stem
- [AfriSpeech-200](https://huggingface.co/datasets/intronhealth/afrispeech-200), the accented English speech dataset our third prosit used (non-commercial licence)
