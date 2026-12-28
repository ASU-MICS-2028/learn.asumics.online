---
title: Encoder-decoder speech models and Whisper
course: natural-language-processing
topic: speech-recognition
order: 5
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 12.md (42:36 to 49:00; code-switching at 45:09 to 47:11)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 14.md (81:37 to 84:44; 91:58 to 93:28)
  - School/Natural Language Processing/Quiz 3 Quiding Questions.pdf (questions 12 to 15)
  - Radford et al. 2022, the Whisper paper on arXiv (sections 1, 2.1 to 2.3, Table 1, 4.5 and 6)
  - SLP3 chapter 16 (Automatic speech recognition)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 learnings/whisper-zero-shot-loops-on-hard-clips.md, eval/results/m3-whisper-small-zeroshot/run.md and scores.json
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr docs/model_card.md (Model details, Language token)
---

# Encoder-decoder speech models and Whisper

## What you'll learn

How an encoder-decoder turns sound into a sentence, and how attention lets the decoder look back at the sound. Then Whisper: its training data, its 30-second windows, its special tokens, why it writes punctuation, and how it fails. Last, when to pick CTC instead.

## Before you start

You should know what an encoder and a decoder are and how a decoder writes one token at a time ([Encoders, decoders and how they learn](../03-transformers-and-llms/01-encoders-and-decoders.md)), and what attention does ([Attention and transformers](../03-transformers-and-llms/02-attention-and-transformers.md)). It helps to have read how audio becomes a spectrogram ([From sound to numbers](02-from-sound-to-features.md)) and how CTC works ([CTC, and adding a language model](04-ctc-and-language-models.md)), since this lesson compares against it.

## Two sets of minutes

Mr Boadu is a clerk at the district assembly in Kibi. He has to write minutes of the assembly's public meetings, and he'd like a speech recogniser to do the first draft. He tries two on the same recording.

The first, a CTC model of the kind in the last lesson, gives him:

`good morning everyone the first item is the new borehole`

The second, Whisper, gives him:

`Good morning, everyone. The first item is the new borehole.`

Only the second could go into the minutes as it is. A week later, the hall's microphone starts to crackle and a generator runs outside. The CTC model writes half the words wrong. Whisper writes `the new borehole the new borehole the new borehole` and keeps going for most of a paragraph.

The tidy sentences and the runaway phrase come from the same design.

## Sound in, sentence out

Thirty seconds of speech is around 70 or 80 words, but the audio arrives as thousands of frames (short slices, one every 10 milliseconds). The input is long, the output is short, and you don't know in advance how long the output will be.

An **encoder-decoder** model handles this in two halves. The encoder reads all the audio frames and turns them into vectors (lists of numbers) that hold what was said. The decoder then writes the text one token at a time, looking at the encoder's vectors and at the text it has written so far. It stops when it writes a special end token.

```mermaid
flowchart LR
    A["Audio frames<br/>(thousands)"] --> E["Encoder"]
    E --> V["Vectors for<br/>the whole clip"]
    V --> D["Decoder"]
    T["Text so far"] --> D
    D --> N["Next token"]
    N -->|"add it and go again"| T
    N -->|"end token"| S["Stop"]
```

Nothing ties output step 5 to audio frame 500, so the decoder writes as many tokens as it needs.

## The squeeze, and how attention fixes it

The first encoder-decoders, built for translation, squeezed the whole input into one vector, and details faded; **attention** fixes this by letting the decoder weight every input position at each step ([Attention and transformers](../03-transformers-and-llms/02-attention-and-transformers.md)). For speech, when the decoder is about to write "borehole", most of the weight lands on the audio positions where that word was spoken. This kind, where the decoder looks at the encoder, is called **cross-attention**.

Whisper builds both halves from transformer blocks: self-attention over the audio in the encoder, and in the decoder a causal mask on its own text (no peeking ahead) plus cross-attention to the audio.

## Whisper: lots of imperfect transcripts

