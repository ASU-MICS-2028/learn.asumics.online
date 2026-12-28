---
title: "IoT data pipelines and MQTT"
course: cloud-computing
topic: iot-edge-and-ml
order: 1
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/prosit 3/week12_lab_Students.docx (Lab 12, Parts A to E, homework extension)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 10.md (83:03 sense, MQTT, compute, control)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 12.md (00:05 to 05:59 sensor to MQTT to database)
  - School/Cloud Computing/final exam/index.html (Prosit 3 IoT ingest, QoS traps)
  - docs.oasis-open.org MQTT Version 5.0 (topic filters and wildcards, QoS flows, retained messages, will message, keep alive)
  - mosquitto.org/man/mqtt-7.html
  - docs.aws.amazon.com/iot/latest/developerguide (MQTT support, QoS 0 and 1 only, X.509 client certificates, policies)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (docs/adr/0001-iot-core-in-ireland.md, deploy/terraform/iot.tf)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (docs/data-contract.md §3.1, simulator/sca_sim/uplink.py)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (ingest/README.md revoking one device, evidence/lab12/21-drill-timeline.txt, 21-query-output.txt)
---

# IoT data pipelines and MQTT

## What you'll learn

How readings get from a sensor in the field to a chart on a screen, and why most of these systems carry them with a protocol called MQTT. You'll see topics and wildcards, the three delivery promises (QoS), retained messages, last wills, and how a gateway keeps readings safe while the network is down.

## Before you start

Read [event-driven design](../07-serverless-and-events/02-event-driven-design.md) first: this lesson uses its publishers, subscribers, at-least-once delivery and idempotency without explaining them again. [Offline-first apps](../04-storage-and-data/02-offline-first-and-sync.md) has the same "hold it until the network comes back" idea for phones.

## A flat line on the Keta lagoon

Selorm runs a small flood-watch project in Keta. She has put six water-level gauges along the lagoon and the sea defence wall. Each one is a cheap board with a sensor and a 2G modem, and every minute it sends its reading to her cloud API as an HTTPS request. A dashboard in the cloud draws the lines.

It worked in the dry months. Then came a wet night in June with a strong tide, and three gauges kept losing signal. Each lost request was a lost reading, because the gauge had nowhere to keep it. The dashboard filled the gaps with zeros, so the lagoon looked empty at the exact hour it was rising. Two gauges also spent most of their battery opening new secure connections over and over.

What should sit between a gauge in Keta and a chart in the cloud, so that a bad night loses nothing and nobody mistakes "no reading" for "no water"?

## The pipeline, end to end

Many IoT (Internet of Things: small devices that sense or act and talk over a network) systems have the same six stages:

```mermaid
flowchart LR
    S["Sensors<br/>(gauges, rain meters)"] -->|"radio or cable"| G["Gateway<br/>(buffers when offline)"]
    G -->|"MQTT over TLS"| B["Broker<br/>(passes messages on)"]
    B --> I["Ingest service<br/>(checks, drops repeats)"]
    I --> D["Time-series store"]
    D --> UI["Dashboard and alerts"]
```

- A sensor measures one thing and may not speak internet at all.
- A gateway is a slightly bigger box nearby (a Raspberry Pi is common) that collects readings from several sensors and sends them on. It's where readings wait when the internet is down.
- A broker is a server that receives messages and passes each one to whoever asked for it.
- An ingest service subscribes to the broker, checks each reading and writes it to storage.
- A time-series store keeps readings stamped with a time, and a dashboard draws them.

## MQTT: publish and subscribe for small devices

**MQTT** is a messaging protocol made for small devices on poor networks. It's an open standard (version 3.1.1 from 2014 and version 5 from 2019 are both in wide use). Mosquitto is a free broker you can run yourself; AWS IoT Core is a managed broker run by Amazon.

A device opens one connection to the broker and keeps it open. To send a reading, it **publishes** a message to a **topic**, a name like `keta/lagoon/level`. Anything that wants readings **subscribes** to topics. The broker passes each published message to every subscriber whose topic matches.

### Topics and wildcards

A topic is split into levels by `/`, like a folder path. Subscribers can use two wildcards:

