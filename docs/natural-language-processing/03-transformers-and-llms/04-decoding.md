---
title: "Decoding: greedy, top-k, top-p and temperature"
course: natural-language-processing
topic: transformers-and-llms
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 3 part 2.md (44:11 to 50:18)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (45:29 to 48:12)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 9.md (36:51 to 42:01, Quiz 1 feedback)
  - KB/ashesi/notes/Natural Language Processing/Personal Notes.md (greedy vs sampling)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A questions 7 and 8)
  - SLP3 chapter 7 (Transformers and Pretraining), sampling section; chapter 13 (Machine Translation), beam search
  - Holtzman et al. 2019, The Curious Case of Neural Text Degeneration (arXiv)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-3 learnings/whisper-zero-shot-loops-on-hard-clips.md, models/whisper_full/zero_shot.py, eval/results/README.md
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 nlp-group-2-prosit-1/section_c_agriculture_llm/Agriculture_LLM.ipynb (cells 1 and 7), nlp-group-2-prosit-1/report/latex/main.tex (Table C6, line 797)
  - github.com/ASU-MICS-2028/nlp-group-3-prosit-3 docs/report/sections.md (decoding and results table)
---

# Decoding: greedy, top-k, top-p and temperature

## What you'll learn

A language model only gives probabilities for the next token; something else has to pick one. You'll see the main ways to pick, work out what temperature does to the numbers, and learn which settings suit code, facts and creative writing.

## Before you start

You should know that a decoder-only model gives a probability for every possible next token ([Encoders, decoders and how they learn](01-encoders-and-decoders.md)). You'll also need **softmax**, the step that turns a list of scores into probabilities that add up to 1, explained in Machine Learning Essentials' [From the perceptron to neural networks](../../machine-learning-essentials/06-neural-networks/01-perceptron-to-mlp.md).

## A slogan that won't stop

Fiifi runs a phone repair kiosk in Prestea. He's set up a small language model to answer customers on WhatsApp and, on slow days, to write lines for his flyers. He asks it for a slogan and gets:

"Fast and fast and fast and fast and fast and..."

He asks again and gets the same slogan, word for word. For a customer asking when the kiosk closes on Saturday, that sameness is just what he'd want. For a flyer it's useless.

The model isn't broken. The few lines of code that turn its probabilities into words, called **decoding**, are doing this.

## From probabilities to one word at a time

During training, the model only learns to give good probabilities (through the cross-entropy loss), and nothing is picked. Picking happens at **inference**, when the trained model is put to work. Then it writes one **token** (a word or a piece of a word) at a time:

```mermaid
flowchart LR
    A["Text so far"] --> B["Model gives a score<br/>for every token"]
    B --> C["Softmax turns scores<br/>into probabilities"]
    C --> D["Decoding rule<br/>picks one token"]
    D --> E["Add it to the text"]
    E --> A
```

The loop stops when the model picks an end-of-text token, or when it hits a limit you set, usually called `max_new_tokens` or `max_tokens`. That limit is a decoding setting too, and Fiifi's slogan only stopped because of it. Change the decoding rule and the same model, with the same weights, writes very different text.

## Greedy decoding: always take the top word

The simplest rule is **greedy decoding**: at every step, pick the token with the highest probability.

Greedy is fast and **deterministic**: the same prompt always gives the same output, which suits Fiifi's closing-time answer. But it has two problems.

First, it can repeat itself. Once a phrase is likely, writing it can make it likely again, and greedy can't step off the loop. Here's a toy version, where a table says which word tends to follow which.

```python
import random

# What the model thinks comes next after each word (a made-up toy table)
next_word = {
    "<s>":      {"fast": 0.6, "cheap": 0.4},
    "fast":     {"and": 0.5, "repairs": 0.3, "</s>": 0.2},
    "cheap":    {"and": 0.5, "repairs": 0.3, "</s>": 0.2},
    "and":      {"fast": 0.4, "cheap": 0.35, "friendly": 0.25},
    "friendly": {"repairs": 0.6, "</s>": 0.4},
    "repairs":  {"</s>": 0.7, "and": 0.3},
}

def write(pick, max_words=8):
    word, out = "<s>", []
    for _ in range(max_words):
        word = pick(next_word[word])
        if word == "</s>":
            break
        out.append(word)
    return " ".join(out)

def greedy(dist):
    return max(dist, key=dist.get)

rng = random.Random(11)
def sample(dist):
    return rng.choices(list(dist), weights=list(dist.values()))[0]

print("greedy: ", write(greedy))
for _ in range(3):
    print("sampled:", write(sample))
# greedy:  fast and fast and fast and fast and
# sampled: fast repairs and cheap repairs
# sampled: fast repairs
# sampled: cheap and fast and friendly
```

