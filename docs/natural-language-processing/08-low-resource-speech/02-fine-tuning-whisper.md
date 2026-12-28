---
title: Fine-tuning Whisper for African accents, and comparing fairly
course: natural-language-processing
topic: low-resource-speech
order: 2
video: {type: mixed, youtube: null}
sources:
  - School/Natural Language Processing/Grad NLP Prosit 3.docx (1).pdf (what the prosit asked)
  - School/Natural Language Processing/prosit-3-readings (Liu, Yang and Qu 2024; Sharma, Pandya and Shukla 2025; Ghimire, Poudyal and Bal 2024)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 15.md (plans, GPU time)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 16.md (30:26 to 31:37 and 77:04, feedback)
  - arxiv.org/abs/2310.00274 (AfriSpeech-200, section 4.1 and 5.8) and the dataset card (CC BY-NC-SA 4.0)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 (learnings/lora-vs-full-fine-tuning.md)
  - nlp-group-2-prosit-3 (evidence/dev-train-duplicates.txt; docs/decisions.md ADR-5)
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr (README.md Results; docs/model_card.md)
---

# Fine-tuning Whisper for African accents, and comparing fairly

## What you'll learn

Why you would fine-tune Whisper for accented clinical speech, what data to use, how full fine-tuning and LoRA differ, why speakers must stay apart between training and test, how to compare models fairly (with a bootstrap you can run), and how to check what the model forgot.

## Before you start

You should know what word error rate (WER) is ([what speech recognition is](../07-speech-recognition/01-what-speech-recognition-is.md)) and how Whisper turns audio into text ([encoder-decoder speech models and Whisper](../07-speech-recognition/05-encoder-decoder-and-whisper.md)). LoRA is explained in [fine-tuning cheaply with LoRA](../04-adapting-llms/03-lora.md), and forgetting in [adapting a model to one field](../04-adapting-llms/04-domain-adaptation.md). Machine Learning Essentials covers [the bootstrap](../../machine-learning-essentials/01-foundations/03-sampling-and-uncertainty.md) and [data leakage](../../machine-learning-essentials/02-preparing-data/02-data-leakage.md).

## A model that only knew five doctors

Dr Ekow Arthur runs the outpatient clinic at a district hospital in Saltpond. He tries free Whisper for dictating notes. It writes "metformin" as "met for men", drops half his drug doses, and stumbles on a colleague's Nigerian accent.

The hospital's IT officer records the five doctors reading 600 old (anonymised) notes aloud, fine-tunes Whisper on 500 of the clips, and tests on the other 100. WER falls from 0.31 to 0.07.

Three months later two house officers join with new accents, and for them the tuned model is barely better than the free one.

The test clips came from the same five voices the model trained on, so 0.07 measured how well it had learnt those five people. How do you get the gain from fine-tuning, and then measure it honestly?

## How we learnt this

There was no lecture on fine-tuning speech models. It came through the third prosit, which asked whether a consultant's advice for hospital dictation was right, what we'd recommend, and to build it. The course set three papers on fine-tuning Whisper (listed at the end). We planned runs around scarce GPU time and presented. Two feedback points appear below.

## Why fine-tune at all

Whisper learnt from 680,000 hours of web audio, but very little of it is a Ghanaian doctor saying "amlodipine 10 mg once daily". So three things go wrong zero-shot (Whisper as downloaded):

- Accents. Sounds unlike the accents it heard most map to the wrong words.
- Medical words. Rare drug names come out as common words that sound alike.
- Style. Your hospital writes "mg", not "milligrams", and has its own short forms.

**Fine-tuning** means you keep training Whisper on pairs of audio and correct transcript from your own setting. The decoder predicts each token of the transcript, you compare with the right one, and nudge the weights. It starts from everything it knows and shifts towards your accents, words and style, so you need far less data than training from scratch.

## The data: AfriSpeech-200

