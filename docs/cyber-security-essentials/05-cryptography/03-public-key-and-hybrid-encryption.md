---
title: "Public-key encryption, Diffie-Hellman and hybrid schemes"
course: cyber-security-essentials
topic: cryptography
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 9.md (109:41 to 113:01 public-key encryption proposed by Diffie and Hellman to solve sharing a secret, a pair of related keys, first used for key exchange, RSA the first general algorithm at 111:01; 120:33 to 121:17 hybrid, RSA for the key and AES for the rest; 123:21 to 127:45 why not RSA alone, part of the key is published so the numbers must be large, a 2048-bit modulus, 124:43 to 124:52 the 2048-bit modulus slide shown and 1024 no longer thought secure, every ciphertext the size of the modulus; 128:38 to 129:35 Diffie-Hellman and ECC use smaller numbers, TLS agrees the algorithms then a session key)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 1.md (57:38 to 57:45 a student in the CyberChef lab finds "the allowed length is 190", no unit given; 58:04 to 58:29 OAEP looked up; 62:06 to 63:28 OAEP is padding that adds randomness, so the same message encrypts differently each time; 143:28 to 147:47 PGP as hybrid, RSA encrypts the AES key, AES the message, two limits of RSA alone; 155:50 to 156:50 Diffie-Hellman left for the next lecture, its purpose is key distribution)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 2.md (00:53 details of RSA, Diffie-Hellman and AES towards the end of the course if necessary)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 12.md (04:24 details of cryptographic algorithms if time permits)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 11.md (09:10 to 11:18 RSA and AES internals only if time permits; 88:00 to 89:47 TLS 1.3 key shares and TLS 1.2 RSA key transport; 96:01 to 96:36 a student asks about the man in the middle on Diffie-Hellman, answered with the certificate)
  - School/Cyber Security Essentials/lectures, L11 Asymmetric Encryption deck (slides 11 to 21 Diffie-Hellman maths and man in the middle, 22 to 31 RSA and OAEP, 32 ECC; checked only so the toy numbers here differ)
  - School/Cyber Security Essentials/prosits/2, Cryptography Lab (Lab 3) and OpenPGP Lab (3D) briefs, and ProSit 2 trigger 2 brief (the problems only)
  - ~/Projects/School/lessons/cyber-taught.md D10 and cyber-outline.md rulings 8 and 10 (190 bytes = 256 - 2x32 - 2)
  - RFC 8017 (PKCS 1 v2.2) section 7.1.1, RSAES-OAEP message length limit mLen <= k - 2hLen - 2
  - NIST SP 800-131A Rev. 2 (March 2019), Table 5, RSA key transport disallowed if len(n) < 2048; PKCS 1 v1.5 padding disallowed after 2023
  - NIST SP 800-57 Part 1 Rev. 5, Table 2 (128-bit security strength, RSA 3072, ECC 256 to 383)
  - RFC 9580 (OpenPGP, July 2024); RFC 8446 (TLS 1.3) section 1.2, static RSA removed; RFC 9180 (HPKE); FIPS 203 (ML-KEM, August 2024)
---

# Public-key encryption, Diffie-Hellman and hybrid schemes

## What you'll learn

How two sides who have never met can share a secret key over the open internet, how RSA and Diffie-Hellman work with numbers small enough to check by hand, why an attacker in the middle can still win, and why PGP and TLS wrap a fresh AES key with public-key maths instead of encrypting everything with it.

## Before you start

[Symmetric encryption, AES and modes](02-symmetric-encryption-and-modes.md) explains AES and AES-GCM. Cloud Computing's [encryption at rest and in transit](../../cloud-computing/06-cloud-security/03-encryption-and-secrets.md) shows envelope encryption with a cloud key service; this lesson does the same trick with someone else's public key.

## Nine masters and a shared inbox

Bayuo Ziem runs a two-room recording studio in Wechiau. In January he finished mastering a nine-track album for a young singer. The release is set for Friday 5 March, and the digital distributor in Berlin, which sends albums on to the streaming services, wants the masters by 19 February.

