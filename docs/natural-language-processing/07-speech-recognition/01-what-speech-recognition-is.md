---
title: "What speech recognition is, why it is hard, and word error rate"
course: natural-language-processing
topic: speech-recognition
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 12.md (00:16 to 47:11)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 14.md (85:12, WER left to read)
  - School/Natural Language Processing/Quiz 3 Quiding Questions.pdf (questions 1 to 4)
  - School/Natural Language Processing/Grad NLP Prosit 3.docx (1).pdf (the problem only)
  - SLP3 chapter 16 (Automatic Speech Recognition), evaluation section
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 common/score.py
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-3 src/evaluation/wer.py, tests/test_wer.py, tests/test_wer_vs_jiwer.py
  - github.com/ASU-MICS-2028/nlp-group-3-prosit-3 src/ayamra_asr/data/text.py, src/ayamra_asr/metrics.py
---

# What speech recognition is, why it is hard, and word error rate

## What you'll learn

What a speech recogniser does, why speech is so much harder for a computer than typed text, and how to score its mistakes with word error rate. You'll line up two sentences, count each kind of error in Python, and see why the text must be cleaned before scoring.

## Before you start

You should be happy with the idea of scoring a model on text it hasn't seen, from [Perplexity](../02-n-gram-language-models/02-perplexity.md). No knowledge of audio is needed: the next lesson, [From sound to numbers](02-from-sound-to-features.md), covers how sound becomes numbers.

## A note that went wrong

Dr Agbenyega works at a health centre in Anloga. Typing notes eats his evenings, so the centre tries a dictation app: he speaks, it types. After a morning clinic he says:

"Start the patient on two tablets daily."

The app writes:

"start patients on to tablets daily now"

The seller's leaflet says the app is "95% accurate". Dr Agbenyega wants to know two things. Why did it get a short, clear sentence wrong? And what does "95% accurate" even mean: 95% of what?

## What speech recognition does

**Automatic speech recognition** (ASR) takes recorded speech in and gives text out. The input is a sound wave, a long list of numbers saying how the air pressure at the microphone changed over time. The output is words: speech in, text out.

You meet ASR in voice typing on a phone, when you'd rather talk than type a long WhatsApp message; in automatic captions on videos and online meetings; in turning a recorded sermon or interview into searchable text; and in dictation apps like the one in our story.

## Why it is hard

Typed text arrives already split into words, and every "t" is the same "t". Speech gives you none of that.

### No two people say a word the same way

Your voice depends on your age, your body, where you grew up and which languages you spoke first. An Ewe speaker from Anloga and a Hausa speaker from Kano say "tablets" differently, and both are correct English. A model trained mostly on American and British voices has heard few of either.

### The room talks too

A microphone picks up the ceiling fan, a baby crying next door and two nurses chatting in the corridor. A cheap phone mic and a headset colour the sound differently too. A model that only heard clean studio audio has to guess.

### People speak at different speeds

Some doctors dictate slowly. Others rattle off a note in one breath, run words together ("give'm two") and drop word endings. There are no spaces in sound, so the model has to work out where each word ends.

### Words that sound the same

Homophones sound alike but are spelt differently. In a clinic you'll hear "patients" and "patience", "two" and "to", and even "ileum" (part of the gut) and "ilium" (part of the hip). From sound alone, there's no way to choose. Names are worse: "Kofi" said quickly sounds a lot like "coffee". ("Give Kofi two tablets" is a safer note than "give coffee two tablets".)

To choose, the system needs to know which words are likely here. That's the job of a language model, added in [CTC, and adding a language model](04-ctc-and-language-models.md).

### Special words and mixed languages

Medicine is full of drug names and abbreviations that everyday speech rarely contains, and the more words a system might write, the more ways it can go wrong. Many people in Ghana also switch between English and Twi, Ewe or Ga in one sentence. That's still an open research problem; models only cope if their training data had plenty of it.