For accented clinical English, the main open dataset is [AfriSpeech-200](https://huggingface.co/datasets/intronhealth/afrispeech-200), described in [Olatunji and colleagues' paper](https://arxiv.org/abs/2310.00274). It has about 200 hours of English read aloud: 67,577 clips from 2,463 speakers, covering 120 African accents from 13 countries, in clinical and general text.

Two design choices matter here. Each speaker appears in only one of train, dev (clips held back to choose settings) and test. And the test set includes accents that aren't in training at all, so you can see how a model does on accents it never heard.

The licence is CC BY-NC-SA 4.0: credit it, no commercial use, and anything you share that's built from it carries the same licence. This lesson doesn't quote its clips or transcripts; the dataset page has them.

## Full fine-tuning or LoRA

In **full fine-tuning**, every weight in Whisper can change. Whisper-small has about 242 million. Training them all needs a lot of GPU memory, and you save a whole new model, close to 1 GB.

With **LoRA** (low-rank adaptation), the original weights stay frozen and you train two small matrices beside some of them, usually the query and value projections (the weight matrices that attention uses to build what each position looks for and what it passes on). The [LoRA lesson](../04-adapting-llms/03-lora.md) shows the saving. Rank 32 with alpha 64 is a common choice for Whisper; Liu and colleagues used exactly that.

| | Full fine-tuning | LoRA |
|---|---|---|
| Weights that change | All of them | A small share, under 2% at rank 32 on query and value |
| What you save | A whole new model | A small adapter file |
| Usual learning rate | Small, around \(10^{-5}\) | Larger, around \(10^{-4}\) to \(10^{-3}\) |
| Many hospitals or accents | One full copy each | One base model, one small adapter each |
| Forgetting | More risk | Less, and the adapter can be switched off |

Which is more accurate depends on the data, and our groups got both answers (see "In the course"). With a few hours of audio, full fine-tuning can overfit: training loss keeps falling while dev WER stalls or rises. One piece of presentation feedback, given about an RNN, applies here too: a bigger model doesn't fix overfitting; more varied data, such as augmented copies, usually does. In speech that often means SpecAugment, which hides random bands of time and frequency in the spectrogram during training so the model can't memorise exact clips.

## Keep speakers apart

The IT officer in Saltpond split his 600 clips at random, so each doctor's voice was in both piles. A model trained on someone's voice does better on that person's new sentences than on a stranger's. With the same speakers in train and test, WER comes out too low in exactly the way that fools you: the model looks ready for new staff when it isn't.

So split by speaker, not by clip:

```mermaid
flowchart LR
    A["All clips, each tagged<br/>with a speaker"] --> B["Group clips by speaker"]
    B --> C["Put each speaker in<br/>one pile only"]
    C --> D["Train"]
    C --> E["Dev"]
    C --> F["Test"]
    F --> G["Also hold back whole<br/>accents for a separate test"]
```

Other things leak too:

- The same sentence read by several people. If a sentence is in training, the model can partly remember it, even in a new voice.
- The same recording twice. Repackaged copies of a dataset can put one clip in two splits with a different speaker ID or accent label, so checking speaker IDs alone won't catch it. Check by clip ID, file path, transcript and length, or hash the audio.
- Choosing settings on the test set. Pick the learning rate, steps and checkpoint on dev, and touch test once, at the end.

## Comparing two models fairly

A fair comparison keeps everything the same except the thing being compared.

### Same clips, same scoring

Score every model on the same test clips with the same **text normaliser**: the rules that clean the reference and the output before counting errors. Small differences here move WER a lot. Take a reference "Take ciprofloxacin 500 mg twice daily." and an output "take ciprofloxacin five hundred mg twice daily":

- Scored raw, "Take"/"take", "500"/"five", the extra "hundred" and "daily."/"daily" are 4 errors in 6 words: WER 0.67.
- With lower case and punctuation removed, only "500" against "five hundred" is left: 2 errors, WER 0.33.
- With a normaliser that also turns spelled-out numbers into digits, as Whisper's English normaliser does, it's 0 errors.

Score two models different ways and you're comparing normalisers. Put the rule in one function and run every model through it. Fix the decoding settings too (beam size, language, temperature).

### Break it down by accent

One overall WER hides who the model fails. Report WER for each accent, and for clinical against general speech, with the number of clips beside each. An accent with 8 clips jumps about from run to run, so flag small groups instead of ranking them. Give the accents the model never trained on their own row: it's the closest you'll get to "how will it do on the next doctor we hire?"

### Say how sure you are

A test set is a sample of speakers, so a gap of 0.01 may be noise. The bootstrap shows how much: draw a new test set from yours, with replacement, many times, and watch the result move.

Resample whole speakers, not single clips. One person's clips are alike, so treating them as separate draws makes the interval too narrow (the cluster bootstrap, with speakers as clusters). Score both models on the same resampled speakers each time, a **paired bootstrap**, so speakers who are hard for both cancel out.

```python
import random

# Made-up test set: (speaker, words in reference, errors before, errors after fine-tuning)
clips = [
    ("s1", 12, 4, 1), ("s1", 9, 3, 1), ("s1", 15, 5, 2),
    ("s2", 10, 2, 2), ("s2", 14, 3, 2), ("s2", 8, 1, 1),
    ("s3", 11, 6, 2), ("s3", 13, 7, 3), ("s3", 9, 5, 1),
    ("s4", 16, 3, 3), ("s4", 12, 2, 2), ("s4", 10, 2, 1),
    ("s5", 9, 4, 4), ("s5", 11, 5, 4), ("s5", 14, 6, 5),
    ("s6", 13, 5, 1), ("s6", 10, 4, 1), ("s6", 12, 4, 2),
    ("s7", 8, 2, 2), ("s7", 15, 3, 4), ("s7", 11, 2, 3),
    ("s8", 12, 6, 2), ("s8", 9, 4, 1), ("s8", 14, 7, 3),
]

def wer(rows, col):
    # Add up errors and words over all clips, then divide (not an average of clip WERs)
    return sum(r[col] for r in rows) / sum(r[1] for r in rows)

def gain(rows):
    return wer(rows, 2) - wer(rows, 3)   # positive means fine-tuning helped

def interval(values):
    values = sorted(values)
    return round(values[int(0.025 * len(values))], 3), round(values[int(0.975 * len(values))], 3)

rng = random.Random(7)
by_speaker = {}
for r in clips:
    by_speaker.setdefault(r[0], []).append(r)
speakers = list(by_speaker)

clip_gains, speaker_gains = [], []
for _ in range(5000):
    # Wrong unit: draw single clips, as if each came from a different person
    clip_gains.append(gain([rng.choice(clips) for _ in clips]))
    # Right unit: draw whole speakers, keeping each speaker's clips together
    sample = [r for s in (rng.choice(speakers) for _ in speakers) for r in by_speaker[s]]
    speaker_gains.append(gain(sample))

print("WER before:", round(wer(clips, 2), 3), " after:", round(wer(clips, 3), 3))
print("gain:", round(gain(clips), 3))
print("95% interval, resampling clips:   ", interval(clip_gains))
print("95% interval, resampling speakers:", interval(speaker_gains))
print("share of speaker rounds with no gain:", sum(g <= 0 for g in speaker_gains) / 5000)

# WER before: 0.343  after: 0.191
# gain: 0.152
# 95% interval, resampling clips:    (0.089, 0.214)
# 95% interval, resampling speakers: (0.05, 0.254)
# share of speaker rounds with no gain: 0.001
```

With 8 speakers the honest interval for the 0.152 gain runs from 0.05 to 0.254, much wider than the clip-level one. Speaker s5 barely improved and s7 got worse. Train with more than one seed (the starting number for the random choices in training) if you can: one run can't tell you how much of a small gap is luck.

### Compare like with like

The second piece of feedback was about what a comparison can claim. Groups compared a recurrent network trained from scratch ([RNNs for speech](../07-speech-recognition/03-rnns-and-cnns-for-speech.md)) with a pretrained Whisper, and Whisper came out ahead. That shows fine-tuning a pretrained model beats training from scratch. It doesn't show transformers beat recurrent networks: only one had been pretrained.

## What fine-tuning makes Whisper forget

Out of the box, Whisper transcribes nearly 100 languages, translates into English, adds timestamps and writes punctuation. Fine-tuning on one narrow task pulls the shared weights towards it, and the rest can fade. This is **catastrophic forgetting**, covered for text models in the [domain adaptation lesson](../04-adapting-llms/04-domain-adaptation.md). Train only on lower-case transcripts with no punctuation, and the model stops writing punctuation. Train only on English, and it can get worse at French.

Liu and colleagues compared five ways to fine-tune Whisper Large-v2 on seven low-resource languages from the FLEURS dataset. All five helped. Adding small modules (bottleneck adapters or LoRA) and training only those leaves the original weights untouched, which they argue avoids forgetting. Accuracy came out slightly below plain fine-tuning. They didn't test forgetting directly.

To catch it, keep a second test set that isn't your target: general English speech, and clips in any other language your users need. Score it before and after. If it gets much worse, lower the learning rate, train fewer steps, mix general audio into training (replay), or use LoRA and switch the adapter off when you need the original.

## In the course

In Prosit 3, a hospital network wanted doctors with African accents to dictate notes, and a consultant had suggested a recurrent network trained on AfriSpeech-200. All three groups tested that advice and recommended fine-tuning a pretrained model instead, with Whisper as the first choice.

- Group 1 trained Whisper-small both ways on the same data for 4,000 steps and scored both on the same 1,000 test clips with the same scorer. Full fine-tuning reached WER 0.156 and LoRA at rank 32 reached 0.174, training 1.46% of the weights. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- Group 2 checked the public copy of AfriSpeech they used and found 73 dev clips that were also in train: the same recordings, but none shared a speaker ID. Their repo isn't linked here yet.
- Group 3's code-switching project (clinic speech mixing English with Twi, Ewe and Ga) also tried both on Whisper-small. On 500 English–Twi test clips, LoRA scored 13.3% WER (95% interval 11.7 to 15.0) and full fine-tuning 15.4% (13.1 to 18.3). LoRA had fewer errors in 999 of 1,000 resamples of the same clips (they resampled clips, not speakers, so the real uncertainty is wider). [Group 3's repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)

