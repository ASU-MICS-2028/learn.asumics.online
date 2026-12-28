---
title: "Pretraining: learning from raw text at scale"
course: natural-language-processing
topic: transformers-and-llms
order: 3
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 1.md (111:37 to 136:37)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (63:47 to 65:16)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A, question 9)
  - arxiv.org/abs/2001.08361 (Kaplan et al. 2020, section 1.1 and 1.2, equation 1.1)
  - arxiv.org/abs/2203.15556 (Hoffmann et al. 2022, abstract, section 1, Table 1)
  - arxiv.org/abs/2307.09288 (Touvron et al. 2023, Table 2, Table 10)
  - arxiv.org/abs/2107.06499 (Lee et al. 2021, abstract)
  - arxiv.org/abs/2104.08758 (Dodge et al. 2021, abstract)
  - arxiv.org/abs/1801.06146 (Howard and Ruder 2018, section 5)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 (stage5_distilgpt2.py docstring, results/distilgpt2_lora.json)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 (report/latex/main.tex section C2)
---

# Pretraining: learning from raw text at scale

## What you'll learn

How a language model learns from text nobody has labelled, what that text looks like and what goes wrong with it, what the scaling laws say, why few can afford to pretrain, and why starting from a pretrained model helps when you have little data.

## Before you start

You should know what a language model does ([predicting the next word](../02-n-gram-language-models/01-predicting-the-next-word.md)) and how it's scored ([perplexity](../02-n-gram-language-models/02-perplexity.md)). The network is covered in [encoders, decoders and how they learn](01-encoders-and-decoders.md) and [attention and the transformer](02-attention-and-transformers.md). For neural network basics, see Machine Learning Essentials on [the perceptron and MLPs](../../machine-learning-essentials/06-neural-networks/01-perceptron-to-mlp.md) and [transformers](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md).

## A pineapple helpline in Nsawam

Adjoa runs a phone helpline for pineapple farmers around Nsawam. Farmers text questions: when to force flowering, what to do about mealybugs. Over two years she has typed up 300 questions with the answers her extension officers gave.

She wants a model that drafts answers so her two officers can handle more calls. A friend tells her 300 pairs is nothing: a model has to learn English, then farming, then how to answer a question, and 300 examples won't teach it any of that.

He's right if she starts from nothing. But the chatbots people use every day didn't learn English from labelled examples either. Where did that knowledge come from, and can Adjoa borrow it?

## Labels are scarce, text is everywhere

Most machine learning needs labelled data: examples where a person has written down the right answer, such as messages marked "spam" or "not spam". Every labelled sentence costs someone's time, so labelled sets stay small. Unlabelled text (web pages, books, news, forum posts) is everywhere. Our first lecture made this point, then showed the trick that gets round it.

## Self-supervised learning: the text labels itself

**Self-supervised learning** makes the labels out of the data itself. You hide part of a text and ask the model to fill it in. The hidden part is the answer and the rest is the question, so no person labels anything. There are two common ways to hide words:

- Next-word prediction: show the start of a sentence and ask for the next word. GPT-style models learn this way.
- Masked-word prediction: blank out a word in the middle and ask the model to fill it in from both sides. BERT learns this way.

Here's one sentence turned into training examples.

```python
text = "farmers in nsawam plant pineapple after the first rains"
words = text.split()

# Next-word prediction: every position is a question with its answer
for i in range(1, 4):
    print(" ".join(words[:i]), "->", words[i])
print(len(words) - 1, "training examples from one sentence")

# Masked-word prediction: hide one word, keep the rest as the clue
masked = words.copy()
answer = masked[4]
masked[4] = "[MASK]"
print(" ".join(masked), "->", answer)

# farmers -> in
# farmers in -> nsawam
# farmers in nsawam -> plant
# 8 training examples from one sentence
# farmers in nsawam plant [MASK] after the first rains -> pineapple
```

Nine words give eight next-word examples. The public web gives trillions.

To guess well, a model has to pick up grammar (a verb comes next), facts (what farmers plant) and topic ("rains" fits better than "taxes"). Nobody teaches these directly. Lecture 5 came back to this: getting good at the guessing game is what gives the model a useful inner picture of language.

