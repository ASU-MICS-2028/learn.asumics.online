---
title: "Fine-tuning cheaply with LoRA"
course: natural-language-processing
topic: adapting-llms
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 5.md (80:07 to 87:29)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 6.md (15:30 to 51:24)
  - Hu et al. 2021, LoRA
  - Dettmers et al. 2023, QLoRA
  - Liu et al. 2024, DoRA
  - Rajbhandari et al. 2019, ZeRO, 16 bytes per weight for mixed-precision Adam
  - huggingface.co/Qwen/Qwen2.5-1.5B-Instruct and Qwen/Qwen2.5-0.5B config.json (layer sizes)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-1 nlp-group-2-prosit-1/section_c_agriculture_llm/Agriculture_LLM.ipynb (cells 1, 8)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-1 stage5_domain.py, results/stage5_domain.json
---

# Fine-tuning cheaply with LoRA

## What you'll learn

Why changing every weight in a large language model costs so much, and how LoRA trains two thin matrices instead. You'll count its weights by hand and in Python, find the rank where it stops saving anything, and meet merging, QLoRA and DoRA.

## Before you start

You should know that a layer multiplies its input by a matrix of weights, and that training nudges them using gradients. [From perceptron to MLP](../../machine-learning-essentials/06-neural-networks/01-perceptron-to-mlp.md) and [Backpropagation](../../machine-learning-essentials/06-neural-networks/02-backpropagation.md) in Machine Learning Essentials cover both. [Instruction tuning](01-instruction-tuning.md) helps too, since LoRA is the usual cheap way to do it.

## A model that won't fit

Dzifa works for a savings and loans company in Akatsi. She wants a language model that drafts replies to customers' messages about mobile money and loan dates in the company's own short, polite style. She has a few thousand old messages with the replies staff sent, and an open model with 1.5 billion weights.

She opens a notebook on a free cloud GPU with about 15 GB of memory and starts ordinary fine-tuning, updating every weight. It runs out of memory before the first step finishes.

Her model is only 3 GB on disk. Why doesn't it fit in 15 GB, and how can she train it anyway?

## What full fine-tuning really costs

When you train a layer, each weight \(W\) gets a gradient \(\nabla W\) of exactly the same shape, and the update is

$$W_{\text{new}} = W - \eta \, \nabla W$$

where \(\eta\) is the learning rate. In full fine-tuning, every weight gets a gradient and an update, and each costs memory several times over. The usual set-up (16-bit weights with the Adam optimiser) needs about 16 bytes per trained weight: 2 for the weight, 2 for its gradient, and 12 for Adam's 32-bit copy of the weight and the two running averages it keeps for each one.

For Dzifa's 1.5 billion weights, that's \(1.5 \times 10^9 \times 16 = 24\) GB before the model has read a single message. Her 15 GB card never had a chance, and each fine-tuned copy would be a whole new 3 GB model.

## The low-rank idea

The lecture's name for the fix is **parameter-efficient fine-tuning** (PEFT): train only a small set of weights and leave the rest alone. The best-known way to do it is LoRA, short for **low-rank adaptation**, from Hu and colleagues (2021). Fine-tuning moves every weight, but Hu and colleagues guessed that the change it makes is usually simple. Dzifa's model already knows English and money; her company's tone barely touches most of that. If they're right, the change \(\Delta W\) added to each matrix can be written with far fewer numbers.

LoRA freezes the original matrix \(W\) and learns the change as a product of two thin matrices:

$$W' = W + \Delta W = W + BA$$

If \(W\) has \(d\) rows and \(k\) columns, then:

- \(B\) has \(d\) rows and \(r\) columns;
- \(A\) has \(r\) rows and \(k\) columns;
- \(r\), the **rank**, is a small number you choose, like 4 or 8 or 16.

A \(d \times r\) matrix times an \(r \times k\) matrix is \(d \times k\), the same shape as \(W\), so the two can be added.

The layer's output for an input \(x\) becomes

$$h = Wx + BAx$$