Whisper is an encoder-decoder transformer from OpenAI, described by Radford and colleagues in 2022. They kept the model design standard on purpose, so that any gains would come from the data.

They collected **680,000 hours** of audio paired with transcripts found on the internet. Of that, 117,000 hours cover 96 languages other than English, and 125,000 hours are speech in another language paired with English text, for translation.

Most were never checked by hand, and many are a bit wrong or out of line with the audio. Training on lots of labels that are only roughly right is called **weak supervision**. Whisper did well on many test sets it was never tuned for (**zero-shot**, meaning used as it is, with no extra training). The authors still dropped the worst: machine-made transcripts (more below), pairs where the spoken language didn't match the text (unless the text was English: those became translation examples), and near-duplicates.

## What happens to 30 seconds of audio

Whisper always reads audio in **30-second windows**. A shorter clip is padded with silence; a longer one is cut into windows transcribed one after another. Each window goes through these steps:

1. The audio is resampled to 16,000 samples a second.
2. It becomes a **log-mel spectrogram**: 80 numbers per frame (128 in the newest large model), each saying how loud one band of pitches is (on a log scale, closer to how ears hear), with a 25-millisecond frame every 10 milliseconds.
3. Two small convolution layers (sliding filters, as in [RNNs and CNNs for speech](03-rnns-and-cnns-for-speech.md)) run over the frames. The second moves two frames at a time, halving the length.
4. Position numbers are added, and the transformer encoder runs.

Here are the sizes, plus a check we'll use later:

```python
import zlib

# How big is one 30-second window by the time the encoder sees it?
seconds = 30
samples = seconds * 16_000          # 16,000 samples a second
frames = seconds * 1000 // 10       # one frame every 10 ms
positions = frames // 2             # the second convolution has stride 2
print("samples:", samples, "frames:", frames, "positions:", positions)

def compression_ratio(text):
    raw = text.encode("utf-8")
    return round(len(raw) / len(zlib.compress(raw)), 2)

normal = "Good morning, everyone. The first item is the new borehole."
looped = "the new borehole " * 15

for text in [normal, looped]:
    ratio = compression_ratio(text)
    print(ratio, "loop?", ratio > 2.4)

# samples: 480000 frames: 3000 positions: 1500
# 0.89 loop? False
# 9.11 loop? True
```

So 480,000 raw numbers become 3,000 frames of 80, then 1,500 positions that the decoder can attend to.

## Special tokens: telling the decoder what job to do

One Whisper model can transcribe, translate into English, name the language and mark when each phrase starts. It learns which job you want from **special tokens** at the start of the decoder's text. For Mr Boadu's meeting it looks roughly like this:

```text
<|startoftranscript|> <|en|> <|transcribe|> <|notimestamps|> Good morning, everyone. ... <|endoftranscript|>
```

- `<|startoftranscript|>` says "begin".
- A language token, one of 99. Leave it out and the model predicts it, which is how Whisper detects the language. A window with no speech gets `<|nospeech|>` instead.
- `<|transcribe|>` (write it in the language spoken) or `<|translate|>` (write it in English).
- `<|notimestamps|>`, or else the model writes time tokens around each phrase, in steps of 20 milliseconds.
- The words, as **byte-pair encoding** (BPE) tokens: pieces of words, from GPT-2's tokeniser refitted for many languages.
- `<|endoftranscript|>` (called `<|endoftext|>` in the code) says "stop".

So the job is just more text for the decoder to carry on from, set in code with arguments such as `language="en"` and `task="transcribe"`.

## Five sizes

The paper trained five sizes, with the same number of blocks and width in the encoder and decoder:

| Size | Layers | Width | Heads | Weights |
|---|---|---|---|---|
| Tiny | 4 | 384 | 6 | 39M |
| Base | 6 | 512 | 8 | 74M |
| Small | 12 | 768 | 12 | 244M |
| Medium | 24 | 1024 | 16 | 769M |
| Large | 32 | 1280 | 20 | 1550M |

(M means million.) Bigger is more accurate and slower. Small is a common choice because it runs on a laptop or on a free cloud GPU (the graphics chip that does the sums for neural networks).