**Pretraining** is this first, long stage, where a model learns from a huge amount of raw text with a self-supervised goal. The result is a **base model** (or pretrained model). The [encoders and decoders lesson](01-encoders-and-decoders.md) shows how the next-word goal becomes a loss the network can learn from.

## What pretraining data looks like

Most pretraining text comes from the web, often via Common Crawl, a non-profit that copies public web pages and gives the copies away. Builders filter it and mix in books, Wikipedia and code. Meta's Llama 2 models were pretrained on 2 trillion tokens (a token is a word or a piece of one).

Raw web text is messy, and the mess goes into the model. Four problems keep coming up.

### The same text, many times

Web pages copy each other. Lee and colleagues looked at C4, a cleaned slice of Common Crawl used to train many models, and found a single 61-word English sentence repeated over 60,000 times. Models trained on such data repeat it back: over 1% of what their models wrote without a prompt was copied word for word from training data. After removing duplicates, the models produced memorised text ten times less often.

### Text you didn't expect

Dodge and colleagues documented what's inside C4. A lot came from places nobody planned for, such as patents and US military websites, and some was test questions from other NLP benchmarks, so a model could later be "tested" on questions it had already read.

### Bias in what's kept and what's thrown away

C4 dropped any page containing a word from a list of rude and offensive words. The same study found this filter removed text from and about minority groups out of proportion to their share, including pages in dialects of English tied to minority identities.

The text that stays carries its writers' habits: the Llama 2 paper found "he" pronouns over-represented in its English data. [What can go wrong with language models](../04-adapting-llms/05-llm-ethics.md) covers the harm that follows.

### Languages left out

