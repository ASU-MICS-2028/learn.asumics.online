---
title: "Edge and fog computing"
course: cloud-computing
topic: iot-edge-and-ml
order: 2
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 10.md (01:50 to 15:03, edge AI paper review)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 9.md (119:28 to 132:28, federated learning paper review)
  - School/Cloud Computing/Papers/Breaking_the_Edge_Enabling_Efficient_Neural_Network_Inference_on_Integrated_Edge_Devices.pdf (abstract, introduction)
  - School/Cloud Computing/Papers/Communication‑efficient edge computing.pdf (abstract, system model, experimental setup)
  - School/Cloud Computing/prosit 3/week12_lab_Students.docx (Lab 12, local buffering, Part C)
  - School/Cloud Computing/prosit 3/week14_lab_Students.docx (Lab 14, Part A, Option 3)
  - ~/Projects/School/lessons/cloud-outline.md (ruling 4)
  - NIST SP 500-325, Fog Computing Conceptual Model
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (analytics/generator/edge_gateway.py docstring)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (simulator/sca_sim/gateway.py docstring)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (README.md lines 168 and 172, ingest/README.md line 37)
---

# Edge and fog computing

## What you'll learn

What "edge" and "fog" mean, which work belongs near the devices and which belongs in the cloud, and what it costs you to move work out of the data centre. You'll also meet two newer ideas in plain words: running AI models on small boards, and federated learning.

## Before you start

Read [IoT data pipelines and MQTT](./01-iot-pipelines-and-mqtt.md) first. It explains how sensors send readings to a broker over MQTT and on into a database. This lesson asks where along that path the work should happen.

## Twelve pumps and one data bundle

The district water team in Damongo looks after twelve boreholes around the town. Each pump has a sensor that measures how deep the water is above the pump's intake. A pump that runs after the water drops below it burns out.

The first design is simple. Every sensor sends a reading every 10 seconds over the mobile network, straight to a database in the cloud. A program there watches the readings and texts the pump attendant if a level drops below 4 metres.

Three things go wrong in the first month. The data bundle runs out in two weeks. Readings vanish whenever the network drops. And one afternoon a low-water alarm reaches the attendant minutes late, after a trip to a data centre abroad and back.

The fix is to do some of the work closer to the pumps. But which work, and how close?

## Cloud, fog and edge

The **cloud** is the far end: rented servers in a provider's data centre, maybe on another continent, with almost unlimited power but a long trip to reach.

The **edge** is the near end: the sensor itself, or a small computer right beside it. **Edge computing** means processing data on or near the device that produced it, instead of sending everything away first.

**Fog computing** is the layer in between: computers that sit close to many devices and do work for all of them before anything goes to the cloud. In Damongo, that could be a small box in the water office that hears all twelve sensors over a local radio link. This box is usually called a **gateway**: it collects readings from the devices near it and decides what to pass on.

```mermaid
flowchart TB
    C["Cloud<br/>all history, dashboards, model training"]
    F["Fog: gateway in the water office<br/>summarises, buffers, raises alarms"]
    E1["Edge: sensor at pump 1"]
    E2["Edge: sensor at pump 2"]
    E3["Edge: sensor at pump 12"]
    E1 -->|local radio| F
    E2 -->|local radio| F
    E3 -->|local radio| F
    F -->|"mobile data, when it's up"| C
```

People use these words loosely (plenty would call the gateway "the edge" too). The real question is how far data travels before someone acts on it.

## When to process near the device

There are four good reasons to do work at the edge or in the fog. If none applies, use the cloud and keep life simple.

### Speed of response

**Latency** is the delay between something happening and the system reacting. A round trip from Damongo to a cloud region can take a fraction of a second on a good day and far longer on a busy mobile network. "Stop the pump, the water's low" is simple enough for the gateway to decide in milliseconds, then tell the cloud.

### Less data to send

**Bandwidth** is how much data a link can carry, and on mobile data you pay for every megabyte. Most of what the pump sensors say is "still fine, still fine". The gateway can boil that down to a few numbers per pump.

### Working when the link is down