A master is the final WAV file. Each one is 24-bit, 48 kHz stereo, so a four-minute track is \(48{,}000 \times 3 \times 2 \times 240 = 69{,}120{,}000\) bytes, about 69 MB. One leaked master on a file-sharing site and the launch loses its surprise.

Bayuo's first plan: an AES-encrypted zip, a download link emailed to the distributor's intake address, and the password in a second email. That address was a shared inbox read by about a dozen staff and two freelancers, so any of them, or anyone in their accounts, had both.

How can Bayuo send a key to people he has never met, over an internet he doesn't control, so that only the distributor's server can use it?

## The key distribution problem

AES is a **symmetric** cipher: the same key locks and opens. That works once both sides hold the key. Getting it there is the **key distribution problem**.

It also grows fast: if 30 studios, labels and distributors each share a key with every other one, that's \(30 \times 29 / 2 = 435\) keys.

## Two keys: one to lock, one to open

In 1976 Whitfield Diffie and Martin Hellman published a way round this, and a year later Ron Rivest, Adi Shamir and Leonard Adleman found a scheme, RSA, that could encrypt this way.

The idea is a **key pair**: two numbers made together, linked by maths. The **public key** can lock but not open. The **private key** opens, and never leaves its owner. Picture the distributor handing out open padlocks to anyone who asks and keeping the only key at home. Once Bayuo snaps one shut, even he can't open it.

So the distributor publishes one public key that any studio can use, and 30 parties need 30 key pairs, not 435 shared secrets. Because the two keys do different jobs, this is also called **asymmetric** encryption.

## RSA with toy numbers

Here is RSA small enough to check with a calculator.

1. Pick two primes: \(p = 13\), \(q = 19\).
2. Multiply them: \(n = 13 \times 19 = 247\). This **modulus** is public.
3. Work out \(\varphi = (p - 1)(q - 1) = 12 \times 18 = 216\). This stays secret.
4. Pick a public exponent \(e = 5\), which shares no factor with 216.
5. Find the private exponent \(d\) so that \(e \times d\) leaves remainder 1 when divided by 216. Here \(d = 173\), because \(5 \times 173 = 865 = 4 \times 216 + 1\).

The public key is \((n, e) = (247, 5)\). The private key is \(d = 173\).

"mod" means "the remainder after dividing by". To encrypt the message \(m = 42\):

$$c = m^{e} \bmod n = 42^{5} \bmod 247 = 74$$

To decrypt, the distributor uses the private exponent:

$$m = c^{d} \bmod n = 74^{173} \bmod 247 = 42$$

Python's `pow(74, 173, 247)` checks it.

To find 173, an attacker needs \(\varphi\), so they must split \(n\) back into its two primes. For 247 that takes seconds. For a 2,048-bit modulus (617 decimal digits), nobody knows how to do it with ordinary computers in any useful time. So real RSA keys are 2,048 bits or more, and RSA-1024 is retired: NIST's SP 800-131A Rev. 2 (2019) disallows RSA key transport with a modulus under 2,048 bits.

Textbook RSA, as above, has a flaw: the same message always gives the same ciphertext, so anyone can guess "is it 42?" and check. Real RSA adds random padding before encrypting. The current scheme is **OAEP** (Optimal Asymmetric Encryption Padding, in RFC 8017). The older PKCS #1 v1.5 padding has known attacks, and NIST disallowed it for key transport after 2023. Never code any of this yourself; use a maintained library.

## Why RSA can't carry the masters

OAEP takes up room inside the RSA block. For a 2,048-bit key, the block is 256 bytes. OAEP with SHA-256 (a hash with a 32-byte output) uses two hash lengths plus two bytes, so the longest message that fits is:

$$256 - 2 \times 32 - 2 = 190 \text{ bytes}$$

One master in 190-byte pieces is 363,790 RSA operations, each giving back 256 bytes, so the file grows to about 93 MB. RSA has no mode like GCM to tie the pieces together, so pieces could be dropped or reordered unnoticed, and each private-key operation is far slower than AES.

So RSA carries something small instead: a 32-byte AES key.

## Diffie-Hellman: agreeing a key in public