- `+` matches exactly one level. `keta/+/level` matches `keta/lagoon/level` and `keta/seafront/level`, but not `keta/lagoon/gauge-03/level`.
- `#` matches that level and everything below it, and must come last. `keta/#` matches every topic under `keta`, and `keta` itself.

Here's a tiny broker in plain Python that follows those rules. Three subscribers are listening; then a phone app subscribes late.

```python
def matches(topic_filter, topic):
    # MQTT rules: "+" is exactly one level, "#" is this level and everything below
    f, t = topic_filter.split("/"), topic.split("/")
    for i, part in enumerate(f):
        if part == "#":
            return True                   # "#" is only allowed last
        if i == len(t) or (part != "+" and part != t[i]):
            return False
    return len(f) == len(t)

class Broker:
    def __init__(self):
        self.subs = []       # (filter, name)
        self.retained = {}   # topic -> last retained payload

    def subscribe(self, name, topic_filter):
        self.subs.append((topic_filter, name))
        for topic, payload in self.retained.items():
            if matches(topic_filter, topic):
                print(f"  {name:<9} gets retained {topic} = {payload}")

    def publish(self, topic, payload, retain=False):
        if retain:
            self.retained[topic] = payload
        got = [name for f, name in self.subs if matches(f, topic)]
        print(f"{topic} = {payload}  ->  {', '.join(got) or 'nobody'}")

b = Broker()
b.subscribe("dashboard", "keta/+/level")
b.subscribe("archive", "keta/#")
b.subscribe("alerts", "keta/lagoon/+")

b.publish("keta/lagoon/level", "1.42 m")
b.publish("keta/seafront/level", "0.88 m")
b.publish("keta/lagoon/rain", "12 mm/h")
b.publish("keta/lagoon/gauge-03/level", "1.40 m")
b.publish("anloga/lagoon/level", "1.10 m")
b.publish("keta/gateway/gw-01/status", "online", retain=True)

print("a phone opens the app later:")
b.subscribe("phone", "keta/gateway/+/status")

# keta/lagoon/level = 1.42 m  ->  dashboard, archive, alerts
# keta/seafront/level = 0.88 m  ->  dashboard, archive
# keta/lagoon/rain = 12 mm/h  ->  archive, alerts
# keta/lagoon/gauge-03/level = 1.40 m  ->  archive
# anloga/lagoon/level = 1.10 m  ->  nobody
# keta/gateway/gw-01/status = online  ->  archive
# a phone opens the app later:
#   phone     gets retained keta/gateway/gw-01/status = online
```

Look at the fourth line. Someone added a gauge ID as an extra level, and the dashboard's `keta/+/level` silently misses it. Only the archive, with `#`, still sees it.

That's the usual topic mistake. Pick one order of levels and keep it for every device, for example `keta/<place>/<gauge-id>/<measurement>`. Then `keta/+/+/level` is every water level and `keta/lagoon/#` is everything at the lagoon. Put a version at the front (`v1/...`) if the layout might change.

### QoS: three delivery promises

Each publish carries a **QoS** (quality of service) level, the promise about delivery:

| QoS | Promise | How | Cost |
|---|---|---|---|
| 0 | at most once | send and forget | can lose a message |
| 1 | at least once | the receiver answers with an acknowledgement (PUBACK); no answer, send again | can deliver twice |
| 2 | exactly once | a four-message handshake | slowest, most round trips |

QoS covers one hop at a time: gauge to broker, then broker to each subscriber. A subscriber gets the lower of the QoS the message was published with and the QoS it asked for.

