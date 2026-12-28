---
title: "Encryption at rest and in transit, keys and secrets"
course: cloud-computing
topic: cloud-security
order: 3
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/lectures/week06_lecture.pptx (slides 11 to 13 and 21)
  - School/Cloud Computing/prosit 2/week06_lab_Students.docx (Lab 6 Part B; secrets rotation drill)
  - School/Cloud Computing/prosit 2/week09_lab_Students.docx (Lab 9 secret scan with a fake key)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 13.md (08:44 to 13:37 and 35:52 to 38:53, encryption at rest and in transit, computing on encrypted data, harvest-now-decrypt-later)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 (deploy/terraform/kms.tf)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (README.md security table, backend/auth.py)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-2 (.github/workflows/ci.yml, infra/README.md security gates)
  - docs.aws.amazon.com/kms/latest/APIReference/API_Encrypt.html (4,096 bytes)
  - docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html (365 days, old key material kept)
  - docs.aws.amazon.com/AmazonS3/latest/userguide/default-encryption-faq.html (5 January 2023)
  - docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html (encrypting an existing instance means a new one)
  - OWASP Password Storage Cheat Sheet (PBKDF2-HMAC-SHA256, 600,000 iterations)
---

# Encryption at rest and in transit, keys and secrets

## What you'll learn

What encryption protects while data moves and while it sits on a disk, who should hold the keys, why passwords are hashed instead, and where an app's passwords and API keys should live if not in its code.

## Before you start

[Load balancers and CDNs](../05-networking/02-load-balancers-and-cdns.md) for HTTPS, and [IAM and least privilege](./02-identity-and-least-privilege.md) for how a server gets permissions without a password.

## A password in a public repo

A team in Ho builds a booking app for a maternity clinic. To get it running, one of them types the database password straight into `settings.py` and pushes the code to a public GitHub repo.

The next morning a teammate spots it, deletes the line and commits "remove password". The database is encrypted, the connection to it is encrypted, and the cloud console says so.

So is the clinic's data safe now? And why didn't all that encryption help?

## Three places data can be read

A patient's blood pressure reading passes through three states:

- **In transit**: moving over a network, from the phone to the load balancer, or from a server to the database.
- **At rest**: stored on a disk, in a database, a bucket or a backup.
- **In use**: in a server's memory while a program works on it.

**Encryption** scrambles data with a **key** (a long random number) so only someone with the right key can turn it back. Clouds make the first two states easy to encrypt. The third is hard: a program must decrypt data before it can add, sort or search it. The security and Terraform seminar near the end of the course dwelt on this. A hospital sending records to the cloud for analysis still has to let the provider's servers see readable data to compute on. Computing directly on encrypted data is still a research area.

The same seminar gave a reason to keep encryption current: an attacker can record encrypted traffic today and keep it until a future (quantum) computer can break it. This is **harvest now, decrypt later**.

## In transit: TLS

The [load balancer lesson](../05-networking/02-load-balancers-and-cdns.md#handling-https-at-the-front-door) showed where HTTPS reaches your app and where TLS ends. Inside TLS are two kinds of encryption:

- **Asymmetric encryption** uses a pair of keys: a public key anyone may have, and a private key only its owner holds. It's slow, so TLS uses it only at the start (the **handshake**). There the two sides run a key agreement that gives both the same fresh key without ever sending it, and the server signs the exchange with its private key to prove who it is.
- **Symmetric encryption** uses one key to lock and open. It's fast, so TLS uses the agreed key for everything after.

The server's **certificate** is what makes that proof count: a trusted body (such as Let's Encrypt, which is free) signs to say this public key belongs to this domain.

For health records, encrypt the inside hops after the load balancer too, and set the database to refuse connections that don't use TLS.

Then test it rather than trust it. Ask for the plain HTTP address (this one is made up):

```bash
curl -sv http://booking.example.org/login -o /dev/null 2>&1 | grep "^< HTTP"
# < HTTP/1.1 301 Moved Permanently    (sent on to https://, good)
```

