---
title: Building a language model when you have little text
course: natural-language-processing
topic: n-gram-language-models
order: 4
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 2 part 1.md (13:13 to 23:42)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section B)
  - KB/ashesi/notes/Natural Language Processing/Prosit 1/Prosit 1 Personal Notes.md (general lessons only, Stage 0)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 (DATASHEET.md lines 71 to 72)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 (README.md lines 26 and 29, report/latex/main.tex section B1, Group2_NLP_Report.pdf)
  - huggingface.co/datasets/ghananlpcommunity/twi-tts-asr (licence tag)
  - huggingface.co/datasets/intronhealth/afrispeech-200 (licence tag)
---

# Building a language model when you have little text

## What you'll learn

What makes a language "low-resource", where its text can come from and what each source does to your model, how to clean that text, the licence and consent questions to settle first, which modelling choices suit small data, and how to test the result honestly.

## Before you start

You should know what an n-gram model is ([predicting the next word](01-predicting-the-next-word.md)), how it's scored ([perplexity](02-perplexity.md)) and what smoothing does for unseen words ([smoothing and unknown words](03-smoothing-and-unknown-words.md)). The part on subwords builds on [tokens and word vectors](../01-language-and-computers/02-tokens-and-word-vectors.md).

## A keyboard for Kusaal

Hawa runs a phone repair stall in the market in Bawku. Most of her customers text in Kusaal, the language of the Kusasi people around Bawku, and the phones' word suggestions are no help: they keep offering English. She asks a friend who studies computing whether he can build something that suggests the next Kusaal word.

An n-gram model would run fine on a cheap phone. The problem is what to count. An English model learns from billions of words of web text. For Kusaal he finds a Bible translation, a few pages of a school reader and some posts from a community Facebook group, and that's it.

Building the model is the easy part. When text is scarce, where do you get more, how do you clean it, are you allowed to use it, and how do you know the model is any good?

## What "low-resource" means

A **low-resource language** is one with little text or speech in a form a computer can use. It says nothing about how many people speak it. Hausa has tens of millions of speakers and is still low-resource for many tasks.

Joshi and colleagues sorted the world's languages into six groups by how much data exists for each. Most sit in the bottom groups, with little raw text and almost no labelled data (text tagged with the right answer for a task).

## Where the text comes from, and what it brings

Our class got advice on finding data for a Ghanaian language in a Prosit 1 check-in early in the course. Here it is, with what each source does to a model.

### Bible translations

The Bible has been translated into hundreds of African languages, so it's the easiest text to find. The lecturer asked us not to rely on it. It's repetitive, and it teaches the model one **register** (a style of language tied to a setting): formal, old-fashioned and religious. Ask it for the next word after a text-message greeting and it reaches for church language. It also brings verse numbers, and the same verse often turns up in more than one edition.

### Radio and other speech

Speech datasets come with transcripts, the typed text of what was said. The lecturer pointed out that you can ignore the audio and train on the transcripts alone. Radio phone-ins give you the language people actually speak, with English mixed in mid-sentence. That mixing is called **code-switching**, and Hawa's keyboard needs to see it, because her customers do it.

Transcripts have their own quirks. Typists spell the same word differently, and a dataset made by asking people to describe pictures is full of words about pictures. The lecturer agreed the text of such an image-description dataset could work for our prosit, but warned that some speech datasets are too repetitive for language modelling.

### Collecting it yourself

Asking speakers to write or record text fills gaps, but it costs money and the result sounds like whoever you asked.

### Join several sources

The main tip from the check-in was to combine sources, with a warning that mixing sources brings its own problems. Each source has its own spelling habits and junk. For size, the lecturer suggested at least a few thousand sentences, and more is better. Another habit worth copying: get the whole pipeline working on 5% of the data, then switch to all of it.

## Cleaning and normalising

**Normalising** means turning every way of writing the same thing into one form. An n-gram model counts exact strings, so one word in three spellings becomes three rare words instead of one common one. With little data you can't afford that.

Three problems come up again and again.

- Look-alike letters. Twi and Ewe use letters English keyboards lack, such as ɛ and ɔ (Ewe also has ɖ, ƒ, ŋ, ʋ and ɣ). People type something that looks the same: the Greek ε for ɛ, or the Icelandic Ð for the Ewe Ɖ. To a computer these are different characters.
- Accents stored two ways. An accented letter can be one character, or a plain letter followed by a separate accent. They look identical. Unicode, the standard that gives every character its code, fixes this with **NFC normalisation**, which stores both the same way.
- Repeats. Remove exact repeated sentences, or one sentence pasted a thousand times will swamp the counts. Then catch near-duplicates: the same verse with and without its number, or with different punctuation.

Here's a small version in Python. The examples are a Twi greeting, "ɛte sɛn" (how are you), typed three ways, and Èʋegbe, the Ewe name for the Ewe language, with its accent stored two ways.

