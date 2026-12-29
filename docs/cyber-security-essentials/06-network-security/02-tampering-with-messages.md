---
title: "Tampering with messages: substitution, insertion and replay"
course: cyber-security-essentials
topic: network-security
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 13.md (00:07 to 04:24 message order vs packet order, TCP corrects packet order but not the order of separate transactions; 05:15 to 05:42 hold a message until it is checked; 06:05 to 06:45 substitution, knowing the field positions is enough; 08:56 to 09:44 formatted messages, non-malicious causes such as crossover on a multiplexed link; 09:56 to 10:17 insertion, nothing removed; 11:06 to 11:50 the Great Cannon example; 12:14 to 12:39 encryption alone is not enough, encrypt then add a MAC or signature; 12:53 to 15:06 replay, the attacker never reads the message; 15:21 to 15:49 message sequence numbers and timestamps; 16:05 to 17:20 a genuine-looking repeat needs a per-transaction second factor; 18:36 to 20:44 idempotency exchange, 19:25 an earlier remark withdrawn (speaker labels unreliable); 20:55 to 21:10 TCP uses the same idea; 21:24 to 22:28 a minute to read the replay figure on the next slide, probably slide 35, not discussed; 23:10 data integrity defined). The lecturer's bank, invoice, SMS and payment examples are not reused.
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 9.md (20:11 to 21:21 replay and delay named as an attack scenario; the example itself not reused)
  - School/Cyber Security Essentials/lectures, L13 Computer Networks and Network Security deck slides 29 to 36 (checking only; sequencing, substitution, insertion, replay, challenge-response, integrity properties; slide examples not reused)
  - School/Cyber Security Essentials/prosits/2, Authentication and Access Control Assignment (the replayed-response test, problem only)
  - RFC 9293 (August 2022) section 2.2 (reliable, in-order byte stream; sequence numbers detect loss)
  - RFC 8446 section 5.3 (64-bit record sequence number per direction, mixed into each record's nonce), Appendix E.2 (records delivered out of order fail AEAD checks), section 2.3 (0-RTT, "no guarantees of non-replay between connections"), section 8 (client retries can duplicate application messages)
  - RFC 4303 section 3.4.3 (ESP anti-replay window, minimum 32 packets, 64 preferred and the default)
  - RFC 4120 section 1.6 (Kerberos clocks loosely synchronised, typically to about 5 minutes, for replay detection) and section 3.2.3 (server MUST use a replay cache for authenticators inside the allowed clock skew, unless it has its own replay protection)
  - citizenlab.ca/2015/04/chinas-great-cannon (10 April 2015; the Great Cannon dropped some requests for Baidu scripts, about 1.75 per cent, and answered with a malicious script; DDoS on GreatFire.org and GitHub)
  - Code run with uv run python3 (Python 3.14.10) on 29 December 2026, on a laptop with no network use
---

# Tampering with messages: substitution, insertion and replay

## What you'll learn

How someone can change, add, drop, reorder or repeat an app's messages even when each one is encrypted and every packet arrives, why a MAC alone can't stop a repeat, and how message numbers, timestamps and nonces do.

## Before you start

[How networks look to an attacker](01-networks-and-reconnaissance.md) covers packets and TCP. MACs are in [Hashes, MACs and digital signatures](../05-cryptography/04-hashes-macs-and-signatures.md), CTR and GCM modes in [Symmetric encryption, AES and modes](../05-cryptography/02-symmetric-encryption-and-modes.md), and TLS in [Certificates, PKI and TLS](../05-cryptography/05-certificates-pki-and-tls.md).

## Two bad nights at the Gambaga ambulance station

Nmanbila Wumbila runs the dispatch desk at the district ambulance station in Gambaga, with two ambulances, Crew 1 and Crew 2. When a call comes in, she types the job into an app on her laptop: a job number, the crew, where to go and a line about the patient. The app encrypts it with AES in CTR mode, using one key built into every crew phone, and posts it over mobile data to a small relay server. Each crew phone asks the relay every few seconds, over plain HTTP, for anything new, and shows each job as it arrives.

One evening in October, at 19:52, she sent job 412 to Crew 1: a man thrown off a motorbike at the junction by the lorry station. Ninety seconds later his brother rang to say a neighbour had taken him to the health centre on a tricycle, so she sent an update: "412: patient now at the health centre". Crew 1's phone got the update first and the original job second, which it put on top as the newest. The crew drove to the junction, found nobody, and lost 15 minutes.

Two weeks later, at 02:10, Crew 2's phone showed job 431: a boy of 9 with a snake bite at a farmhouse 11 km out of town. Nmanbila had sent nothing since midnight. Job 431 was real, but she had sent it nine days earlier, and the boy was treated that night. Crew 2 was away for 50 minutes, so when a woman in labour called at 02:35, only Crew 1 was left. The relay's log showed the 02:10 message posted from 203.0.113.7, an address Nmanbila's laptop had never used.

Both nights every message was encrypted, and every message that arrived was intact. So what went wrong, and what would have caught it?

## Packets in order, messages out of order

TCP (Transmission Control Protocol) numbers every byte it sends, so the receiver can put pieces back in order and ask again for a missing one. RFC 9293 calls this "a reliable, in-order, byte-stream service". That promise holds inside one connection.

Job 412 and its update were two separate HTTP requests. Nmanbila's mobile data dropped while the first was going out, so the app retried it on a new connection two minutes later, after the update had gone through on its own. TCP had nothing to fix: it doesn't know the two are related, or which Nmanbila meant first.

```mermaid
sequenceDiagram
    participant L as Nmanbila's laptop
    participant R as Relay
    participant P as Crew 1's phone
    L-xR: job 412 (connection A drops)
    L->>R: 412 update (connection B)
    R->>P: 412 update
    L->>R: job 412 again (connection C, 2 min later)
    R->>P: job 412
    Note over P: shows the update first, then the job on top as newest
```

So the app has to carry its own idea of order. Nobody attacked anyone that night.

## Five ways to tamper with a message stream

The second night someone did. Someone on the path can do five things to a stream of messages, and Nmanbila's system allowed all five.

Substitution replaces one part of a message with something else. CTR has no change check ([05-02](../05-cryptography/02-symmetric-encryption-and-modes.md)), so an attacker who knows where the crew sits in the layout can flip "1" to "2" without the key.

Insertion adds a message, or part of one, that the sender never sent. XOR (combining two strings of bits so matching bits give 0) a captured job's ciphertext with its guessed text and you get its keystream, the bytes it was encrypted with. XOR that with your own text, such as "412: patient gone, return to base", and you have a new job that decrypts properly. The phones kept no record of what they had seen, so they'd accept it.

Deletion drops a message, such as the 412 update.

Reordering delivers messages out of the order they were sent in, as the first night did by accident. An attacker does it by holding one back.

Replay sends a recorded message again later; the attacker never needs to read it or hold the key. At 02:10 job 431 was genuine, so the phone showed it.

## A MAC stops forgeries, not repeats

A **MAC** (message authentication code) is a tag computed from the message and a secret key. Change one bit and the tag no longer matches, and nobody without the key can make a new one. AES-GCM builds one in.

A MAC would have stopped the flipped crew number and the made-up "return to base". But the 02:10 replay was a real message with its real tag. A tag says "someone with the key made exactly these bytes", not when, or whether the phone has seen them before. It also can't notice a message that never arrives.

With one key in every phone, anyone holding a crew phone could tag messages for all of them, so each phone needs its own key.

## Numbering every message

A **sequence number** is a counter the sender puts in each message: 1, 2, 3 and so on. The receiver remembers the highest it has seen. The number must sit inside the part the MAC covers, or an attacker could change it. Then:

- A replay carries a number the phone has already seen, so it's rejected.
- A gap (3 arrives, 2 never did) shows a message is missing, and the phone asks dispatch to resend it.
- A missing number that turns up late is shown as older than what's on screen.

Keep one counter per key and per direction. Save it before acting on a message, because a phone that restarts at 0 after a flat battery accepts every old message again. And a gap shows only when the next message arrives, so dispatch should expect a "received" reply to every job within a minute, and phone the crew if none comes.

Lower layers number their messages too. TLS 1.3 keeps a 64-bit record counter in each direction and mixes it into every record's nonce (RFC 8446, section 5.3), so a record replayed or reordered inside one connection fails to decrypt. IPsec, often used for [VPNs](04-firewalls-segmentation-and-vpns.md), keeps a sliding window of recent numbers: it must support at least 32 packets, and 64 is the recommended default (RFC 4303, section 3.4.3).

Switching the relay to HTTPS helps: nobody on the path could read, flip or usefully record jobs. But TLS protects one connection at a time, and a message sent again on a new connection looks new to it. RFC 8446 even says its "0-RTT" data (which a returning client sends before the handshake finishes) has "no guarantees of non-replay between connections" (section 2.3). So the checks have to travel inside the message, from Nmanbila's laptop to the phone.

## Timestamps and nonces

A **timestamp** lets the receiver reject anything too old. A phone refusing jobs over two minutes old would have stopped the nine-day-old replay,, but a crew out of signal for ten minutes would lose real jobs too.

Timestamps also need clocks that agree. Kerberos, the sign-in system behind Windows domains, allows about 5 minutes' difference (RFC 4120, section 1.6) and remembers every request it sees inside that window (its replay cache, section 3.2.3), because a timestamp alone would let a replay within five minutes through. What the timestamp buys is a limit on how long the receiver must remember.

A **nonce** is a value used once; here, a random one that proves a message is fresh. The strongest form is a challenge, picked by the receiver. When a crew phone asks "anything for me?", it sends a fresh random value, and the reply must include it inside the MAC. A recorded reply carries an old value and fails, with no clock or saved counter needed. Passkey sign-in works this way ([lesson 04-03](../04-identity-and-access/03-passkeys-and-phishing-resistant-login.md)).

## A repeat that is genuine

On the first night the app resent the same sealed job, number and all, so with counters the copy would count as a repeat. But suppose the first copy had arrived and the app rebuilt the job as a new message for the retry (a new number and a new tag). That passes every check, and Crew 1's phone sounds a second alarm for the same man.

That isn't an attack, so the fix isn't a security check. The phone treats the job number as the job's identity: another message for 412 updates job 412 and never creates a second one. This is idempotency, covered in Software Engineering's [queues and concurrency lesson](../../software-engineering-essentials/05-software-architecture/06-queues-storage-and-concurrency.md) and Cloud Computing's [event-driven design](../../cloud-computing/07-serverless-and-events/02-event-driven-design.md).

## Trying it

Run this with `uv run python3 dispatch_check.py`. It uses only Python's standard library, with HMAC (the MAC built from a hash in [05-04](../05-cryptography/04-hashes-macs-and-signatures.md)), and sends nothing over a network. Try replaying real traffic only on systems you own or have written permission to test; in Ghana, interfering with other people's systems can break the [Cybersecurity Act 2020 (Act 1038)](https://www.csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf).

```python
import hashlib, hmac, json, os

key = os.urandom(32)  # one key per crew phone, known only to that phone and dispatch

def seal(number, job, text):
    msg = json.dumps({"n": number, "job": job, "text": text}).encode()
    return msg, hmac.new(key, msg, hashlib.sha256).digest()

class CrewPhone:
    def __init__(self):
        self.last = 0        # highest message number seen (kept on disk in real life)
        self.missing = set() # numbers skipped over, still expected

    def receive(self, msg, tag):
        if not hmac.compare_digest(hmac.new(key, msg, hashlib.sha256).digest(), tag):
            return "rejected: tag doesn't match"
        m = json.loads(msg)
        n, line = m["n"], f"job {m['job']}: {m['text']}"
        if n > self.last:
            self.missing |= set(range(self.last + 1, n))
            self.last = n
            gap = f" (missing {sorted(self.missing)}, asking dispatch)" if self.missing else ""
            return "shown: " + line + gap
        if n in self.missing:
            self.missing.remove(n)
            return f"shown as OLDER than {self.last}: " + line
        return f"rejected: message {n} already seen"

phone = CrewPhone()
m1 = seal(1, 412, "man off motorbike, junction by the lorry station")
m2 = seal(2, 412, "UPDATE: patient now at the health centre")
m3 = seal(3, 431, "boy, 9, snake bite, farmhouse 11 km out, east road")

print("a:", phone.receive(*m2))   # the update overtakes the job
print("b:", phone.receive(*m1))   # the job turns up late
forged = m3[0].replace(b"east road", b"west road")
print("c:", phone.receive(forged, m3[1]))   # substitution, old tag
print("d:", phone.receive(*m3))   # the real message 3
print("e:", phone.receive(*m3))   # replay of message 3
print("f:", phone.receive(*m1))   # replay of message 1

# Output from a run on 29 December 2026 with Python 3.14:
# a: shown: job 412: UPDATE: patient now at the health centre (missing [1], asking dispatch)
# b: shown as OLDER than 2: job 412: man off motorbike, junction by the lorry station
# c: rejected: tag doesn't match
# d: shown: job 431: boy, 9, snake bite, farmhouse 11 km out, east road
# e: rejected: message 3 already seen
# f: rejected: message 1 already seen
```

A real phone would also cap the `missing` set, as IPsec caps its window.

## What the station changes

Each phone now has its own key, every job is sealed with AES-GCM with its message number, time sent and job number inside the tag, and the phones run the checks above and save the counter. The relay moves to HTTPS and takes posts only from the dispatch laptop, and every job needs a "received" reply within a minute or Nmanbila phones the crew.

## In the course

Lecture 13 opened on message order against packet order (00:07 to 04:24): TCP fixes packet order but not the order of separate transactions, and a doubtful message should be held until checked (05:15 to 05:42). Then came substitution (06:05 to 09:44), including accidental causes such as crossover on a shared line, and insertion (09:56 to 10:17). Encryption alone isn't enough: add a MAC or a signature (12:14 to 12:39). Replay followed (12:53 to 15:06), with sequence numbers and timestamps as defences (15:21 to 15:49), a fresh second factor for each transaction to catch a repeat that looks genuine (16:05 to 17:20), and the link to how TCP numbers packets (20:55 to 21:10). The lecture gave us a minute to read the next slide's replay figure, probably slide 35's challenge-response, without discussing it (21:24 to 22:28), then defined data integrity (23:10). Lecture 9 had named replay and delay among its attack scenarios (20:11 to 21:21). Deletion wasn't covered as an attack of its own.

Two corrections. The insertion example was China's Great Cannon (2015). Citizen Lab's report says it dropped about 1.75 per cent of requests for scripts from Baidu's servers and answered with a malicious script that aimed visitors' browsers at GreatFire.org and GitHub, so it was closer to substituting a whole response, and it relied on unencrypted traffic. And when a student raised idempotency (18:36 to 20:44), the definitions got tangled and an earlier remark was withdrawn (19:25); the section on genuine repeats above gives the standard meaning.

## Revision

**Key points**

- TCP orders bytes within one connection. It can't know that two separate messages belong together or which came first.
- The five stream attacks are substitution, insertion, deletion, reordering and replay. Encryption alone stops none of them.
- A MAC stops changed or made-up messages, but a replayed message carries a valid tag, and a deleted one leaves nothing to check.
- Sequence numbers inside the MAC catch replays, gaps and reordering. Keep one counter per key and direction, and save it before acting.
- A genuine retry needs idempotency, not a security check: the job number decides whether work is new.

**Definitions**

- **Substitution**: replacing part of a message with something else on the way.
- **Insertion**: adding a message, or part of one, that the sender never sent.
- **Deletion**: dropping a message so it never arrives.
- **Reordering**: delivering messages in a different order from the one they were sent in.
- **Replay**: sending a real, recorded message again later.
- **MAC**: a tag computed from a message and a secret key.
- **Sequence number**: a counter in each message that lets the receiver spot repeats, gaps and reordering.
- **Timestamp**: the time a message was sent, used to reject messages that are too old.
- **Nonce**: a value used once; as a challenge, a random value the receiver picks and the reply must include.
- **Idempotency**: doing the same request twice has the same effect as doing it once.

**Practice questions**

1. An irrigation scheme in Langbinsi opens and closes field gates by sending messages such as "open gate 4" and "close gate 4" to a controller over mobile data. Each message has an HMAC tag (a MAC built from a hash) and nothing else. Name the attack in each case, and say whether the tag catches it: (a) Monday's "open gate 4" is recorded and sent again on Thursday; (b) "close gate 4" never arrives; (c) "open gate 4" and "close gate 4" arrive in the wrong order.

    ??? note "Answer"
        (a) Replay, (b) deletion, (c) reordering. The tag catches none, because every message that arrives is real and correctly tagged. A sequence number inside the tag catches all three: a repeated number, a gap once the next message comes, and "open" arriving with a lower number than "close".

2. The Langbinsi controller adds sequence numbers but keeps the last number only in memory. After a power cut it starts again at 0. What can an attacker who has recorded last week's messages do, and how do you fix it?

    ??? note "Answer"
        Replay every recorded message, since all their numbers are now above 0. Save the counter to storage before acting on each message, or after a restart have the controller send a random challenge and accept only messages that include it.

3. The sender in Langbinsi gets no answer to "open gate 4, request 5521", so it sends the same request again with a new sequence number and a new tag. The controller had already opened the gate the first time. Should the counter reject the second message? What should the controller do?

    ??? note "Answer"
        No. It has a fresh number and a valid tag, so it's genuine and the counter is right to pass it. The controller should treat request 5521 as one request that is already done, answer "done" again and leave the gate as it is. That's idempotency, a different problem from freshness.

## Further reading

- [RFC 9293: Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293), section 2.2 on TCP's in-order byte stream
- [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446), section 5.3 on record sequence numbers and section 8 on 0-RTT and replay
- [RFC 4303: IPsec ESP](https://www.rfc-editor.org/rfc/rfc4303), section 3.4.3 on the anti-replay window
- [China's Great Cannon](https://citizenlab.ca/2015/04/chinas-great-cannon/), Citizen Lab's 2015 report
- Ross Anderson, [Security Engineering](https://www.cl.cam.ac.uk/~rja14/book.html) (3rd edition, free online), chapter 4 on protocols: freshness, nonces and replay
