---
title: "Instruction tuning: teaching a model to follow requests"
course: natural-language-processing
topic: adapting-llms
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (66:21 to 78:21)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 6.md (11:52 to 14:07)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 4.md (68:57 to 71:41)
  - KB/ashesi/notes/Natural Language Processing/Discussions/ProSit 2 Quiz Preparation.md (01:20 to 05:06, evidence it was examined)
  - School/Natural Language Processing/Grad NLP Prosit 1.docx.pdf (Section A, instruction tuning question)
  - SLP3 chapter 8, Post-training (draft of 19 August 2026)
  - Ouyang et al. 2022, arxiv.org/abs/2203.02155 (InstructGPT, section 3)
  - Wei et al. 2021, arxiv.org/abs/2109.01652 (FLAN, sections 2 and 4.2)
  - Wang et al. 2022, arxiv.org/abs/2212.10560 (Self-Instruct)
  - Zhou et al. 2023, arxiv.org/abs/2305.11206 (LIMA)
  - Touvron et al. 2023, arxiv.org/abs/2307.09288 (Llama 2, section 3.1)
  - Gudibande et al. 2023, arxiv.org/abs/2305.15717
  - Chung et al. 2022, arxiv.org/abs/2210.11416 (Flan-T5)
  - Shi et al. 2024, arxiv.org/abs/2405.14394
  - github.com/tatsu-lab/stanford_alpaca (README)
  - huggingface.co/docs/transformers chat templating pages; Qwen/Qwen2.5-1.5B-Instruct tokenizer_config.json
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 (README.md line 22, stage5_distilgpt2.py, results/distilgpt2_lora.json)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 (nlp-group-2-prosit-1/report/latex/main.tex line 581)
---

# Instruction tuning: teaching a model to follow requests

## What you'll learn

Why a pretrained model answers a request with more text instead of doing it, how training on request and answer pairs fixes that, how chat models mark who is speaking, where the pairs come from, why the loss usually counts only the answer, and what this training can't do.

## Before you start