```python
import hashlib
import string
import unicodedata

# Letters that look the same on screen but are different characters
LOOK_ALIKES = {
    "\u03b5": "\u025b",  # Greek epsilon ε -> Twi/Ewe open e ɛ
    "\u00f0": "\u0256",  # Icelandic eth ð -> Ewe ɖ
    "\u00d0": "\u0189",  # Icelandic Eth Ð -> Ewe Ɖ
}

def normalise(text):
    text = unicodedata.normalize("NFC", text)   # one code for each accented letter
    text = "".join(LOOK_ALIKES.get(ch, ch) for ch in text)
    return " ".join(text.lower().split())       # lower case, single spaces

spellings = [
    "\u025bte s\u025bn",       # ɛte sɛn, typed with the right letters
    "\u03b5te s\u03b5n",       # same look, Greek epsilon
    "\u0190te  s\u025bn ",     # capital Ɛ and stray spaces
]
print(len(set(spellings)))                       # 3
print(len({normalise(s) for s in spellings}))    # 1

# The same word with its tone mark stored two ways
precomposed = "\u00c8\u028begbe"      # È as one character
decomposed = "E\u0300\u028begbe"      # E plus a separate grave accent
print(precomposed == decomposed)                         # False
print(normalise(precomposed) == normalise(decomposed))   # True

def near_duplicate_key(text):
    text = normalise(text)
    text = "".join(ch for ch in text if ch not in string.punctuation and not ch.isdigit())
    return hashlib.md5(" ".join(text.split()).encode()).hexdigest()[:8]

a = "3 The rain came early this year."
b = "The rain came early this year!"
print(near_duplicate_key(a) == near_duplicate_key(b))    # True
```

The near-duplicate key drops case, digits and punctuation, then turns the rest into a short fingerprint.

### Choices a table can't make for you

Tone marks: many writers leave them out. You can strip them everywhere and lose some meaning, or keep them and split your counts. Try both and compare on your dev set (development set: held-back text you use to choose settings, kept apart from the final test set); with very little text, stripping is a common choice. Never strip the special letters, though: ɛ and e are different letters, not one letter with a mark.

Code-switching: keep the English words as ordinary words, since your test text will have them too. What you don't want is whole sentences in another language. Kreutzer and colleagues audited web-crawled datasets and found that for many small languages, much of the text wasn't in that language at all. Keeping only sentences with one of the language's own letters helps, but it won't catch a neighbour that shares those letters, so read a sample.

## Licences and consent

Before you train on a text, check what its licence lets you do and whether the people in it agreed.

A **licence** is the owner's permission. Creative Commons licences are common for datasets, and their codes tell you the rules:

- BY: credit the source.
- NC: non-commercial use only. AfriSpeech-200, a dataset of African-accented English speech used later in this course, is CC BY-NC-SA: fine for study and research, not for a product you sell.
- SA: share alike, so what you make from it carries the same licence.
- ND: no derivatives, so you may only share it unchanged. Whether a trained model counts as a derivative isn't settled, so treat ND data as "use, don't share".

No licence doesn't mean free to use. By default the author keeps every right.

Consent is a separate question: if people recorded their voices or had their names typed into a dictionary, did they agree to this use? A model can repeat rare training sentences word for word, so sharing it can leak personal details. The Masakhane community, which builds tools for African languages, argues that speakers should help shape the work, from what to collect to how it's used.

For Hawa's keyboard: the Bible translation's licence needs checking with its publisher, the school reader is almost certainly copyright, and the Facebook posts were written by people who never agreed to train anyone's model.

## Choices that suit small data

With little text, the model has to be modest.

- Use a smaller n. A bigram or trigram sees each short context often enough to learn from it. A 5-gram mostly meets contexts it has never seen.
- Use pieces smaller than words. Many words share stems and endings, and spellings vary, so a whole-word model keeps meeting new words. Subword tokens let it treat a new word as pieces it has seen.
- Try a character model. It predicts the next letter, so nothing is ever completely new, and it picks up spelling patterns from very little text.
- Borrow from a related language. Twi and Fante are close relatives within Akan, and Ewe is a Gbe language like Fon and Aja. Text in a close relative helps a model start, and a large model already trained on many languages can be adapted to yours (the [machine learning course](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md) covers the network side).

Here's why smaller units help. Train on four English sentences, then check how much of a new one has been seen, as words and as three-letter pieces.

```python
train = """the market opens early on monday
traders bring onions and millet to the market
the rain came late so the millet is small
she sells onions near the lorry station""".split("\n")
test = "the traders sold their onions at the station"

def char_trigrams(sentence):
    padded = f" {sentence} "
    return [padded[i:i + 3] for i in range(len(padded) - 2)]

seen_words = {w for line in train for w in line.split()}
seen_tris = {t for line in train for t in char_trigrams(line)}

test_words = test.split()
test_tris = char_trigrams(test)
new_words = [w for w in test_words if w not in seen_words]
new_tris = [t for t in test_tris if t not in seen_tris]

print(new_words)                                     # ['sold', 'their', 'at']
print(f"{len(new_words)}/{len(test_words)} words unseen")       # 3/8 words unseen
print(f"{len(new_tris)}/{len(test_tris)} trigrams unseen")      # 11/44 trigrams unseen
```

