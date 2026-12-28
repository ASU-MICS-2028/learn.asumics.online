---
title: "Training CNNs: overfitting, dropout and normalisation"
course: machine-learning-essentials
topic: neural-networks
order: 4
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 13.md (42:00 to 84:25)
  - School/Machine Learning Essentials/lectures/Convolutional Neural Networks.pptx (slides 45 to 56)
  - github.com/ASU-MICS-2028/mle-group-2-capstone (README lines 77 and 200 to 212; src/pricewise/models/mlp.py; docs/decision_log.md D-22; the team log's 2026-12-09 review of PR 24)
  - github.com/ASU-MICS-2028/mle-group-3-capstone (docs/experiment_protocol.md round 3; src/experiments.py neural_net)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (report/paper/sections/05_methods.md; notebooks/GridWatch_V2_Master_Experiments.ipynb cells 2 and 9)
---

# Training CNNs: overfitting, dropout and normalisation

## What you'll learn

How to tell when a neural network has started memorising its training images, and the usual ways to stop it: early stopping, weight decay, data augmentation and dropout. You'll also see what batch normalisation does, and why it's mostly about steady training.

## Before you start

Read [overfitting, bias-variance and regularisation](../03-supervised-learning/07-bias-variance-and-regularisation.md) first: this lesson doesn't repeat what overfitting is or how L1 and L2 penalties work. You should also know what a [convolutional neural network](03-convolutional-neural-networks.md) is, and what a loss, an epoch and a mini-batch are from [backpropagation](02-backpropagation.md).

## A model that learnt the tray

Imagine a cocoa cooperative wants a phone app that tells good beans from mouldy ones. Staff take 400 photos, and you train a CNN on 300 of them. After 40 epochs (40 passes through the training photos) it gets all 300 right. On the 100 photos you held back, it gets 68 right.

Then someone notices that most of the mouldy beans were photographed at one depot, on a blue tray. The network had a lot of weights and only 300 photos, so it grabbed the easiest clue going: blue tray means mouldy.

How do you catch this while training, and how do you push a network towards the beans rather than the tray?

## Why CNNs overfit so easily

A CNN can have millions of weights. With only a few hundred images, it has enough freedom to memorise each one, tray and all, instead of learning what the label is really about.

## Watch two curves

The training loss alone won't show overfitting, because it keeps falling. Hold back a **validation set** (images the network never trains on) and track its loss after every epoch too. The loss here is log loss (the cross-entropy from [backpropagation](02-backpropagation.md)), which punishes a wrong answer more the more confident the network was.

scikit-learn has no convolution layers, so the code uses a plain network on its small set of handwritten digits (8x8 grey images). The tricks are the same on a CNN. To make overfitting easy to see, the network gets only 100 training images and two big hidden layers.

```python
import copy
import numpy as np
from sklearn.datasets import load_digits
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

X, y = load_digits(return_X_y=True)     # 1,797 handwritten digits, each 8x8 pixels
X = X / 16                              # pixel values 0 to 16, squeezed to 0 to 1
X_train, X_val, y_train, y_val = train_test_split(
    X, y, train_size=100, test_size=500, random_state=0, stratify=y)

net = MLPClassifier(hidden_layer_sizes=(512, 256), alpha=0.0,
                    learning_rate_init=0.01, random_state=0)
digits = np.arange(10)
best_loss, patience, waited = np.inf, 10, 0

for epoch in range(1, 151):
    net.partial_fit(X_train, y_train, classes=digits)    # one more pass over the data
    train_loss = log_loss(y_train, net.predict_proba(X_train), labels=digits)
    val_loss = log_loss(y_val, net.predict_proba(X_val), labels=digits)
    if epoch in (1, 5, 11, 20, 50, 150):
        print(f"epoch {epoch:>3}: train loss {train_loss:.3f}, val loss {val_loss:.3f}")
    if val_loss < best_loss:            # a new best: save a copy of the network
        best_loss, best_epoch, best_net, waited = val_loss, epoch, copy.deepcopy(net), 0
    else:
        waited += 1
    if waited == patience:
        print(f"no better for {patience} epochs at epoch {epoch}: go back to epoch {best_epoch}")

print("val accuracy, epoch", best_epoch, "copy:", best_net.score(X_val, y_val))
print("val accuracy, epoch 150:", net.score(X_val, y_val))

# epoch   1: train loss 1.808, val loss 1.891
# epoch   5: train loss 0.386, val loss 0.620
# epoch  11: train loss 0.022, val loss 0.378
# epoch  20: train loss 0.002, val loss 0.757
# no better for 10 epochs at epoch 21: go back to epoch 11
# epoch  50: train loss 0.000, val loss 0.751
# epoch 150: train loss 0.000, val loss 0.742
# val accuracy, epoch 11 copy: 0.896
# val accuracy, epoch 150: 0.894
```

Both losses fall together for 11 epochs. Then the training loss heads to zero while the validation loss doubles, from 0.378 to 0.757. That gap is overfitting.

Accuracy barely moves (0.896 against 0.894), but the network at epoch 150 is far more sure of itself when it's wrong, and an app's "98% sure" should mean something.

## Early stopping

The loop above already does **early stopping**. If the validation loss hasn't improved for a set number of epochs, called the **patience**, training stops and you go back to the copy saved at the best epoch. With a patience of 10, training stops at epoch 21 and keeps epoch 11. The loop keeps going only so you can see what happens next; in real use you'd stop at epoch 21.

The validation loss wobbles, so a patience of 1 is too twitchy. And the validation set must look like the data the model will face: for data over time, like daily prices, hold back the latest days, not a random handful. Group 2 ran into this (see "In the course").

## Weight decay

CNNs use the L2 penalty from the [overfitting lesson](../03-supervised-learning/07-bias-variance-and-regularisation.md) more than any other, and call it **weight decay**. With a penalty \(\lambda w^2\) added to the loss \(L\), one step of gradient descent with learning rate \(\eta\) becomes:

$$w \leftarrow w - \eta\left(\frac{\partial L}{\partial w} + 2\lambda w\right) = (1 - 2\eta\lambda)\,w - \eta\,\frac{\partial L}{\partial w}$$

The last part is the normal update. The first part shrinks the weight before every step: with \(\eta = 0.01\) and \(\lambda = 0.5\), each weight is multiplied by 0.99. A weight decays towards zero unless the data keeps pushing it back up, so big weights survive only if they really cut the loss.

You choose \(\lambda\) on the validation set. In scikit-learn's `MLPClassifier`, `alpha` plays the part of \(\lambda\) (scikit-learn also divides it by the number of training rows).

## Data augmentation

The best cure for overfitting is more data. When you can't collect more, make extra training images by changing the ones you have in ways that don't change the label. That's **data augmentation**. A bean is still mouldy if you shift the photo a few pixels, turn it a little or make it dimmer, so the network has to learn what mould looks like.

The next block compares the digit network after 150 epochs: plain, with weight decay (`alpha=0.1`), with augmentation, and with both. Each training digit becomes 13 images: shifted one pixel in each of 8 directions, not moved, and tilted by 8 or 15 degrees each way.

```python
# Using X_train, X_val and so on from the block above
from scipy.ndimage import rotate, shift

def train(X_tr, y_tr, alpha):
    net = MLPClassifier(hidden_layer_sizes=(512, 256), alpha=alpha,
                        learning_rate_init=0.01, random_state=0)
    for epoch in range(150):
        net.partial_fit(X_tr, y_tr, classes=np.arange(10))
    val_loss = log_loss(y_val, net.predict_proba(X_val), labels=np.arange(10))
    return f"val loss {val_loss:.3f}, val accuracy {net.score(X_val, y_val):.3f}"

def nudges(img):   # 13 versions of one 8x8 digit, all still the same digit
    out = [shift(img, (dy, dx), order=0) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    out += [rotate(img, angle, reshape=False, order=1) for angle in (-15, -8, 8, 15)]
    return out

X_aug = np.array([v for img in X_train.reshape(-1, 8, 8) for v in nudges(img)]).reshape(-1, 64)
y_aug = np.repeat(y_train, 13)
print("training images after augmentation:", len(y_aug))

print("plain:        ", train(X_train, y_train, alpha=0.0))
print("weight decay: ", train(X_train, y_train, alpha=0.1))
print("augmented:    ", train(X_aug, y_aug, alpha=0.0))
print("both:         ", train(X_aug, y_aug, alpha=0.1))

# training images after augmentation: 1300
# plain:         val loss 0.742, val accuracy 0.894
# weight decay:  val loss 0.357, val accuracy 0.880
# augmented:     val loss 0.435, val accuracy 0.918
# both:          val loss 0.250, val accuracy 0.916
```

On this split, weight decay halves the validation loss but costs 7 digits of accuracy (0.880 against 0.894). On other random splits the accuracy change goes either way, while the loss halves every time. Augmentation helps both: 12 more of the 500 validation digits are right. Adding weight decay on top gives the lowest loss, and the accuracy barely moves (a gap of 0.002 is one digit).

Two warnings. First, a change must keep the label true. A digit flipped left to right isn't a digit, and a 6 turned upside down is a 9, which is why the code tilts by 15 degrees at most. Flipping a chest X-ray left to right puts the heart on the wrong side.

Second, augment only the training images. Validation and test images should look like real use.

## Dropout

**Dropout** switches off a random set of neurons on every training step. Each neuron is dropped with probability \(p\), which you choose. 0.2 to 0.5 is the usual range, mostly in the dense layers near the end of a CNN. A dropped neuron outputs 0 for that step.

Without dropout, neurons can come to rely on each other: one learns to patch another's mistakes, and the pair only works together. This is **co-adaptation**, and it helps a network memorise its training images.

Here's one layer of six neurons over three training steps, then at test time:

```python
import numpy as np

rng = np.random.default_rng(1)
h = np.array([0.8, 0.1, 0.5, 0.9, 0.3, 0.6])   # six neurons' outputs for one image
p = 0.5                                         # chance each neuron is dropped

for step in range(3):
    keep = rng.random(6) >= p                   # True means this neuron stays
    print("kept:", keep.astype(int).tolist(),
          " passed on:", (h * keep / (1 - p)).round(2).tolist())

print("at test time:", h.tolist())              # no dropping, no scaling

# kept: [1, 1, 0, 1, 0, 0]  passed on: [1.6, 0.2, 0.0, 1.8, 0.0, 0.0]
# kept: [1, 0, 1, 0, 1, 1]  passed on: [1.6, 0.0, 1.0, 0.0, 0.6, 1.2]
# kept: [0, 1, 0, 0, 0, 0]  passed on: [0.0, 0.2, 0.0, 0.0, 0.0, 0.0]
# at test time: [0.8, 0.1, 0.5, 0.9, 0.3, 0.6]
```

In the third step, five of the six happen to drop out. The survivors are divided by \(1 - p\), so 0.8 becomes 1.6: with half the neurons gone, doubling the rest keeps the total signal about the same on average. At test time you want the full network and the same answer every time, so nothing is dropped or scaled. This is how libraries do it. The original paper scaled at test time instead.

## Batch normalisation

Inside a network, the values a layer passes on (its **activations**) can drift to very different sizes in different channels: one filter's output might sit around 100, another's around 0.2. Big values make gradient descent jumpy, so you have to keep the learning rate small.

**Batch normalisation** (batch norm) fixes the scale. For each channel, it takes the mean \(\mu\) and variance \(\sigma^2\) of that channel's activations across the mini-batch and every position in the feature map, and rescales them:

$$\hat{a} = \frac{a - \mu}{\sqrt{\sigma^2 + \epsilon}}, \qquad \text{output} = \gamma\,\hat{a} + \beta$$

\(\epsilon\) is a tiny number that stops a division by zero. \(\gamma\) and \(\beta\) are two weights the network learns, so it can stretch or shift the result back if that helps.

A tiny example: suppose one channel's values are 120, 80, 100 and 140. Their mean is 110 and their variance is 500, so 120 becomes \((120 - 110) / \sqrt{500} \approx 0.45\). After batch norm, every channel has mean 0 and standard deviation 1, whether it started around 100 or around 0.2.

With every channel on the same scale, training is steadier and you can often use a bigger learning rate. The noise in each batch's statistics regularises a little, but steady training is the main point. In a CNN it usually goes straight after a convolution. At test time there may be only one image, so the network uses averages of the means and variances saved during training.

The weak spot is small batches. With only a few images per batch, the mean and variance jump around from batch to batch and drift away from the averages saved for test time, so the network trains on one scale and is tested on another. That's common with large images, where few fit in memory. [Wu and He](https://arxiv.org/abs/1803.08494) showed batch norm's error rising sharply as the batch shrinks.

**Group normalisation** (group norm) skips the batch. It works on one image at a time, splitting its channels into groups (say 64 channels split into 4 groups of 16) and normalising within each group.

## In the course

Three groups trained small networks on tables of numbers, and these tricks show up in their code.

- Group 2 forecast the change in next month's crop prices with a scikit-learn network of two hidden layers (32 and 16 neurons), an L2 penalty (`alpha` 0.1) and early stopping that gave up after 15 epochs with no gain on a 15% validation slice. On the practice folds, its average miss of GH₵0.418 per kg was worse than just repeating last month's price. A teammate's review noted that the early stopping held out a random slice of the training months. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 3 gave their air-quality networks an L2 penalty (`alpha = 0.01`). How they handled early stopping is in the [gradient descent lesson](../03-supervised-learning/02-gradient-descent.md). [Group 3's capstone](https://github.com/ASU-MICS-2028/mle-group-3-capstone)
- Group 4's outage networks use dropout of 0.2. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- Training loss falling while validation loss rises means overfitting.
- Early stopping keeps the best epoch's weights. For data over time, validate on the latest data.
- Augment only the training set, and only with changes that keep the label true.
- Dropout scales the kept neurons by \(1/(1-p)\) and is off at test time.
- Batch norm mainly steadies training. Group norm works within one image, so it copes with tiny batches.

**Definitions**

- **Validation set**: images held back from training, used to watch for overfitting and choose settings.
- **Early stopping**: stopping training when the validation loss stops improving, and going back to the best epoch.
- **Patience**: how many epochs without improvement early stopping waits.
- **Weight decay**: an L2 penalty on the weights, which shrinks every weight a little on each step.
- **Data augmentation**: making extra training examples by changing existing ones in ways that keep the label.
- **Dropout**: switching off each neuron with probability \(p\) on every training step.
- **Co-adaptation**: neurons that only work in combination with each other.
- **Batch normalisation**: rescaling each channel's activations with the mean and variance over the current mini-batch and every position in the feature map.
- **Group normalisation**: rescaling activations with the mean and variance of a group of channels within one image.

**Practice questions**

1. You train a CNN with early stopping and a patience of 5. The validation loss is lowest at epoch 14 and never beats that afterwards. At which epoch does training stop, and which weights do you keep?

    ??? note "Answer"
        Epochs 15 to 19 are five in a row with no improvement, so training stops at epoch 19. You keep the weights saved at epoch 14.

2. You're training a CNN to read road signs. A teammate augments every image, training and validation alike, with left-to-right flips and upside-down turns. What's wrong?

    ??? note "Answer"
        A flipped "turn left" sign becomes "turn right", and nobody sees an upside-down sign on a real road. Small turns, zooms and brightness changes are safer. Also, only training images should be augmented: validation images should look like the signs the model will meet.

3. A layer uses dropout with \(p = 0.5\). One neuron's output is 0.6. What can it pass on during training, and at test time?

    ??? note "Answer"
        During training it passes on 0 when dropped, or 0.6 / (1 − 0.5) = 1.2 when kept, each with probability 0.5, so 0.6 on average. At test time nothing is dropped or scaled, so it passes on 0.6.

## Further reading

- [Dropout](https://d2l.ai/chapter_multilayer-perceptrons/dropout.html), [weight decay](https://d2l.ai/chapter_linear-regression/weight-decay.html) and [batch normalisation](https://d2l.ai/chapter_convolutional-modern/batch-norm.html), chapters from the free textbook Dive into Deep Learning, with code
- [Neural networks part 2](https://cs231n.github.io/neural-networks-2/), Stanford's free CS231n notes on normalisation, L2 and dropout
- [Dropout: a simple way to prevent neural networks from overfitting](https://jmlr.org/papers/v15/srivastava14a.html), Srivastava and others, the open-access paper that introduced dropout
- [Group normalization](https://arxiv.org/abs/1803.08494), Wu and He, the paper on why batch norm struggles with small batches