Look back at Dr Agbenyega's sentence. "Two" became "to" (a homophone). "The patient" became "patients" (fast speech blurring two words). "Now" appeared from nowhere, perhaps a word from someone in the corridor.

## Word error rate

**Word error rate** (WER) counts how many word-level edits it takes to turn what the system wrote (the **hypothesis**) into what was really said (the **reference**, typed by a person who listened carefully). There are three kinds of edit:

- a **substitution** (S): the system wrote a different word in the right place, such as "to" for "two";
- a **deletion** (D): the system missed a word that was said;
- an **insertion** (I): the system wrote a word that wasn't said.

Add them up and divide by the number of words in the reference, \(N\):

$$
\text{WER} = \frac{S + D + I}{N}
$$

Lower is better. 0 is a perfect transcript; 0.25 (often written "25% WER") is about one error for every four words said. So "95% accurate" on the leaflet most likely means 5% WER on some test set, and whose voices were in that test set matters a lot.

### Lining the words up

The hard part is deciding which hypothesis word goes with which reference word. Try the wrong way first, position by position:

| Position | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Reference | start | the | patient | on | two | tablets | daily |
| Hypothesis | start | patients | on | to | tablets | daily | now |

Only "start" matches. After the missing "the", every word slides one place, so you'd count six errors in seven words. That badly overcounts. We want the **fewest** edits that turn one sentence into the other: the **edit distance** (or Levenshtein distance), the idea a spell checker uses on letters, here used on whole words.

### The edit distance table

Put the reference words down the side and the hypothesis words along the top. Each cell holds the fewest edits that turn the first few reference words into the first few hypothesis words. The first row and column are easy: turning nothing into three words takes three insertions. Every other cell takes the cheapest of three moves:

- from the cell diagonally above-left: add 0 if the two words match, or 1 for a substitution;
- from the cell above: add 1 for a deletion;
- from the cell to the left: add 1 for an insertion.

Here's the corner of the table for the first three words of each sentence:

| | (nothing) | start | patients | on |
|---|---|---|---|---|
| (nothing) | 0 | 1 | 2 | 3 |
| start | 1 | **0** | 1 | 2 |
| the | 2 | 1 | **1** | 2 |
| patient | 3 | 2 | 2 | **2** |

For three words, two substitutions is cheapest (bold cells), but the full table later finds that pairing "on" with "on" wins. Each cell keeps the best answer so far; the bottom-right corner holds the minimum, and walking back from it shows which edits were used.

### Doing it in Python

Here it is in plain Python. It fills the table, walks back and labels each step.

```python
import re


def normalise(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9' ]", " ", text)  # punctuation becomes a space
    return " ".join(text.split())


def align(ref, hyp):
    # cost[i][j]: fewest edits to turn the first i reference items into the first j hypothesis items
    cost = [[0] * (len(hyp) + 1) for _ in range(len(ref) + 1)]
    for i in range(len(ref) + 1):
        cost[i][0] = i                     # delete them all
    for j in range(len(hyp) + 1):
        cost[0][j] = j                     # insert them all
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            same = ref[i - 1] == hyp[j - 1]
            cost[i][j] = min(cost[i - 1][j - 1] + (0 if same else 1),  # match or substitute
                             cost[i - 1][j] + 1,                       # delete
                             cost[i][j - 1] + 1)                       # insert
    # walk back from the bottom-right corner to see which edits were used
    steps, i, j = [], len(ref), len(hyp)
    while i > 0 or j > 0:
        if i > 0 and j > 0 and cost[i][j] == cost[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            steps.append(("ok" if ref[i - 1] == hyp[j - 1] else "S", ref[i - 1], hyp[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and cost[i][j] == cost[i - 1][j] + 1:
            steps.append(("D", ref[i - 1], "-"))
            i -= 1
        else:
            steps.append(("I", "-", hyp[j - 1]))
            j -= 1
    return steps[::-1]


def error_rate(ref, hyp):
    steps = align(ref, hyp)
    errors = sum(1 for kind, _, _ in steps if kind != "ok")
    return errors / len(ref), steps


def wer(reference, hypothesis):
    return error_rate(normalise(reference).split(), normalise(hypothesis).split())


def cer(reference, hypothesis):
    return error_rate(list(normalise(reference)), list(normalise(hypothesis)))


said = "start the patient on two tablets daily"
heard = "start patients on to tablets daily now"
rate, steps = wer(said, heard)
for kind, r, h in steps:
    print(f"{kind:3}{r:10}{h}")
print("WER:", round(rate, 3))

print("WER:", wer("fine", "I am feeling fine today thank you")[0])
print("WER:", wer("paracetamol", "paracetamole")[0],
      "CER:", round(cer("paracetamol", "paracetamole")[0], 3))
print("raw WER:", round(error_rate("Two tablets, daily.".split(), "two tablets daily".split())[0], 3),
      "normalised WER:", wer("Two tablets, daily.", "two tablets daily")[0])
```