Three of the eight words are new, but only 11 of 44 letter triples. "Their" is a new word, yet " th" and "the" give the model something to go on.

## Testing it fairly

A score on small data is easy to fool, usually by accident.

```mermaid
flowchart LR
    S["Several sources"] --> N["Normalise letters,<br/>accents, spaces"]
    N --> D["Remove exact<br/>repeats"]
    D --> G["Group near-duplicates<br/>by fingerprint"]
    G --> P["Split whole groups<br/>into train, dev, test"]
    P --> E["Tune on dev, score<br/>test once, per source"]
```

Make every choice (n, smoothing, tone marks) on the dev set, and score the test set once at the end.

- Split by group, not by sentence. If a verse is in training and its near-copy is in the test set, the model has seen the answer, and the score means less than it looks.
- Score each source separately. A model trained mostly on Bible text can look fine on Bible text and fall apart on radio transcripts.
- Compare like with like. Perplexity depends on the vocabulary and tokeniser, so word and subword models can't be compared on it. Bits per character can, as the [perplexity lesson](02-perplexity.md) explains.
- Ask a speaker to read the model's suggestions. Numbers can't tell you a suggestion is rude or a spelling is wrong.

## In the course

In Prosit 1, each group built a language model for a low-resource Ghanaian language, and Section B of the report asked what data they used, whether n-grams beat neural models for such a language, and how they trained and evaluated it. Here are their data choices.

- Group 1 wrote a datasheet giving each source's licence. It notes the main web corpus's licence isn't stated on its page and the dictionary examples' licence is unverified, and says not to redistribute the Ewe data or models trained on it.
- Group 2 built their Twi model from one public speech dataset's transcripts and kept the text out of their repo. The dataset's page lists CC BY-NC 4.0, which fits coursework; their report doesn't mention a licence. [Group 2's repo](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)
- Group 3 also built an Ewe n-gram model; their repo isn't linked here.

## Revision

**Key points**

- Low-resource means little usable text or speech, not few speakers.
- Each source brings a bias: the Bible is repetitive and religious, transcripts are conversational but messy, and collected text sounds like its writers. Combine several.
- Normalise before you count: NFC for accents, a table for look-alike letters, one decision on tone marks.
- Remove repeats, then group near-duplicates so no copy lands on both sides of the split.
- Check licence and consent before sharing data or a model trained on it. No licence means no permission.
- With little data, use a smaller n, subwords or characters, or start from a related language.
- Score each source separately, compare tokenisers with bits per character, and ask a speaker.

**Definitions**

- **Low-resource language**: a language with little text or speech available in a form computers can use.
- **Register**: a style of language tied to a setting, such as church, news or text messages.
- **Code-switching**: moving between two languages in one conversation or sentence.
- **Normalising**: turning different ways of writing the same thing into one form before counting.
- **NFC normalisation**: the Unicode rule that stores every accented letter in one standard way.
- **Licence**: the owner's permission saying what you may do with their data.

**Practice questions**

1. A classmate trains a Twi bigram model on a Bible translation and gets a low perplexity on a test set drawn at random from the same Bible. Give two reasons the score might mislead.

    ??? note "Answer"
        The same or nearly the same verse can appear in more than one place or edition, so a random split puts copies on both sides and the model has seen test sentences. And the test set is in the same register as the training set, so the score says nothing about everyday Twi such as text messages or radio talk. Group near-duplicates before splitting, and test on other sources too.

2. Your Twi text has the letter ɛ in some words and the Greek ε in others. What happens to an n-gram model if you leave it, and why won't NFC fix it?

    ??? note "Answer"
        The model counts them as two different words, so the counts for that word and every n-gram containing it are split in two. NFC only merges different ways of storing the same character, such as a letter plus a separate accent. ɛ and ε are different characters, so you need your own replacement table.

3. You find a Kusaal dataset of radio transcripts licensed CC BY-NC-ND. Can you train a model on it for a class project? Can you sell a keyboard app built on it?

    ??? note "Answer"
        A class project is non-commercial, so training and reporting results fits, as long as you credit the source. Sharing the trained model is less clear, because ND forbids sharing changed versions and it isn't settled whether a model counts as one, so keep the model private. Selling the app breaks NC, so no, unless the owners give you separate permission.

## Further reading

- [Speech and Language Processing, chapter 3: n-gram language models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Jurafsky and Martin's free textbook chapter
- [The state and fate of linguistic diversity and inclusion in the NLP world](https://arxiv.org/abs/2004.09095), Joshi and colleagues on how much data each language has
- [Quality at a glance: an audit of web-crawled multilingual datasets](https://arxiv.org/abs/2103.12028), Kreutzer and colleagues on web text that isn't in the language it claims
- [Participatory research for low-resourced machine translation](https://arxiv.org/abs/2010.02353), the Masakhane community on working with speakers as partners
- [Datasheets for datasets](https://arxiv.org/abs/1803.09010), Gebru and colleagues on recording where data comes from and how it may be used
- [About Creative Commons licences](https://creativecommons.org/licenses/), what BY, NC, SA and ND mean