A `200 OK` would mean anyone on the clinic's Wi-Fi could read the traffic. Even a redirect leaves that first plain request exposed, so also send an **HSTS** header, which tells the browser to use HTTPS for this site every time from then on.

## At rest: the disk that walks away

Encryption at rest protects the stored bytes from someone who gets them without going through your app: a disk pulled from a data centre, a backup copied to the wrong place, a snapshot shared by mistake. Without the key they get noise. It does nothing against someone who comes in the front door. Steal a nurse's login and the app decrypts every record for you, as it would for the nurse.

On the big clouds it's mostly one setting, often on already:

- Amazon S3 has encrypted every new object by default since 5 January 2023, with keys S3 manages.
- Amazon RDS (the managed SQL database) encrypts if you choose it at creation. To encrypt an existing database you must build a new one from an encrypted copy, so decide on day one.

The week 6 slides were firm: use the managed services' built-in encryption, not your own code.

## Who holds the keys

Encrypted data is only as safe as its key, so clouds keep keys in a **key management service (KMS)**: on AWS, AWS KMS (Azure and Google have the same). You never download the main key. You ask KMS to use it for you, and KMS checks your permissions first and records every request.

| | Provider-managed key | Customer-managed key |
|---|---|---|
| Who creates it | The service (S3, RDS) | You, in KMS |
| Who can use it | Anyone the service lets read the data | Only who you name in the key's policy |
| Can you switch it off? | No | Yes, disable or delete it |
| Cost | No key fee | A small monthly fee per key, plus a fee per request |

A customer-managed key adds a second lock: to read the data you need permission on the database or bucket and on the key. Disable the key and the data, backups included, can't be decrypted; AWS shuts down an RDS database within hours of losing access to its key.

**Key rotation** means moving to new key material on a schedule, so a key that leaked long ago is no use for new data. For a customer-managed key on AWS KMS it's optional and off until you turn it on; then new material arrives every 365 days by default (you can change the period). KMS keeps the old material, so older data still opens. Rotation doesn't re-encrypt existing data: only new data uses the new material.

## Envelope encryption

AWS KMS will encrypt at most 4,096 bytes in one request: fine for a password, not for a 2 GB backup.

So clouds use **envelope encryption**, like locking documents in a box and keeping the box's key in a bank safe:

1. Make a fresh random **data key** and lock the record with it, right where the data is.
2. Ask KMS to lock the data key with the **master key**, which never leaves KMS.
3. Store the locked record and the locked data key together, and throw away the plain data key.

