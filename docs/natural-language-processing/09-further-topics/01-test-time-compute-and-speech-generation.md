---
title: "Test-time compute, text-to-speech and speech translation: a short map"
course: natural-language-processing
topic: further-topics
order: 1
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - School/Natural Language Processing/Graduate NLP 2026 Course Outline.docx.pdf (topics list, LLM Post-training, Instruction Tuning, Alignment, and Test-Time Compute)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 12.md (00:53 and 06:35 text-to-speech named as text in, waveform out; 06:59 speech translation named)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 14.md (93:44 to 94:01, no space for text-to-speech)
  - arxiv.org/abs/2203.11171 (self-consistency; already covered in 05-04)
  - arxiv.org/abs/2408.03314 (Snell et al. 2024; abstract, more than 4x more efficient than best-of-N; FLOPs-matched, outperforms a 14x larger model on problems where the smaller model has non-trivial success)
  - arxiv.org/abs/1712.05884 (Tacotron 2 abstract, characters to mel spectrogram, WaveNet vocoder, MOS 4.53 vs 4.58 for recorded speech)
  - web.stanford.edu/~jurafsky/slp3/17.pdf (SLP3 chapter 17, text-to-speech with codec audio tokens and a language model)
  - arxiv.org/abs/2212.04356 (Whisper; a <|translate|> task token, any-to-English speech translation)
  - arxiv.org/abs/2308.11596 (SeamlessM4T abstract, one model, up to 100 languages; beats strong cascades by 1.3 BLEU into English for speech-to-text)
  - github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr (README chrF table, Ga to English on reference transcripts, 21.0 whole sentence, 50.1 Ga spans only, 45.7 copying the input; src/csasr/mt.py)
---

# Test-time compute, text-to-speech and speech translation: a short map

## What it is

Three ideas sit at the edge of this course. Each gets a few short paragraphs here, with places to read more.

### Test-time compute

Most of what makes a language model good is paid for before you ever use it: pretraining on a huge pile of text, then post-training to follow instructions. "Test-time compute" is the other side. It means letting the model spend more computation while it answers your question (at "test time", the moment of use), so it gets a better answer from the same weights.

You've met the simplest version already. In the [prompting lesson](../05-retrieval-and-rag/04-prompting-and-chain-of-thought.md), chain of thought asks the model to write out its working before the answer, which costs more tokens and often gets more right. Self-consistency in the same lesson goes further: sample several chains of thought (with some randomness, see [decoding](../03-transformers-and-llms/04-decoding.md)) and keep the answer that comes up most often. Both spend more on each question in exchange for accuracy.

Other ways to spend it: generate many answers and let a second model, a "verifier", score them and pick the best (called best-of-N), or have the model check and revise its own draft. "Reasoning models" are trained to do long chains of working by themselves before they reply, and many let you choose how long they think. That is why the same question can cost more on one setting than on another.

Snell and colleagues (2024) measured how much it buys on maths problems. Choosing how to spend the budget for each question, based on how hard it is, was more than four times as efficient as plain best-of-N. On problems where a small model already got some answers right, spending the extra compute at test time beat a model 14 times larger with the same total compute. On the hardest problems, extra thinking helped much less. The user also waits longer and pays for every extra token.

### Text-to-speech

Text-to-speech (TTS) runs speech recognition backwards: text goes in, a waveform comes out. It is harder than it sounds. The system has to expand "Dr" and "GH₵20" into words, decide how each word sounds, and choose where the voice rises, falls and pauses.

One common design works in two steps. First a model turns the text into a mel spectrogram, the picture of sound over time that speech recognisers take in (see [from sound to features](../07-speech-recognition/02-from-sound-to-features.md)). Then a second model, called a vocoder, turns that picture into an actual waveform. Tacotron 2 (2017) did exactly this, and listeners rated it 4.53 out of 5, against 4.58 for recordings of a real person.

Newer systems treat sound like text. An audio codec cuts speech into short pieces and gives each one a token number, the way a tokeniser does for words. Then a language model learns to predict the next audio token after some text, much like predicting the next word. Chapter 17 of SLP3 explains this design. Give such a model a short sample of someone's voice and it can carry on in that voice. That is useful for a person who has lost theirs, and dangerous in the hands of a fraudster.

### Speech translation

Speech translation takes speech in one language and gives text (or speech) in another. There are two ways to build it.

A cascade chains two systems: a speech recogniser writes the words down, then a text translation model translates them. Each part can be trained and tested on its own, and you can swap either one out. But any mistake the recogniser makes gets passed straight to the translator, and things like tone of voice are lost once the speech is text.

A direct model goes from audio to the other language in one go, usually an [encoder-decoder](../03-transformers-and-llms/01-encoders-and-decoders.md). [Whisper](../07-speech-recognition/05-encoder-decoder-and-whisper.md) can do this: a special token at the start tells it to translate into English instead of writing down what was said. Meta's SeamlessM4T is one model that handles speech and text in up to 100 languages, and its authors report it beat strong cascades by 1.3 BLEU points (BLEU counts how many word sequences match a human translation, out of 100) when translating speech into English text. The catch is data: a direct model needs recordings paired with translations, which few Ghanaian languages have.

## In the course

None of the three was taught.

- Test-time compute is in the course outline, listed with instruction tuning and alignment under post-training. No lecture or prosit taught it.
- Text-to-speech came up when the speech lecture sorted problems by what goes in and what comes out (Lecture 12, 00:53 and 06:35). Two lectures later it came up again, with the word that there wasn't space for it for now, but that someone who understands speech recognition well enough shouldn't find it too hard (Lecture 14, 93:44 to 94:01).
- Speech translation was named once, as speech-to-text taken a step further: speech in one language, text in another (Lecture 12, 06:59).

One group built a cascade anyway. Group 3's code-switching project for clinic speech transcribes with Whisper, then translates the mixed transcript into English. On their English and Ga recordings, translating each perfect transcript whole scored a chrF of 21.0 (chrF counts how many character sequences match a human translation, out of 100). Just copying the input untranslated scored 45.7. The Ga translator garbled the English half of each sentence, so they translated only the Ga stretches their language tagger found, and the score went up to 50.1 ([Group 3's repo](https://github.com/ASU-MICS-2028/ASU-MICS-2028-nlp-group-3-codeswitch-asr)).

## Further reading

- [Scaling LLM test-time compute optimally can be more effective than scaling model parameters](https://arxiv.org/abs/2408.03314), Snell and colleagues (2024), the study quoted above.
- [Speech and Language Processing, chapter 17: Text-to-Speech](https://web.stanford.edu/~jurafsky/slp3/17.pdf), Jurafsky and Martin's free textbook chapter.
- [Hugging Face audio course: from text to speech](https://huggingface.co/learn/audio-course/chapter6/introduction), and its [speech-to-speech translation unit](https://huggingface.co/learn/audio-course/chapter7/speech-to-speech), which builds a cascade: Whisper, then a text-to-speech model.