Diffie and Hellman's own scheme doesn't encrypt anything. It lets two sides **agree** a secret by swapping public numbers that a listener can't use. With toy numbers, both sides first agree in public on a prime \(p = 29\) and a base \(g = 2\).

| Step | Studio | Distributor | What a listener sees |
|---|---|---|---|
| Pick a secret | \(a = 9\) | \(b = 20\) | nothing |
| Send \(g^{\text{secret}} \bmod p\) | \(2^{9} \bmod 29 = 19\) | \(2^{20} \bmod 29 = 23\) | 19 and 23 |
| Raise what arrived to your secret | \(23^{9} \bmod 29 = 7\) | \(19^{20} \bmod 29 = 7\) | nothing |

Both get 7, because \((2^{20})^{9}\) and \((2^{9})^{20}\) are both \(2^{180}\). A listener has 29, 2, 19 and 23 and must find which power of 2 gives 19, the **discrete logarithm** problem. With 29 you can try all 28 powers; with a prime of 2,048 bits or more, nobody can. Real systems then pass the shared value through a **key derivation function**, a hash-based step that turns it into a clean AES key.

In **ephemeral** Diffie-Hellman both sides make fresh secrets for each connection and throw them away afterwards; [lesson 05](05-certificates-pki-and-tls.md) shows why that matters.

## The man in the middle

Diffie-Hellman on its own can't tell either side who it's talking to. Suppose someone controls a router on the path between Wechiau and Berlin. They pick their own secret, 4, and send \(2^{4} \bmod 29 = 16\) to both sides, pretending to be the other one.

```mermaid
sequenceDiagram
    participant S as Studio
    participant M as Attacker on the path
    participant D as Distributor
    S->>M: 19 (meant for the distributor)
    M->>S: 16 (pretending to be the distributor)
    D->>M: 23 (meant for the studio)
    M->>D: 16 (pretending to be the studio)
    Note over S,M: both work out key 24
    Note over M,D: both work out key 20
```

The studio computes \(16^{9} \bmod 29 = 24\), and the attacker gets the same 24 from \(19^{4}\). The distributor computes \(16^{20} \bmod 29 = 20\), and the attacker gets 20 from \(23^{4}\). The attacker decrypts each master with 24, keeps a copy, and re-encrypts it with 20. Both ends see a working, encrypted connection. The same trick works on RSA: hand Bayuo your own public key under the distributor's name, and he'll encrypt the masters to you.

The fix is to prove where a key came from: the distributor signs its share with a long-term private key, and the studio checks it against a public key it already trusts, through a fingerprint (a short hash of the key) checked on a separate channel (as PGP users do) or a certificate (as browsers do). Signatures are in [Hashes, MACs and digital signatures](04-hashes-macs-and-signatures.md), and certificates in [Certificates, PKI and TLS](05-certificates-pki-and-tls.md).

## Elliptic curves, briefly

**Elliptic-curve cryptography (ECC)** does the same jobs with a hard problem based on points on a curve, and much smaller keys. NIST's key-size table (SP 800-57 Part 1, Rev. 5) puts a 256-bit curve at the same 128-bit strength as a 3,072-bit RSA key. Many new systems use elliptic-curve Diffie-Hellman (ECDH), often on the curve X25519, where a public key is 32 bytes.

Quantum computers threaten all three ([lesson 01](01-what-cryptography-does.md)).

## Hybrid encryption: what PGP and TLS do

Put the pieces together and you get **hybrid encryption**:

1. Make a fresh random AES key for this one file.
2. Encrypt the file with AES-GCM, which also detects any change.
3. Wrap the AES key: encrypt it with the recipient's RSA public key, or derive it from an ECDH key agreement with them.
4. Send the wrapped key and the encrypted file together.

```mermaid
flowchart LR
    F[Master WAV] -->|AES-GCM with fresh key K| C[Encrypted master]
    K[Fresh AES key K] -->|RSA-OAEP with distributor's public key| W[Wrapped K, 256 bytes]
    C --> U[Upload]
    W --> U
    U --> D[Distributor unwraps K with private key, then opens the file]
```