"fast" leads to "and" and "and" leads back to "fast", so greedy circles until `max_words` stops it. Sampling escapes by sometimes taking a second or third choice.

Second, picking the best word at each step doesn't always give the best sentence. Say a different model starts a slogan:

| First word | Probability | Best next word | Probability | Whole two words |
|---|---|---|---|---|
| fast | 0.6 | and | 0.35 | 0.6 × 0.35 = 0.21 |
| cheap | 0.4 | repairs | 0.9 | 0.4 × 0.9 = 0.36 |

Greedy takes "fast" because 0.6 beats 0.4, and ends up with a two-word start worth 0.21. "cheap repairs" was worth 0.36, but greedy never looked down that road.

## Beam search: keep a few roads open

**Beam search** fixes the second problem. At each step it extends the \(B\) best partial outputs (\(B\) is the **beam width**) by every possible token and keeps the \(B\) with the highest total probability. With \(B = 2\) in the table above, both "fast" and "cheap" survive step one, and "cheap repairs" wins at step two. With \(B = 1\), beam search is just greedy.

It's the usual choice for translation and speech recognition, where there's one right answer. For open writing it backfires. Holtzman and colleagues showed in 2019 that beam search text from a large model tends to be bland and repetitive, while real human text often isn't the most likely choice at each step.

## Sampling: roll a weighted die

The other road is **sampling**: pick the next token at random, weighted by its probability, so a token with probability 0.42 comes out 42% of the time.

Sampling escapes loops and varies each run, good for slogans. But a real vocabulary has tens of thousands of tokens or more. Most have tiny probabilities, yet together they add up to a fair chunk, so now and then sampling picks a strange one, and the rest of the answer follows it off course.

So greedy is too dull and pure sampling is too wild. The next three settings sit between them.

## Temperature: sharpen or flatten the odds

The model's last layer gives a raw score for each token, called a **logit**. Softmax turns those scores \(z_1, \ldots, z_n\) into probabilities. **Temperature** \(T\) divides every score before softmax:

$$p_i = \frac{e^{z_i / T}}{\sum_{j=1}^{n} e^{z_j / T}}$$

With \(T = 1\) you get the model's own probabilities. Take Fiifi's flyer: "Fiifi's Phone Repairs: fast, cheap and ...". Suppose the model gives these scores for the next word:

| Word | reliable | friendly | quick | honest | local | shiny |
|---|---|---|---|---|---|---|
| Score \(z\) | 2.0 | 1.5 | 1.0 | 0.5 | 0.0 | −1.0 |

At \(T = 1\), raise \(e\) to each score: 7.389, 4.482, 2.718, 1.649, 1.000 and 0.368. They add up to 17.606. Divide each by the total and "reliable" gets \(7.389 / 17.606 \approx 0.42\).

At \(T = 0.5\), the scores are doubled, so the top one becomes 4.0, and \(e^{4.0} = 54.598\) out of a new total of 85.926 gives "reliable" 0.64. A small \(T\) stretches the gaps, and the top word pulls away. At \(T = 2\), the scores are halved, the gaps shrink, and "reliable" drops to 0.29 while "shiny" climbs from 0.02 to 0.06.

That gives the two ends our lecturer described in class:

- As \(T\) gets close to 0, the top word's probability goes to 1. Sampling becomes greedy. At \(T = 0.1\), "reliable" already gets 0.99. (You can't divide by zero, so many servers and APIs treat \(T = 0\) as greedy; in Hugging Face you set `do_sample=False` instead.)
- As \(T\) gets very large, every score gets close to 0 and every word gets about the same probability. Sampling becomes **uniform**: every word equally likely, whatever the model thought.

Temperature never removes a word, so "shiny" keeps a small chance. To cut the tail off, you need top-k or top-p.

## Top-k: only the \(k\) best

**Top-k sampling** keeps the \(k\) most likely tokens, sets every other token to 0, and rescales the survivors so they add up to 1 again. Then it samples.

With \(k = 3\), Fiifi's flyer keeps "reliable", "friendly" and "quick". Their probabilities add up to about 0.83, and dividing each by that gives 0.51, 0.31 and 0.19. "shiny" can never come out.