Only \(A\) and \(B\) get gradients. \(W\) never changes, so it needs no gradient or optimiser memory. (In the lecture we wrote the input as a row, \(h = xW + xAB\), so \(A\) and \(B\) swap places; it's the same idea.)

```mermaid
flowchart LR
    x["input x<br/>(k numbers)"] --> W["W, frozen<br/>d × k"]
    x --> A["A, trained<br/>r × k"]
    A --> B["B, trained<br/>d × r"]
    W --> plus(("+"))
    B --> plus
    plus --> h["output h<br/>(d numbers)"]
```

\(A\) begins with small random numbers and \(B\) begins as all zeros, so \(BA\) is zero on the first step. The adapted model starts out as exactly the original.

## Counting the weights

Take a matrix with \(d = 600\) rows and \(k = 400\) columns (real ones are bigger, but the sums work the same).

The full matrix holds \(600 \times 400 = 240{,}000\) weights, and full fine-tuning trains all of them. With LoRA at rank \(r = 4\), \(B\) is \(600 \times 4 = 2{,}400\) weights and \(A\) is \(4 \times 400 = 1{,}600\), so 4,000 train instead of 240,000, under 2% of the matrix. In general, LoRA trains

$$r \times (d + k)$$

weights per matrix, while the matrix itself has \(d \times k\).

### When LoRA stops saving

At some rank, \(A\) and \(B\) hold as many weights as \(W\) and you've gained nothing. Set the two counts equal:

$$r \times (d + k) = d \times k \quad\Longrightarrow\quad r = \frac{d \times k}{d + k}$$

For this matrix, \(r = 240{,}000 / 1{,}000 = 240\). Check it: \(B\) is \(600 \times 240 = 144{,}000\) and \(A\) is \(240 \times 400 = 96{,}000\), which add to 240,000. Any rank at or above 240 costs as much as full fine-tuning, or more.

We worked the same sum on a different matrix in the lecture. In practice people use ranks of 4 to 64 on matrices with thousands of rows, far below break-even.

### Try it in Python

This stdlib counter does the 600 by 400 matrix, then whole models, using layer sizes from two real models' published settings (see "In the course").

```python
def lora_params(d, k, r):
    """Weights in B (d x r) plus A (r x k)."""
    return r * (d + k)

def break_even(d, k):
    """The rank at which B and A hold as many weights as W itself."""
    return d * k / (d + k)

# One matrix: 600 rows, 400 columns
d, k = 600, 400
print(f"full matrix: {d * k:,} weights, break-even rank {break_even(d, k):.0f}")
for r in [4, 8, 240, 300]:
    n = lora_params(d, k, r)
    print(f"rank {r:>3}: {n:>7,} weights ({100 * n / (d * k):.1f}% of the full matrix)")
# full matrix: 240,000 weights, break-even rank 240
# rank   4:   4,000 weights (1.7% of the full matrix)
# rank   8:   8,000 weights (3.3% of the full matrix)
# rank 240: 240,000 weights (100.0% of the full matrix)
# rank 300: 300,000 weights (125.0% of the full matrix)

# A whole model: LoRA on every attention and MLP matrix in each layer.
# Each matrix is (inputs, outputs). Sizes come from the model's config.json.
def layer_matrices(hidden, kv, mlp):
    return [(hidden, hidden), (hidden, kv), (hidden, kv), (hidden, hidden),  # q, k, v, o
            (hidden, mlp), (hidden, mlp), (mlp, hidden)]                     # gate, up, down

def count(matrices, layers, r, dora=False):
    total = sum(lora_params(i, o, r) for i, o in matrices)
    if dora:
        total += sum(o for i, o in matrices)   # one length per output
    return total * layers

qwen_1_5b = layer_matrices(hidden=1536, kv=256, mlp=8960)
print(f"Qwen2.5-1.5B, rank 16, 28 layers: {count(qwen_1_5b, 28, 16):,}")

qwen_0_5b = layer_matrices(hidden=896, kv=128, mlp=4864)
for r in [2, 8, 32]:
    print(f"Qwen2.5-0.5B, rank {r:>2}, 16 layers: {count(qwen_0_5b, 16, r):,}")
print(f"Qwen2.5-0.5B, DoRA rank 8, 16 layers: {count(qwen_0_5b, 16, 8, dora=True):,}")
# Qwen2.5-1.5B, rank 16, 28 layers: 18,464,768
# Qwen2.5-0.5B, rank  2, 16 layers: 733,184
# Qwen2.5-0.5B, rank  8, 16 layers: 2,932,736
# Qwen2.5-0.5B, rank 32, 16 layers: 11,730,944
# Qwen2.5-0.5B, DoRA rank 8, 16 layers: 3,135,488
```

The k and v matrices are narrow ("kv") because these models share key and value heads across several query heads.

## Choosing the rank and alpha

### Rank

A higher rank lets \(BA\) describe a more complicated change. Too low, and the adapter can't hold the change your task needs. Too high, and you head back towards full fine-tuning. Hu and colleagues found very small ranks often did as well as larger ones, which backed up their guess that the useful change is simple. Start at 8 or 16, try one lower and one higher, and keep whichever scores best on your validation set (never the test set).

### Alpha

LoRA doesn't add \(BA\) as it is. It scales it:

$$h = Wx + \frac{\alpha}{r} BAx$$

\(\alpha\) (alpha) is a fixed number you set. Dividing by \(r\) means you need to retune less when you change the rank. The paper set \(\alpha\) once and didn't tune it. A common habit today is \(\alpha = 2r\) (rank 16 with alpha 32), a scale of 2.

Libraries differ. Hugging Face's PEFT takes `r` and `lora_alpha` and works out \(\alpha / r\) for you; Apple's MLX takes the scale itself.

## Which layers get adapters

In each transformer layer, the attention part has four matrices: query, key, value and output (often called `q_proj`, `k_proj`, `v_proj` and `o_proj`). In the feed-forward part (the MLP) of most recent models there are three more: `gate_proj`, `up_proj` and `down_proj`. You choose which get an \(A\) and \(B\); the rest stay frozen with no adapter.

The original LoRA paper mostly adapted only the query and value matrices, to keep the count tiny. The QLoRA paper later found adapters on all of them were needed to match full fine-tuning, so many recipes now adapt all seven. The count stays small: at rank 16 on a 1.5-billion-weight model it's about 18 million weights, around 1%, as the code shows. The token embeddings and the final output layer are usually left frozen.

## Saving, switching and merging adapters

After training, you save only \(A\) and \(B\) for every adapted matrix. That file is the **adapter**. Eighteen million weights in 16-bit is about 37 MB, against 3 GB for the whole model. Dzifa can keep one base model and a folder of small adapters (customer replies, loan reminders, complaints) and switch on whichever she needs. In our lecture someone asked whether you could keep adding adapters. You can: people train one per field and turn them on or off.

If she wants only one behaviour in production, she can **merge** the adapter back in:

$$W_{\text{merged}} = W + \frac{\alpha}{r} BA$$

Work that sum once and throw \(A\) and \(B\) away. The merged model has the original's shape, so it runs just as fast. Hu and colleagues list this as a main selling point: no extra delay at inference time, unlike older adapter methods that added new layers.

## QLoRA: freeze the model in 4 bits

LoRA cuts the gradient and optimiser memory, but the frozen \(W\) still takes 2 bytes per weight: 130 GB for a 65-billion-weight model.

QLoRA (Dettmers and colleagues, 2023) stores the frozen weights in 4 bits, half a byte each, and trains ordinary 16-bit LoRA adapters on top. Each 4-bit weight is turned back into 16 bits just long enough to do its multiplication. Its tricks include a 4-bit format called NormalFloat (NF4), built for weights that cluster around zero, and storing the 4-bit blocks' scaling constants in fewer bits too (double quantisation).

With these, it fine-tuned a 65-billion-weight model on a single 48 GB GPU. Reach for QLoRA when the frozen model itself won't fit in 16 bits. Dzifa's 1.5-billion-weight model fits at 3 GB, so plain LoRA is enough for her.

## DoRA: train length and direction apart

Think of the weights that feed one output of a layer as an arrow, with a length and a direction. Liu and colleagues (2024) found that full fine-tuning and LoRA change these two in different patterns. **DoRA** (weight-decomposed low-rank adaptation) trains them separately:

$$W' = m \cdot \frac{W + BA}{\lVert W + BA \rVert}$$

The direction is \(W + BA\) squeezed to length 1, updated by an ordinary LoRA pair. The length \(m\) is a trained vector with one number per output (the paper writes the matrix the other way round, so it says per column), which is why the DoRA line in the code adds the output sizes. Like LoRA, it merges back into one matrix, so it adds nothing at inference time. The paper reports it beating LoRA at the same rank on several tasks.

## In the course

In our first prosit, each group built a language model for a low-resource Ghanaian language, then tuned an English model to one field. The lecture taught the low-rank maths, the counting and switching adapters; alpha, merging, QLoRA and DoRA weren't lectured, and the groups picked ranks, alphas and layers themselves.

- Group 2 tuned Qwen2.5-1.5B-Instruct with LoRA at rank 16 and alpha 32 on all seven matrices. Their notebook prints 18,464,768 trainable weights out of 1,562,179,072 (1.1820%), exactly what the counter above gives. [Group 2's repo](https://github.com/ASU-MICS-2028/nlp-group-2-prosit-1)
- Group 1 used LoRA at ranks 2, 8 and 32 and DoRA at rank 8 in 16 of Qwen2.5-0.5B's 24 layers, with a fixed scale of 20.0. Their results file gives 0.733, 2.933, 11.731 and 3.135 million trained weights. Their script doesn't say which matrices get adapters, but the counter matches all four counts only with all seven adapted, so that's almost certainly what MLX did. In the same way, DoRA's extra 0.2 million matches the output sizes exactly, so it's almost certainly the length vector.

What these adapters did to each model's skill in its field, and what it cost elsewhere, is the subject of [Adapting a model to one field without breaking it](04-domain-adaptation.md).

## Revision

**Key points**

- Full fine-tuning updates every weight and, with 16-bit weights and Adam, needs about 16 bytes per weight, so a 1.5-billion-weight model needs about 24 GB before it reads any text.
- LoRA freezes each weight matrix \(W\) (\(d \times k\)) and learns the change as \(BA\), with \(B\) of size \(d \times r\) and \(A\) of size \(r \times k\).
- LoRA trains \(r(d + k)\) weights per matrix instead of \(dk\). It stops saving anything at the break-even rank \(r = dk/(d + k)\).
- The update is scaled by \(\alpha / r\), so you need to retune less when you change the rank. Libraries take either alpha or the scale itself.
- An adapter is a small file. You can switch adapters on one base model, or merge one into \(W\) so inference costs nothing extra.
- QLoRA stores the frozen model in 4 bits under 16-bit adapters. DoRA trains a length vector plus a LoRA-updated direction.

**Definitions**

- **Parameter-efficient fine-tuning (PEFT)**: adapting a model by training only a small set of weights and freezing the rest.
- **LoRA (low-rank adaptation)**: freezing the pretrained weights and training a low-rank update \(BA\) for chosen matrices.
- **Rank**: the inner size \(r\) shared by \(B\) and \(A\); it limits how complicated the learned change can be.
- **Alpha**: a fixed number that sets the scale \(\alpha / r\) applied to \(BA\).
- **Adapter**: the saved \(A\) and \(B\) matrices for one task, loaded on top of the frozen base model.
- **QLoRA**: LoRA on top of a base model stored in 4 bits.
- **DoRA**: weight-decomposed low-rank adaptation, which trains each weight's length and direction separately.

**Practice questions**

1. A weight matrix is 1,024 by 1,024. How many weights does LoRA train at rank 8, what share of the matrix is that, and at what rank does LoRA stop saving anything?

    ??? note "Answer"
        LoRA trains \(8 \times (1{,}024 + 1{,}024) = 16{,}384\) weights. The matrix holds \(1{,}024 \times 1{,}024 = 1{,}048{,}576\), so that's about 1.6%. The break-even rank is \(1{,}048{,}576 / 2{,}048 = 512\).

2. Group 2 used rank 16 with alpha 32. What scale multiplies \(BA\)? If they moved to rank 64 and kept alpha at 32, what would the scale be, and what alpha keeps their habit of \(\alpha = 2r\)?

    ??? note "Answer"
        The scale is \(\alpha / r = 32 / 16 = 2\). At rank 64 with alpha 32 it drops to \(32 / 64 = 0.5\). Keeping \(\alpha = 2r\) means alpha 128, which brings the scale back to 2.

3. Dzifa now wants three behaviours (customer replies, loan reminders and complaints) and her company is moving to a 13-billion-weight model. Which of these should she use: full fine-tuning, LoRA, merged LoRA or QLoRA? Explain how you'd decide.

    ??? note "Answer"
        Full fine-tuning means three full copies and far more memory than her card has, so it's out. Even frozen, the model needs 26 GB in 16 bits, more than her 15 GB card, so she needs QLoRA: about 6.5 GB of 4-bit weights with LoRA adapters on top. She should keep three adapters and switch between them, since merging bakes one behaviour into the weights. Merging makes sense only if one behaviour ends up with its own server.

## Further reading

- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685), Hu and colleagues (2021), the original paper
- [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314), Dettmers and colleagues (2023)
- [DoRA: Weight-Decomposed Low-Rank Adaptation](https://arxiv.org/abs/2402.09353), Liu and colleagues (2024)
- [LoRA in Hugging Face PEFT](https://huggingface.co/docs/peft/main/en/conceptual_guides/lora), a short guide to the settings, including `r`, `lora_alpha` and `target_modules`
- [Parameter-efficient LLM fine-tuning with LoRA](https://sebastianraschka.com/blog/2023/llm-finetuning-lora.html), an open article that builds LoRA up in code