OpenPGP (RFC 9580, July 2024) encrypts each message with a fresh session key and puts that key, encrypted to each recipient's public key, at the front. TLS 1.3 (RFC 8446) agrees a fresh key with (EC)DHE on almost every connection and removed RSA key transport.

In Python with the `cryptography` library, run with `uv run --with cryptography python3 hybrid.py`:

```python
import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# The distributor makes this pair once and keeps the private key on its own server.
dist_private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
dist_public = dist_private.public_key()   # this half goes to the studio

oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),
                    algorithm=hashes.SHA256(), label=None)

# 1. RSA-OAEP on its own: 190 bytes fit, 191 don't.
print(len(dist_public.encrypt(b"x" * 190, oaep)))
try:
    dist_public.encrypt(b"x" * 191, oaep)
except ValueError as err:
    print("191 bytes:", err)

# 2. Hybrid: a fresh AES key for this one file, wrapped with RSA-OAEP.
master = os.urandom(5_000_000)   # stands in for a 5 MB WAV master
aes_key = AESGCM.generate_key(bit_length=256)
nonce = os.urandom(12)
label = b"track-03.wav"            # authenticated, not secret
sealed = AESGCM(aes_key).encrypt(nonce, master, label)
wrapped_key = dist_public.encrypt(aes_key, oaep)
print(len(wrapped_key), len(sealed) - len(master))

# Same key wrapped twice gives two different results: OAEP adds randomness.
print(wrapped_key == dist_public.encrypt(aes_key, oaep))

# 3. The distributor unwraps the key, then opens the file.
key_back = dist_private.decrypt(wrapped_key, oaep)
print(AESGCM(key_back).decrypt(nonce, sealed, label) == master)
```

```text
256
191 bytes: Encryption failed
256 16
False
True
```

The wrapped key is 256 bytes and GCM adds a 16-byte tag. Both travel in the open with the nonce; none of them helps without the private key.

Bayuo now gets the distributor's public key once and checks its fingerprint with their operations manager on a video call. Each master goes up with its own wrapped AES key, and the shared inbox gets only a link.

## In the course

Lecture 9 introduced public-key encryption in the last part of its cryptography section, as Diffie and Hellman's answer to sharing a secret, with RSA the first general algorithm (109:41 to 113:01). It then asked why we can't encrypt everything with public keys (120:33 to 127:45): the published numbers must be large (a 2,048-bit modulus; 1,024 bits was called no longer secure at 124:52), and every ciphertext is the size of the modulus. So public-key maths moves the key and AES moves the data (127:45 to 129:35).

Lecture 10 opened with an ungraded CyberChef lab in pairs: a short message encrypted with a shared AES key, with RSA-2048 using OAEP and SHA-256, and with OpenPGP. A student hit the RSA limit and read out "the allowed length is 190" with no unit (57:45); it means bytes. The pair looked up OAEP and found it adds randomness (58:04 to 63:28). The lecture later explained PGP as RSA wrapping the AES key (143:28 to 147:47) and left Diffie-Hellman for the next class (155:50).

The deck's slides on the Diffie-Hellman and RSA maths and ECC (slides 11 to 32) were left for reading, apart from the modulus slide shown in Lecture 9 (124:43 to 124:52). The details were put off "if necessary" or "if time permits" three times (Lecture 10 part 2, 00:53; Lecture 11, 09:10 to 11:18; Lecture 12, 04:24). In Lecture 11 a student asked whether Diffie-Hellman is open to a man in the middle, and the answer was the server's certificate (96:01 to 96:36).

In the OpenPGP lab, pairs swapped public keys, checked each other's fingerprints, encrypted and signed files, and answered a question about a public key whose owner you can't confirm. ProSit 2's second trigger was the key distribution problem gone wrong: one long-lived AES key had been shared out to several programs and a vendor, and nobody could say where all the copies were.

## Revision

**Key points**

