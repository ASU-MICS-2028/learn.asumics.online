---
title: From LeNet to ResNet and vision transformers
course: machine-learning-essentials
topic: neural-networks
order: 5
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 14.md (10:11 to 38:59, plus 38:59 to 61:31 for the ResNet block)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 15.md (summary and 38:29, to check coverage only)
  - School/Machine Learning Essentials/lectures/Convolutional Neural Networks.pptx (slides 62 to 70)
  - Fukushima 1980, Neocognitron, Biological Cybernetics 36:193-202
  - LeCun et al. 1998, Gradient-based learning applied to document recognition (LeNet-5)
  - Krizhevsky et al. 2012, ImageNet classification with deep convolutional neural networks (AlexNet)
  - Simonyan and Zisserman 2014, Very deep convolutional networks for large-scale image recognition (VGG)
  - Szegedy et al. 2014, Going deeper with convolutions (GoogLeNet)
  - He et al. 2015, Deep residual learning for image recognition (ResNet)
  - He et al. 2016, Identity mappings in deep residual networks
  - Dosovitskiy et al. 2020, An image is worth 16x16 words (vision transformer)
  - github.com/ASU-MICS-2028/mle-group-2-capstone docs/decision_log.md (D-22), docs/model_selection.md
  - github.com/ASU-MICS-2028/mle-group-4-capstone report/paper/sections/05_methods.md, 06_results.md, report/draft/C_methods_results.md section 5.10
---

# From LeNet to ResNet and vision transformers

## What you'll learn

What changed in the famous image networks from 1998 to 2020, why stacking more layers stopped working after about 20, how ResNet's skip connections fixed that, and what a vision transformer does differently.

## Before you start

Read [Convolutional neural networks](03-convolutional-neural-networks.md) first: you'll need filters, pooling and how to count a layer's weights. [Backpropagation](02-backpropagation.md) and [Training CNNs](04-training-cnns.md) help too.

## Picking a network off the shelf

Say a hospital in Kumasi wants software that flags chest X-rays for a radiologist to look at first. They won't design a network from nothing. They'll download a trained one from a menu like this: VGG16, ResNet-18, ResNet-50, ResNet-152, MobileNet, ViT.

The numbers in most of those names are layer counts. But in 2014, the Oxford team behind VGG stopped at 19 layers: their error had stopped improving by then. So what happened the next year that made 152 layers trainable?

## The scoreboard: ImageNet

Most of these networks became famous by winning one competition. ImageNet is a huge collection of labelled photos, and from 2010 its yearly challenge asked teams to sort about 1.2 million training images into 1,000 classes, from goldfish to garbage trucks.

The usual score is the **top-5 error**: the model gets five guesses per photo, and it counts as wrong only if the true label isn't among them. Lower is better. Most pretrained image networks you can download today were trained on ImageNet.

| Year | Network | Layers with weights | Main change | ImageNet top-5 error |
|---|---|---|---|---|
| 1998 | LeNet-5 | 7 | The conv, pool, dense layout, trained by backpropagation | (digits, not ImageNet) |
| 2012 | AlexNet | 8 | ReLU, dropout, training on GPUs | 15.3%, 1st |
| 2014 | VGG | 16 to 19 | Only small 3 × 3 filters | 7.3%, 2nd |
| 2014 | GoogLeNet | 22 | Several filter sizes side by side | 6.67%, 1st |
| 2015 | ResNet | up to 152 | Skip connections | 3.57%, 1st |
| 2020 | Vision transformer | varies | No convolutions; image cut into patches | (needs far more training data) |

## Before 2012: the idea and the template

In 1980, Kunihiko Fukushima's neocognitron had units that each looked at a small patch of the picture, much like a filter. But it didn't learn by backpropagation: each unit adjusted its own weights locally.

In 1998, Yann LeCun and his colleagues published LeNet-5. It took a 32 by 32 greyscale image of a handwritten digit and passed it through convolution, pooling, convolution, pooling, then dense layers, all trained together by backpropagation. It got 0.95% of the test digits wrong on the MNIST digit set, and 0.8% when the training images were also shown shifted, stretched and slanted.

## 2012: AlexNet and the jump

