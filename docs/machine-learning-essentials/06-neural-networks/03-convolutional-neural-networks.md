---
title: Convolutional neural networks
course: machine-learning-essentials
topic: neural-networks
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 12 part 1.md (03:29 to 54:48)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 13.md (summary, CNN feature hierarchy)
  - School/Machine Learning Essentials/lectures/Convolutional Neural Networks.pptx (slides 3 to 39)
  - github.com/ASU-MICS-2028/mle-group-4-capstone (report/paper/sections/05_methods.md; notebooks/GridWatch_V2_Master_Experiments.ipynb cells 2 and 9)
---

# Convolutional neural networks

## What you'll learn

Why a plain neural network struggles with pictures, and how a convolutional neural network (CNN) gets around it. You'll slide a filter over a tiny image by hand, then learn stride, padding, pooling, the output-size formula and how to count a CNN's parameters (its weights and biases).

## Before you start

You should know what a neuron, a weight, a bias and a layer are, and what ReLU does, all covered in [From the perceptron to neural networks](01-perceptron-to-mlp.md).

## A photo of a tomato leaf

A farmer near Techiman takes a photo of a tomato leaf with brown spots and wants an app to say whether it's diseased. The photo is small, 100 pixels wide and 100 pixels tall. Each pixel has three numbers, one each for red, green and blue, so the photo is 30,000 numbers.

You already know networks that take a list of numbers and give a yes or no. So why not feed one the 30,000 numbers? This lesson is about why that goes badly, and what to do instead.

## Why pictures break a plain network