The first part prints:

```text
ok start     start
D  the       -
S  patient   patients
ok on        on
S  two       to
ok tablets   tablets
ok daily     daily
I  -         now
```

```text
WER: 0.571
```

Two substitutions, one deletion and one insertion: four edits over seven reference words.

$$
\text{WER} = \frac{2 + 1 + 1}{7} = \frac{4}{7} \approx 0.571
$$

That's 57% WER on this one sentence, far from the leaflet's 5%. (Another cheapest path makes "the" the substitution and "patient" the deletion; the WER is the same.)

### Why WER can be more than 1

WER sounds like "share of words wrong", which would stop at 100%. It doesn't, because the bottom of the fraction counts reference words and insertions have no limit. Say a patient answers "fine", and the system, hearing a relative chatting nearby, writes "I am feeling fine today thank you":

```text
WER: 6.0
```

Six insertions over one reference word: 600%. Some models write long sentences nobody said when given noise or silence. So "accuracy" as 1 minus WER only makes sense while WER stays small.

## Character error rate

**Character error rate** (CER) is the same calculation on letters (spaces included) instead of words. Look at the third line:

```text
WER: 1.0 CER: 0.091
```

"paracetamole" for "paracetamol" is one wrong word in one (100% WER) but one extra letter in eleven (about 9% CER). A pharmacist would still read it correctly. CER gives partial credit for near-misses like this, and it works for languages such as Chinese and Thai that don't put spaces between words. Many teams report both.

## Clean the text before you score it

Here is the last line of output:

```text
raw WER: 1.0 normalised WER: 0.0
```

The reference was typed "Two tablets, daily." and the model wrote "two tablets daily". Every word is right, but as raw text "Two", "tablets," and "daily." each differ from "two", "tablets" and "daily", so all three words count as wrong and a perfect transcript scores 1.0.

The fix is **text normalisation**: put the reference and the hypothesis through the same cleaning before scoring. The `normalise` function above only lowercases, turns punctuation into spaces and squeezes spaces. Fuller normalisers, such as Whisper's, also:

- turn numbers into words, or words into numbers, so "2" and "two" match;
- write out units, so "15mg" and "fifteen milligrams" match;
- join dotted abbreviations, so "B.P." and "BP" match;
- settle spelling differences, such as "haemoglobin" and "hemoglobin".

Never clean away real mistakes: a normaliser that drops numbers gives a perfect score to "5 mg" for "50 mg", which could hurt a patient. Say in your report what your normaliser does. Why every model in a comparison needs the same one is covered in [Fine-tuning Whisper for African accents, and comparing fairly](../08-low-resource-speech/02-fine-tuning-whisper.md).

## In the course

The lecture that opened our speech topic covered what ASR is and what makes it hard: domain words, vocabulary size, noise and the recording channel, the speaker's age and accent, and code-switching. A later lecture left word error rate for us to read up on, and it was on the study questions for the third quiz. We learned it by building it.

