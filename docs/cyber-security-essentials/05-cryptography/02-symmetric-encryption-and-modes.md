---
title: "Symmetric encryption, AES and modes: ECB, CBC, CTR and GCM"
course: cyber-security-essentials
topic: cryptography
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 9.md (04:05 internals of DES, AES and RSA put off; 92:29 to 103:55 ECB, CBC with a random IV, block reordering)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 10 part 1.md (13:27 to 15:00 CyberChef AES exercise; about 96:00 to 104:00 ECB and CBC again; 107:08 to 112:17 AES internals sketched, not examined; 112:28 to 115:42 IV can be public, new IV per message; 113:22 ECB patterns; 116:07 to 117:35 nonce, counter mode, GCM, unique key and nonce pairs; 118:19 to 132:52 a wrong IV garbles only the first block; 120:32 padding described as zeros; 138:08 OFB, not used)
  - School/Cyber Security Essentials/prosits/2, Cryptography Lab (Lab 3, CyberChef, AES in CBC mode with a given key and IV; problem only, values not reused)
  - ~/Projects/Technical/ashesi/cs-group-1-assignment-1 scripts/part-b-crypto-demo.js (lines 105 to 117 ciphertext byte flipped, lines 120 to 132 tag byte flipped, line 70 final() throws on change); evidence/part-b-crypto-log.json (both tamper tests rejected, nonces unique)
  - NIST SP 800-38D (November 2007), section 5.2.1.1 recommends 96-bit IVs; section 8 uniqueness requirement (no greater than 2^-32); section 8.3 at most 2^32 invocations with random IVs; Appendix A, repeated IV lets an attacker find the hash subkey and forge
  - NIST SP 800-38A (December 2001), the five modes; Appendix C, CBC IVs must be unpredictable
  - NIST SP 800-131A Rev. 2 (March 2019), two-key TDEA encryption disallowed; three-key TDEA disallowed for encryption after 31 December 2023, decryption allowed for legacy use
  - NIST FIPS 197, AES, 128-bit block, 128, 192 or 256-bit keys, 10, 12 or 14 rounds
---

# Symmetric encryption, AES and modes: ECB, CBC, CTR and GCM

## What you'll learn

What a block cipher such as AES does with a file that's bigger than one block, why the simplest way (ECB) leaks the shape of your data, how CBC, CTR and GCM fix that, and why GCM's nonce must never be used twice with the same key.

## Before you start

[What cryptography does, and how it gets attacked](01-what-cryptography-does.md) covers the basic terms and attacks. Cloud Computing's [Encryption at rest and in transit, keys and secrets](../../cloud-computing/06-cloud-security/03-encryption-and-secrets.md) shows at-rest and envelope encryption with AES-GCM; this lesson looks inside the "GCM" part.

## A backup with a tooth in it

Dr Awintuma Atubiga runs a two-chair dental clinic in Pusiga. Every night at 10 pm a script copies the day's X-rays and patient charts to an external drive, and on Fridays she takes the drive home so a fire at the clinic can't take everything.

A drive in a handbag can get lost, so she added encryption herself, from a short example online that used AES "in ECB mode, the simple one, no IV to worry about". It ran, the files came out as noise, and she moved on.