AlexNet, from the University of Toronto, kept LeNet's basic plan and made it much bigger: five convolutional layers and three dense layers, with about 60 million weights. Three of its changes matter most here:

- ReLU instead of tanh (an S-shaped activation like the sigmoid, running from -1 to 1). tanh goes flat for big inputs, so its slope there is near 0; ReLU's slope stays 1 for any positive input. In a small test network it reached the same training error six times faster.
- Dropout in the first two dense layers (see [Training CNNs](04-training-cnns.md)).
- Training on two graphics cards (GPUs), which do thousands of multiplications at once. It still took five to six days.

It won the 2012 challenge with a top-5 error of 15.3%. The second-best entry got 26.2%.

## 2014: VGG goes deeper with small filters

AlexNet's first layer used big 11 × 11 filters. The VGG team, from Oxford's Visual Geometry Group, asked a simple question: what if every filter is 3 × 3?

Stack three 3 × 3 layers and each output value ends up depending on a 7 × 7 patch of the input. That patch is called the **receptive field**. So three small layers see as much as one 7 × 7 layer, but with fewer weights and with an activation between each layer, which lets the network learn curvier patterns.

Count it with the same formula as the CNN lesson, for a layer with 256 channels in and out:

```python
# Weights in a conv layer: (filter height x width x channels in + 1 bias) x filters
def conv(k, c_in, c_out):
    return (k * k * c_in + 1) * c_out

def dense(n_in, n_out):
    return (n_in + 1) * n_out

# One 7x7 layer against three stacked 3x3 layers, 256 channels in and out
print(f"{conv(7, 256, 256):,}")      # one 7x7 layer
print(f"{3 * conv(3, 256, 256):,}")  # three 3x3 layers

# VGG16: 13 conv layers (all 3x3), then 3 dense layers
convs = [(3, 64), (64, 64), (64, 128), (128, 128),
         (128, 256), (256, 256), (256, 256),
         (256, 512), (512, 512), (512, 512),
         (512, 512), (512, 512), (512, 512)]
conv_total = sum(conv(3, a, b) for a, b in convs)
dense_total = dense(7 * 7 * 512, 4096) + dense(4096, 4096) + dense(4096, 1000)
total = conv_total + dense_total
print(f"{conv_total:,} {dense_total:,} {total:,}")
print(round(dense_total / total, 2))

# 3,211,520
# 1,770,240
# 14,714,688 123,642,856 138,357,544
# 0.89
```

The three small layers need about 45% fewer weights than the one big layer. That saving let VGG reach 16 and 19 layers (VGG16 and VGG19).

The second half shows VGG's weak spot. Of VGG16's 138 million weights, 89% sit in the three dense layers at the end. So VGG is big to store, and on small datasets it overfits easily. It's also slow, but that's from its conv layers working on large feature maps.

The same year, Google's GoogLeNet beat VGG by running 1 × 1, 3 × 3 and 5 × 5 filters side by side in each block (the Inception module) and stacking the results. Cheap 1 × 1 filters shrank the channels first, so its 22 layers used 12 times fewer weights than AlexNet.

## The wall at about 20 layers

You'd expect a deeper network to at least match a shallower one, since the extra layers could just pass their input through unchanged. It doesn't work out that way. On a small image set called CIFAR-10, a plain 56-layer network had higher error than a 20-layer one, even on the training data. This is called **degradation**.

In class we put this down to [vanishing gradients](02-backpropagation.md). The ResNet authors checked, and in their networks the gradients hadn't vanished: the deeper plain networks were just much harder to optimise.

## 2015: ResNet adds a shortcut

A Microsoft team made one change. Instead of a block of layers turning its input \(x\) into some output \(F(x)\), they added the input back on at the end:

$$y = F(x) + x$$

The extra path that carries \(x\) around the layers is the **skip connection** (or shortcut). The layers now only learn \(F(x)\), the change to make to the input. That change is called the **residual**, which is where the name ResNet comes from.

```mermaid
flowchart LR
    X["Input x"] --> C1["3 × 3 conv,<br/>batch norm, ReLU"]
    C1 --> C2["3 × 3 conv,<br/>batch norm"]
    C2 --> P(("+"))
    X -->|skip connection| P
    P --> R["ReLU"] --> Y["Output y"]
```