- Symmetric keys must be shared first (the key distribution problem); a key pair avoids that with a public key anyone may use and a private key only its owner holds.
- RSA's safety rests on factoring the modulus. Use 2,048 bits or more; RSA-1024 is retired.
- Always pad RSA with OAEP. With a 2,048-bit key and SHA-256 it fits at most 190 bytes.
- Diffie-Hellman agrees a key in public but can't tell who's on the other end, so an attacker in the middle can run two exchanges. Signatures and certificates fix that.
- Hybrid encryption wraps a fresh AES key with RSA or ECDH and encrypts the data with AES-GCM. PGP and TLS both work this way.

**Definitions**

- **Key distribution problem**: getting a shared secret key to the other side without anyone else seeing it.
- **Public key / private key**: the two halves of a key pair; the public one locks or verifies, the private one opens or signs.
- **RSA**: a public-key scheme whose safety rests on how hard it is to factor a large number.
- **OAEP**: random padding added before RSA encryption, so the same message never gives the same ciphertext.
- **Diffie-Hellman**: a way for two sides to agree a secret by swapping public values.
- **Man in the middle**: an attacker who sits between two parties and runs a separate exchange with each.
- **Hybrid encryption**: data encrypted with a fresh symmetric key, which is itself wrapped with public-key maths.

**Practice questions**

1. A student in Funsi practises textbook RSA with \(p = 11\), \(q = 23\) and \(e = 3\). Work out \(n\), \(\varphi\) and \(d\), then encrypt \(m = 9\).

    ??? note "Answer"
        \(n = 253\), \(\varphi = 10 \times 22 = 220\). \(d = 147\), because \(3 \times 147 = 441 = 2 \times 220 + 1\). \(c = 9^{3} \bmod 253 = 729 \bmod 253 = 223\), and \(223^{147} \bmod 253 = 9\) gets it back. Real keys use primes hundreds of digits long, and OAEP padding.

2. A dawadawa processors' group in Funsi encrypts each 160-byte delivery note straight to its buyer's RSA-2048 key with OAEP and SHA-256. A developer switches OAEP to SHA-512 "for extra security", and every note starts failing. Why, and what's the better design?

    ??? note "Answer"
        OAEP's room depends on the hash: with SHA-256 the limit is \(256 - 64 - 2 = 190\) bytes, so 160 fits; with SHA-512 it is \(256 - 128 - 2 = 126\) bytes, so 160 doesn't. Better: encrypt each note with a fresh AES-GCM key and wrap only that 32-byte key with RSA-OAEP, so the note's length never matters.

3. Two offices in Funsi run plain Diffie-Hellman over the internet with \(p = 31\) and \(g = 3\). Office A picks 7, office B picks 12. What key do they agree? If someone in the middle picks the secret 3 and sends both offices \(3^{3} \bmod 31\) instead, what keys result, and what would stop it?

    ??? note "Answer"
        A sends \(3^{7} \bmod 31 = 17\), B sends \(3^{12} \bmod 31 = 8\), and both get \(8^{7} \bmod 31 = 17^{12} \bmod 31 = 2\). With the attacker's value \(3^{3} \bmod 31 = 27\), A computes \(27^{7} \bmod 31 = 15\) and B computes \(27^{12} \bmod 31 = 16\). The attacker gets the same keys from \(17^{3} \bmod 31 = 15\) and \(8^{3} \bmod 31 = 16\). Each office should sign its share with a long-term key the other has already verified, through a checked fingerprint or a certificate.

## Further reading

- [RFC 8017, PKCS #1: RSA Cryptography Specifications](https://www.rfc-editor.org/rfc/rfc8017), the RSA and OAEP standard; section 7.1.1 gives the length limit
- [NIST SP 800-131A Rev. 2](https://csrc.nist.gov/pubs/sp/800/131/a/r2/final), which key sizes and padding are still allowed
- [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final), key management, with the table comparing RSA and ECC strengths
- [RFC 9580, OpenPGP](https://www.rfc-editor.org/rfc/rfc9580), how PGP wraps a session key for each recipient
- [The `cryptography` library's RSA guide](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/rsa/), the code used above
- [Dan Boneh and Victor Shoup, A Graduate Course in Applied Cryptography](https://toc.cryptobook.us/), free; the chapters on public-key encryption and Diffie-Hellman go much deeper