The mobile network will drop. If the gateway keeps readings on its own disk while the link is down, then sends them once it's back (oldest first), nothing is lost. This is called **store and forward**, or local buffering. It's the same thinking as an [offline-first app](../04-storage-and-data/02-offline-first-and-sync.md), applied to a box on a wall. The IoT lesson covers how it works in [Buffering at the gateway](./01-iot-pipelines-and-mqtt.md#buffering-at-the-gateway).

### Data that shouldn't leave

Some data is sensitive, or rules limit where it may go, as with patient records. If the work happens on a machine inside the clinic, only the results cross the internet.

## How much does a gateway save?

Here's the Damongo gateway as code. It makes up one hour of readings from twelve pumps, one every 10 seconds each. Then it does what a gateway would: one summary per pump every 5 minutes (lowest, highest and average level), plus an alarm straight away if any reading drops below 4 metres.

```python
import json
import random
from statistics import mean

random.seed(7)
LOW_WATER_M = 4.0   # below this, the pump is about to run dry


def size(messages):
    return sum(len(json.dumps(m)) for m in messages)


# One hour of raw readings: 12 pumps, one reading every 10 seconds each
raw = []
for t in range(0, 3600, 10):
    for p in range(1, 13):
        dry = p == 5 and t >= 3000          # pump 5's borehole drops near the end
        level = random.uniform(3.0, 3.9) if dry else random.uniform(6.0, 9.0)
        raw.append({"pump": p, "t": t, "level_m": round(level, 2)})

# The gateway: one summary per pump every 5 minutes, plus any alarm at once
sent = []
for p in range(1, 13):
    mine = [r for r in raw if r["pump"] == p]
    for start in range(0, 3600, 300):
        w = [r["level_m"] for r in mine if start <= r["t"] < start + 300]
        sent.append({"pump": p, "from": start, "min": min(w),
                     "max": max(w), "mean": round(mean(w), 2)})
    low = [r for r in mine if r["level_m"] < LOW_WATER_M]
    if low:
        sent.append({"pump": p, "t": low[0]["t"], "alarm": "low water"})

print(len(raw), "readings,", size(raw), "bytes")      # 4320 readings, 167800 bytes
print(len(sent), "messages,", size(sent), "bytes")    # 145 messages, 9318 bytes
print(f"saved {1 - size(sent) / size(raw):.0%}")      # saved 94%
print([m for m in sent if "alarm" in m])  # [{'pump': 5, 't': 3000, 'alarm': 'low water'}]
```

The gateway sends 145 messages instead of 4,320, and 94% fewer bytes. The alarm for pump 5 is stamped at second 3,000, the moment the level first dips, and goes out straight away instead of waiting for a summary.

There's a price: the detail inside each 5-minute window never reaches the cloud. A common middle path is to keep the raw readings on the gateway's disk for a week, in case someone asks.

## What stays in the cloud

Some jobs only make sense where all the data meets:

- Long-term history. A gateway's disk holds days; the cloud holds years, with backups.
- Comparing sites. Only the cloud sees every borehole in the district side by side.
- Training models, which needs months of data and more power than a small box has.
- Keeping track of the devices: which gateways exist, what each runs, which have gone quiet.

## Running AI on small boards

**Edge AI** means running a trained machine learning model on a small device instead of a cloud server. The training (learning from lots of examples) usually still happens in the cloud. The device only uses the finished model on new data, which is called **inference**.

Say the water team wants to hear a failing pump bearing before it seizes. A small board with a microphone could run a model that listens all day and sends only "pump 5 sounds wrong", instead of hours of audio.

The catch is that small boards are slow and short of memory. That was the problem in one paper a classmate reviewed for us: Zhang et al., "Breaking the Edge: Enabling Efficient Neural Network Inference on Integrated Edge Devices" (IEEE Transactions on Cloud Computing, 2025, DOI 10.1109/TCC.2025.3559346).

A computer with a separate graphics card gives the CPU (the main processor) and the GPU (the graphics processor, which does the heavy maths in AI models) separate memories, so data gets copied between them. Some edge boards, such as NVIDIA's Jetson range, put both on one chip sharing one memory, so the copying could be skipped ("zero copy"). The authors' system, EdgeNN, skips it whenever it safely can and splits the work so the CPU and GPU run at the same time. They report average speed-ups of between 3.12 and 8.80 times over the four edge CPUs they tested, and 55.86% less time than using the board's GPU alone. The weak spots raised in the review: the tests used older kinds of models (no Transformers, the kind behind modern chatbots), only NVIDIA hardware was tried, and a plain Raspberry Pi is cheaper.

## Federated learning: sharing what you learnt, not the data

Now say the clinics around Damongo each have photos of skin conditions and want a model that helps nurses spot the dangerous ones. No one clinic has enough photos, but the photos are health records and shouldn't leave the clinic.

**Federated learning** gets around this. Each clinic trains a copy of the model on its own photos, on its own machine. Only the model's learnt numbers (its weights) go to a central server, never the photos. The server averages the clinics' models into one shared model and sends it back. The clinics train a bit more and send their weights again. Each trip round this loop is called a round.

```mermaid
flowchart LR
    A["Clinic A<br/>trains on own photos"] -->|weights only| S["Server<br/>averages the models"]
    B["Clinic B<br/>trains on own photos"] -->|weights only| S
    S -->|shared model| A
    S -->|shared model| B
```

This was the subject of the second paper review: Eshwarappa et al., "Communication-efficient and privacy-preserving federated learning for medical image classification in multi-institutional edge computing" (Journal of Cloud Computing, 2025, DOI 10.1186/s13677-025-00734-z). In their set-up, each healthcare centre's images go to an edge server inside its own healthcare system, where the model trains. Ordinary federated averaging then sends every edge server's model to one central server. Their version, Edge-Avg, averages on the edge servers first, so there are fewer slow trips to the far server.

They report training time 24% lower than ordinary federated averaging and 47% lower than putting all the data in one place, with 93.94% accuracy at sorting skin cancer images into harmful and harmless. The limit noted in the review: the "hospitals" were four simulated clients on Google Colab, not real clinics with messy, different data.

## What edge computing costs you

Every bit of work you move out of the data centre lands on a box you now have to look after, on a wall in Damongo with dust, heat and power cuts.

- Managing many devices. Twelve gateways can be looked after by hand; five hundred need a list of every device, what it runs and when it last checked in.
- Updates. A fix or a new model has to reach every device over the network, and an update that fails halfway can leave a box someone must drive out to. Update a few devices first and keep the old version ready.
- Security. Anyone can open a device in the field and copy what's inside. Give each device its own credentials, so one stolen box can be shut out alone, and encrypt the disk that holds its buffer.
- Harder debugging. When something breaks, the logs are spread across hundreds of boxes, some of them offline.

## In the course

There was no lecture on edge or fog computing. We met the ideas in two student paper review sessions, on the two papers above. After the federated learning review, the lecturer added that a Raspberry Pi beside the sensors could process data where it's collected and push the results to the cloud later.

The hands-on part came in labs. In Lab 12, each team was asked to stop their database or broker for a moment and check that readings waited in a local file and went in once it was back. Lab 14 offered a federated learning demo as one option for an advanced feature test: split one sensor dataset between two pretend parties, train a model on each, average their numbers and compare. The handout said an averaged model doing worse than either party alone was an expected, honest result.

The third prosit was a sensor system for a city, with readings from across Accra feeding warnings and forecasts. Each group handled the edge differently.

- Group 1 ran one edge gateway for each of eight pilot zones. Each tick (each time the gateway reads its sensors), it sends one message for the whole zone instead of one per sensor, to save bandwidth. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2's simulated Raspberry Pi gateway raises an alarm by itself if a drain hits the "act now" level while the cloud is out of reach, because waiting for the internet during a flood isn't acceptable. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 put their buffer in the program between the broker and the database. With the database stopped mid-run, it spooled 33 readings (saved them to a file on disk to wait) and sent them in once the database came back: 289 readings sent, 289 stored, none missing. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- The cloud is far away, the edge is the device or a box beside it, and fog is the layer in between, such as a gateway.
- Process near the device for a fast reaction, to send less data, to keep working offline, or to keep data on site.
- A gateway can summarise routine readings and still send alarms at once.
- Store and forward: buffer on disk when the link is down, send oldest first when it's back, and let the cloud ignore repeats.
- Federated learning shares model weights, never raw data, and averages them over many rounds.
- Edge work costs you device management, remote updates, physical security and harder debugging, so the cloud stays the default.

**Definitions**

- **Edge computing**: processing data on or right next to the device that produced it.
- **Fog computing**: a layer of computers between the devices and the cloud that does work for many devices nearby.
- **Gateway**: a local computer that collects readings from nearby devices and decides what to send on.
- **Store and forward**: keeping messages on local disk while the link is down and sending them once it's back.
- **Edge AI**: running a trained model on a small device instead of a cloud server.
- **Federated learning**: training a shared model where each party trains on its own data and shares only the model's weights.

**Practice questions**

1. A market in Damongo puts a camera at its gate to count how many people come in each hour. The video would use about 2 GB a day over mobile data. Where should the counting happen, and what should go to the cloud?

    ??? note "Answer"
        Count on a small board at the gate (edge AI) and send only the hourly counts, which the cloud stores and charts. Sending video wastes the data bundle, and keeping it local means shoppers' faces never leave the market.

2. The Damongo gateway sends only 5-minute summaries to the cloud. Then pump 7 burns out, and an engineer wants to see, reading by reading, how fast its water level fell in the last ten minutes. Where should those raw readings have been kept, and why not just send everything to the cloud?

    ??? note "Answer"
        Keep the raw readings on the gateway's own disk for a set time (say a week), and fetch them for the cloud only when someone investigates. Day to day, the cloud gets the cheap summaries and the alarms. Sending every raw reading would bring back the data bill the gateway was meant to cut, for detail that's needed only after something goes wrong.

3. Three clinics each train a model on their own patients and a server averages the three. The averaged model scores worse than Clinic A's own model on Clinic A's patients. Has something gone wrong?

    ??? note "Answer"
        Not necessarily. If the clinics see different kinds of patients (different ages, skin types or common conditions), each one's own model fits its own patients, and an average of three can fit none of them quite as well. Check how different the clinics' data are and report the result honestly. The shared model's job is to do well across all clinics, especially those with too little data to train alone.

## Further reading

- [Fog Computing Conceptual Model (NIST SP 500-325)](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.500-325.pdf), NIST's free definition of fog and where it sits between devices and the cloud
- [Communication-efficient and privacy-preserving federated learning for medical image classification](https://journalofcloudcomputing.springeropen.com/articles/10.1186/s13677-025-00734-z), the open-access federated learning paper from our review
- [EdgeNN source code](https://github.com/ChenyangZhang-cs/EdgeNN), the open-source code from the "Breaking the Edge" paper
- [Federated learning comic](https://federated.withgoogle.com/), Google's free illustrated explainer
