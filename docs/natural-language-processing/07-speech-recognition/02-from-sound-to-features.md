---
title: "From sound to numbers: samples, frames and spectrograms"
course: natural-language-processing
topic: speech-recognition
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 14.md (13:08 to 35:12)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 12.md (14:08 to 17:14; "16 Hz" means 16 kHz, ruling 12)
  - School/Natural Language Processing/Quiz 3 Quiding Questions.pdf (questions 5 to 7)
  - SLP3 chapter 15 (Phonetics and Speech Feature Extraction), sections 15.5 and 15.6
  - Radford et al. 2022, the Whisper paper, section 2.2
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 models/rnn_ctc/data.py (lines 136 to 137)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-3 src/models/rnn_ctc.py (lines 26 to 29, 53 to 63)
  - github.com/ASU-MICS-2028/nlp-group-3-prosit-3 src/ayamra_asr/data/features.py (line 18)
---

# From sound to numbers: samples, frames and spectrograms

## What you'll learn

A speech model never hears anything. It gets a long list of numbers. You'll see how a recording becomes that list, why we cut it into short overlapping slices, and how each slice becomes 80 numbers that say which pitches are loud. (How many times a second a wave repeats is its frequency, which we hear as pitch.) By the end you'll know how many numbers a model reads for each second of speech, and why.

## Before you start

Read [What speech recognition is, why it is hard, and word error rate](01-what-speech-recognition-is.md) first. It also helps to know what a recurrent network is, from Machine Learning Essentials' [Recurrent neural networks](../../machine-learning-essentials/07-beyond-cnns/01-recurrent-neural-networks.md). You only need multiplying and dividing, plus a rough idea that a logarithm turns multiplying into adding.

## A voice note with no sound in it

Dr Tetteh works at a polyclinic in Dodowa. Between patients she holds up her phone and says "Patient has had a fever for three days." The note lasts four seconds, and a dictation app sends it to a speech model.

The model didn't receive a voice. It got 64,000 numbers in a row, each between about −1 and 1. Somewhere in there is the word "fever". This lesson follows those numbers to the grid of features most speech models read.

## Sound is pressure over time

When Dr Tetteh speaks, her voice pushes the air in tiny waves. The pressure near the phone rises a little above normal, falls a little below, and rises again, hundreds of times a second. The microphone turns that into an electrical signal with the same shape. That shape, pressure against time, is the **waveform**. A computer can't store a smooth curve, so it measures it at fixed moments, again and again.

## Sampling and the Nyquist limit

Each measurement is a **sample**. The number of samples per second is the **sampling rate**, in hertz (Hz): 1 kHz means a thousand times a second. Most speech models use 16 kHz, so Dr Tetteh's note is

$$4 \times 16{,}000 = 64{,}000 \text{ samples}$$

The figure comes from a simple rule. To catch a wave you need at least two samples in each cycle, one near the top and one near the bottom. So the highest pitch a recording can hold is half its sampling rate, the **Nyquist limit**:

$$f_{\max} = \frac{\text{sampling rate}}{2}$$

At 16 kHz that's 8,000 Hz, which covers most of what tells one speech sound from another. A phone line only carries sound below about 4,000 Hz, so phone calls are often sampled at 8 kHz. SLP3 (Speech and Language Processing, the free textbook this course follows) gives both figures.

A pitch above the limit doesn't vanish. It shows up as a fake, lower pitch, called **aliasing**. In the code below, a 5,000 Hz tone recorded at 8 kHz comes out as 3,000 Hz.

Mixing rates is a trap, so you **resample** (convert) every clip to one rate first. If some of your data came over a phone line, SLP3 says to bring everything down to 8 kHz, because you can't put back what the line cut off.

## Bit depth, briefly

Each sample is stored as a whole number, and the **bit depth** says how many values are allowed: microphone audio is often 16-bit, whole numbers from −32,768 to 32,767. Libraries divide by 32,768, which is why samples in Python sit between −1 and 1.

## Why not feed in the raw samples?

The simple idea is to hand the model all 64,000 samples. For a plain recurrent network (one that reads a sequence one step at a time, carrying a memory forward) that goes badly. It's too long: 64,000 steps for one short sentence. One sample means almost nothing on its own, since speech sounds differ by which pitches are loud, and pitch only shows across many samples. And the raw numbers change for reasons that have nothing to do with the words: move the phone closer and every sample roughly doubles.