## Why the text comes out with commas and capitals

A typical CTC model writes from a small set of letters, for example a to z, a space, an apostrophe and the blank. Its training transcripts were usually cleaned first (lowercased, punctuation stripped), so to get "Good morning, everyone." you need a second step that adds punctuation and capitals.

Whisper skips that step. Its authors trained it to predict the raw text of each transcript "without any significant standardization", so the commas, capitals and digits that people typed are part of what it learned to write.

Older recognisers often write all lowercase or all capitals and never use commas, which people rarely do; that's how the authors spotted machine-made transcripts and dropped them.

If a doctor dictates "patient stable full stop", Whisper may write the words "full stop" or a ".", and the reference may have the other. Scoring counts that as an error, though a person would call them the same.

## When it goes wrong: loops and made-up text

The decoder is a language model that listens. That's why it writes well, and it's also how it fails: when the audio gives little to go on, it can lean on its own text more than on the sound. The paper names three failures:

- Repetition loops: the decoder writes a phrase, which makes the same phrase likely again, and it never reaches the end token. Mr Boadu's "the new borehole" is one. Greedy decoding (always taking the most likely token) loops more often.
- Skipped words: it sometimes leaves out the first or last few words of a window.
- Hallucination: fluent text that isn't in the audio at all, which the paper calls "complete hallucination where the model will output a transcript entirely unrelated to the actual audio".

A CTC model rarely fails this way. It makes one guess per frame, so its output can't outgrow the audio, and it has no memory of its own words to get stuck on. When lost, it writes garbled letters you can spot.

Now the second half of the code. A looping transcript repeats itself, so it compresses very well. Whisper's own decoding uses this: if the text compresses by more than 2.4 times (or the model was unsure of its words), it decodes the window again with a little randomness. Our looped line compressed 9.11 times; the normal one not at all (0.89, as a short string can grow when compressed). Hugging Face's version measures it on token numbers instead of letters, so its usual setting is 1.35, a different scale. The settings behind the retry are in [Decoding](../03-transformers-and-llms/04-decoding.md).

## CTC or encoder-decoder?

When a student asked after the CTC lecture whether CTC was a poor choice, the answer was that it's still very useful and depends on the job. Here's how they compare:

| | CTC | Encoder-decoder (Whisper) |
|---|---|---|
| How it writes | one guess per frame, all at once, then collapse | one token at a time, each depending on the last |
| Speed | fast; every frame in parallel | slower; one decoder step per token |
| Accuracy | usually lower on its own | usually higher; pretraining on unlabelled audio narrows the gap |
| Word timings | built in, though a little rough, as each output is tied to a frame | needs extra time tokens |
| Language model | none built in; add an n-gram | the decoder is one |
| Punctuation and capitals | usually needs a second step | written directly |
| Typical failure | misspelt or garbled words | loops, skipped words, fluent made-up text |
| Text while someone speaks | possible, if the encoder only looks backwards | awkward; it wants a whole window |

The language model row matters. CTC's guess for one frame doesn't depend on its other guesses, which is why adding an n-gram helps so much ([CTC, and adding a language model](04-ctc-and-language-models.md)). The decoder already predicts each token from the ones before, so it carries a language model inside.

For Mr Boadu, a fair plan is Whisper for the minutes, where its punctuated text saves him hours, and a loop check on any meeting with a bad microphone before the draft goes out.

## In the course

Two lectures covered this briefly. The first speech lecture gave the intuition (an encoder squeezes the input into a hidden space, a decoder generates from it) and called code-switching, moving between English and a local language mid-sentence, an open problem that even Whisper struggles with unless its data has it. A later lecture, right after CTC, walked through the speech version, with the decoder predicting one letter at a time until end-of-sentence. Attention and Whisper's details weren't lectured; we met them through Quiz 3 and the third prosit (dictation for hospital doctors with African accents).