A month later she opens an encrypted X-ray in a hex viewer (a program that shows a file's raw bytes); the X-ray software saves its images uncompressed. The same 32 characters repeat line after line, stopping and starting in a pattern. It's AES with a 256-bit key. So what is it still giving away, and could someone with the drive change a chart without her noticing?

## One key for both ways

Symmetric encryption uses the same key to encrypt and decrypt. It's fast, so it does the bulk work in disk encryption, backups and HTTPS. The hard part is getting the same key to both ends safely, which is what [public-key and hybrid encryption](03-public-key-and-hybrid-encryption.md) solves.

A **block cipher** encrypts a fixed-size chunk at a time. Two you'll meet:

- DES (the Data Encryption Standard) has a 56-bit key, short enough to search; [lesson 01](01-what-cryptography-does.md) tells that story. NIST disallowed Triple DES, its stopgap, for encryption after 31 December 2023 (SP 800-131A Rev. 2); it may still be used to decrypt old data.
- AES (the Advanced Encryption Standard, FIPS 197, 2001) works on 128-bit blocks, which is 16 bytes, with a key of 128, 192 or 256 bits. It works in rounds, each mixing the block's bytes with part of the key.

Nobody is going to try \(2^{256}\) keys, so AES isn't the weak point in the clinic. The weak point is how the script uses AES on a file thousands of blocks long. That choice is called the **mode of operation**.

## Blocks and padding

A file is cut into 16-byte blocks. The last piece is usually short, so the cipher **pads** it to a full block. The usual scheme, PKCS#7, fills the gap with bytes that each hold the number of bytes added. The demo's chart note, `EXTRACT tooth 18; patient 0417 consented`, is 40 bytes (two full blocks and 8 over), so it is padded to 48 bytes with eight bytes that each hold `08`. On decryption the last byte says how much to strip; data that fills its last block exactly gets a whole extra block of padding.

## ECB: the same block in, the same block out

**ECB** (Electronic Codebook) is what Dr Atubiga's script used. Each 16-byte block is encrypted on its own with the same key. That's the problem: two identical plaintext blocks always give two identical ciphertext blocks.

A dental X-ray saved uncompressed is mostly dark background around a few white teeth. Large areas of identical bytes mean large runs of identical blocks, and ECB turns each run into a run of identical ciphertext. Someone with the drive can't read a pixel, but they can see where the tooth is.

ECB has a second flaw, raised in class: an attacker can cut, paste or swap blocks and each still decrypts cleanly.

The demo near the end draws the encrypted X-ray. It prints one character per 16-byte block of ciphertext: a dot if the block is the same as the first one, `#` if it's different.

## CBC: chain each block to the one before

**CBC** (Cipher Block Chaining) mixes each plaintext block with the previous ciphertext block before encrypting it, using XOR (exclusive or: compare two bits, give 1 if they differ). The first block has no previous block, so it is mixed with an **initialisation vector (IV)**, 16 random bytes made fresh for each file.

```mermaid
flowchart LR
  IV[IV] --> X1((XOR))
  P1[Block 1] --> X1 --> E1[AES with key] --> C1[Cipher 1]
  C1 --> X2((XOR))
  P2[Block 2] --> X2 --> E2[AES with key] --> C2[Cipher 2]
  C2 --> X3((XOR))
  P3[Block 3] --> X3 --> E3[AES with key] --> C3[Cipher 3]
```

Now two blocks of dark background give different ciphertext, and the same X-ray backed up two nights running looks different each time, because the IV changes.

The IV is stored at the front of the file. NIST's SP 800-38A says a CBC IV need not be secret but must be unpredictable (Appendix C), so make it with a proper random generator, not a plain counter or the date.

CBC hides data but doesn't notice changes. Decrypting block 1 means "decrypt, then XOR with the IV", so flipping a bit in the stored IV flips the same bit in block 1, and the rest decrypts as normal. An attacker who can guess what block 1 says can rewrite it without the key.

## CTR: turn the block cipher into a stream

**CTR** (Counter mode) encrypts a counter, not your data: a nonce (a number used once) followed by 1, 2, 3 and so on. The output, a stream of random-looking bytes called the keystream, is XORed with the data; decryption XORs the same keystream again.

CTR needs no padding. It shares CBC's gap (no change detection), and worse: flip any ciphertext bit and the same plaintext bit flips. It also adds a rule: never repeat a nonce under the same key. Two files with the same nonce and key use the same keystream, so XORing the two ciphertexts cancels it and leaves the two plaintexts XORed together. Anyone who knows or guesses one file can then read the other.

## GCM: encrypt and check in one go

**GCM** (Galois/Counter Mode) is CTR encryption plus an **authentication tag**: usually 16 bytes, computed from the key, the nonce, the ciphertext and any associated data. On decryption the library recomputes the tag and returns nothing if it doesn't match. Modes like this are called **authenticated encryption**.

The associated data stays readable but is still protected. For the clinic it's a short header on each file (the date and which chart, no patient names) so the restore can sort files without decrypting them. Change one character of it and the tag fails, so nobody can relabel one night's chart as another's. Together this is AEAD (authenticated encryption with associated data).

GCM's nonce is normally 12 bytes. SP 800-38D (November 2007), NIST's GCM standard, calls it the IV, recommends that length (section 5.2.1.1) and sets one hard rule in section 8: the chance that the same IV and the same key are ever used on two different inputs "shall be no greater than \(2^{-32}\)". Appendix A explains that with a repeated IV an attacker can probably work out the hash subkey (the internal value that makes tags) and then forge a valid tag for any ciphertext they like. So a reused nonce costs you both secrecy and the tamper check.

With random 12-byte nonces, section 8.3 caps one key at \(2^{32}\) encryptions (about 4.3 billion), far beyond 300 files a night but within reach of a busy service.

## The demo

Run it with `uv run --with cryptography python3 modes_demo.py`. The ECB and CBC parts are there to show failures; don't copy them.

```python
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

key = os.urandom(32)  # one AES-256 key for the whole demo

# A pretend X-ray: 12 rows of 256 bytes. 0 is dark background, 200 is a tooth.
TOOTH = ["................",
         ".....######.....",
         "....########....",
         "....########....",
         ".....######.....",
         ".....######.....",
         ".....##..##.....",
         ".....##..##.....",
         ".....##..##.....",
         "......#..#......",
         "................",
         "................"]
xray = b"".join(bytes([200 if c == "#" else 0]) * 16 for row in TOOTH for c in row)

def blocks(data):
    return [data[i:i + 16] for i in range(0, len(data), 16)]

def draw(ct):
    # One character per 16-byte block: "." if it matches the first block.
    bs = blocks(ct)[:len(TOOTH) * 16]
    for r in range(len(TOOTH)):
        print("".join("." if b == bs[0] else "#" for b in bs[r * 16:(r + 1) * 16]))

ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
ecb_ct = ecb.update(xray) + ecb.finalize()
nonce = os.urandom(12)
gcm_ct = AESGCM(key).encrypt(nonce, xray, None)

print("ECB distinct blocks:", len(set(blocks(ecb_ct))), "of", len(blocks(xray)))
print("GCM distinct blocks:", len(set(blocks(gcm_ct[:-16]))), "of", len(blocks(xray)))
draw(ecb_ct)

# CBC: change the first block of a chart note without the key.
note = b"EXTRACT tooth 18; patient 0417 consented"
iv = os.urandom(16)
pad = 16 - len(note) % 16
enc = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
cbc_ct = enc.update(note + bytes([pad]) * pad) + enc.finalize()

bad_iv = bytearray(iv)
bad_iv[14] ^= ord("1") ^ ord("2")  # byte 14 of the note is the "1" in 18
dec = Cipher(algorithms.AES(key), modes.CBC(bytes(bad_iv))).decryptor()
out = dec.update(cbc_ct) + dec.finalize()
print("CBC, IV edited:", out[:-out[-1]].decode())

# GCM: the same kind of edit, and an edit to the readable header.
header = b"backup 2026-11-03 chart-0417"
nonce2 = os.urandom(12)  # a fresh nonce for every encryption
blob = AESGCM(key).encrypt(nonce2, note, header)
edited = bytearray(blob)
edited[14] ^= ord("1") ^ ord("2")
for label, ct, ad in [("untouched", blob, header),
                      ("one byte edited", bytes(edited), header),
                      ("header edited", blob, b"backup 2026-11-04 chart-0417")]:
    try:
        print("GCM,", label + ":", AESGCM(key).decrypt(nonce2, ct, ad).decode())
    except InvalidTag:
        print("GCM,", label + ": refused (InvalidTag)")

# The mistake: two notes, same key, same nonce.
nonce3 = os.urandom(12)
a = b"Chart 0417: extraction booked"
b = b"Chart 0588: allergic to latex"
ca = AESGCM(key).encrypt(nonce3, a, None)
cb = AESGCM(key).encrypt(nonce3, b, None)
xor = bytes(x ^ y for x, y in zip(ca, cb))
recovered = bytes(x ^ y for x, y in zip(xor, a))  # attacker knows note a
print("nonce reused, second note read:", recovered.decode())
```

```text
ECB distinct blocks: 2 of 192
GCM distinct blocks: 192 of 192
................
.....######.....
....########....
....########....
.....######.....
.....######.....
.....##..##.....
.....##..##.....
.....##..##.....
......#..#......
................
................
CBC, IV edited: EXTRACT tooth 28; patient 0417 consented
GCM, untouched: EXTRACT tooth 18; patient 0417 consented
GCM, one byte edited: refused (InvalidTag)
GCM, header edited: refused (InvalidTag)
nonce reused, second note read: Chart 0588: allergic to latex
```

The CBC line is the tooth 18 note rewritten as tooth 28 (the upper left wisdom tooth instead of the upper right) with no error. The GCM edit changes the same character of the note and gets a refusal instead of a wrong tooth. The last line never touches the key: two ciphertexts under one nonce and a guess at one note (a template line is easy to guess) are enough.

## What the clinic's script does now

She rewrote the nightly job around AES-256-GCM:

1. A fresh random 12-byte nonce for every file, stored in front of its ciphertext.
2. The header goes in as associated data.
3. The restore refuses any file whose tag fails, so she knows to use another night's copy.
4. The key isn't on the drive. Losing the handbag loses ciphertext only. Keeping and wrapping keys is in Cloud's [envelope encryption section](../../cloud-computing/06-cloud-security/03-encryption-and-secrets.md#envelope-encryption) and in [lesson 03](03-public-key-and-hybrid-encryption.md).

She wrote none of the AES herself. Checking a file without hiding it, or proving who made it, is in [Hashes, MACs and digital signatures](04-hashes-macs-and-signatures.md).

## In the course

Lecture 9 went through ECB, CBC with a random IV, and the block reordering problem (92:29 to 103:55), and put the internals of DES and AES off for later (04:05). Lecture 10 part 1 came back to ECB and CBC (about 96:00 to 104:00), then sketched AES's insides and said they wouldn't be examined (107:08 to 112:17).

That session started with an ungraded CyberChef lab in pairs; the first exercise had us encrypt and decrypt a short message with AES in CBC mode, using a key and IV from the lab sheet (from about 13:27). The theory after it covered why the IV can be public and why each message needs a new one (112:28 to 115:42), ECB's patterns (113:22), and nonces, counter mode and GCM, with the rule that each key and nonce pair must be unique (116:07 to 117:35). The padding was described in class as zeros added at the end (120:32); PKCS#7, the scheme most libraries use, adds bytes holding the count instead. A classmate noticed that decrypting with a changed IV garbled only the first block, and working out why took from 118:19 to 132:52: the property the tooth 18 demo uses.

The Authentication and Access Control practical ended with a short task: protect a made-up student record export with authenticated encryption, then explain why encryption doesn't replace sign-in or permission checks.

- Group 1 ([cs-group-1-assignment-1](https://github.com/ASU-MICS-2028/cs-group-1-assignment-1)) used AES-256-GCM from Node's built-in crypto module. Their tamper test in `scripts/part-b-crypto-demo.js` flips one byte of the ciphertext (lines 105 to 117) and one byte of the tag (lines 120 to 132), and their saved log shows both rejected.
- Groups 3 and 4: see [Access control models](../04-identity-and-access/04-access-control-models.md) and [Accounts over time](../04-identity-and-access/05-accounts-over-time.md). Group 2's repo is empty.

## Revision

**Key points**

- AES with a good key is rarely what fails; the mode, the nonce and where the key is kept are.
- Triple DES has been disallowed for encryption since the end of 2023. Use AES.
- AES encrypts 16-byte blocks; PKCS#7 pads the last one, so a 40-byte note becomes 48 bytes ending in eight `08` bytes.
- ECB encrypts identical blocks to identical ciphertext, so the shape of the data shows, and blocks can be moved.
- CBC chains blocks from a random, unpredictable IV. The IV can be public. CBC hides data but doesn't detect changes.
- CTR XORs a keystream from a nonce and counter. Reusing a nonce with one key exposes both plaintexts.
- GCM adds a tag over the ciphertext and associated data, and refuses anything changed. A reused nonce under one key can let an attacker forge tags (SP 800-38D, section 8 and Appendix A).

**Definitions**

- **Symmetric encryption**: one key both encrypts and decrypts.
- **Block cipher**: a cipher that encrypts a fixed-size block; AES's block is 16 bytes.
- **Padding**: bytes added so the last block is full; PKCS#7 fills with the count.
- **Mode of operation**: the rule for using a block cipher on data longer than one block.
- **Initialisation vector (IV)**: a random starting block for CBC, new for each message, not secret.
- **Nonce**: a number that must never be used twice with the same key.
- **Authenticated encryption (AEAD)**: encryption that also detects any change to the ciphertext or to readable associated data.
- **Authentication tag**: the short value GCM checks before it returns any plaintext.

**Practice questions**

1. A shop in Hamile encrypts its nightly sales database with AES-256 in ECB mode. The owner says, "256-bit AES can't be broken, so the mode doesn't matter." What can someone with a copy of two nights' backups still learn?

    ??? note "Answer"
        Which 16-byte blocks are the same, within a file and across both nights, since ECB turns the same block into the same ciphertext under one key. So they can see roughly what changed and where without reading a value. They can also move or swap blocks without any error.

2. A developer uses AES-GCM for a clearing agent's shipment records, with the nonce set to the date (`2026-12-03` padded to 12 bytes) "so it's unique". The script runs every hour. What goes wrong, and what's the fix?

    ??? note "Answer"
        The 24 hourly runs on one day use the same key and the same nonce. XORing two of those files removes the keystream, and SP 800-38D warns a repeated nonce can let an attacker forge tags. Fix: a fresh random 12-byte nonce for every encryption (or a counter that is stored safely and never goes back), kept in front of each file.

3. A restore tool for CBC-encrypted backups decrypts each file and writes out whatever comes back, logging a warning only if the padding looks wrong. Why is that not enough, and what would you switch to?

    ??? note "Answer"
        CBC doesn't detect changes. An attacker who can guess the first block can rewrite it through the IV, with valid padding and no warning, and a changed later block garbles one block and flips bits in the next. Switch to AES-GCM (or another AEAD mode), check the tag, and refuse the whole file if it fails.

## Further reading

- [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final), the GCM standard; section 8 and Appendix A explain why the nonce must never repeat
- [NIST SP 800-38A](https://csrc.nist.gov/pubs/sp/800/38/a/final), the ECB, CBC, CFB, OFB and CTR modes, with the IV rules in Appendix C
- [NIST FIPS 197](https://csrc.nist.gov/pubs/fips/197/final), the AES standard, for anyone who wants the rounds in full
- [Boneh and Shoup, A Graduate Course in Applied Cryptography](https://toc.cryptobook.us/), free; the chapters on block ciphers and authenticated encryption
- [cryptography.io: authenticated encryption](https://cryptography.io/en/latest/hazmat/primitives/aead/), the Python AESGCM class used above
- [CyberChef](https://gchq.github.io/CyberChef/), the browser tool from the lab; try AES in ECB on a repeated message and watch the ciphertext repeat