So we turn samples into **features**, a smaller set of numbers that keeps what tells words apart and drops what doesn't.

```mermaid
flowchart LR
    A["Waveform<br/>16,000 samples a second"] --> B["Frames<br/>25 ms each, every 10 ms"]
    B --> C["Fourier transform<br/>energy at each pitch"]
    C --> D["Mel bands<br/>80 per frame"]
    D --> E["Log<br/>80 numbers per frame"]
    E --> F["Model"]
```

## Framing: 25 ms slices, every 10 ms

A **frame** is a short slice of the recording, usually 25 milliseconds (ms). At 16 kHz that's

$$0.025 \times 16{,}000 = 400 \text{ samples}$$

It's short because speech keeps changing. The "f" in "fever" lasts maybe a tenth of a second before the mouth moves on. Inside about 25 ms the sound is roughly steady, so "which pitches are loud right now?" has a clear answer. Much shorter fails the other way: a voice pitched at 100 Hz repeats every 10 ms, so 2 ms wouldn't hold even one cycle. A 25 ms frame holds two and a half.

The next frame starts 10 ms (160 samples) later, a step called the **hop** or **stride**, so neighbouring frames overlap by 15 ms. Before measuring pitches, each frame is multiplied by a curve (usually the **Hamming window**) that fades it to nearly zero at both ends, because sharp edges create false pitches. The overlap makes sure every moment lands near the middle of some frame. The 10 ms hop gives 100 frames a second, fine enough to catch the short "t" in "patient".

For Dr Tetteh's note, the number of 400-sample frames with a 160-sample hop is

$$1 + \left\lfloor \frac{64{,}000 - 400}{160} \right\rfloor = 1 + 397 = 398 \text{ frames}$$

(The brackets mean "round down".) Libraries often pad the ends so the first frame is centred on the first sample, which adds a few frames (three here).

## The Fourier transform: which pitches are in this frame?

Each frame is still 400 numbers in time order. We want to know which pitches are loud in it.

The **Fourier transform** does that. Its idea is simple: any wave, however messy, can be built by adding up plain, smooth tones of different pitches, each at its own strength. The Fourier transform works backwards. Give it the messy wave and it tells you how strong each plain tone is.

The fast version on a computer is the **FFT** (fast Fourier transform). For a 400-sample frame at 16 kHz it gives the strength at 201 pitches, 40 Hz apart (\(16{,}000 / 400 = 40\)), from 0 Hz up to the 8,000 Hz limit. That list is the frame's **spectrum**. You don't need the formula; SLP3 chapter 15 has it.

## The spectrogram

Put the spectra of all frames side by side in time order and you get a **spectrogram**: time left to right, pitch bottom to top, brightness for energy. In "fever", the "f" is a faint hiss spread high up, the "e" shows as bright horizontal bands lower down, and the pause after the word is dark.

Dr Tetteh's spectrogram is 398 frames by 201 pitches, nearly 80,000 numbers: more than the samples we started with. Two more steps make it smaller and closer to how people hear.

## The mel scale

Ears tell low pitches apart much better than high ones. 100 Hz to 200 Hz sounds like a big jump; 7,000 Hz to 7,100 Hz you'd barely notice. The **mel scale** stretches pitch so equal steps sound equally far apart. SLP3 gives it as

$$\text{mel}(f) = 1127 \ln\left(1 + \frac{f}{700}\right)$$

where \(f\) is the pitch in hertz. With it, 100 to 200 Hz is a gap of 133 mels, and 7,000 to 7,100 Hz only 15.

Speech systems lay overlapping triangle-shaped filters along the pitch axis, narrow and close together at low pitches, wide and far apart at high ones. Each filter adds up the energy under it and gives one number. With the usual 80 filters, each frame's 201 numbers become 80. That's a **mel spectrogram**.

## Taking the log

Last, take the logarithm of each of the 80 numbers. That gives a **log-mel spectrogram**.

One reason is hearing: ten times the energy doesn't sound ten times as loud. The other is practical. If Dr Tetteh holds her phone closer, every band's energy goes up by about the same factor, say 4. A log turns that into adding: \(\ln(4E) = \ln 4 + \ln E\). Many systems then subtract each clip's average (all three groups did), which removes the added amount. Loud and quiet "fever" now look alike.