In the third prosit, a hospital network in several African cities wanted its doctors to dictate notes instead of typing them. A consultant had suggested recurrent neural networks (RNNs, models that read a sequence one step at a time) trained on [AfriSpeech-200](https://huggingface.co/datasets/intronhealth/afrispeech-200), an open dataset of 200 hours of English from 2,463 speakers with 120 African accents (non-commercial use only). We had to say whether RNNs were the best choice, recommend an approach and build it. Every group needed a WER scorer before it could compare anything.

- Group 1's scorer adds up errors over all the test clips and divides once, instead of averaging each clip's WER, which would let a 3-word clip count as much as a 60-word one. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- Group 2 wrote its own edit-distance WER, like the one above, so every line could be explained in the viva. They tested it with 17 tests, including examples worked out by hand, and checked it against jiwer (an open Python scoring library) on 2,000 random pairs of word strings.
- Group 3 puts every transcript through one `normalize()` function, used both to train their own model and to score it and Whisper, so both are judged on identical text. [Group 3's repo](https://github.com/ASU-MICS-2028/nlp-group-3-prosit-3)

## Revision

**Key points**

- ASR turns recorded speech into text. Accents, noise, speaking speed, homophones, special words and mixed languages make it hard.
- WER is (S + D + I) / N, using the fewest edits. It can go above 1.
- CER does the same on letters and gives partial credit for near-misses.
- Normalise both texts the same way before scoring, and never let the normaliser hide a real mistake.

**Definitions**

- **Automatic speech recognition (ASR)**: turning recorded speech into written text.
- **Reference** and **hypothesis**: the correct transcript typed by a person, and the one the system produced.
- **Edit distance (Levenshtein distance)**: the fewest single-item edits that turn one sequence into another.
- **Word error rate (WER)**: \((S + D + I) / N\), with \(N\) the number of words in the reference.
- **Character error rate (CER)**: the same calculation on characters instead of words.
- **Text normalisation**: cleaning both transcripts the same way (case, punctuation, numbers) so that only real differences count as errors.

**Practice questions**

1. The reference is "the nurse will check her blood pressure" and the hypothesis is "the nurse check a blood pressure now". Count S, D and I, and work out the WER.

    ??? note "Answer"
        Line them up: "the" and "nurse" match; "will" is missing (D); "check" matches; "her" became "a" (S); "blood" and "pressure" match; "now" is extra (I). That's 1 substitution, 1 deletion and 1 insertion, so 3 edits over 7 reference words. WER = 3 / 7, about 0.429.

2. A seller says their app has "a WER of 5%". A friend says that means it can never be worse than 100% wrong on any sentence. Is your friend right? What two questions would you ask the seller?

    ??? note "Answer"
        No. Insertions have no limit, so a short sentence with many made-up words can score well above 100%. Ask which test set the 5% was measured on (whose voices, which accents, how noisy), and how the text was normalised before scoring.

3. Two models are scored on the same clips. Model A's output is put through a normaliser that turns "2" into "two"; Model B's output isn't. Model A wins by a small margin. What's wrong with the comparison, and how would you fix it?

    ??? note "Answer"
        The models weren't scored the same way, so A's lead may come from the cleaning, not the recognition. Put both hypotheses and the reference through the same normaliser and score again.

## Further reading

- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook; chapter 16 covers speech recognition and how WER is worked out
- [Evaluation metrics for ASR](https://huggingface.co/learn/audio-course/chapter5/evaluation), part of Hugging Face's free audio course, with WER, CER and normalisation in code
- [jiwer](https://github.com/jitsi/jiwer), the open Python library most teams use to score WER and CER
- [AfriSpeech-200](https://arxiv.org/abs/2310.00274), the paper behind the accented English dataset we used in the third prosit
- [The Whisper paper](https://arxiv.org/abs/2212.04356) (Radford and colleagues, 2022), whose appendix describes the text normaliser its authors built for fair scoring