You should know what pretraining does: a model learns to predict the next token from huge amounts of raw text ([pretraining and scale](../03-transformers-and-llms/03-pretraining-and-scale.md)). It helps to know how a model picks words when it writes ([decoding](../03-transformers-and-llms/04-decoding.md)) and what a token is ([tokens and word vectors](../01-language-and-computers/02-tokens-and-word-vectors.md)). The network itself is covered in the [machine learning course's transformer lesson](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md).

## A shop assistant that won't answer

Kobina sells safety boots, helmets and reflective vests to mine workers in Tarkwa. Most orders come by WhatsApp, and he spends his evenings typing the same replies. A friend puts a small open language model on a laptop and they try it:

> Write a short WhatsApp message telling customers the new helmets have arrived.

The model replies:

> Write a short WhatsApp message telling customers the shop will close early on Friday. Write a short WhatsApp message thanking customers for their orders. Write a

It hasn't written the message. It has written more requests like Kobina's, as if finishing a list of exercises. The model isn't broken: it's doing what it was trained to do. So what extra training turns it into something that answers?

## Why a base model continues instead of answering

A **base model** has been pretrained and nothing more. It saw billions of words of web pages, books and code and learned to guess the next token. That's its whole skill: given some text, what usually comes next?

On the web, a line like Kobina's request is often followed by another like it, in a worksheet or a list of writing prompts. So "more requests" is a sensible guess. OpenAI's InstructGPT paper starts from this problem: making a model bigger doesn't make it better at doing what the user meant.

Our class met this in two lectures: a model that just carries on your request, instead of doing it, isn't helpful.

## Supervised fine-tuning on instruction and response pairs

The fix is to keep training the model, but on a different kind of text: thousands of examples where each one is a request followed by a good answer. Kobina's helmet request, for instance, would be paired with "Good news! New safety helmets are in at the shop. Come by any day this week."

Then you train the model on these pairs with the same task as before: predict the next token. The lecturer stressed this most. The objective doesn't change, only the data does, and now every piece of training text has the shape "request, then the answer to it".

This is called **instruction tuning**. It is also called **supervised fine-tuning**, or **SFT**. "Fine-tuning" means taking a trained model and training it a bit more on new data. "Supervised" because every example comes with a right answer that comes with the data.

```mermaid
flowchart LR
    R["Raw text<br/>(web, books, code)"] --> B["Base model<br/>continues text"]
    P["Instruction and<br/>response pairs"] --> S["Supervised<br/>fine-tuning"]
    B --> S
    S --> I["Instruction model<br/>answers requests"]
    I -.-> A["Alignment with<br/>preferences (next lesson)"]
```

The surprising part is that the model learns more than the tasks in its training set. The FLAN paper from Google rewrote 62 existing language datasets as plain-English instructions, with ten templates per dataset, and fine-tuned a 137-billion-parameter model on them. Tested on kinds of task it had never trained on, it beat its untuned self, and beat GPT-3 asked with no examples on 20 of 25 tasks.

## Chat templates and roles

A chat model must know where your message ends, where its own answer starts, and what the business told it beforehand. All of that has to fit into one string of tokens, because that's all a language model reads.

A **chat template** is the fixed layout that turns a conversation into that string. Each message gets a **role**:

- `system`: instructions from whoever set the model up, such as "You answer questions for a safety-gear shop in Tarkwa". The person chatting usually doesn't see it.
- `user`: what the person typed.
- `assistant`: the model's reply.

In code and in training files, a conversation is usually stored as a list of messages in JSON. Here is one training example for Kobina's assistant:

```json
{"messages": [
  {"role": "system", "content": "You answer questions for a safety-gear shop in Tarkwa."},
  {"role": "user", "content": "Do you have size 44 boots?"},
  {"role": "assistant", "content": "Yes, size 44 is in stock."}
]}
```

Before the model sees it, the template turns that list into one string with special marker tokens. Many open models use a layout called ChatML, where each turn sits between `<|im_start|>` and `<|im_end|>`; the code further down prints this example in that form.

When the model is in use, the software stops the string just after `<|im_start|>assistant` and lets the model write. Because every training example ended its answer with `<|im_end|>`, the model learns to write that marker when it's done, and the software stops there. Lecture 4 made the same point: labels like these are in the training text, but nobody chatting types them.

Each model family marks turns its own way. Hugging Face's documentation warns that the template must match the one the model was trained with, or you get poor or odd output, so libraries store each model's template with its tokeniser.

## Where the instruction data comes from

Someone has to produce thousands of good request and answer pairs. There are three main ways.

### People write them

For InstructGPT, OpenAI hired about 40 contractors to write prompts and to write the answers they wanted for both their own prompts and real ones sent to OpenAI's API. The fine-tuning set had about 13,000 training prompts. Meta's Llama 2 team stopped after 27,540 examples written through annotation vendors. They found that fewer, better examples of their own beat millions from other people's datasets.

Human-written data is the most trusted and the most expensive.

### Existing datasets, rewritten as instructions

The FLAN approach wraps each example of an existing labelled dataset in an instruction: a sentiment dataset becomes "Is this review positive or negative?" plus the label. These are often called **FLAN-style collections**. A later Google version (Chung and colleagues, 2022) used 1,800 tasks. It's cheap and covers many tasks, but the answers are often short labels, so on its own it doesn't teach long, chatty replies.

### A model writes them

Self-Instruct starts from 175 tasks written by people, asks a model to invent new instructions and answers, filters out bad and near-copy ones, and fine-tunes on the rest. With GPT-3 it made about 52,000 instructions. Stanford's Alpaca used the idea with a newer OpenAI model to make 52,000 examples for a 7-billion-parameter LLaMA model. It's cheap, but the student rarely gets better than the model that wrote its data, and licences follow the data: Alpaca's dataset is CC BY-NC 4.0, research use only.

## Counting the loss only on the response

In pretraining, the model is scored on every token. In instruction tuning, the usual choice is to score it only on the assistant's reply. The system message is the same in every example, and the user's question will always be given, never written by the model. Counting those tokens spends training effort on predicting customers' questions, when we want the model to learn what follows them.

The **loss** is the number training tries to make smaller. For a language model it's the average of \(-\ln p\) over the tokens being scored, where \(p\) is the probability the model gave the right next token. Write \(A\) for the set of positions in the assistant's answer:

$$
\text{loss} = -\frac{1}{|A|} \sum_{t \in A} \ln p(x_t \mid x_1, \ldots, x_{t-1})
$$

The model still reads the whole conversation, so each answer token is predicted with the question in view. Only the sum skips the prompt. In practice each prompt token gets a label the loss ignores (\(-100\) in PyTorch). The Llama 2 paper does exactly this, and Jurafsky and Martin's textbook teaches it this way.

Here it is in Python, with Kobina's conversation and some made-up probabilities. To keep it readable, each space-separated piece stands in for a token.

```python
import math

messages = [
    {"role": "system", "content": "You answer questions for a safety-gear shop in Tarkwa."},
    {"role": "user", "content": "Do you have size 44 boots?"},
    {"role": "assistant", "content": "Yes, size 44 is in stock."},
]

def render(messages):
    """Turn the list of turns into one string, ChatML style."""
    return "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)

text = render(messages)
print(text, end="")
# <|im_start|>system
# You answer questions for a safety-gear shop in Tarkwa.<|im_end|>
# <|im_start|>user
# Do you have size 44 boots?<|im_end|>
# <|im_start|>assistant
# Yes, size 44 is in stock.<|im_end|>

# Everything up to the start of the assistant's turn is the prompt.
prompt = render(messages[:-1]) + "<|im_start|>assistant\n"
answer = text[len(prompt):]

# Pretend each space-separated piece is one token (real tokenisers cut finer).
prompt_tokens = prompt.split()
answer_tokens = answer.split()
labels = [-100] * len(prompt_tokens) + answer_tokens   # -100 means "no loss here"
# labels is what a trainer is given alongside the text

print(len(prompt_tokens), "prompt tokens, no loss")   # 18 prompt tokens, no loss
print(len(answer_tokens), "answer tokens:", answer_tokens)
# 6 answer tokens: ['Yes,', 'size', '44', 'is', 'in', 'stock.<|im_end|>']

# Made-up probabilities the model gives each answer token, before training
probs = [0.05, 0.30, 0.10, 0.60, 0.40, 0.20]
loss = -sum(math.log(p) for p in probs) / len(probs)
print(f"loss on the answer: {loss:.2f}")             # loss on the answer: 1.59
```

Of the 24 pieces, 18 carry no loss. Training pushes up the six probabilities in `probs` and nothing else.

Masking is a default, not a law. Shi and colleagues found that keeping loss on the instruction can help when instructions are long and answers short, or when there are few training examples.

## What instruction tuning can't do

The LIMA authors argue that instruction tuning changes how a model behaves far more than what it knows. Their paper from Meta fine-tuned a 65-billion-parameter LLaMA model on just 1,000 carefully chosen examples, and people judged its answers as good as or better than GPT-4's in 43% of cases. The authors' explanation: nearly all of a model's knowledge comes from pretraining, and instruction tuning mostly teaches it which style and format to answer in.

The flip side: if the base model doesn't know Tarkwa's bus times, instruction tuning gives it a polite format for making them up. Gudibande and colleagues found the same when they fine-tuned open models on ChatGPT's answers: crowd workers rated the copies close to ChatGPT, but careful tests showed they had picked up its style, not its facts.

Some other limits:

- The model learns only behaviours that are in the data. If no example ever says "I don't know" or "that's not something this shop can help with", the model won't learn to say it.
- An instruction-tuned model follows harmful requests as readily as helpful ones, and can still state wrong things confidently. Teaching it which of several answers people prefer is the job of the [next lesson on alignment](02-alignment-rlhf-and-dpo.md).

Teaching a model a whole field, such as farming, is [domain adaptation](04-domain-adaptation.md), and doing either cheaply is the [LoRA lesson](03-lora.md).

## In the course

Instruction tuning came up in Lectures 5 and 6 and was a Section A question in the first two prosits and came up in the second quiz. The first prosit also had each group adapt an English language model to one field, which meant choosing a starting model and a training format.

- Group 1 tested loss masking directly. In a small laptop run they trained a base model (distilgpt2) on farming question and answer pairs laid out as plain "Question: ... Answer: ..." text, once with loss on every token and once on the answer only. On 222 held-out questions, perplexity on the answers alone was 30.0 for the all-tokens model and 29.09 for the answer-only one, almost the same. On the full text, questions included, the answer-only model scored 51.39, nearly double the all-tokens model's figure, which fits: it was never trained to predict the questions. Their repo isn't linked here yet.
- Group 2 started from an instruction-tuned model, Qwen2.5-1.5B-Instruct, and laid out each farming example with that model's own chat template: a fixed system prompt, the farmer's question as the user turn and the reference answer as the assistant turn. They counted the loss only on the answer tokens. [Group 2's repo](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)

## Revision

**Key points**

- A base model only continues text. Given a request, it often writes more text like the request instead of answering it.
- Instruction tuning (supervised fine-tuning, SFT) keeps the next-token objective and changes the data to request and answer pairs.
- A chat template turns a list of system, user and assistant messages into one string with marker tokens. Use the template the model was trained with.
- Instruction data comes from people (best, costliest), from labelled datasets rewritten as instructions (FLAN-style), or from another model (cheap, but it copies that model's limits and licence).
- The loss is usually counted only on the assistant's reply. The model still reads the prompt.
- Instruction tuning mostly teaches style and format (LIMA's view); it doesn't add new facts reliably. It doesn't stop the model making things up or following harmful requests.

**Definitions**

- **Base model**: a model that has been pretrained on raw text and not trained any further.
- **Instruction tuning**: fine-tuning a model on request and answer pairs so it learns to follow requests.
- **Supervised fine-tuning (SFT)**: another name for instruction tuning; each example comes with its answer.
- **Chat template**: the fixed layout that turns a conversation into one string, with markers where each message starts and ends.
- **Role**: the label on each message in a chat: system (set-up instructions), user (the person) or assistant (the model).
- **FLAN-style collection**: existing labelled datasets rewritten as plain-language instructions.
- **Loss masking**: leaving prompt tokens out of the loss so training scores only the answer.

**Practice questions**

1. Kobina's friend fine-tunes the base model on 2,000 of his old WhatsApp chats, and it now answers stock questions well. A customer asks, "Is the Tarkwa to Bogoso road open today?" and it answers confidently. Why shouldn't Kobina trust it, and what would you add to the training data?

    ??? note "Answer"
        Instruction tuning taught the model how to answer, not what is true today. Road news isn't in the chats and changes daily, so the model is making up a plausible reply in the shop's style. Add examples where the assistant says it doesn't know or that the shop can't help with that, so it learns that behaviour too.

2. You train on chat examples where every system message is the same 30-token paragraph, and the questions and answers are about 10 tokens each. Without loss masking, roughly what share of the scored tokens are the system message, and why is that a problem?

    ??? note "Answer"
        Each example has about 50 scored tokens and 30 of them (60%) are the system message. Most of the training signal goes into predicting a paragraph that is identical in every example, and only a fifth into the answers you care about. Masking the prompt puts all of the signal on the answers.

3. A classmate sends an instruction-tuned model plain text like "Question: ... Answer:" instead of using its chat template. The answers ramble and sometimes run into a made-up next question. Why?

    ??? note "Answer"
        The model learnt to answer inside its own chat template, with marker tokens for the start of its turn and the end of its answer. Without those markers it falls back towards its base-model habit of continuing text, and it never writes the end marker that tells the software to stop. Use the tokeniser's chat template so the layout matches training.

## Further reading

- [Speech and Language Processing, chapter 8: Post-training](https://web.stanford.edu/~jurafsky/slp3/8.pdf), Jurafsky and Martin's free chapter on instruction tuning and what follows it
- [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155), Ouyang and colleagues (InstructGPT), section 3 for the supervised step
- [Finetuned language models are zero-shot learners](https://arxiv.org/abs/2109.01652), Wei and colleagues (FLAN)
- [LIMA: less is more for alignment](https://arxiv.org/abs/2305.11206), Zhou and colleagues on how little data instruction tuning needs
- [Hugging Face LLM course: supervised fine-tuning](https://huggingface.co/learn/llm-course/chapter11/1), a free hands-on walkthrough including chat templates
- [Chat templates in Transformers](https://huggingface.co/docs/transformers/main/en/chat_templating), how roles become a model's input