Before neural networks, the standard went one step further, to **MFCCs** (mel-frequency cepstral coefficients): a further transform of the log-mel numbers plus how they change over time, 39 numbers per frame in SLP3's version. Many modern systems stop at log-mel. The original Whisper, a widely used speech model from OpenAI, resamples all audio to 16 kHz and reads 80-channel log-mel spectrograms made with 25 ms windows and a 10 ms stride.

## How many numbers per second?

| Step | Numbers per second of speech |
|---|---|
| Raw samples at 16 kHz | 16,000 |
| Spectra (100 frames × 201 pitches) | 20,100 |
| Log-mel (100 frames × 80 bands) | 8,000 |

The model reads 100 vectors of 80 numbers a second instead of 16,000 single numbers: half the numbers, and 160 times fewer steps.

For Dr Tetteh's note that's 398 frames of 80 numbers, 31,840 in all. Her sentence is 38 characters long (letters and spaces). Turning 398 vectors into 38 characters is the job of [RNNs and CNNs for speech](03-rnns-and-cnns-for-speech.md) and [CTC, and adding a language model](04-ctc-and-language-models.md).

## Try it in Python

This script makes one second of fake audio (440 Hz, then 1,000 Hz from half a second), cuts it into frames and finds the strongest pitch in each. Run it with `uv run --with numpy python3 frames.py`.

```python
import numpy as np

rate = 16_000                       # samples per second
t = np.arange(rate) / rate          # one second of time stamps
# A made-up "voice note": 440 Hz for half a second, then 1,000 Hz
sound = np.where(t < 0.5, np.sin(2 * np.pi * 440 * t), np.sin(2 * np.pi * 1000 * t))
print("samples:", len(sound))

win, hop = 400, 160                 # 25 ms window, 10 ms hop at 16 kHz
n_frames = 1 + (len(sound) - win) // hop
print("frames:", n_frames)

def strongest(frame, rate):
    spectrum = np.abs(np.fft.rfft(frame * np.hamming(len(frame))))
    freqs = np.fft.rfftfreq(len(frame), d=1 / rate)
    return int(freqs[spectrum.argmax()])

peaks = [strongest(sound[i * hop : i * hop + win], rate) for i in range(n_frames)]
print("first 3 frames:", peaks[:3])
print("frames 46 to 51:", peaks[46:52])
print("last 3 frames:", peaks[-3:])

# Nyquist: a 5,000 Hz tone sampled only 8,000 times a second
low = 8_000
tone = np.sin(2 * np.pi * 5000 * np.arange(200) / low)   # 25 ms at 8 kHz
print("5000 Hz at 8 kHz looks like:", strongest(tone, low))

def mel(f):
    return 1127 * np.log(1 + f / 700)

print("mel gaps:", [round(float(mel(b) - mel(a))) for a, b in [(100, 200), (1000, 1100), (7000, 7100)]])
print("raw numbers a second:", rate)
print("log-mel numbers a second:", 100 * 80)
# samples: 16000
# frames: 98
# first 3 frames: [440, 440, 440]
# frames 46 to 51: [440, 440, 440, 1000, 1000, 1000]
# last 3 frames: [1000, 1000, 1000]
# 5000 Hz at 8 kHz looks like: 3000
# mel gaps: [133, 64, 15]
# raw numbers a second: 16000
# log-mel numbers a second: 8000
```

Frame 49 (samples 7,840 to 8,240) holds both tones, and the Hamming curve gives its middle, after the switch, the most say.

## Features a network learns itself

Everything above is a recipe people designed. The other route lets a network's first layers learn their own features from raw samples, usually in a **convolutional neural network (CNN)**, which slides small filters along the input looking for local patterns. wav2vec 2.0 does this, turning raw 16 kHz audio into about 50 vectors a second. The CNN route is in [RNNs and CNNs for speech](03-rnns-and-cnns-for-speech.md), and wav2vec 2.0 in [Learning from unlabelled audio](../08-low-resource-speech/01-self-supervised-speech-models.md).

## In the course