The networks from the earlier lessons are **fully connected**: every neuron in a layer is wired to every number coming in (they're also called dense layers).

### Too many weights

Give the first layer 1,000 neurons. Each one needs a weight for each of the 30,000 inputs:

$$30{,}000 \times 1{,}000 = 30{,}000{,}000 \text{ weights}$$

Say the app is trained on 2,000 labelled leaf photos. That's 15,000 weights for every photo, plenty to memorise each one, shadows and all, and then fail on the next leaf it sees (overfitting).

### No sense of what's next to what

A dense layer treats the photo as a long list with no idea which pixels sit next to each other. Shuffle every photo's pixels in the same fixed order and it learns just as well, though the photos now look like static to you. But a brown spot is a patch of brown pixels sitting together, so nearness matters.

A spot in the top-left corner and the same spot in the bottom-right also land on different weights, so the network has to learn "brown spot" separately for every place it could appear.

## The fix: a small filter that slides

A CNN looks at a small patch at a time, say 3 by 3 pixels, using a **filter** (also called a **kernel**): a small grid of weights. Lay the filter over a patch, multiply each pixel by the weight on top of it, and add the nine products up to get one number. Then slide the filter along and repeat.

This multiply-and-add-while-sliding step is called **convolution**. The grid of numbers it produces is a **feature map**.

### A filter by hand

Here's a tiny 6 by 6 greyscale image, where 0 is dark and 10 is bright. Every row reads 0, 0, 0, 10, 10, 10: dark on the left half, bright on the right. Here's a 3 by 3 filter:

$$
\text{filter} =
\begin{bmatrix}
-1 & 0 & 1 \\
-1 & 0 & 1 \\
-1 & 0 & 1
\end{bmatrix}
$$

It takes away what's on the left of the patch and adds what's on the right, so it gives a big number where dark meets bright.

Put it on the top-left 3 by 3 patch. Every row is 0, 0, 0, so everything multiplies to 0. Flat dark, no edge, nothing to report.

Slide one step right. Every row of the patch is now 0, 0, 10, so each row gives:

$$(-1 \times 0) + (0 \times 0) + (1 \times 10) = 10$$

Three rows make 30. One more step and the rows are 0, 10, 10, giving \(0 + 0 + 10 = 10\) per row, so 30 again. At the last step the rows are 10, 10, 10: \(-10 + 0 + 10 = 0\). The patch is all bright, so the filter goes quiet again.

Do every position and you get a 4 by 4 feature map. Here it is in code, along with what happens when the edge moves one step to the right:

```python
import numpy as np

def convolve(image, kernel):
    k = kernel.shape[0]
    size = image.shape[0] - k + 1
    out = np.zeros((size, size))
    for i in range(size):
        for j in range(size):
            patch = image[i:i+k, j:j+k]
            out[i, j] = np.sum(patch * kernel)   # multiply, then add up
    return out

kernel = np.array([[-1, 0, 1],
                   [-1, 0, 1],
                   [-1, 0, 1]])   # dark on the left, bright on the right

image = np.array([[0, 0, 0, 10, 10, 10]] * 6)    # dark half, bright half
print(convolve(image, kernel)[0].tolist())       # every row is the same
# [0.0, 30.0, 30.0, 0.0]

shifted = np.array([[0, 0, 0, 0, 10, 10]] * 6)   # same edge, one step right
print(convolve(shifted, kernel)[0].tolist())
# [0.0, 0.0, 30.0, 30.0]
```

When the edge moved right, the 30s in the feature map moved right too, with nothing new learnt. The filter needed nine weights in total, not nine per position, and used the same nine at every spot. This is called **weight sharing**, and it's why the shifted edge was found for free: a "brown spot" filter learnt in one corner works in every corner. And because each output number comes from one small patch (its receptive field), the network keeps track of which pixels sit together.

### Who chooses the filter's numbers?

The edge filter above was picked by hand so you could check the sums. In a real CNN, the filters start as random numbers and [backpropagation](02-backpropagation.md) adjusts them during training, like any other weights. Early filters tend to pick up edges; deeper ones combine them into bigger parts of the leaf, like the outline of a spot.

## Colour images and many filters

A greyscale image has one number per pixel, so we say it has one **channel**. A colour photo has three channels (red, green and blue), so the tomato photo is a block of numbers 100 by 100 by 3.

For a colour image, the filter is 3 by 3 by 3, covering the same patch in all three channels. It multiplies 27 numbers by its 27 weights, adds them up with its bias, and gives one number. So one filter, however many channels it reads, makes one feature map.

One filter finds one kind of thing, so a layer usually has many, say 24. They make 24 feature maps, stacked into a block with 24 channels, and the next layer's filters read all 24.

Count the parameters for that layer on the tomato photo. Each filter has \(3 \times 3 \times 3 = 27\) weights and 1 bias:

$$(27 + 1) \times 24 = 672$$

Compare that with 30 million for the dense layer. And 672 stays the same however big the photo is.

## Stride and padding

**Stride** is how many pixels the filter jumps each time it slides. Our example used stride 1. With stride 2 on the 6 by 6 image, the filter stops at only two places across and two down, so the map is 2 by 2 instead of 4 by 4: a quarter of the work, but a rougher idea of where the edge sits.

**Padding** means adding a border of extra pixels, usually zeros, around the image before you slide the filter. Without it, the map shrinks (our 6 by 6 image became 4 by 4), and the border gets less attention: in our image, the corner pixel is covered by one filter position while a pixel near the middle is covered by nine. A brown spot on the edge of the photo would barely register.

Add a border of 1 and the 6 by 6 image becomes 8 by 8, so the 3 by 3 filter gives back a 6 by 6 map. For a filter \(K\) pixels wide (\(K\) odd), padding \(P = (K - 1)/2\) keeps the size the same.

### The output-size formula

You can work out a feature map's size without sliding anything. For an input \(N\) pixels wide, a filter \(K\) wide, padding \(P\) and stride \(S\):

$$O = \frac{N - K + 2P}{S} + 1$$

If the division doesn't come out even, round down. Check it on our examples:

- No padding, stride 1: \((6 - 3 + 0)/1 + 1 = 4\)
- No padding, stride 2: \((6 - 3 + 0)/2 + 1 = 2\) (3/2 rounds down to 1)
- Padding 1, stride 1: \((6 - 3 + 2)/1 + 1 = 6\)

## Pooling: shrinking the maps

After a convolution or two, CNNs usually add a **pooling layer**. It shrinks each feature map by replacing each small block, usually 2 by 2, with one number. **Max pooling** keeps the biggest number in the block; **average pooling** keeps the average.

In the 4 by 4 feature map below, the top-left block is 2, 0, 1, 3. Its max is 3 and its average is \(6 / 4 = 1.5\). Doing all four blocks:

```python
import numpy as np

fmap = np.array([[2, 0, 1, 4],
                 [1, 3, 2, 2],
                 [6, 1, 0, 0],
                 [0, 2, 5, 1]])

# Cut the map into 2x2 blocks, then take the max (or mean) of each block
blocks = fmap.reshape(2, 2, 2, 2).swapaxes(1, 2)
print(blocks.max(axis=(2, 3)).tolist())    # [[3, 4], [6, 5]]
print(blocks.mean(axis=(2, 3)).tolist())   # [[1.5, 2.25], [2.25, 1.5]]
```

The map went from 16 numbers to 4. With max pooling, the block's strongest response survives, and a shift of a pixel often changes nothing. Pooling has no weights to learn, but every layer after it has less work to do.

## Putting it together

A typical CNN has two stages. The first finds features: a few rounds of convolution, each followed by ReLU so the stack doesn't collapse into one straight-line function ([lesson 1](01-perceptron-to-mlp.md) explains why), then pooling (often two convolutions per pool).

The second stage makes the decision. The last block of feature maps is **flattened**: every number is laid out in one long list. That list goes into ordinary dense layers, ending in sigmoid or softmax as in [lesson 1](01-perceptron-to-mlp.md).

```mermaid
flowchart LR
    I["Image"] --> C1["Conv + ReLU"]
    C1 --> P1["Pool"]
    P1 --> C2["Conv + ReLU"]
    C2 --> P2["Pool"]
    P2 --> F["Flatten"]
    F --> D["Dense layer"]
    D --> O["Sigmoid or<br/>softmax"]
```

### Counting parameters in a small CNN

Take a small greyscale image, 28 by 28 pixels (a handwritten digit, say), and a CNN that sorts it into 10 classes. It has a conv layer of 8 filters, a 2 by 2 max pool, a conv layer of 16 filters, another pool, then one dense layer with 10 outputs. All filters are 3 by 3 with padding 1. The second conv layer's filters are 3 by 3 by 8, because they read all 8 maps from the layer before. A dense layer has one weight per input per neuron, plus one bias per neuron. Here's the count, next to a plain network with one hidden layer of 100 neurons:

```python
def out_size(n, k, p=0, s=1):
    return (n - k + 2 * p) // s + 1

def conv_params(k, c_in, filters):
    return (k * k * c_in + 1) * filters   # +1 is each filter's bias

def dense_params(n_in, n_out):
    return (n_in + 1) * n_out

print([out_size(6, 3), out_size(6, 3, s=2), out_size(6, 3, p=1)])   # [4, 2, 6]

n = out_size(28, 3, p=1)          # 28: padding 1 keeps the size
c1 = conv_params(3, 1, 8)         # 80
n = n // 2                        # 14 after 2x2 max pooling
c2 = conv_params(3, 8, 16)        # 1168
n = n // 2                        # 7 after pooling again
flat = n * n * 16                 # 784 numbers go into the dense layer
d = dense_params(flat, 10)        # 7850
print([c1, c2, flat, d, c1 + c2 + d])                     # [80, 1168, 784, 7850, 9098]
print(dense_params(784, 100) + dense_params(100, 10))     # 79510
```

The CNN has 9,098 parameters. The plain network has 79,510, nearly nine times as many, and it still doesn't know which pixels are neighbours. Most of the CNN's parameters sit in the dense layer at the end.

How to stop a CNN overfitting is the next lesson, [Training CNNs](04-training-cnns.md).

## In the course

No group trained a model on pictures, so no one built a CNN for images.

- Group 4 tried a 1-D convolutional network for their outage ranking: its filters slide along time instead of across a picture, over the last three days of features for each site. It has two convolution layers of 32 filters, each filter 3 days wide with padding 1 and followed by ReLU, then flattening and dense layers. [Group 4's capstone](https://github.com/ASU-MICS-2028/mle-group-4-capstone)

## Revision

**Key points**

- A dense layer on a photo needs a huge number of weights and ignores which pixels sit next to each other.
- A filter is a small grid of weights that slides over the image, multiplying and adding to build a feature map. The same filter is used everywhere, so a feature is found wherever it appears, with very few weights.
- One filter makes one feature map, however many channels it reads.
- Output size is \((N - K + 2P)/S + 1\). Padding keeps the size; a bigger stride shrinks it.
- Pooling shrinks feature maps and has no weights. Max pooling keeps the strongest response in each block.
- The usual layout: conv, ReLU and pooling a few times, then flatten, dense layers, and sigmoid or softmax.

**Definitions**

- **Filter** (or **kernel**): a small grid of learnt weights that slides over an image.
- **Convolution**: sliding a filter over an input, multiplying and adding at each position.
- **Feature map**: the grid of numbers a filter produces.
- **Weight sharing**: using the same filter weights at every position in the image.
- **Channel**: one layer of numbers in an image or feature map, like the red part of a colour photo.
- **Stride**: how many pixels the filter moves at each step.
- **Padding**: extra pixels, usually zeros, added around the border before convolution.
- **Pooling layer**: a layer that shrinks each feature map by summarising small blocks, using the max or the average.

**Practice questions**

1. A 32 by 32 image goes through a 5 by 5 filter. What size is the feature map with no padding and stride 1? With padding 2 and stride 1? With padding 2 and stride 2?

    ??? note "Answer"
        No padding: \((32 - 5 + 0)/1 + 1 = 28\), so 28 by 28. Padding 2: \((32 - 5 + 4)/1 + 1 = 32\), the same size as the input. Padding 2 and stride 2: \((32 - 5 + 4)/2 + 1 = 31/2 + 1\), and 31/2 rounds down to 15, so 16 by 16.

2. A conv layer reads a colour image (3 channels) with 16 filters, each 3 by 3. How many parameters (weights and biases) does it have? Does the answer change if the image is twice as big?

    ??? note "Answer"
        Each filter has \(3 \times 3 \times 3 = 27\) weights and 1 bias, so \((27 + 1) \times 16 = 448\). It doesn't change with image size: the same filters just visit more positions.

3. You apply the edge filter from this lesson (left column \(-1\), middle 0, right column 1) to a patch whose rows are all 5, 5, 1. What number comes out, and what does ReLU turn it into?

    ??? note "Answer"
        Each row gives \(-5 + 0 + 1 = -4\), so the three rows give \(-12\). ReLU turns it into 0. This patch goes from bright to dark, the opposite of what the filter looks for, so it stays quiet.

## Further reading

- [CNN Explainer](https://poloclub.github.io/cnn-explainer/), an interactive page showing a small CNN's filters and feature maps
- [Convolutional neural networks](https://cs231n.github.io/convolutional-networks/), Stanford's free CS231n notes, with an animation of filters sliding over a colour image