## Revision

**Key points**

- Fine-tuning on matched audio and transcripts fixes much of zero-shot Whisper's trouble with accents, drug names and house style.
- AfriSpeech-200 keeps each speaker in one split and holds some accents out of training. Its licence is non-commercial and share-alike.
- Full fine-tuning changes every weight; LoRA trains small add-on matrices. Neither wins every time.
- Split by speaker, and check for repeated sentences and duplicate recordings across splits.
- Fair comparison: same test clips, normaliser and decoding settings; WER by accent with clip counts; a paired bootstrap over speakers.
- Fine-tuning can make Whisper forget. Score a general test set before and after.

**Definitions**

- **Fine-tuning**: continuing to train a pretrained model on labelled examples from your own setting.
- **LoRA**: freezing the model and training small low-rank matrices beside some of its layers.
- **Speaker split**: dividing data so each speaker appears in only one of train, dev and test.
- **Text normaliser**: rules applied to both reference and output before counting errors, such as lower case, no punctuation, numbers as digits.
- **Paired bootstrap**: resampling the test set many times and scoring both models on each resample, to see how much the gap between them moves.
- **Catastrophic forgetting**: a model losing skills it had before training on something new.

**Practice questions**

1. A team reports that their fine-tuned Whisper gets WER 0.09 against 0.21 for another team's. You learn the first team removed punctuation and lower-cased before scoring, and the second didn't. What can you conclude, and what would you ask for?

    ??? note "Answer"
        Nothing yet. Much of the gap may be scoring, since capitals and punctuation count as errors when scored raw. Ask for both outputs on the same test clips, scored with one normaliser and the same decoding settings, with a bootstrap interval on the gap.

