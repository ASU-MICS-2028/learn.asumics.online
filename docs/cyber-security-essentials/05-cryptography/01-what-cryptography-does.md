---
title: "What cryptography does, and how it gets attacked"
course: cyber-security-essentials
topic: cryptography
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 9.md (05:05 to 05:16 OWASP; 11:52 and 26:12 to 26:22 data in transit and at rest; 12:00 to 25:26 attack scenarios and the goals, 24:28 availability only indirect; 27:12 to 31:30 terms, 31:10 to 31:30 algorithms public, key secret; 33:01 to 33:20 quantum; 33:44 to 37:13 cryptanalysis and cryptology; 38:40 to 42:33 classical ciphers, left to self-study; 43:10 to 43:27 never implement it yourself; 49:40 to 57:54 stream and block; 58:05 to 65:15 brute force, 60:50 DES 56-bit, 64:47 "beyond eighty bits" (corrected); 67:19 to 79:05 ciphertext-only to chosen-text, 77:55 to 78:23 chosen text as a fifth model)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 1.md (40:37 to 41:48 Base64 in the CyberChef recipe; 66:52 to 67:50 a student shows Base64 decodes with no key and the lecturer agrees; 148:48 to 153:44 one-time pad)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 2.md (01:10 to 01:20 everything except availability)
  - School/Cyber Security Essentials/lectures/L08 Cryptographic Tools deck (slides 3 to 25) and L01 Security Landscape deck (slide 5, quantum); checking only, no examples reused
  - School/Cyber Security Essentials/prosits/2 (trigger 2, problem only)
  - School/lessons/cyber-outline.md (row 05-01, rulings 2, 8 and 10) and cyber-taught.md (A1, C1, C2, D)
  - NIST SP 800-131A Rev. 2 (112-bit minimum; 80 bits before 2014)
  - NIST IR 8547 (final, October 2026; quantum-vulnerable public-key deprecated after 2030, disallowed after 2035; symmetric standards not expected to need replacing; NIST's 112-bit symmetric options disallowed in 2030)
  - NIST news release, 13 August 2024 (FIPS 203 ML-KEM, FIPS 204 ML-DSA, FIPS 205 SLH-DSA)
  - EFF, Cracking DES (July 1998, 56 hours, under US$250,000; January 1999, 22 hours 15 minutes with distributed.net)
  - RFC 4648 (Base64), RFC 8439 (ChaCha20), FIPS 197 (AES)
  - Kerckhoffs, La cryptographie militaire (1883); Shannon, Communication Theory of Secrecy Systems (1949)
  - Code run with uv run python3, 29 Dec 2026
---

# What cryptography does, and how it gets attacked

## What you'll learn

What cryptography can and can't protect, the basic words, and how ciphers get attacked: by trying every key, by what the attacker knows, and through home-made code. Also why Base64 hides nothing, and what quantum computers change.

## Before you start

[What security protects](../01-security-foundations/01-what-security-protects.md) explains confidentiality, integrity, availability, authenticity and non-repudiation. [Security design principles](../01-security-foundations/02-security-design-principles.md#4-open-design) introduces open design, which this lesson takes further. [Storing passwords, and how they get cracked](../04-identity-and-access/02-storing-and-attacking-passwords.md) does brute force on passwords; here we do it on keys.

## A file that ends in "=="

Edudzi Akpabli runs a land-surveying office in Bodada with one assistant and a GNSS receiver (a satellite positioning set). After each job she sends two things: a site plan as a PDF, and a list of the plot's boundary pillars with their coordinates. They go to the client and, when the client registers the land, to the lands office.

Change one pillar's easting (its distance east of a fixed origin; the northing is its distance north) by a few metres and a fence goes up on a neighbour's land. Let a buyer's plot be seen before the paperwork is done and someone else can try to sell it.

Her survey software has a "secure export" button, and she has used it for every coordinate list this year. The file it makes is a block of letters and digits ending in "==".

In March a client's daughter pastes one into a free website and reads every pillar in under a minute. So was the file ever encrypted? And what would real encryption have done for Edudzi, and what wouldn't it?

## Base64 is a costume

Here is roughly what the button did:

```python
import base64

# What the "secure export" button produced for one plot (invented coordinates)
exported = base64.b64encode(
    b"Pillar,Easting,Northing\n"
    b"BP1,412305.80,611872.45\nBP2,412385.80,611872.45\n"
).decode()
print(exported[:44] + "...")

# Anyone can undo it: no key, no secret, one function call
print(base64.b64decode(exported).decode())

# UGlsbGFyLEVhc3RpbmcsTm9ydGhpbmcKQlAxLDQxMjMw...
# Pillar,Easting,Northing
# BP1,412305.80,611872.45
# BP2,412385.80,611872.45
```

**Base64** (RFC 4648) turns any bytes into 64 safe characters so they survive email and web forms. Every 3 bytes become 4 characters, and "=" pads the end. It is an **encoding**: a public rule for writing data in another form, with no key, so anyone can reverse it.

## What cryptography can do for Edudzi

For her office, cryptography supports four goals:

| Goal | What goes wrong in Bodada without it | What cryptography adds |
|---|---|---|
| Confidentiality | Someone on the same café Wi-Fi reads a buyer's coordinates before registration | Encryption: only the key holder can read the list |
| Integrity | A pillar's northing is changed on the way to the lands office | A MAC (a check value made with a secret key) or a signature: any change is caught |
| Authenticity | A forged site plan arrives "from" her office | A MAC or signature: only her key could have made it |
| Non-repudiation | A client later says he never approved the final boundary | A digital signature from his own key, which only he holds |

Encryption alone covers only the first row; the others have their own lesson ([04-hashes-macs-and-signatures](04-hashes-macs-and-signatures.md)).

It protects data **in transit** (crossing a network, such as an email to the lands office) and **at rest** (stored, such as the plans on her laptop's disk).

### What it can't do: availability

Availability means the data is there when you need it. Cryptography can't keep the lands office's email server up, and it can even work against availability: if Edudzi loses the key to last year's archive, those plans are gone for her too.

## The words

```mermaid
flowchart LR
    P["Plaintext<br/>pillar list"] --> E["Encrypt<br/>(algorithm)"]
    K1["Key"] --> E
    E --> C["Ciphertext<br/>looks random"]
    C --> D["Decrypt<br/>(same algorithm)"]
    K2["Key"] --> D
    D --> P2["Plaintext<br/>pillar list"]
```

**Plaintext** is the readable data, Edudzi's pillar list. **Ciphertext** is what encryption turns it into, which should look like random bytes. The **algorithm**, or **cipher**, is the recipe, such as AES. The **key** is the secret input; with symmetric encryption the same key locks and opens.

**Cryptanalysis** is the work of breaking a cipher: finding the plaintext or the key from what an attacker can see.

### Kerckhoffs's principle

In 1883 Auguste Kerckhoffs published six rules for military ciphers. His second says the system must not need to be secret, and must be able to fall into enemy hands without harm.

So the algorithm is public and only the key is secret. That helps Edudzi: AES has been attacked in public since the late 1990s, and if her assistant leaves she changes a 32-byte key, not her whole system.

## Classical and modern ciphers

The oldest ciphers work on letters. Julius Caesar, according to the Roman writer Suetonius, wrote to friends with each letter moved three places along the alphabet, so A became D. There are only 25 useful shifts, so anyone can try them all, and the shift doesn't even hide how often each letter appears. Other classical ciphers swap letters by a table (substitution) or shuffle their order (transposition), and frequency counts break them too.

The one-time pad combines the message with a random key as long as the message, used once and then destroyed. Shannon proved in 1949 that this gives perfect secrecy: the ciphertext tells you nothing at all. The catch is the key. Edudzi would need a fresh random key as long as every plan she sends, delivered safely in advance, and a pad page used twice loses the perfection. Soviet pads reused in the 1940s let the US Venona project read some of their messages.

Modern ciphers such as AES work on bits, not letters, and use a short key, 128 or 256 bits, that can be reused safely for many messages. How AES handles messages longer than one block is in [02-symmetric-encryption-and-modes](02-symmetric-encryption-and-modes.md).

## Stream and block ciphers

A **stream cipher** encrypts data a bit or byte at a time. It grows a long stream of random-looking bits from the key and a nonce (a number used once, fresh for each message), then combines it with the plaintext using XOR (same bits give 0, different bits give 1). The same XOR again gives the plaintext back. ChaCha20 (RFC 8439) is a stream cipher that TLS, the encryption behind HTTPS, can use; devices without AES hardware often prefer it.

A **block cipher** encrypts a fixed-size chunk at once. AES works on 16-byte blocks; how longer messages are handled is lesson 02.

## How attackers go after a cipher

### Brute force: try every key

A **brute-force attack** on a cipher tries every possible key until the output reads as plaintext. Here is a toy with only 256 keys: every byte XORed with the same one-byte key.

```python
# TOY ONLY: XOR every byte with the same one-byte key. Never use this.
plain = b"Pillar,Easting,Northing\nBP1,412305.80,611872.45\n"
key = 90
cipher = bytes(b ^ key for b in plain)
print(cipher[:12])

# Brute force, ciphertext only: try all 256 keys and keep any whose output
# is entirely printable text (letters, digits, punctuation, spaces, newlines)
def looks_like_text(data):
    return all(32 <= b < 127 or b == 10 for b in data)

hits = [k for k in range(256) if looks_like_text(bytes(b ^ k for b in cipher))]
print("keys that give printable text:", hits)

# Known plaintext: one known byte gives the key at once
print("key from the first byte, known to be 'P':", cipher[0] ^ ord("P"))

# b'\n366;(v\x1f;).3'
# keys that give printable text: [90]
# key from the first byte, known to be 'P': 90
```

The search needed no known words, only that the plaintext is ordinary text. The second attack needed one byte.

Modern ciphers have far too many keys to try, as long as the key is long enough. Each extra bit doubles the count. At an assumed trillion keys a second:

| Key length | Keys to try | Time to try them all |
|---|---|---|
| 40 bits | \( 1.1 \times 10^{12} \) | 1.1 seconds |
| 56 bits | \( 7.2 \times 10^{16} \) | 20 hours |
| 80 bits | \( 1.2 \times 10^{24} \) | 38,000 years |
| 128 bits | \( 3.4 \times 10^{38} \) | \( 1.1 \times 10^{19} \) years |
| 256 bits | \( 1.2 \times 10^{77} \) | \( 3.7 \times 10^{57} \) years |

On average the key turns up halfway, so halve each time. DES, the US standard from 1977, had a 56-bit key. In July 1998 the Electronic Frontier Foundation built a machine for under US$250,000 that found a DES key in 56 hours, and in January 1999, working with volunteers' computers, it took 22 hours and 15 minutes. NIST's rule today (SP 800-131A Rev. 2) is at least 112 bits of security for new protection; before 2014 it was 80. NIST IR 8547 adds that NIST's few 112-bit symmetric options will be disallowed (no longer allowed under its rules) in 2030, so aim for 128: AES-128 and AES-256 are both fine.

### Cryptanalysis: the four attack models

Cleverer attacks use the cipher's maths and whatever extra the attacker has. The **attack models** rank that from least to most:

| Model | What the attacker has | In Edudzi's office |
|---|---|---|
| Ciphertext-only | Encrypted data and the (public) algorithm | Someone copies her encrypted email off the café Wi-Fi |
| Known-plaintext | Some plaintext with its matching ciphertext | Every coordinate list uses the same column names, and a client shares his own decrypted plan |
| Chosen-plaintext | Can get plaintext of their choice encrypted | A stranger books a survey online with a name and notes he wrote, and the office system encrypts them into the job file he can later see |
| Chosen-ciphertext | Can get ciphertext of their choice decrypted, or learn something from trying | He sends doctored encrypted files to an upload page and watches whether it says "damaged file" or "wrong format" |

The XOR toy fell to the first two at once. Attackers can nearly always guess some of the plaintext, so a cipher that falls to known plaintext is useless. Chosen plaintext is free with public-key encryption, since anyone may encrypt with a public key. Chosen-ciphertext sounds far-fetched, but a server that answers differently to different bad ciphertexts leaks; "padding oracle" attacks have read whole messages that way. AES in a proper mode is meant to resist all four.

### Never write your own crypto

Edudzi's assistant offers to "improve" the export: XOR every byte with the word BODADA, then Base64 it. It fails two ways:

- It is the toy above with a 6-byte key. The key repeats every 6 bytes and every file starts with "Pillar", so those 6 known bytes give back the whole key.
- The "secret formula" breaks Kerckhoffs's rule: once someone sees the script, every file ever made with it is open.

Even with a good algorithm, home-made code slips: a predictable random generator (Python's `random`; use `secrets` for keys), a reused nonce, an error message that leaks. OWASP's Top 10:2025 puts cryptographic failures fourth. Use a maintained library, such as Python's `cryptography` package, with its defaults.

## Quantum computers

A large enough quantum computer would run Shor's algorithm, which breaks RSA, Diffie-Hellman and elliptic-curve cryptography: the public-key methods behind HTTPS, signatures and key exchange ([03-public-key-and-hybrid-encryption](03-public-key-and-hybrid-encryption.md)). None that big exists yet. Symmetric ciphers are much less exposed, and NIST doesn't expect to replace AES.

The worry today is "harvest now, decrypt later": an attacker records encrypted traffic now and waits. A boundary file sent today can still matter decades from now.

On 13 August 2024 NIST published its first three post-quantum standards, FIPS 203 to 205, for agreeing on keys and for signatures. Its transition plan, NIST IR 8547 (final in October 2026), deprecates quantum-vulnerable public-key algorithms after 2030 (still allowed, but on the way out) and disallows them after 2035. The new methods reach Edudzi through software updates.

## What Edudzi changes

She stops trusting the "secure export" and encrypts plans with a standard tool and keys she controls, kept apart from the files and backed up. She also signs what goes to the lands office, so a changed pillar is caught ([04-hashes-macs-and-signatures](04-hashes-macs-and-signatures.md)).

## In the course

Lecture 9 was the main cryptography lecture. After OWASP's ranking (05:05), attack scenarios led to the goals, with availability only indirect (12:00 to 25:26). The terms and the public-algorithm rule followed (27:12 to 31:30), then cryptanalysis (33:44 to 37:13). Quantum got a short mention (33:01 to 33:20), with the claim that a quantum computer could break a scheme within a minute; no such machine exists yet. Classical ciphers were left to a self-study deck (38:40 to 42:33), and "never implement algorithms on your own" came at 43:10. Then stream and block ciphers (49:40 to 57:54), brute force and DES (58:05 to 65:15) and the attack models (67:19 to 79:05), including a fifth, chosen text, where the attacker has both chosen plaintexts and chosen ciphertexts (77:55 to 78:23). At 64:47 the lecture said anything beyond 80 bits is the standard; that was NIST's minimum before 2014, and it is now 112.

In the CyberChef lab in Lecture 10, a Base64 step followed RSA encryption (40:37); a student showed it decodes with no key, and the lecturer agreed (66:52 to 67:50). Later the same session explained the one-time pad and why it is perfect but impractical (148:48 to 153:44). Lecture 10's short second part closed the cryptographic tools lecture: cryptography gives everything except availability (01:20).

ProSit 2's crypto trigger put several of these mistakes into one case; lessons 03 to 05 take them apart.

## Revision

**Key points**

- Cryptography supports confidentiality, integrity, authenticity and non-repudiation. It doesn't give availability, and a lost key can destroy it.
- Base64 is an encoding with no key. The algorithm is public and only the key is secret.
- Every extra key bit doubles brute-force work. 56 bits fell in 1998; NIST asks for at least 112 today and 128 from 2030.
- Attack models, weakest attacker first: ciphertext-only, known-plaintext, chosen-plaintext, chosen-ciphertext.
- Use maintained libraries, never home-made crypto. Quantum computers threaten public-key methods most; NIST's FIPS 203 to 205 are the replacements.

**Definitions**

- **Plaintext and ciphertext**: the readable data, and its encrypted form.
- **Key**: the secret input that controls the cipher (the public algorithm).
- **Kerckhoffs's principle**: a cipher must stay secure even when everything about it except the key is known.
- **Encoding**: a public, keyless way of rewriting data, such as Base64.
- **Stream and block ciphers**: one encrypts a bit or byte at a time with a key stream, the other a fixed-size block (16 bytes for AES).
- **Brute-force attack**: trying every possible key.
- **Attack model**: what the attacker has to work with: only ciphertext, some known plaintext, plaintext of their choice encrypted, or ciphertext of their choice decrypted.

**Practice questions**

1. A toll road near Papase sells monthly passes as encrypted QR codes, scanned at the barrier. Name the attack model in each case: (a) a man photographs other drivers' codes and studies them; (b) he buys ten passes with number plates and names he picks and studies their codes; (c) he knows every code ends with the expiry date, which is printed on the pass; (d) he prints altered codes and watches whether the barrier says "invalid" or "expired".

    ??? note "Answer"
        (a) Ciphertext-only. (b) Chosen-plaintext: he picked what got encrypted. (c) Known-plaintext: part of every code's plaintext is known. (d) Chosen-ciphertext: he feeds in ciphertexts of his choice and learns from the different answers, so the barrier should give one answer for every bad code.

2. The toll road's old pass system uses a cipher with a 64-bit key. An attacker can test a trillion (\( 10^{12} \)) keys a second. How long does trying every key take, and how long on average? Does it meet NIST's minimum?

    ??? note "Answer"
        \( 2^{64} \approx 1.84 \times 10^{19} \) keys at \( 10^{12} \) a second is about \( 1.84 \times 10^{7} \) seconds, roughly 213 days. On average half that, about 107 days. No: 64 bits is below NIST's 112-bit minimum, and 112-bit symmetric options are disallowed from 2030, so it should move to AES-128 or AES-256.

3. A Papase drumming and dance troupe emails its members' list, with phone numbers, as Base64, and its secretary says it is "encrypted, so it's safe". Is she right? If they switch to real encryption with AES, which goals do they gain, and what happens if the secretary loses the only copy of the key?

    ??? note "Answer"
        No. Base64 has no key, so anyone can decode it. AES gives confidentiality, but alone it doesn't prove the list is unchanged or who sent it; that needs a MAC or signature (or an authenticated mode such as AES-GCM). If the only key is lost, nobody can read the list, the troupe included: they lose availability. Keep a safe backup of the key.

## Further reading

- [Boneh and Shoup, A Graduate Course in Applied Cryptography](https://toc.cryptobook.us/), free; chapter 2 on ciphers and the one-time pad
- [NIST: first three finalised post-quantum encryption standards](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards) (FIPS 203, 204 and 205)
- [NIST IR 8547: Transition to Post-Quantum Cryptography Standards](https://csrc.nist.gov/pubs/ir/8547/final)
- [NIST SP 800-131A Rev. 2: Transitioning the Use of Cryptographic Algorithms and Key Lengths](https://csrc.nist.gov/pubs/sp/800/131/a/r2/final)
- [OWASP Top 10:2025, A04 Cryptographic Failures](https://owasp.org/Top10/2025/A04_2025-Cryptographic_Failures/)
- [Kerckhoffs, La cryptographie militaire (1883)](https://www.petitcolas.net/kerckhoffs/), with an English summary of the six rules