To read, send the small locked data key to KMS, get the plain one back (if you're allowed) and open the record yourself.

```mermaid
flowchart LR
  R[Patient record] -->|locked with data key| LR[Locked record]
  DK[Data key] -->|locked by KMS with master key| LDK[Locked data key]
  LR --> S[(Stored together)]
  LDK --> S
```

Here it is in Python, with a variable standing in for the key inside KMS. It uses AES-GCM, a symmetric cipher clouds use for data at rest. Run it with `uv run --with cryptography python3 envelope.py`.

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

def lock(key, data):
    nonce = os.urandom(12)  # a fresh random number for every message
    return nonce + AESGCM(key).encrypt(nonce, data, None)

def open_with(key, blob):
    return AESGCM(key).decrypt(blob[:12], blob[12:], None)

master_key = AESGCM.generate_key(bit_length=256)  # plays the key inside KMS

# Lock the record with a fresh data key, lock the data key with the
# master key, store both locked things and forget the plain data key.
record = b"Patient 0042: Esi, 61, BP 162/98"
data_key = AESGCM.generate_key(bit_length=256)
locked_record = lock(data_key, record)
locked_key = lock(master_key, data_key)
del data_key

print(len(record), "bytes in,", len(locked_record), "bytes stored")
print("name readable on disk?", b"Esi" in locked_record)
print(open_with(open_with(master_key, locked_key), locked_record).decode())

# New master key: re-lock only the small data key. The record is untouched.
new_master = AESGCM.generate_key(bit_length=256)
locked_key = lock(new_master, open_with(master_key, locked_key))
print(open_with(open_with(new_master, locked_key), locked_record).decode())

# Delete the master key and nothing can open the data key again.
try:
    open_with(AESGCM.generate_key(bit_length=256), locked_key)
except InvalidTag:
    print("wrong master key: refused")

# 32 bytes in, 60 bytes stored
# name readable on disk? False
# Patient 0042: Esi, 61, BP 162/98
# Patient 0042: Esi, 61, BP 162/98
# wrong master key: refused
```

Changing the master key is cheap: you re-lock a few small data keys, not terabytes of records.

## Passwords are hashed, not encrypted

The app also stores staff passwords. Should it encrypt them? No: whoever has the key can decrypt them, and the app has the key.

A **hash** is a one-way fingerprint of some data, with no key to reverse it. To check a login, the app hashes what was typed and compares fingerprints, so it never needs to keep the password. Two things make it safe:

- A **salt**, a random value stored with each hash, so two people with the same password get different hashes.
- A deliberately slow hash, so each guess costs an attacker time. OWASP's first choice is Argon2id; PBKDF2 is acceptable if you run it 600,000 rounds with SHA-256.

The demo uses PBKDF2 because it's in Python's standard library. Run this with `uv run python3 passwords.py`:

```python
import hashlib, hmac, os

ROUNDS = 600_000  # OWASP's advice for PBKDF2 with SHA-256

def hash_password(password):
    salt = os.urandom(16)  # random, different for every user
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ROUNDS)
    return salt + digest   # store both; the salt isn't secret

def check_password(password, stored):
    salt, digest = stored[:16], stored[16:]
    attempt = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ROUNDS)
    return hmac.compare_digest(attempt, digest)

kwame = hash_password("mango-season-7")
yaa = hash_password("mango-season-7")  # same password, another user

print("stored bytes:", len(kwame))
print("same stored value?", kwame == yaa)
print("right password:", check_password("mango-season-7", kwame))
print("wrong password:", check_password("mango-season-8", kwame))