- Group 1 ran Whisper-small zero-shot with greedy decoding on their 1,000-clip test set. The score of 0.480 (the one temperature fallback later cut, see [Decoding](../03-transformers-and-llms/04-decoding.md)) had a lopsided cause: on 49 of the 1,000 clips (flagged by a WER-above-1 check, which also catches a few clips that are just wrong) Whisper fell into a loop; one clip whose reference was 12 words long came out as about 290 words. Those 49 clips had a word error rate of 6.06 between them. Leaving them out gave 0.326, a number they used only to diagnose the problem, never as their result. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- In their code-switching project (speech that mixes English with Twi, Ewe or Ga), Group 3's model card notes that Whisper has no language token for Twi, Ewe or Ga, so every clip uses the "english" token, and fine-tuning teaches the model the local words. [Group 3's repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)

How the groups fine-tuned Whisper is in [Fine-tuning Whisper for African accents](../08-low-resource-speech/02-fine-tuning-whisper.md).

## Revision

**Key points**

- An encoder-decoder reads the audio into vectors, then a decoder writes the text one token at a time until an end token, so input and output lengths don't have to match.
- Attention lets the decoder weight every audio position at each step, instead of squeezing the clip into one vector.
- Whisper is a transformer encoder-decoder trained on 680,000 hours of weakly supervised web audio. It reads 30-second log-mel windows, and special tokens set the language and the job.
- It writes punctuation and capitals because it learned from raw human transcripts.
- Its decoder acts as a language model, so it can loop or write text nobody said. CTC is faster and fails visibly, and can stream if its encoder only looks backwards, but needs extra steps for punctuation and a language model.

**Definitions**

- **Encoder-decoder model**: a model whose encoder turns the input into vectors and whose decoder writes the output one token at a time while looking at them.
- **Cross-attention**: attention where the decoder weights the encoder's vectors to decide which part of the input to use.
- **Weak supervision**: training on many labels that are only roughly right, instead of a few checked by hand.
- **Hallucination (in speech recognition)**: fluent output text that isn't in the audio.
- **Repetition loop**: the decoder writing the same phrase again and again instead of reaching the end token.

**Practice questions**

1. A 12-second voice note goes into Whisper. How many samples does it have at 16,000 a second, and how many encoder positions will Whisper produce?

    ??? note "Answer"
        It has \(12 \times 16{,}000 = 192{,}000\) samples. Whisper pads every clip to 30 seconds, so the encoder still sees 480,000 samples, 3,000 frames and 1,500 positions.

2. A pharmacy in Kibi wants live captions as the pharmacist speaks, and a clinic wants punctuated notes from recorded consultations. Which suits each, CTC or Whisper?

    ??? note "Answer"
        Live captions suit CTC: it guesses every frame in parallel, and it can write letters as frames arrive, as long as its encoder doesn't need the whole clip. Whisper wants a whole window. Recorded notes suit Whisper, which writes punctuation and capitals directly, though someone should still check for loops and made-up sentences.

3. A friend says: "Whisper wrote 'the new borehole' 40 times on a noisy recording, so it can't hear properly." What's a better explanation, and what would you try?

    ??? note "Answer"
        The loop comes from the decoder, which predicts each token from the text it has written. When the audio gives little to go on, a repeated phrase makes itself likely again. Try settings that break loops (beam search, or Whisper's retry when the text compresses too well), and flag any output far longer than the clip could hold.

## Further reading

- [The Whisper paper](https://arxiv.org/abs/2212.04356) (Radford and colleagues, 2022): sections 2.2 and 2.3 cover the model and the special tokens, section 6 the failure modes
- [Whisper's code and model card](https://github.com/openai/whisper), OpenAI's open-source release, with the list of languages
- [Speech and Language Processing, chapter 16](https://web.stanford.edu/~jurafsky/slp3/16.pdf), Jurafsky and Martin's free textbook draft, on encoder-decoder and CTC speech recognition
- [Hugging Face audio course, unit 5](https://huggingface.co/learn/audio-course/chapter5/introduction), on choosing and running speech recognition models, including Whisper