The weak spot is the fixed \(k\). After "The capital of Ghana is", \(k = 50\) lets in dozens of wrong tokens. For the first word of a story, \(k = 5\) throws away hundreds of fine ones.

Several of us mixed this up in our first quiz with **top-5 accuracy**, a score that counts a classifier's prediction as right if the true answer is among its five best guesses; top-k sampling scores nothing.

## Top-p: keep just enough words

**Top-p sampling**, also called **nucleus sampling**, came out of that same 2019 paper by Holtzman and colleagues. Instead of a fixed number of tokens, it keeps the smallest group of top tokens whose probabilities add up to at least \(p\). That group is the "nucleus". It then rescales and samples, as top-k does.

With \(p = 0.9\), walk down Fiifi's list adding as you go: 0.42, then 0.67, then 0.83, then 0.92. That passes 0.9 at the fourth word, so the nucleus is "reliable", "friendly", "quick" and "honest". With \(p = 0.5\), the running total passes 0.5 at the second word (0.67), so only "reliable" and "friendly" stay.

So the nucleus follows the model's confidence: one token when the model is sure, many when it isn't. That fixes top-k's weak spot.

## Try it in Python

This standard-library script runs the flyer example: softmax at four temperatures, then top-k and top-p on the \(T = 1\) probabilities.

```python
import math

words = ["reliable", "friendly", "quick", "honest", "local", "shiny"]
scores = [2.0, 1.5, 1.0, 0.5, 0.0, -1.0]      # the model's raw scores (logits)

def softmax(z, temperature=1.0):
    exps = [math.exp(s / temperature) for s in z]
    total = sum(exps)
    return [e / total for e in exps]

def show(label, probs):
    print(f"{label:10}", [round(p, 2) for p in probs])

def top_k(probs, k):
    keep = sorted(range(len(probs)), key=lambda i: -probs[i])[:k]
    total = sum(probs[i] for i in keep)
    return [probs[i] / total if i in keep else 0.0 for i in range(len(probs))]

def top_p(probs, p):
    keep, running = [], 0.0
    for i in sorted(range(len(probs)), key=lambda i: -probs[i]):
        keep.append(i)
        running += probs[i]
        if running >= p:          # stop once the kept words cover p of the probability
            break
    total = sum(probs[i] for i in keep)
    return [probs[i] / total if i in keep else 0.0 for i in range(len(probs))]

print(words)
show("T = 1", softmax(scores))
show("T = 0.5", softmax(scores, 0.5))
show("T = 2", softmax(scores, 2))
show("T = 0.1", softmax(scores, 0.1))

probs = softmax(scores)
show("top-k 3", top_k(probs, 3))
show("top-p 0.9", top_p(probs, 0.9))
show("top-p 0.5", top_p(probs, 0.5))
# ['reliable', 'friendly', 'quick', 'honest', 'local', 'shiny']
# T = 1      [0.42, 0.25, 0.15, 0.09, 0.06, 0.02]
# T = 0.5    [0.64, 0.23, 0.09, 0.03, 0.01, 0.0]
# T = 2      [0.29, 0.23, 0.18, 0.14, 0.11, 0.06]
# T = 0.1    [0.99, 0.01, 0.0, 0.0, 0.0, 0.0]
# top-k 3    [0.51, 0.31, 0.19, 0.0, 0.0, 0.0]
# top-p 0.9  [0.46, 0.28, 0.17, 0.1, 0.0, 0.0]
# top-p 0.5  [0.62, 0.38, 0.0, 0.0, 0.0, 0.0]
```

In Hugging Face Transformers, `do_sample=False` is greedy, `num_beams=4` is a beam of 4, and `do_sample=True` turns on `temperature`, `top_k` and `top_p`.

## Which to use when

It depends on whether there's one right answer.

| Job | What you want | Settings to start from |
|---|---|---|
| Code, forms, JSON | small slips break things | greedy, or temperature 0 to 0.2 |
| Factual answers ("When do you close on Saturday?") | the same answer every time | greedy or low temperature |
| Translation, speech to text | the single most likely output | beam search with a small beam |
| Slogans, stories, brainstorming | variety, and no loops | temperature about 0.7 to 1.0, or top-p about 0.9 to 0.95 |

Many API docs suggest changing temperature or top-p, not both, as they pull on the same thing. And a low temperature makes a model consistent, not correct: if its top answer is wrong, greedy gives that wrong answer every time.

## In the course