# stored bytes: 48
# same stored value? False
# right password: True
# wrong password: False
```

## Secrets stay out of code

A **secret** is anything that lets a program prove who it is: a database password, an SMS service's API key, the key that signs login tokens.

Back to the clinic team. Deleting the line didn't help:

- Git keeps every version, so anyone can open the commit before "remove password".
- Programs sweep public GitHub commits for anything that looks like a key, and any clone made in the meantime keeps its copy.

The fix is to **rotate** the secret: make a new password, give it to the app, switch the old one off. Keep secrets out of Docker images too, since anyone who pulls an image can read its files.

On a laptop, keep secrets in a `.env` file (`NAME=value` lines the app reads at start) and commit two other files:

`.env.example`, committed, with names only and fake values:

```bash
DATABASE_URL=postgresql://app:change-me@localhost:5432/booking
SMS_API_KEY=your-test-key-here
```

`.gitignore`, committed, so Git never adds the real file:

```bash
.env
```

Each person copies `.env.example` to `.env` and fills it in. Check `git status` before committing: a `.gitignore` written after the file was committed doesn't remove it.

In the cloud, use a **secret manager**: on AWS, Secrets Manager or Parameter Store, whose SecureString values are encrypted with KMS (Azure and Google have the same). The app fetches the secret when it starts, using its IAM role, so no password is needed to get the password. AWS Secrets Manager can also rotate a database password on a schedule, updating the database and the stored value together.

The last guard is a **secret scanner** in your CI pipeline (the automated checks on every push). Tools such as gitleaks fail the build if a commit holds anything shaped like a key, and GitHub's push protection can refuse the push itself.

## In the course

There's no recording of the week 6 class, so we learnt this from the slides and Lab 6, and the security seminar came back to encryption later. The lab asked teams to prove, not assume, that encryption at rest was on for their database and bucket, and to show with `curl -v` that plain HTTP was refused or redirected. An extra task was a rotation drill: change the database password, switch the app over, check the old one fails, and time it. In Lab 9, teams committed a fake key on purpose to watch their secret scan stop it.

The second prosit was telehealth for rural health workers, so patient records were the data to protect.

- Group 1 made one customer-managed KMS key, with rotation on, for their patient data at rest: the database, its master password in Secrets Manager, and the patient media bucket. A comment in their Terraform gives the reason: reading patient data then also needs `kms:Decrypt` on that key, which only the app role and account admins have. [Group 1's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's README says passwords are never stored: they're hashed with bcrypt, one-way and salted, and the backend's `hash_password` makes a fresh salt each time. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3's pipeline runs gitleaks over the whole Git history and fails the build on any key, token or password ever committed. Their checkout step fetches every commit, with a comment saying why: a secret removed later is still public. [Group 3's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-2)

## Revision

**Key points**

- In TLS, the slow key-pair step only sets up the connection; a shared key does the bulk work. Encrypt inside hops for sensitive data, and test that plain HTTP is refused.
- Encryption at rest protects stolen disks and copied backups, not someone who logs in. On RDS, choose it at creation.
- A KMS keeps the master key. A customer-managed key adds a second permission check and an off switch.
- Hash passwords with a salt and a slow hash; encrypt only what you must read back.
- Secrets stay out of code, images and Git: `.env` plus `.env.example` locally, a secret manager in the cloud. A leaked secret must be rotated.

**Definitions**

- **Symmetric / asymmetric encryption**: one shared key that locks and opens; or a public key that locks and a private key that opens.
- **Key management service (KMS)**: a cloud service that stores master keys and uses them for you.
- **Envelope encryption**: locking data with a data key, then locking the data key with a master key.
- **Key rotation**: moving to new key material on a schedule.
- **Hash**: a one-way fingerprint of some data.
- **Salt**: a random value added to each password before hashing.
- **Secret manager**: a service that stores secrets encrypted and hands them to programs allowed to read them.

**Practice questions**

1. A district health office keeps scanned patient forms in an S3 bucket with the default encryption. An officer says, "It's encrypted, so a stolen login can't read the forms." Is that right? What would a customer-managed key change?

    ??? note "Answer"
        No. S3 decrypts for anyone it lets read the bucket, so a stolen login with read access gets the forms. A customer-managed key adds a second check: the login also needs permission to use the key. You can also disable the key to cut off access to everything that key protects. But a login with both permissions still reads the forms; that's a job for least privilege, MFA and audit logs.

2. A team wants to encrypt a 3 GB nightly backup by sending it to AWS KMS's Encrypt call. Why won't that work, and what should they do?

    ??? note "Answer"
        Encrypt takes at most 4,096 bytes. They should use envelope encryption: get a data key from KMS, encrypt the backup locally with it, have KMS lock the data key with the master key, and store the locked key beside the backup.

3. A developer commits `SMS_API_KEY=live_...`, notices an hour later and force-pushes a cleaned history. What should they do next, and what would have stopped it?

    ??? note "Answer"
        Rotate the key: make a new one with the SMS provider, give it to the app through the secret manager, and revoke the old one. A clone or a scanner may already have the old key. A secret scanner in CI, or GitHub's push protection, would have stopped it.

## Further reading

- [Data keys in AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/data-keys.html), how envelope encryption works on AWS
- [Rotating AWS KMS keys](https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html), what automatic rotation does and why old data still opens
- [Encrypting Amazon RDS resources](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html), including how to encrypt a database created without it
- [Transport Layer Security](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Transport_Layer_Security), MDN's short page on what TLS does and how to set it up well
- [Removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository), GitHub's guide, which starts by telling you to rotate the secret
- [gitleaks](https://github.com/gitleaks/gitleaks), a free secret scanner for your laptop or CI