QoS 1 is the usual choice for readings that matter. A lost acknowledgement means a reading arrives twice, so give each reading a unique key (gauge ID plus the time it was measured) and have the ingest service drop repeats, as in [idempotency](../07-serverless-and-events/02-event-driven-design.md#idempotency). QoS 2 avoids repeats but costs extra round trips on a link that's already slow, and AWS IoT Core doesn't support it (only 0 and 1). QoS 0 suits readings where the next one replaces the last and nobody alerts on them.

### Retained messages and last wills

A **retained message** is one the broker keeps as the latest value for its topic and hands to anyone who subscribes later, as the phone got `online` above. A new subscriber gets that one value and none of the readings before it, so use it for state ("gateway online", "pump on"). (An empty retained message clears it.)

A **last will** is a message a device leaves with the broker when it connects, for the broker to publish if the device vanishes, such as a retained `offline` on the gateway's status topic. The broker notices through **keep alive**: the device promises to send something at least every, say, 60 seconds. If the broker hears nothing for one and a half times that, it treats the device as gone. A device that disconnects politely doesn't trigger its will.

### Why MQTT suits weak networks

Selorm's HTTPS requests each carried a few hundred bytes of headers, and when the connection had dropped, each one paid for a new TLS handshake (several round trips on a slow 2G link). MQTT keeps one connection open, and its fixed header can be as small as 2 bytes, so a reading costs the topic name plus the value: tens of bytes instead of hundreds. (Short topic names help.)

The broker also pushes each message as it arrives, so nobody polls "anything new?". And with a **persistent session** (clean session off in MQTT 3.1.1; in MQTT 5, Clean Start off with a session expiry interval above zero), the broker holds a subscriber's QoS 1 messages while it's disconnected and delivers them when it's back. That covers a restarting ingest service, but not the gauge's own link, which is the gateway's job.

## Device identity

Selorm's gauges all sent the same API key, so anyone who took one off the wall and read its memory could post readings as any gauge.

Give every device its own identity, so you can switch one off alone. Two common ways:

- A username and password per device, checked by the broker. Mosquitto does this with a password file.
- An **X.509 certificate** per device: a signed file that proves the device holds a private key. The device and broker check each other during the TLS handshake (**mutual TLS**). AWS IoT Core's usual setup is a certificate per device on port 8883.

Then add an **ACL** (access control list) so each device may publish only to its own topics. Someone holding a stolen gauge can only publish as that one gauge, and you revoke its one credential while the rest carry on. That's [least privilege](../06-cloud-security/02-identity-and-least-privilege.md) for devices, and certificates are explained in [encryption in transit](../06-cloud-security/03-encryption-and-secrets.md#in-transit-tls). What's new is that a gauge on a sea wall is hard to reach, so plan from day one how you'll revoke and replace one.

## Buffering at the gateway

QoS 1 only helps while there's a connection. When the link is down for twenty minutes, the gateway must keep the readings itself: **store and forward**. A few rules make it work:

- Store on disk (a file or SQLite), not only in memory, so a power cut doesn't lose the queue.
- Set a limit (a day of readings, say) and drop the oldest when it's full.
- Stamp each reading with the time it was **measured**, so a reading sent an hour late lands at its real time on the chart.
- Expect repeats (a reading whose acknowledgement was lost gets sent again), and let the ingest service drop them by key.

When the link returns, send the live reading first so the dashboard is current at once, then the backlog, oldest first. A gateway can also work on readings before sending them, such as averaging or raising a local alarm: that's [edge and fog computing](02-edge-and-fog-computing.md), the next lesson.

## Storing and showing the readings

Sensor readings are **time-series data**: (device, time, value) rows that only grow and are nearly always asked for by time ("the lagoon gauges, last six hours"). [Storage types and databases](../04-storage-and-data/01-storage-types-and-databases.md) covers choosing a database in general; for time series, pick one that's fast at time ranges, such as PostgreSQL with the TimescaleDB extension, InfluxDB or Amazon Timestream for InfluxDB. Then:

- Make (device, measured time) unique, so the database itself refuses a repeat.
- Keep raw readings for a while, and keep hourly or daily averages much longer (**downsampling**). Six gauges sending once a minute make 8,640 rows a day; a year of hourly averages is 52,560.

On the dashboard, show a gap as a gap. No reading means you don't know the level, which is different from a level of zero.

## In the course

The third prosit asked for a system that turns sensor readings into warnings for Accra. We used MQTT in Lab 12, which was hands-on setup rather than theory. No lecture or deck taught it (the Prosit 3 launch slides only listed it as a video to look up), and two recorded sessions named it in passing as the path from sensor to database. In the lab each team ran an MQTT broker (most used Mosquitto), a simulated sensor and a bridge into a time-series database, and gave each device its own credential.

- Group 1 found that AWS IoT Core isn't offered in Cape Town, where the rest of their system runs, so their gateways connect to IoT Core in Ireland and the readings go on to Cape Town to be stored. Each gateway has its own X.509 certificate, and its policy lets it publish only to `smartcity/gw/<its own name>/telemetry`; one rule reads `smartcity/gw/+/telemetry` to collect them all. [Group 1's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2 proposed their topic layout in a draft data contract (not yet agreed by the team): `sca/v1/{zoneId}/{sensorType}/{sensorId}/reading`, with a version at the front. Each gateway registers a last will, so if it vanishes the broker publishes `{"online": false}` on its status topic, and their simulator publishes at QoS 1. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 gave every simulated device its own password and an ACL that lets it write only its own topic, then ran the revocation drill. They revoked `aq-nima-001` 25 seconds in: it stopped at 8 readings and its reconnects were refused, while the other 10 devices stored all 20 readings each (208 published, 208 stored). [Group 3's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- An IoT pipeline runs sensor, gateway, broker, ingest service, time-series store, dashboard.
- MQTT is publish/subscribe through a broker. Devices publish to topics; subscribers use `+` for one level and `#` for everything below.
- QoS 0 can lose, QoS 1 can repeat, QoS 2 is exactly once but slow. Most systems use QoS 1 and drop repeats by (device, measured time).
- A retained message is the latest value for new subscribers, not a history. A last will, with keep alive, tells everyone a device has dropped off.
- Give each device its own credential and limit it to its own topics, so one can be revoked alone.
- The gateway stores readings on disk while the link is down and sends them later, stamped with the time they were measured.
- Store readings in a time-series database, downsample old data, and show gaps as gaps.

**Definitions**

- **Broker**: the server in the middle of MQTT that receives messages and passes them to matching subscribers.
- **QoS**: the delivery promise on an MQTT message: at most once (0), at least once (1) or exactly once (2).
- **Retained message**: the last message on a topic, kept by the broker and sent to each new subscriber.
- **Last will**: a message the broker publishes for a device that disconnects without warning.
- **Store and forward**: saving messages locally while the link is down and sending them once it's back.

**Practice questions**

1. A team in Sogakope publishes bin fill levels to `sogakope/<market>/<bin-id>/fill` and air readings to `sogakope/<market>/air`. Their alert service subscribes to `sogakope/+/fill`. Why does it never fire, and what would you change?

    ??? note "Answer"
        `+` matches exactly one level, so `sogakope/+/fill` only matches three-level topics. The bin topics have four (`sogakope/<market>/<bin-id>/fill`). Subscribe to `sogakope/+/+/fill`, and give air readings the same shape (`sogakope/<market>/<sensor-id>/air`).

2. An ingest service subscribes at QoS 1, and every gauge publishes at QoS 1. During a 5-minute redeploy of the ingest service, the gauges keep publishing and the broker accepts every reading, yet those 5 minutes never reach the database. The service connects with clean session switched on. What went wrong, and what would you change?

    ??? note "Answer"
        With clean session on, the broker throws away the service's session when it disconnects, so nothing is held for it while it's gone, and the readings it missed are never sent. Connect with clean session off (in MQTT 5, Clean Start off and a session expiry interval long enough to cover a redeploy), keep the same client ID each time, and subscribe at QoS 1. The broker then holds the readings and delivers them when the service is back.

3. Rain gauges at a school in Aflao send readings through one gateway. One afternoon the dashboard shows the last reading from 13:05 as the current value until 16:40, then more than three hours of readings appear at once. What happened, what should the dashboard have shown, and which MQTT feature helps?

    ??? note "Answer"
        The gateway lost its link at about 13:05 and sent its backlog at 16:40. The dashboard should have shown the gateway as offline and the gap as a gap. A retained last will on the gateway's status topic, with a keep alive of a minute or so, would have reported it offline within a couple of minutes.

## Further reading

- [MQTT Version 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html), the OASIS standard itself; the sections on topic names and filters, and QoS, are readable on their own
- [mqtt(7)](https://mosquitto.org/man/mqtt-7.html), Mosquitto's short manual page on topics, wildcards, QoS, retained messages and wills
- [MQTT in AWS IoT Core](https://docs.aws.amazon.com/iot/latest/developerguide/mqtt.html), including what IoT Core supports and what it doesn't
- [X.509 client certificates](https://docs.aws.amazon.com/iot/latest/developerguide/x509-client-certs.html), AWS's page on giving each device its own certificate
- [MQTT Essentials](https://www.hivemq.com/mqtt-essentials/), HiveMQ's free series of short articles, one topic per page