Lecture 12 gave this a few minutes: a microphone gives numbers, the numbers make a waveform, libraries turn it into a mel spectrogram, and a device can only capture pitches up to half its sampling rate. Lecture 14 went step by step: 16,000 samples a second, 25 ms frames of about 400 numbers stepping by 10 ms so they overlap, then features from the Fourier transform and MFCCs, or features a CNN learns. It skipped the Fourier transform's maths. Quiz 3 asked how audio is represented, why we extract features and what a spectrogram shows.

In the third prosit (dictation for hospital doctors with African accents), every group built this front end: 16 kHz, 25 ms windows every 10 ms, 80 log-mel bands.

- Group 1 set their 80 mel bands to run from 0 Hz up to `SAMPLE_RATE / 2.0`, which is 8,000 Hz at 16 kHz: the Nyquist limit. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- Group 2's feature function stops with an error if the audio isn't 16 kHz, rather than make features from the wrong rate. (Group 2)
- Group 3's feature code notes that the AfriSpeech audio they trained on is 44.1 kHz, so it resamples every clip to 16 kHz ("speech needs only 16 kHz", in their comment) before making features. [Group 3's repo](https://github.com/ASU-MICS-2028/nlp-group-3-prosit-3)

All three used [AfriSpeech-200](https://arxiv.org/abs/2310.00274), a dataset of accented English speech under a non-commercial licence.

## Revision

**Key points**

- A recording is pressure over time, measured at a fixed rate. Speech models use 16 kHz, which holds pitches up to 8,000 Hz.
- Audio is cut into 25 ms frames every 10 ms: short enough that each sound is steady, overlapping so edges aren't lost.
- A Fourier transform, 80 mel bands and a log turn each frame into 80 numbers, so a second of speech becomes 100 vectors of 80.

**Definitions**

- **Sampling rate**: how many times a second the wave is measured, in hertz.
- **Nyquist limit**: the highest pitch a sampling rate can record, half the rate. Higher pitches turn into fake lower ones (aliasing).
- **Bit depth**: how many bits store each sample, which sets how many values it can take.
- **Frame**: a short slice of audio, usually 25 ms, taken every 10 ms (the hop).
- **Fourier transform**: a method that takes a wave and gives the strength of each plain tone in it.
- **Spectrogram**: the spectra of all frames side by side: time across, pitch up, brightness for energy.
- **Mel scale**: a pitch scale stretched so equal steps sound equally far apart to people.
- **Log-mel spectrogram**: a spectrogram squashed into mel bands (often 80), with the log of each value.

**Practice questions**

1. A clip lasts 2 seconds at 16 kHz. How many samples? How many 25 ms frames with a 10 ms hop, without padding? How many numbers in its 80-band log-mel spectrogram?

    ??? note "Answer"
        \(2 \times 16{,}000 = 32{,}000\) samples. Frames: \(1 + \lfloor (32{,}000 - 400) / 160 \rfloor = 1 + 197 = 198\). Log-mel: \(198 \times 80 = 15{,}840\) numbers.

2. A clinic records dictations over a phone line at 8 kHz, but the model was trained on 16 kHz microphone audio. What's the highest pitch each can hold, and what should the team do?

    ??? note "Answer"
        8 kHz holds pitches up to 4,000 Hz; 16 kHz up to 8,000 Hz. Upsampling the phone audio to 16 kHz doesn't bring back the missing 4,000 to 8,000 Hz, so the model sees audio unlike its training data. The safer fix is to train or fine-tune on audio brought down to 8 kHz, so training and use match.

3. Why take the log of the mel energies instead of using them as they are?

    ??? note "Answer"
        Hearing works more like a log scale. Also, speaking louder or holding the microphone closer multiplies every band's energy by about the same factor. A log turns that into adding the same amount to every number. Many systems then subtract each clip's average (all three groups did), which removes it, so loud and quiet versions of a word look alike to the model.

## Further reading

- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook. Chapter 15 covers sampling, windowing, the Fourier transform and log-mel features.
- [The Whisper paper](https://arxiv.org/abs/2212.04356) (Radford and colleagues, 2022). Section 2.2 gives Whisper's log-mel settings.
- [Hugging Face Audio course: introduction to audio data](https://huggingface.co/learn/audio-course/chapter1/audio_data), with waveforms and mel spectrograms you can plot yourself.
- [wav2vec 2.0](https://arxiv.org/abs/2006.11477) (Baevski and colleagues, 2020), a model that learns its own features from raw audio.
