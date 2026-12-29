---
title: "Hashes, MACs and digital signatures"
course: cyber-security-essentials
topic: cryptography
order: 4
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 1 Friday.md (49:05 to 50:41 checksum vs hash, 50:13 to 50:31 checksum described as counting the bits received (corrected in the lesson); 51:05 to 51:34 integrity, then checksums, hashing and digital signatures, which also give non-repudiation; 51:47 signatures promised for later)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 9.md (116:27 to 118:43 private-key "encryption" for authenticity, the basis of signatures (corrected in the lesson))
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 1.md (157:56 to 160:37 message vs entity authentication; 158:47 active attacks; 161:31 to 162:10 symmetric encryption seems to authenticate, but who sent it when several share the key; 164:01 to 169:59 the MAC tag, 164:36 described as encrypting part of the message (corrected); 165:34 to 166:02 and 171:59 hash as an alternative to a MAC (corrected); 166:25 SHA-1 said to be 128 bits (it is 160); 172:21 to 173:20 published SHA-256 of a download; 174:25 to 174:31 "third thing" left for later; 175:04 "unique hash value" and 177:42 to 177:47 no two messages share a hash (corrected); 176:53 to 177:29 one-way function; transcript ends 177:47)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 2.md (00:00 to 00:45 hash calculator on files and strings; 01:20 cryptography gives every property except availability)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 11.md (18:01 to 18:27 signatures give non-repudiation as long as the private key isn't compromised; 19:47 wrong key, the maths still works)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 2.md (24:53 to 27:50 and 75:57 to 76:19 who needs non-repudiation, the shared vendor login fails first; 67:48 to 68:02 SHA-256 is hashing, not encryption)
  - School/Cyber Security Essentials/prosits/2, OpenPGP Lab 3D brief (fingerprint check, detached signature, tamper test; problem only, its file and figures not reused) and ProSit 2 Stage 2 brief (problem only)
  - School/Cyber Security Essentials/lectures, L08 Cryptographic Tools deck slides 38 to 52 (checking only; slide 47 names the SHA-3 family)
  - shattered.io (23 February 2017, CWI Amsterdam and Google, two PDFs with one SHA-1, about nine quintillion SHA-1 computations, 6,500 CPU-years and 110 GPU-years; out of reach of a casual attacker in 2017, thousands of times faster than brute force, the cost only falls)
  - RFC 6151 (March 2011; MD5 no longer acceptable where collision resistance is required such as digital signatures; first collisions 2004, Wang, Feng, Lai and Yu; HMAC-MD5 not urgent to remove, but not for new designs)
  - nist.gov news, 15 December 2022 (SHA-1 to be phased out by 31 December 2030 in favour of SHA-2 and SHA-3)
  - RFC 2104 (February 1997, Krawczyk, Bellare and Canetti; HMAC(K, m) = H(K xor opad, H(K xor ipad, m)), ipad 0x36, opad 0x5C)
  - FIPS 180-4 (SHA-2), FIPS 202 (SHA-3, August 2015), FIPS 186-5 (February 2023, ECDSA and EdDSA), RFC 8032 (Ed25519, 32-byte public keys, 64-byte signatures)
  - Code run with uv run --with cryptography python3 on 29 Dec 2026
---

# Hashes, MACs and digital signatures

## What you'll learn

What a cryptographic hash promises, why MD5 and SHA-1 were retired for signatures, and what a hash, a MAC and a digital signature each prove, and don't.

## Before you start

[What security protects](../01-security-foundations/01-what-security-protects.md) defines integrity and non-repudiation. [Public-key encryption, Diffie-Hellman and hybrid schemes](03-public-key-and-hybrid-encryption.md) explains key pairs. Hashing passwords is covered in [Storing passwords, and how they get cracked](../04-identity-and-access/02-storing-and-attacking-passwords.md); the signatures behind passkeys are in [Passkeys and logins that phishing can't steal](../04-identity-and-access/03-passkeys-and-phishing-resistant-login.md).

## A bid that lost a page

Ndinyin Konlan runs a small building firm, Konlan Works, in Nakpanduri. The district assembly invited tenders for a lorry park with 20 market stalls and, for the first time, took bids by upload. The form had one extra box: "SHA-256 of your bid document", so the assembly could show later that nothing had changed.

Ndinyin's bid was a 14-page PDF: her bill of quantities (the list of every item of work with its quantity and price), a total of GHS 1,846,300, and on page 14 a scan of her tax clearance certificate, which every bidder must include. She uploaded it and pasted in its hash.

At the bid opening, Konlan Works had the lowest price, but the PDF on the portal had 13 pages and no tax clearance certificate. The committee ruled the bid non-responsive and moved to the next lowest, at GHS 1,990,000. Ndinyin stood up and said page 14 had been there. The procurement officer checked the portal: the file's hash matched the hash in the form. "The system says your file wasn't changed."

What does a matching hash prove? And what would let the assembly know a bid is unchanged, that it came from Konlan Works, and that Konlan Works can't later deny what it sent?

## What a hash promises

A **cryptographic hash function** turns any amount of data into a short fixed-length value called a **digest**. SHA-256 always gives 256 bits, written as 64 hex characters (0 to 9 and a to f). The same input always gives the same digest, and any change gives a completely different one. Below, the full bid line ending "Tax clearance: attached, page 14" gives a digest starting `6628d44a`; with that one entry changed to "Tax clearance: none", the digest starts `6dfd02c5`.

There are only \( 2^{256} \) digests but endlessly many files, so different files with the same digest must exist. A good hash makes them impossible to find in practice, in three senses:

| Property | The attacker has | And must find |
|---|---|---|
| Preimage resistance (one-way) | only a digest | any input with that digest |
| Second preimage resistance | one particular file | a different file with the same digest |
| Collision resistance | nothing; they choose both files | any two files with the same digest |

Collisions are the easiest to attack, because the attacker shapes both files. The birthday paradox (among 23 people, two probably share a birthday) means a blind search for one in an \( n \)-bit hash takes about

$$
2^{n/2} \text{ tries: } 2^{128} \text{ for SHA-256, } 2^{80} \text{ for SHA-1's 160 bits.}
$$

A preimage takes about \( 2^{n} \). Flaws in a hash's design can bring these costs down, and that is what happened to MD5 and SHA-1.

## Why MD5 and SHA-1 were retired

The first MD5 collisions (MD5 is 128 bits) were published in 2004 by Wang, Feng, Lai and Yu. RFC 6151 (2011) says MD5 "is no longer acceptable where collision resistance is required such as digital signatures."

On 23 February 2017, researchers from CWI Amsterdam and Google published SHAttered: two PDFs, visibly different, with the same SHA-1 digest. It took about nine quintillion SHA-1 computations, roughly 6,500 CPU-years and 110 GPU-years. The SHAttered site says that kept it out of reach of a casual attacker in 2017, but it was thousands of times faster than brute force, and the cost only falls. In December 2022 NIST said SHA-1 should be phased out by 31 December 2030, in favour of SHA-2 and SHA-3.

A signature is made over a file's digest, so a collision breaks it. If bids were signed over SHA-1, a dishonest bidder could make two bid files with one digest, sign and submit the honest one, and after winning produce the other. The signature checks on both, and nobody can prove which was signed.

## SHA-256 and SHA-3

SHA-256 is part of the SHA-2 family (FIPS 180-4). No practical attack on it is known. SHA-3 (FIPS 202, 2015) is built in a completely different way, so a flaw found in SHA-2's design wouldn't carry over. It also avoids a quirk of SHA-256 called **length extension**: from the digest of some unknown data, and knowing only how long that data is, anyone can compute the digest of that data followed by a few padding bytes and then bytes of their own. So "SHA-256 of a secret key followed by the message" is not a safe tag. HMAC, below, fixes that.

None of these is encryption. Encryption is undone with a key; a hash has no key and can't be undone.

## A hash alone proves nothing to an attacker

Whoever removed page 14 could write to the portal's database, where the hash Ndinyin typed also sat. They swapped the PDF, then the hash. "Does the file match its stored hash?" now passes, because the attacker supplied both halves.

So the hash only helps if the digest is kept where the attacker can't reach it, such as a receipt the officer signs at submission.

## A MAC: a hash with a key

A **message authentication code** (MAC) is a tag computed from the message and a secret key. Without the key you can't make a valid tag.

**HMAC** (RFC 2104, 1997) builds a MAC from a hash. It hashes twice, mixing the key in each time with two fixed byte patterns, ipad (0x36 repeated) and opad (0x5C repeated):

$$
\text{HMAC}(K, m) = H\big((K \oplus \text{opad}) \,\|\, H((K \oplus \text{ipad}) \,\|\, m)\big)
$$

Here \( \oplus \) is XOR and \( \| \) means "followed by". The outer hash is what stops length extension. The tag in [AES-GCM](02-symmetric-encryption-and-modes.md) is also a MAC.

Say each contractor shared a secret key with the assembly and Ndinyin attached an HMAC tag. A rival bidder without the key couldn't remove page 14 unnoticed. But the assembly holds the same key, so anyone there with it can change her bid and make a fresh valid tag. A valid tag on a disputed bid can't show whether Ndinyin or the assembly made it.

## A digital signature: only one party can make it

A **digital signature** uses a key pair. Ndinyin signs with her **private key**, which never leaves her laptop. Anyone with her **public key** can check the signature but can't make one, and changing one byte of the bid makes the check fail.

Two schemes are common. Ed25519 (RFC 8032) has 32-byte public keys and 64-byte signatures, and signing needs no random number, so there's none to get wrong. ECDSA, usually on the P-256 curve (a standard elliptic curve published by NIST), is what passkeys use; it needs a fresh secret random number per signature, and reusing one gives away the private key. FIPS 186-5 (2023) approves both.

Signatures give **non-repudiation**: evidence strong enough that the signer can't credibly deny the action. The assembly can show anyone that Ndinyin's key signed exactly that bid, and it can't forge her signature, since it never had her private key.

There are two limits. A signature proves which key signed, so it only names Ndinyin if the assembly knows that public key is hers; otherwise an attacker signs the fake with their own key and sends that key along. And if her private key is stolen, her signatures stop proving it was her.

## Trying all three

Run this with `uv run --with cryptography python3 bid_check.py`.

```python
import hashlib, hmac, os
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

bid = b"Konlan Works | Nakpanduri lorry park | GHS 1,846,300 | Tax clearance: attached, page 14"
fake = b"Konlan Works | Nakpanduri lorry park | GHS 1,846,300 | Tax clearance: none"

# 1. A hash: one changed entry gives an unrelated digest
print("real:", hashlib.sha256(bid).hexdigest()[:16])
print("fake:", hashlib.sha256(fake).hexdigest()[:16])

# 2. The hash kept beside the file: whoever swaps the file swaps the hash
portal = {"file": bid, "sha256": hashlib.sha256(bid).hexdigest()}
portal["file"] = fake
portal["sha256"] = hashlib.sha256(fake).hexdigest()
print("hash check on swapped bid:",
      hashlib.sha256(portal["file"]).hexdigest() == portal["sha256"])

# 3. HMAC-SHA-256 with a key Ndinyin and the assembly both hold
key = os.urandom(32)
def tag(msg):
    return hmac.new(key, msg, hashlib.sha256).digest()
def hmac_ok(msg, t):
    return hmac.compare_digest(tag(msg), t)
ndinyin_tag = tag(bid)
print("HMAC, real bid:", hmac_ok(bid, ndinyin_tag))
print("HMAC, swapped bid, her tag:", hmac_ok(fake, ndinyin_tag))
print("HMAC, swapped bid, tag made at the assembly:", hmac_ok(fake, tag(fake)))

# 4. Ed25519: only Ndinyin's private key can sign; anyone can check
private_key = Ed25519PrivateKey.generate()   # stays on her laptop
public_key = private_key.public_key()        # registered with the assembly
signature = private_key.sign(bid)
def signed_ok(msg, sig):
    try:
        public_key.verify(sig, msg)
        return True
    except InvalidSignature:
        return False
print("signature length:", len(signature), "bytes")
print("signature, real bid:", signed_ok(bid, signature))
print("signature, swapped bid:", signed_ok(fake, signature))

# real: 6628d44a20fe0f12
# fake: 6dfd02c5ec87488f
# hash check on swapped bid: True
# HMAC, real bid: True
# HMAC, swapped bid, her tag: False
# HMAC, swapped bid, tag made at the assembly: True
# signature length: 64 bytes
# signature, real bid: True
# signature, swapped bid: False
```

## Back to Ndinyin's questions

| | Would the missing page be caught? | Could someone at the assembly fake it? | Does it name Konlan Works? | Can Konlan Works later deny it? |
|---|---|---|---|---|
| Hash in the portal | no, the hash was swapped too | yes | no | yes |
| HMAC tag | yes, unless the change was made at the assembly | yes, they hold the key | only "Konlan Works or the assembly" | yes, she can blame the assembly |
| Ed25519 signature | yes | no | yes, if the registered key is hers | no, while her private key stays private |

## What the assembly changes

At supplier registration, each contractor brings the public key they made on their own laptop, and the officer writes its **fingerprint** (a short digest of the key) into the register, which the contractor signs. [Certificates, PKI and TLS](05-certificates-pki-and-tls.md) shows how certificate authorities do this at internet scale. Bids then come with a detached signature (a separate small file, so the PDF stays as it is). At the opening, the committee checks each one against the key in the register, never a key that came with the upload, and reads each bid's SHA-256 into the minutes.

Now a bid with a page removed fails its check at the opening. And if Konlan Works wins and later says GHS 1,846,300 was a typing error, the assembly can show that her own key signed it.

## In the course

The first week's Friday lecture separated a checksum from a hash (49:05 to 50:41) and named signatures as giving non-repudiation too (51:05 to 51:34). It described a checksum as counting the bits received (50:13 to 50:31); most checksums, such as a CRC (cyclic redundancy check, the error check in network packets and zip files), are computed from the bits' values, and anyone can recompute one.

Lecture 10, after the CyberChef lab, separated message authentication from entity authentication (157:56 to 160:37), then covered the MAC tag (164:01 to 169:59), the hash as an alternative to a MAC (165:34 to 166:02), a download's published SHA-256 (172:21 to 173:20) and the one-way property (176:53 to 177:29). Four points need correcting: the MAC was mostly described as encrypting part of the message (164:36), but HMAC covers all of it; a plain hash only stands in for a MAC when the digest is protected some other way; SHA-1 gives 160 bits, not 128 (166:25); and hashes aren't unique (175:04, 177:42 to 177:47), since collisions must exist and a good hash only makes them infeasible to find.

The lecture promised signatures as a "third thing" (174:25 to 174:31) but ended before them. Lecture 9 had described signing as encrypting with the private key (116:27 to 118:43); that picture only fits textbook RSA (plain RSA with no padding, as in toy examples), and Ed25519 and ECDSA encrypt nothing. Lecture 11 said signatures give non-repudiation as long as the private key isn't compromised (18:01 to 18:27). SHA-3 appeared only as a name on a slide (slide 47 of the cryptographic tools deck); SHAttered and length extension weren't covered, and come from the public sources below.

The OpenPGP lab made the point that a "good signature" only means a file matches some public key, and that comparing fingerprints face to face is what says whose key it is.

ProSit 2's second trigger turned on a SHA-256 mismatch between a partner's copy of a file and the sender's, with staff claiming that "SHA-256 encryption" would protect files and that AES encryption proves the sender. The feedback pressed one group on who needs non-repudiation, naming the shared vendor login as the first place it fails (24:53 to 27:50, 75:57 to 76:19), and picked up a slide calling SHA-256 encryption (67:48 to 68:02).

## Revision

**Key points**

- A good hash resists preimages, second preimages and collisions; collisions are easiest, at about \( 2^{n/2} \) tries.
- MD5 (2004) and SHA-1 (SHAttered, 2017) have practical collisions, so neither is used for signatures. Use SHA-256 or SHA-3.
- A hash has no key. Someone who can replace both the file and its hash beats it.
- A MAC such as HMAC stops anyone without the key, but either key holder could have made the tag.

**Definitions**

- **Cryptographic hash function**: a keyless function that turns any input into a fixed-length digest, built so preimages, second preimages and collisions can't be found in practice.
- **Preimage resistance**: given a digest, you can't find an input that produces it.
- **Second preimage resistance**: given one input, you can't find another with the same digest.
- **Collision resistance**: you can't find any two inputs with the same digest.
- **MAC**: a tag computed from a message and a shared secret key.
- **HMAC**: a MAC built from a hash with two keyed passes (RFC 2104).
- **Digital signature**: a value made from a message with a private key, checkable by anyone with the public key.
- **Non-repudiation**: evidence strong enough that someone can't credibly deny an action was theirs.
- **Fingerprint**: a short digest of a public key, compared by another route to confirm whose key it is.

**Practice questions**

1. A yoghurt company in Gwollu posts the MD5 digest of its yearly accounts on its notice board, and the managing director signs that digest. Which property must each person break? (a) Someone with only the digest who wants the accounts. (b) A shareholder who wants a different file matching the board. (c) The accountant, who prepares the accounts before they're signed. Which is a real worry with MD5?

    ??? note "Answer"
        (a) Preimage resistance. (b) Second preimage resistance, since the posted file is fixed. (c) Collision resistance: the accountant makes two versions with one digest, gets the honest one signed, and later shows the other. MD5 collisions have been practical since 2004, so (c) is the real worry.

2. A transport union in Gwollu sends fuel-price circulars to 40 drivers through an app, and fakes have been going round. Plan A gives all 40 drivers one HMAC key and tags each circular. Plan B signs each circular with the union's Ed25519 private key and builds the public key into the app. Which plan stops a driver faking a circular?

    ??? note "Answer"
        Plan B. With one shared HMAC key, every driver can make a valid tag. Only the union holds the private key, and the public key built into the app can check signatures but not make them.

3. A contractor in Gwollu wins a tender with an Ed25519-signed bid. Two months later she says her laptop was stolen in March, so someone else signed it. What does the signature prove, and what should the assembly check?

    ??? note "Answer"
        It proves the registered key signed this exact bid, not that she typed the price. The assembly should check whether, and when, she reported the theft: no report, or one made after the bid, weakens her claim.

## Further reading

- [SHAttered](https://shattered.io/): the 2017 SHA-1 collision, with the two PDFs and the paper
- [NIST retires SHA-1](https://www.nist.gov/news-events/news/2022/12/nist-retires-sha-1-cryptographic-algorithm) (December 2022)
- [RFC 6151: security considerations for MD5 and HMAC-MD5](https://www.rfc-editor.org/rfc/rfc6151) and [RFC 2104: HMAC](https://www.rfc-editor.org/rfc/rfc2104)
- [RFC 8032: EdDSA](https://www.rfc-editor.org/rfc/rfc8032), which defines Ed25519
- [FIPS 202: SHA-3](https://csrc.nist.gov/pubs/fips/202/final) and [FIPS 186-5: Digital Signature Standard](https://csrc.nist.gov/pubs/fips/186-5/final)
- Dan Boneh and Victor Shoup, [A Graduate Course in Applied Cryptography](https://toc.cryptobook.us/), chapters on hashes, MACs and signatures