2. The Saltpond IT officer re-splits his data properly: four doctors for training, one for testing. WER on the test doctor is 0.18. Why should he still be careful about that number?

    ??? note "Answer"
        It comes from one speaker, so it says little about the next person, and a bootstrap over one speaker can't show any spread. He needs more test speakers with different accents, including some not in training, and WER per accent with clip counts.

3. A hospital wants a model for English dictation but also needs Whisper's French transcription for a separate project. Full fine-tuning or LoRA, and why?

    ??? note "Answer"
        LoRA. The base weights stay frozen, so switching the adapter off gives back the original Whisper with its French. Full fine-tuning changes every weight and could make the model forget French. Either way, test French clips before and after.

## Further reading

- [AfriSpeech-200: Pan-African accented speech dataset for clinical and general domain ASR](https://arxiv.org/abs/2310.00274), Olatunji and colleagues, and the [dataset page](https://huggingface.co/datasets/intronhealth/afrispeech-200) (CC BY-NC-SA 4.0)
- [Exploration of Whisper fine-tuning strategies for low-resource ASR](https://doi.org/10.1186/s13636-024-00349-3), Liu, Yang and Qu, open access
- [Fine-tuning Whisper Tiny for Swahili ASR](https://aclanthology.org/2025.africanlp-1.11/), Sharma, Pandya and Shukla
- [Improving on the limitations of the ASR model in low-resourced environments using parameter-efficient fine-tuning](https://aclanthology.org/2024.icon-1.47/), Ghimire, Poudyal and Bal, on LoRA for Nepali
- [The Whisper paper](https://arxiv.org/abs/2212.04356), Radford and colleagues
- [Fine-tune Whisper for multilingual ASR with Transformers](https://huggingface.co/blog/fine-tune-whisper), Hugging Face's step-by-step guide