Decoding came up in two lectures. The first split training (learn the distribution) from inference (pick from it) and contrasted greedy with top-k; the second added temperature, sliding between greedy and uniform. Our first prosit asked each of us to explain decoding strategies in writing, and Quiz 1 tested the terms. Beam search and top-p never came up in a lecture; we met them answering the prosit question. Each group then chose decoding settings in its own code.

- In the third prosit (dictation for hospital doctors with African accents), Group 1 found that with greedy decoding, Whisper-small (an off-the-shelf speech model that writes text one token at a time) sometimes got stuck repeating itself. They switched on temperature fallback: decode at temperature 0, and if the output compresses too well (a sign of repetition) or the model was unsure of its own words, sample again at 0.2, then 0.4, up to 1.0. The word error rate (errors per word of the reference) fell from 0.480 to 0.350. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-3)
- In the first prosit, Group 2 built an English farming-advice model. Their code writes answers greedily (`do_sample=False`, up to 512 new tokens), and they scored 100 test answers from the original model and from their fine-tuned one against reference answers. With greedy decoding there's no dice roll, so any difference in the answers comes from the models. [Group 2's repo](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)
- In the third prosit, Group 3 decoded their own speech model (a recurrent network trained from scratch) two ways. Greedy and a beam of 64, with no language model, gave the same test word error rate: 0.564. In their words, a beam without a language model "gives nothing, because the model's character errors are confident, not near-ties". [Group 3's repo](https://github.com/ASU-MICS-2028/nlp-group-3-prosit-3)

## Revision

**Key points**

- Training shapes the probabilities. Decoding picks a token from them at inference, one step at a time, until an end token or a length limit.
- Greedy is fast and repeatable, but it can loop and can miss a better whole sentence. Beam search fixes the second problem and suits translation and speech.
- Use greedy or low temperature for code and facts, and sampling with temperature or top-p for creative text.

**Definitions**

- **Decoding**: turning the model's next-token probabilities into actual tokens, one step at a time.
- **Greedy decoding**: always picking the most likely next token.
- **Beam search**: keeping the \(B\) most likely partial outputs at each step and extending them all.
- **Sampling**: picking the next token at random, weighted by its probability.
- **Temperature**: a number \(T\) that divides the logits before softmax; below 1 sharpens the distribution, above 1 flattens it.
- **Top-k sampling**: sampling only from the \(k\) most likely tokens, after rescaling them to add up to 1.
- **Top-p (nucleus) sampling**: sampling only from the smallest set of top tokens whose probabilities add up to at least \(p\).

**Practice questions**

1. A model gives three tokens the scores 1.0, 0.0 and 0.0. Work out their probabilities at \(T = 1\) and at \(T = 0.5\).

    ??? note "Answer"
        At \(T = 1\): \(e^{1} = 2.718\) and \(e^{0} = 1\), so the total is 4.718 and the probabilities are about 0.58, 0.21 and 0.21. At \(T = 0.5\) the scores become 2.0, 0.0 and 0.0: \(e^{2} = 7.389\), the total is 9.389, and the probabilities are about 0.79, 0.11 and 0.11. Halving the temperature made the top token more likely.

2. Next-token probabilities are 0.50, 0.20, 0.15, 0.10 and 0.05. Which tokens does top-k keep with \(k = 2\), and which does top-p keep with \(p = 0.8\)? Give the rescaled probabilities for each.

    ??? note "Answer"
        Top-k with \(k = 2\) keeps the first two, 0.50 and 0.20. They add up to 0.70, so they become about 0.71 and 0.29. For top-p, the running total is 0.50, 0.70, then 0.85, which passes 0.8 at the third token. So it keeps 0.50, 0.20 and 0.15, which add up to 0.85 and become about 0.59, 0.24 and 0.18.

3. A classmate writes "top-k is how we measure a model, for example top-5 accuracy". What's wrong, and which decoding setting would you pick for a bot that writes SQL queries?

    ??? note "Answer"
        Top-k sampling is a decoding rule that limits which tokens can be picked next. Top-5 accuracy is a score: a prediction counts as right if the true answer is in the five best guesses. For SQL, use greedy or a temperature close to 0, because one random slip breaks the query.

## Further reading

- [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751), Holtzman and colleagues' 2019 paper that introduced top-p sampling
- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook; chapter 7 covers sampling and temperature, chapter 13 beam search
- [How to generate text](https://huggingface.co/blog/how-to-generate), Hugging Face's post running each method on a real model
- [The Whisper paper](https://arxiv.org/abs/2212.04356) (Radford and colleagues, 2022), which describes the temperature fallback idea Group 1 used
