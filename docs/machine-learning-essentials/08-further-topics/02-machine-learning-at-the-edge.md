---
title: Machine learning at the edge
course: machine-learning-essentials
topic: further-topics
order: 2
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 14.md (17:53, with 18:34 and 18:50)
  - All mle-group-* repos searched for on-device models (TFLite, ONNX, MobileNet, quantisation; none found)
---

# Machine learning at the edge

## What it is

Most models you meet in a course live on a server. Your phone sends a photo over the internet, a big computer runs the model and sends the answer back. Machine learning at the edge means running the model on the device itself: the phone, a cheap sensor box, a small board like a Raspberry Pi. "Edge" just means the outer end of the network, where the people and the data are.

Picture a cassava farmer near Yendi whose leaves have yellow patches. She takes a photo with an app. If the model sits on a server, the photo has to upload over a weak signal, it costs her data bundle, and if the network drops she gets nothing. If the model sits on the phone, she gets an answer in a second, with no signal at all, and the photo never leaves her hand.

That's the case for the edge: no waiting on the network (people call this delay latency), no data cost, it keeps working offline, and private data stays on the device.

The catch is that phones and sensors have little memory, slow chips and batteries to protect. So edge models are made small on purpose. You can pick an architecture built to be light, cut out weights that barely matter (pruning), or store each weight with fewer bits, say 8 instead of 32 (quantisation). Each step usually costs a little accuracy, so you test how much before you ship.

## In the course

It came up for about a minute. While walking through the history of image networks, the lecturer said that if your dataset is small or you want to put the model on a low-resource edge device, a smaller ResNet is a good choice (Lecture 14, 17:53). Straight after, EfficientNet and the even lighter MobileNet were named for models going onto phones or other small connected devices (Lecture 14, 18:34 and 18:50). That was the only time it came up in the lectures.

None of the group repos run a model on a phone or small device.

## Further reading

- [Machine Learning Systems](https://mlsysbook.ai/), a free online textbook from Harvard with chapters on making models small and running them on tiny devices.
- [LiteRT](https://ai.google.dev/edge/litert), Google's free toolkit (formerly TensorFlow Lite) for running models on Android, iOS and small boards, with guides and ready-made models.
- [Edge Impulse documentation](https://docs.edgeimpulse.com/), free tutorials that take you from collecting sensor data to a model running on a cheap board.
