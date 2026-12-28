---
title: "Event-driven design: queues, topics, retries and idempotency"
course: cloud-computing
topic: serverless-and-events
order: 2
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/lectures/week07_lecture.pptx (slides 8 to 14, building blocks, choreography vs orchestration, idempotency, retries and DLQs, appointment flow, webhooks)
  - School/Cloud Computing/prosit 2/week07_lab_students.docx (Parts A and B, one event and two consumers)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 10.md (43:26 to 44:02 a group's SNS to SQS to Lambda flow with a dead-letter queue)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 (deploy/terraform/events.tf, functions/src/common.py)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (backend/reminders.py, docs/AWS_DEPLOYMENT.md step 1.6)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-2 (backend/src/routes/appointments.ts, backend/src/events.ts)
  - docs.aws.amazon.com SQS developer guide (standard and FIFO queues, visibility timeout, dead-letter queues), SNS fan-out, EventBridge
  - aws.amazon.com/builders-library (retries and backoff with jitter; idempotent APIs)
  - microservices.io/patterns/data/transactional-outbox.html
---

# Event-driven design: queues, topics, retries and idempotency

## What you'll learn

How the parts of a cloud system can tell each other "this happened" without waiting on each other, using queues and topics. You'll also see what goes wrong when a message fails or arrives twice, and the habits that fix it: retries with backoff, dead-letter queues and idempotency.

## Before you start

It helps to have read [Serverless and functions as a service](01-serverless.md), since the code that reacts to events is often a small function.

## A Friday night in Odumase-Krobo

Akosua sells glass beads online from her shop in Odumase-Krobo. When a customer pays with mobile money, her checkout code does four things in a row: it marks the order as paid, sends an SMS receipt, takes the beads off the stock count and books a motor rider.

One Friday night the SMS provider is having a bad evening. Each text takes 30 seconds and then fails. The checkout waits for the SMS step, so every customer stares at a spinning wheel and then sees "Something went wrong". Their money has gone and no rider is coming. Some of them pay again.

How do you build a system where that can't happen, and where a message sent twice doesn't text or deliver twice?

## Direct calls and events

Akosua's checkout uses **direct calls**: it calls each service and waits for an answer before moving on. That's easy to follow, but every service in the chain has to be up and fast at the same moment.

The other way is to publish an **event**: a short record that something has already happened, such as `order.paid` with the order number. The checkout (the **producer**) saves the order, publishes the event and answers the customer at once. Other services (the **consumers**) pick the event up and do their own work in their own time. The producer doesn't know who is listening.

```mermaid
flowchart LR
    subgraph Direct calls
        C1["Checkout"] -->|"wait"| S1["SMS"]
        C1 -->|"wait"| K1["Stock"]
        C1 -->|"wait"| R1["Rider booking"]
    end
    subgraph Events
        C2["Checkout"] -->|"order.paid"| B["Topic"]
        B --> S2["SMS"]
        B --> K2["Stock"]
        B --> R2["Rider booking"]
    end
```

Now if the SMS provider is down, the stock still drops, the rider still comes and the receipt goes out late.

The cost is that no single piece of code tells you what happens when an order is paid; you have to read every consumer. When later steps depend on what earlier ones decided, one program that calls each step in turn and picks the next (AWS Step Functions is a service for this) is easier to follow.

## Queues: one message, one reader

A **queue** holds messages until a consumer is ready. AWS's queue service is SQS. The rule that matters: each message is handled by one consumer. Run three copies of the stock worker on one queue and they share the messages, so when orders pile up, you add workers.

SQS doesn't delete a message when a worker takes it. It hides it (for the **visibility timeout**, 30 seconds by default) until the worker deletes it. If the worker crashes first, the message reappears.

## Topics: one message, many readers

A **topic** works the other way round. Every subscriber gets its own copy of each message. This is **fan-out**, also called publish/subscribe. AWS's topic service is SNS; Google Cloud has Pub/Sub.

Akosua wants every `order.paid` event to reach three consumers, so she needs a topic. The trap is putting all three consumers on one queue instead. The queue gives each message to only one of them, so each order gets a receipt, or a stock update, or a rider. Never all three.

The usual set-up is a topic in front, with one queue per consumer behind it:

```mermaid
flowchart LR
    P["Checkout"] -->|"order.paid"| T["SNS topic"]
    T --> Q1["SMS queue"] --> F1["SMS function"]
    T --> Q2["Stock queue"] --> F2["Stock function"]
    T --> Q3["Rider queue"] --> F3["Rider function"]
    Q1 -.->|"after 3 failures"| D1["SMS dead-letter queue"]
```

If the SMS function is stuck, its queue fills up while stock and riders carry on. (An **event bus** such as AWS EventBridge adds rules about which consumer gets which events.)

## At-least-once delivery

Say the stock worker takes a message, removes the beads from the count, then crashes before deleting the message. The visibility timeout runs out, the message reappears, and another worker removes the beads again.

Most queues and topics, SQS standard queues and SNS standard topics included, promise **at-least-once delivery**: every message gets through, but some get through more than once. SQS FIFO queues drop a copy sent with the same deduplication ID within 5 minutes of the first, but that only stops the producer sending twice. A FIFO consumer that crashes before deleting a message still sees it again. So you design every consumer to cope with seeing a message twice.

## Retries and backoff

Some failures fix themselves: the SMS provider times out, the database is busy, the network drops for a second. Trying again later usually works.

If a thousand messages fail at once and all retry a second later, they knock the struggling provider over again. So each try waits longer than the last, which is called **exponential backoff**: 2 seconds, then 4, then 8, up to a ceiling. Good retry code also adds **jitter**, a small random amount on each wait, so the retries spread out instead of arriving in step.

Other failures, like an event with a missing field, happen on every try, and retrying them forever wastes money and hides the problem.

## Dead-letter queues

A **dead-letter queue** (DLQ) is where a message goes after failing too many times. In SQS you set a `maxReceiveCount` on the main queue; once a message has been received that many times without being deleted, SQS moves it to the DLQ. The message is parked where you can read it, not thrown away, and the DLQ becomes a short list of exactly the messages that broke.

Put an alarm on the DLQ so a person hears about the first dead letter, not the hundredth. Once the bug is fixed, SQS can send the parked messages back to the main queue (a redrive).

## Idempotency

An operation is **idempotent** if doing it twice has the same effect as doing it once. With at-least-once delivery, every consumer should be.

"Set order 1041 to paid" is idempotent by nature. "Take two strings of beads off the stock" run twice takes four, and "send a receipt" run twice sends two. So where you can, write down where things should end up, not the step to get there: "order 1041 has taken two strings" stays true however often you write it, and "minus two" doesn't.

When you can't, use an **idempotency key**: a unique ID that travels with the message. The consumer records the keys it has finished and skips any it has seen. Akosua's own events carry an event ID. Payments come from outside: the mobile money provider tells her checkout about each one with a **webhook**, an HTTP request to an address she gave it, and if the checkout is slow to answer, the provider sends the same payment again. The resend carries the same transaction reference, so that reference is the key. (Her handler should also check the provider's signature, or anyone could post a "payment received" for a free necklace.)

Here's the receipt consumer in Python. The SMS provider times out on its first two calls, `evt-1041` is delivered twice, and `evt-1042` has no "to" field, so it can never work. It prints the waits instead of sleeping.

```python
from collections import deque

MAX_RECEIVES = 3   # after the third failed try, park the message

def backoff(attempt, base=2, cap=60):
    # wait 2, 4, 8, 16... seconds, never more than cap
    return min(cap, base * 2 ** (attempt - 1))

class FlakySms:
    # a pretend SMS provider that times out on its first few calls
    def __init__(self, failures):
        self.failures = failures
        self.sent = []

    def send(self, to, text):
        if self.failures > 0:
            self.failures -= 1
            raise TimeoutError("provider timed out")
        self.sent.append(text)

def run(messages, use_key):
    sms = FlakySms(failures=2)
    queue = deque((m, 1) for m in messages)   # (message, how many times received)
    done, dead = set(), []
    while queue:
        msg, receives = queue.popleft()
        key = msg["event_id"]
        if use_key and key in done:
            print(f"  {key}: seen before, skipped")
            continue
        try:
            sms.send(msg["to"], f"Order {msg['order']} paid. Thank you!")
            done.add(key)
            print(f"  {key}: SMS sent")
        except (TimeoutError, KeyError) as err:
            if receives == MAX_RECEIVES:
                dead.append(msg)
                print(f"  {key}: failed {receives} times, moved to dead-letter queue")
            else:
                print(f"  {key}: {type(err).__name__}, try again in {backoff(receives)}s")
                queue.append((msg, receives + 1))
    print(f"  texts sent: {len(sms.sent)}, dead letters: {len(dead)}")

paid = {"event_id": "evt-1041", "order": 1041, "to": "Efua"}
broken = {"event_id": "evt-1042", "order": 1042}    # no "to": can never work
messages = [paid, broken, paid]                     # evt-1041 delivered twice

print("without an idempotency key")
run(messages, use_key=False)
print("with an idempotency key")
run(messages, use_key=True)

# without an idempotency key
#   evt-1041: TimeoutError, try again in 2s
#   evt-1042: KeyError, try again in 2s
#   evt-1041: TimeoutError, try again in 2s
#   evt-1041: SMS sent
#   evt-1042: KeyError, try again in 4s
#   evt-1041: SMS sent
#   evt-1042: failed 3 times, moved to dead-letter queue
#   texts sent: 2, dead letters: 1
# with an idempotency key
#   evt-1041: TimeoutError, try again in 2s
#   evt-1042: KeyError, try again in 2s
#   evt-1041: TimeoutError, try again in 2s
#   evt-1041: SMS sent
#   evt-1042: KeyError, try again in 4s
#   evt-1041: seen before, skipped
#   evt-1042: failed 3 times, moved to dead-letter queue
#   texts sent: 1, dead letters: 1
```

Without a key the customer gets two receipts; with one, the second copy is skipped. Either way the broken event fails three times and goes to the dead-letter queue.

A real consumer keeps its keys in a database. One catch: if two workers get copies of the same message at the same moment, both can check "seen before?", both hear "no", and both send. So the check and the record must be one step only one worker can win, such as an insert that fails if the key already exists. [The CAP theorem lesson](../02-scale-and-failure/03-cap-theorem-and-replication.md) shows a database doing exactly that for records sent from phones.

## Ordering

An SQS standard queue tries to keep order but doesn't promise to. So the rider function could see `order.cancelled` before `order.paid` and book a rider for a cancelled order.

There are two common fixes. An SQS FIFO queue keeps order within a **message group**, so you make each order number its own group, and events for order 1041 come out in the order they went in. Or, on any queue, give each event a version number and have the consumer ignore one older than what it already has.

## Saving and publishing: the outbox

One gap is left. The checkout saves the order and then publishes `order.paid`. If the server crashes between the two, the order is paid but no event was sent: no receipt, no stock change, no rider.

The fix is a **transactional outbox**: the checkout writes the order and the event (as a row in an `outbox` table) in one database transaction, so both are saved or neither is. A small separate process publishes unsent rows and marks them sent. A crash in between means a row is sent twice, which the consumers already handle. It's the sync queue from [offline-first apps](../04-storage-and-data/02-offline-first-and-sync.md), moved to the server.

## In the course

We learnt event-driven design from the week 7 slides and Lab 7; there was no recorded lecture on it. Lab 7, described in [the serverless lesson](01-serverless.md), had each group publish one appointment event to two functions, and groups later presented their SNS to SQS to Lambda flows in progress reports.

- Group 1 put an SNS topic in front of one SQS queue per consumer, and their Terraform file says why: one SQS message is read by one reader, so two consumers sharing a queue would each see half the events. Each consumer gets its own copy, its own retries and its own dead-letter queue, reached after three failed tries. [Group 1's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's reminder job could overlap with itself, so it claims each appointment before texting: an `UPDATE` that marks it "sending" only if its reminder status is still empty (or was left half-done by a run that crashed more than 15 minutes ago), which only one run can win. A failed SMS is tried again on later runs, and after 3 attempts it's marked failed so the health volunteer can remind the patient in person. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3's API saves the appointment and publishes `appointment.created` only after the save commits. If SNS can't be reached, the booking stands, the error is logged and the reply says `"event": "not_published"`, so the app can send it again (the booking ID comes from the phone, so a resend doesn't book twice). But nothing on the server retries, and a crash between save and publish would go unnoticed. Their code has no outbox table; that's the gap an outbox closes. [Group 3's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-2)

## Revision

**Key points**

- Publishing an event lets the producer carry on while consumers react in their own time, so one slow service doesn't stop the rest.
- A queue gives each message to one consumer; a topic gives every subscriber a copy. For several consumers of one event, put a topic in front of one queue per consumer.
- Most queues and topics deliver at least once, so every consumer must cope with duplicates.
- Retry failures that fix themselves with exponential backoff and jitter. After a few tries, move the message to a dead-letter queue and alarm on it.
- Make consumers idempotent: record where things should end up, or keep an idempotency key with a write only one worker can win.
- Keep order per item where it matters (FIFO message groups or version numbers), and save data with its event in one transaction (an outbox).

**Definitions**

- **Event**: a record that something has already happened, such as `order.paid`.
- **Queue**: holds messages until a consumer takes them; each message goes to one consumer.
- **Topic**: delivers a copy of each message to every subscriber (fan-out).
- **Visibility timeout**: how long SQS hides a message a worker has taken before another worker can have it.
- **At-least-once delivery**: every message arrives, but some arrive more than once.
- **Dead-letter queue**: where a message goes after failing too many times, so it can be inspected.
- **Idempotent**: doing it twice has the same effect as doing it once.
- **Idempotency key**: a unique ID that lets a consumer spot a message it has already handled.
- **Transactional outbox**: saving an event in the same transaction as its data, then publishing it separately.

**Practice questions**

1. A school fees app publishes `fees.paid`. A receipt SMS, a ledger update and a note to the class teacher must all happen. A developer points all three functions at one SQS queue. What goes wrong, and how should it be set up?

    ??? note "Answer"
        Each queue message goes to only one consumer, so each payment triggers a receipt, or a ledger update, or a note, never all three. Publish `fees.paid` to a topic (such as SNS) and give each consumer its own queue subscribed to it.

2. A ride-hailing app's "credit the driver" function adds the fare to the driver's balance for each `trip.finished` event. Drivers in Takoradi say some trips are paid twice. Why, and what are two fixes?

    ??? note "Answer"
        The queue delivers at least once, and adding a fare isn't idempotent. Fix one: record each trip ID as an idempotency key with a write that fails if it already exists, and skip the payment when it does. Fix two: store one payment row per trip ID and add up those rows for the balance.

3. A clinic's reminder function fails on every event after a bug puts badly formed events on its queue. There's no dead-letter queue and retries never stop. What happens, and what would you change?

    ??? note "Answer"
        The function keeps running, and costing money, on work that can never succeed, and nobody is told. Add a dead-letter queue with a small `maxReceiveCount` (say 3), retry with backoff, and alarm on the dead-letter queue so someone fixes the bug and redrives the events.

## Further reading

- [Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/), from the Amazon Builders' Library
- [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/), also from the Builders' Library
- [Amazon SQS dead-letter queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html), AWS's guide
- [Amazon SQS FIFO queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues.html), on ordering and message groups
- [Fan-out with Amazon SNS](https://docs.aws.amazon.com/sns/latest/dg/sns-common-scenarios.html), a topic in front of queues
- [Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html), Chris Richardson's write-up of the pattern