The main reason this helps is that doing nothing becomes easy. If a block has nothing useful to add, its weights can settle near zero, so \(F(x) \approx 0\) and the block passes \(x\) through untouched. A deeper ResNet can always fall back to behaving like a shallower one, and a plain network finds it surprisingly hard to learn "change nothing".

A follow-up paper by the same team in 2016 added a second explanation: the gradient gets a clear path back. Take the slope of \(y\) with respect to \(x\):

$$\frac{dy}{dx} = F'(x) + 1$$

Even if \(F'(x)\) is tiny, the slope of the block is close to 1, not close to 0. Multiply many of those together and the result doesn't collapse. Here's that difference in numbers, for blocks whose own slopes are small random values between \(-0.3\) and \(0.3\):

```python
import numpy as np

rng = np.random.default_rng(0)
# How much each block changes what passes through it, as backprop sees it
slopes = rng.uniform(-0.3, 0.3, size=50)

for depth in [5, 20, 50]:
    s = slopes[:depth]
    plain = abs(np.prod(s))         # plain: multiply the slopes
    residual = abs(np.prod(1 + s))  # residual: each block's slope is F'(x) + 1
    print(depth, f"{plain:.1e}", round(float(residual), 2))

# 5 1.7e-04 0.57
# 20 7.0e-18 0.78
# 50 6.5e-47 1.01
```

With 50 plain blocks, the signal reaching the first layer is about \(10^{-47}\), which is nothing. With skip connections it stays around 1. (Real slopes are matrices, not single numbers, but the idea carries over.)

You can only add \(x\) to \(F(x)\) if they're the same shape, so a block that takes 64 channels in gives 64 out. Where the channel count changes, the shortcut usually gets its own 1 × 1 convolution to match.

With this, the team trained networks of 18, 34, 50, 101 and 152 layers. Their 152-layer network was 8 times deeper than VGG, yet needed less computing per image: 11.3 billion operations against 15.3 billion for VGG16. Part of the saving is that ResNet drops VGG's huge dense layers. An ensemble of ResNets (several ResNets whose answers are combined) won the 2015 challenge with a top-5 error of 3.57%.

Not every job needs 152 layers: with a few thousand X-rays, a small ResNet-18 or a MobileNet is often the better pick.

## 2020: vision transformers

Transformers came from language, where they read a sentence as a list of word pieces called tokens. Their main part, **attention**, lets every token look at every other token and decide which ones matter to it. ([Transformers and attention](../07-beyond-cnns/02-transformers-and-attention.md) explains how.)

In 2020, a Google team dropped convolutions altogether. Their vision transformer (ViT) cuts an image into squares of 16 by 16 pixels, called **patches**, and treats each patch like a word (the paper is titled "An image is worth 16x16 words"). Each patch becomes a list of numbers, gets a tag saying where in the picture it came from, and goes into a standard transformer.

The patch size stays fixed, so a bigger image means more patches. And because attention compares every patch with every other patch, the work grows with the square of the patch count:

```python
patch = 16
for side in [224, 448]:
    patches = (side // patch) ** 2
    pairs = patches ** 2   # attention compares every patch with every patch
    print(f"{side} pixels: {patches} patches, {pairs:,} pairs")

# 224 pixels: 196 patches, 38,416 pairs
# 448 pixels: 784 patches, 614,656 pairs
```

Double the image width and you get 4 times the patches but 16 times the pairs. That's why high-resolution images are expensive for transformers.

Data is the other catch. A CNN assumes nearby pixels go together; a transformer has to learn that from examples. Trained on ImageNet alone, the first ViTs scored a few percentage points below ResNets of similar size. Pretrained on 14 million images (ImageNet-21k) or Google's private set of 303 million, they came close to or beat the best CNNs.

So for a small project, a pretrained CNN is usually the sensible start. A vision transformer makes sense when someone else has already paid for the pretraining and you only fine-tune it (train it a little more on your own photos).

## In the course

As [lesson 03](03-convolutional-neural-networks.md) says, no group worked with images, so nobody trained these networks, but two groups faced the same question of how big a model their data could support.

- Group 2 used a small scikit-learn network instead of PyTorch Lightning. The course wanted classical models first, and on 6,922 rows of table data the small network ran in under a second without about 2.5 GB of deep-learning libraries. [Group 2's capstone](https://github.com/ASU-MICS-2028/mle-group-2-capstone)
- Group 4 tried the pretrained route: two pretrained forecasting models (Chronos-T5-Mini and Chronos-Bolt-Small), run on each site's last 14 days without retraining. In their exploratory runs, they did no better than a simple average of past outage minutes. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- LeNet (1998) set the conv, pool, dense layout. AlexNet (2012) made it big, with ReLU, dropout and GPUs.
- VGG used stacks of 3 × 3 filters, which see the same area as one big filter with fewer weights. Most of its 138 million weights sit in its dense layers.
- Past about 20 layers, plain networks got worse even on training data, because they were harder to optimise.
- ResNet adds the input back after each block, \(y = F(x) + x\), so a block can do nothing if that's best. A later paper added that the block's slope becomes \(F'(x) + 1\), giving gradients a clear path back.
- Vision transformers cut images into small patches (16 by 16 in the best-known version) and use attention. They need much more data than CNNs, and their cost grows with the square of the number of patches.

**Definitions**

- **Top-5 error**: the share of images where the true label isn't among the model's five best guesses.
- **Degradation**: a deeper plain network doing worse than a shallower one, even on its training data.
- **Skip connection**: a path that carries a block's input around it and adds it to the block's output.
- **Residual**: the change \(F(x)\) a block learns to add to its input.
- **Patch**: one square piece of an image that a vision transformer treats as a token.

**Practice questions**

1. A layer has 128 channels in and 128 out. Count the weights (with biases) for one 5 × 5 layer and for two stacked 3 × 3 layers. Do the two see the same size of patch?

    ??? note "Answer"
        One 5 × 5 layer: \((5 \times 5 \times 128 + 1) \times 128 = 409{,}728\). Two 3 × 3 layers: \(2 \times (3 \times 3 \times 128 + 1) \times 128 = 295{,}168\). Yes: two stacked 3 × 3 layers have a 5 × 5 receptive field. The stack uses about 28% fewer weights and adds an extra activation.

2. A vision transformer uses 16 by 16 patches. How many patches does a 384 by 384 image give? About how many times more patch pairs is that than for a 224 by 224 image (196 patches)?

    ??? note "Answer"
        \(384 / 16 = 24\), so \(24 \times 24 = 576\) patches. Pairs: \(576^2 = 331{,}776\) against \(196^2 = 38{,}416\), about 8.6 times as many.

3. A friend says the 56-layer plain network did worse than the 20-layer one because it overfitted. What evidence says otherwise, and how would a skip connection help?

    ??? note "Answer"
        Its error was higher on the training data too, and overfitting means low training error with high test error. So this is degradation: the deeper network was harder to optimise. With skip connections, a block that can't help only has to learn \(F(x) \approx 0\) to pass its input on unchanged, so the 56-layer network can at least match the 20-layer one.

## Further reading

- [Deep residual learning for image recognition](https://arxiv.org/abs/1512.03385), He and others, the open ResNet paper; figure 1 shows the 20-layer against 56-layer result
- [Identity mappings in deep residual networks](https://arxiv.org/abs/1603.05027), He and others, the follow-up paper that works out the gradient path through skip connections
- [Very deep convolutional networks for large-scale image recognition](https://arxiv.org/abs/1409.1556), Simonyan and Zisserman, the VGG paper; table 2 lists the parameter counts
- [ImageNet classification with deep convolutional neural networks](https://papers.nips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html), Krizhevsky and others, the AlexNet paper
- [Going deeper with convolutions](https://arxiv.org/abs/1409.4842), Szegedy and others, the GoogLeNet paper
- [An image is worth 16x16 words](https://arxiv.org/abs/2010.11929), Dosovitskiy and others, the vision transformer paper
- [Dive into Deep Learning](https://d2l.ai/chapter_convolutional-modern/index.html), a free textbook whose chapter on modern CNNs builds AlexNet, VGG, GoogLeNet and ResNet step by step