The Llama 2 paper lists every language found in at least 0.005% of its pretraining documents. English is 89.70%. The next largest named language, German, is 0.17% (another 8.38% couldn't be identified, partly code). No African language is on the list.

It's the low-resource problem from [building a language model when you have little text](../02-n-gram-language-models/04-a-model-for-a-low-resource-language.md), at the scale of trillions of tokens.

## The scaling laws

Our first lecture told the story of GPT as a run of bets: make the transformer bigger, feed it more web text, and watch the scores rise. It named the "scaling laws" paper; the numbers below come from the papers.

### Kaplan and colleagues, 2020

A team at OpenAI trained many transformer language models and measured their test loss (lower means better prediction; perplexity is built from it). They varied the number of weights N (the numbers the network learns), the tokens of training data D, and the computing used, C.

Loss fell as a **power law** in each, as long as the other two didn't hold it back. A power law means every tenfold increase cuts the same fraction off the loss. Their fit for model size was

$$L(N) = \left(\frac{N_c}{N}\right)^{\alpha_N}, \qquad N_c \approx 8.8 \times 10^{13}, \quad \alpha_N \approx 0.076$$

Here it is across the sizes they trained (up to about 1.5 billion weights, not counting the word-lookup table).

```python
# Kaplan et al. (2020), equation 1.1: test loss from model size alone
N_C, ALPHA_N = 8.8e13, 0.076

def loss(n_params):
    return (N_C / n_params) ** ALPHA_N

previous = None
for n in [1e6, 1e7, 1e8, 1e9]:
    l = loss(n)
    drop = "" if previous is None else f"  ({previous - l:.3f} lower)"
    print(f"{n:>13,.0f} weights: loss {l:.3f}{drop}")
    previous = l
print(f"each 10x keeps {10 ** -ALPHA_N:.1%} of the loss")

#     1,000,000 weights: loss 4.016
#    10,000,000 weights: loss 3.371  (0.645 lower)
#   100,000,000 weights: loss 2.830  (0.541 lower)
# 1,000,000,000 weights: loss 2.376  (0.454 lower)
# each 10x keeps 83.9% of the loss
```

Each tenfold jump cuts the loss by about 16%. The gains keep coming, but each is smaller than the last and costs ten times as much.

Given 10 times more compute, their advice (as the Chinchilla paper later summed it up) was about 5.5 times more weights but only 1.8 times more data.

### Hoffmann and colleagues, 2022: Chinchilla

A team at DeepMind redid the experiment with over 400 models, from 70 million to over 16 billion weights, trained on 5 to 500 billion tokens. Their answer: weights and tokens should grow in equal proportion. Double the model, double the data.

So the big models of the day were undertrained. Most had seen about 300 billion tokens, whatever their size. To test it, DeepMind took the compute budget of their Gopher model (280 billion weights, 300 billion tokens) and spent it on a model four times smaller trained on four times more data. That was Chinchilla: 70 billion weights, 1.4 trillion tokens. It beat Gopher and the larger GPT-3 across many tasks, and being smaller it was cheaper to run.

The paper puts Gopher's training at 5.76 × 10²³ operations, and Chinchilla used the same budget. Divide Chinchilla's tokens by its weights and you get 20 (our sum, not a figure the paper gives); Gopher saw about 1 token per weight.

## Why pretraining is expensive, and who can pay

The Llama 2 paper reports its pretraining time on Nvidia A100 GPUs (graphics chips that do many small sums side by side). The 70-billion-weight model took 1,720,320 GPU hours. On one GPU that's about 196 years; on 1,000 GPUs, about 72 days. The paper estimates 539 tonnes of carbon dioxide for training all four Llama 2 sizes.

Our first lecture tied the rise of these models to the web supplying text in huge amounts and to GPUs, first built for games, making neural networks fast to train. The other side is that only a handful of large companies and well-funded labs can pretrain a big model. Adjoa can't, and nor can most universities.

What changes the picture is that some of them release their trained weights for anyone to download, so, as the Llama 2 paper puts it, others needn't pay the pretraining cost again.

## Base models and fine-tuned models

A base model continues text the way the web would, which isn't the same as answering you ([instruction tuning](../04-adapting-llms/01-instruction-tuning.md) fixes that).

**Fine-tuning** means training a pretrained model a little more on a smaller, targeted set of examples. Most models you've used are a base model plus fine-tuning.

```mermaid
flowchart LR
    W["Trillions of tokens<br/>of raw text"] --> P["Pretraining<br/>(self-supervised)"]
    P --> B["Base model:<br/>continues text"]
    B --> I["Fine-tune on<br/>instructions and answers"]
    B --> D["Fine-tune on<br/>one field's text"]
    I --> C["Chat model"]
    D --> F["Domain model,<br/>e.g. farming"]
```

Fine-tuning on one field's text is [domain adaptation](../04-adapting-llms/04-domain-adaptation.md), and [LoRA](../04-adapting-llms/03-lora.md) does it cheaply. Both keep the next-word goal and change only the data.

## Transfer: why a pretrained start helps with little data

**Transfer learning** means reusing what a model learnt on one task to do better on another. Here the first task is pretraining and the second is whatever you need.

Start from nothing, and Adjoa's 300 examples must teach the model English, pineapples and answering questions. A fresh network with millions of weights would likely memorise 300 answers and talk nonsense on question 301. Start from a pretrained model, and English is already there, with a rough idea of farming because farming is on the web. Her 300 pairs only have to teach her farmers' kind of question and her officers' kind of answer.

Howard and Ruder measured this in 2018. They pretrained a language model on Wikipedia, then fine-tuned it to sort movie reviews into positive and negative. With 100 labelled reviews it did as well as a model trained from scratch on 10 times as many. When it could also read 50,000 unlabelled reviews first, 100 labelled ones matched a scratch model trained on 100 times as many.

Two cautions. Transfer helps most when the new task looks like the pretraining data, so it brings less to a language the web barely holds. And fine-tuning can wear away some of what the model knew (see [domain adaptation](../04-adapting-llms/04-domain-adaptation.md)).

## In the course

In Prosit 1 every group built a language model for a low-resource Ghanaian language, then tuned an English model to one field. Groups 1 and 2 both started from a pretrained model.

- Group 1 ran a small test on a laptop CPU. They took distilgpt2, an 82-million-weight pretrained model, and trained it on 500 farming question-and-answer pairs with LoRA, which adds 147,456 new weights and leaves the original ones frozen. Its perplexity on held-out farming questions fell from 56.08 to 28.13.
- Group 2 wrote down why they didn't train from scratch: 19,509 farming question-and-answer pairs were far too few to learn English and farming together. A pretrained model already has the English, so only the farming has to be learned. [Group 2's repo](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)

