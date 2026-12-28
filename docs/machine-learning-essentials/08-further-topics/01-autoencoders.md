---
title: Autoencoders
course: machine-learning-essentials
topic: further-topics
order: 1
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 4.md (line 12, course plan lists autoencoders)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 8.md (17:46, with the lead-in from 15:46)
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 10.md (40:42 to 40:53)
  - All mle-group-* repos searched for autoencoders in code (none found)
---

# Autoencoders

## What it is

An autoencoder is a neural network that learns to copy its input. The catch is that the copy has to pass through a narrow middle layer.

Take a small black-and-white photo of a handwritten digit, 28 by 28 pixels. That's 784 numbers. The first half of the network, the encoder, squeezes those 784 numbers down to 32. The second half, the decoder, tries to rebuild all 784 from just those 32. Training nudges the weights until the rebuilt digits look like the originals.

Those 32 numbers are called the code (or the latent representation, "latent" meaning hidden). To rebuild a digit from them, the network has to learn what matters about digits: the loops, the strokes, the slant. Nobody gives it labels, so this is unsupervised learning.

Once it's trained, you can use it in a few ways:

- Keep only the encoder and feed its 32 numbers into another model, instead of the raw 784 pixels.
- Spot odd inputs. Train it only on normal mobile money transactions, and a strange one will come back badly rebuilt, which is a warning sign.
- Shrink data for storage, accepting a slightly blurry copy.

If this sounds like [principal component analysis](../05-unsupervised-learning/02-principal-component-analysis.md), it is. PCA also squeezes many columns into a few, but it can only use straight-line combinations of them. An autoencoder can learn curved ones, so it can capture patterns PCA misses (and it needs a lot more data and training time to do it).

## In the course

Autoencoders were on the course plan shown in an early lecture, but after that they came up only twice, both in passing. In the lecture that opened unsupervised learning, they were one item in a list of uses: you can take the encoder half and use it to pull features out of your data before the main model sees it (Lecture 8, 17:46). Later, in a quick review of network types, the lecturer described an encoder as the part that compresses data into a compact form (Lecture 10, 40:42). Neither lecture built one or showed code.

None of the group repos train an autoencoder.

## Further reading

- [Building autoencoders in Keras](https://blog.keras.io/building-autoencoders-in-keras.html), a short hands-on post that builds several kinds, starting with the digit example above.
- [Tutorial 9: Deep autoencoders](https://uvadlc-notebooks.readthedocs.io/en/latest/tutorial_notebooks/tutorial9/AE_CIFAR10.html) from the University of Amsterdam, a free notebook that trains one on small colour photos in PyTorch.
- [Chapter 14 of Deep Learning](https://www.deeplearningbook.org/contents/autoencoders.html) by Goodfellow, Bengio and Courville, free online, for the maths once the idea is clear.