## Revision

**Key points**

- Self-supervised learning hides part of raw text and predicts it: the next word (GPT) or a masked word (BERT). No labels needed.
- Web text is duplicated, full of surprises, filtered in ways that drop some groups, and mostly English: 89.70% for Llama 2, with no African language above 0.005%.
- Loss falls as a power law in size, data and compute: each tenfold increase buys the same fraction, so gains shrink as costs grow.
- Kaplan (2020) said to spend extra compute mostly on size. Chinchilla (2022) said grow weights and tokens equally; Chinchilla itself saw about 20 tokens per weight.
- Pretraining Llama 2 70B took 1,720,320 GPU hours, so few can do it, but released weights let anyone start from one.
- A base model continues text. Fine-tuning makes it useful, and a pretrained start lets a small dataset go much further than training from scratch.

**Definitions**

- **Self-supervised learning**: learning from unlabelled data by hiding part of it and predicting the hidden part, so the data supplies its own labels.
- **Pretraining**: the first, long stage of training a language model on a huge amount of raw text with a self-supervised goal.
- **Base model**: a model after pretraining and before fine-tuning; it continues text rather than following requests.
- **Scaling law**: a measured rule for how a model's loss changes as its size, data or compute grows.
- **Fine-tuning**: training a pretrained model further on a smaller, targeted dataset.
- **Transfer learning**: reusing what a model learnt on one task to do better on another.

**Practice questions**

1. Turn the sentence "the trotro leaves the station when it is full" into next-word training examples. How many do you get, and who labelled them?

    ??? note "Answer"
        Eight: "the -> trotro", "the trotro -> leaves", and so on up to "the trotro leaves the station when it is -> full". Every word after the first is the answer for the words before it. Nobody labelled them: the text supplies its own answers, which is what makes it self-supervised.

2. A fixed budget could train either a 200-billion-weight model on 400 billion tokens or a 50-billion-weight model on 1.6 trillion tokens. Using six operations per weight per token, check the budgets match. Which would Chinchilla's authors pick, and why?

    ??? note "Answer"
        Both come to 4.8 × 10²³ (6 × 200 billion × 400 billion, and 6 × 50 billion × 1.6 trillion). The first model sees 2 tokens per weight, the second 32. Chinchilla saw about 20, so the first is badly undertrained and the second much closer. They'd pick the smaller one, which is also cheaper to run.

3. Adjoa's friend says that since big models are pretrained mostly on English web text, starting from one won't help her helpline. Where is he wrong, and where does he have a point?

    ??? note "Answer"
        He's wrong for her case: her pairs are in English and the web has plenty of farming text, so a pretrained model already knows the language and something of the topic. Her 300 pairs only teach the style of her questions and answers. He'd have a point if her farmers wrote in Twi or Ga, which barely appear in pretraining data (neither reached 0.005% in Llama 2's), so the model would bring much less.

## Further reading

- [Speech and Language Processing, chapter 7: transformers and pretraining](https://web.stanford.edu/~jurafsky/slp3/7.pdf), Jurafsky and Martin's free textbook chapter
- [Scaling laws for neural language models](https://arxiv.org/abs/2001.08361), Kaplan and colleagues, 2020
- [Training compute-optimal large language models](https://arxiv.org/abs/2203.15556), Hoffmann and colleagues, 2022 (the Chinchilla paper)
- [Deduplicating training data makes language models better](https://arxiv.org/abs/2107.06499), Lee and colleagues on repeated text in C4
- [Documenting large webtext corpora](https://arxiv.org/abs/2104.08758), Dodge and colleagues on what's inside C4
- [Universal language model fine-tuning for text classification](https://arxiv.org/abs/1801.06146), Howard and Ruder on transfer with little labelled data
- [Llama 2: open foundation and fine-tuned chat models](https://arxiv.org/abs/2307.09288), with its training languages and compute
- [Hugging Face LLM course, chapter 1](https://huggingface.co/learn/llm-course/chapter1/1), a free introduction
