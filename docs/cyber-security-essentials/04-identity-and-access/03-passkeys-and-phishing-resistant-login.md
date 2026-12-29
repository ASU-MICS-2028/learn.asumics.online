---
title: "Passkeys and logins that phishing can't steal"
course: cyber-security-essentials
topic: identity-and-access
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (105:16 to 106:30 authenticator apps and time-limited codes; 109:45 phishing-resistant MFA at the highest level; 110:06 to 111:47 MFA can still be beaten by a phishing page, push fatigue, malware and a man in the middle relaying the login; 111:56 passkeys as part of FIDO2; 113:15 to 117:53 the key pair made at registration, the server's random challenge, the device PIN or fingerprint; 116:39 "a digital signature in some sense"; 118:52 to 119:11 a fake website can't authenticate you; 119:23 to 122:53 a student asks whether a phone caller could still trick a passkey user; 123:36 to 131:22 is the challenge encrypted, the lecturer checks and says at 131:22 it is sent in plain text; 131:40 passkeys withstand phishing; 132:46 to 133:30 passwordless, but passwords remain widely used; 165:56 to 168:12 slide 20 talked through, SIM swap and phishing of SMS codes 166:20 to 167:04, app codes 167:13, hardware key and passkey recovery and device loss 167:23 to 168:00; 168:12 to 168:59 slide 21, replay 168:25)
  - School/Cyber Security Essentials/lectures, L06 User Authentication deck (slide 20 SMS OTP, authenticator app, hardware key and passkey with their concerns; slide 21 remote authentication risks including replay and a rogue site; wording not reused)
  - School/Cyber Security Essentials/prosits/2, Authentication and Access Control Assignment (the problem and the replay test only)
  - ~/Projects/Technical/ashesi/cs-group-1-assignment-1 src/server.js lines 185 to 188 and 313 to 316 (challenge deleted from the session before verification); lines 209 to 210 and 349 to 350 (expectedOrigin, expectedRPID); evidence/test-run-log.json replay test (replay answered 400 with the already-used-challenge error, tampered signature attempt 401, no session)
  - w3.org/TR/webauthn-3 (W3C Recommendation, 25 August 2026; section 7.2 steps on C.type, challenge, origin, rpIdHash, UP, UV, BE and BS, the signature over authData and the hash of clientDataJSON, signCount; 13.4.3 challenges random, made on the server, at least 16 bytes, stored until the operation completes; section 4 Terminology, RP ID definition, which must equal or be a registrable domain suffix of the origin's effective domain; 5.11 related origins; 6.1 BE and BS flags)
  - pages.nist.gov/800-63-4/sp800-63b.html (SP 800-63B-4; 3.1.1 passwords not phishing-resistant; 3.1.3 out-of-band not phishing-resistant, 3.1.3.3 PSTN restricted, 3.2.9 restricted authenticators need an unrestricted alternative and notice of the risks; 3.2.5 phishing resistance, manual entry of an output not phishing-resistant; 2.2.2 AAL2 SHALL offer a phishing-resistant option; 2.3.2 AAL3 non-exportable key, syncable authenticators not at AAL3; 4.2 recovery methods and the recovery notification to the subscriber or their designee; csrc.nist.gov gives the publication date as July 2025)
  - fidoalliance.org/passkeys (definition; synced or device-bound; syncing end-to-end encrypted; phishing-resistant)
---


# Passkeys and logins that phishing can't steal

## What you'll learn

Why a password plus a code from SMS or an app can still be phished, how a passkey ties its answer to the real website and to a challenge used only once, the difference between synced and device-bound passkeys, and why enrolment and recovery become the attacker's next target.

## Before you start

[Identification, authentication, authorisation and accountability](01-who-are-you-and-what-may-you-do.md) explains factors and assurance levels, and [Storing passwords, and how they get cracked](02-storing-and-attacking-passwords.md) covers passwords on the server. [Phishing and social engineering](../02-threats-and-attacks/03-phishing-and-social-engineering.md) covers fake messages and MFA push fatigue. Cloud Computing's [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) introduces MFA.

## A tuning that wasn't

Mwinsoba Yirbuor makes gyils, the wooden xylophones of the Upper West, in a workshop in Jirapa. Customers use his portal at `gyil.yirbuor.example` to order one, enter a delivery address, and approve a recording of the finished tuning before it's packed. Mwinsoba's staff account can see every customer's name, address and phone number.

He'd done what most advice says: a long, unique password, and a six-digit code by SMS at every sign-in.

On a Thursday afternoon an email arrived: "Tuning rejected, order 4471. Customer's voice note attached. Please review before 5 pm." The link went to `gyil-yirbuor.example`, a hyphen where the real address has a dot. He typed his password, his phone buzzed with a real code from the real portal, and he typed that too. The page said "Session expired, try again later."

Within twenty minutes someone had downloaded the names, delivery addresses and phone numbers of about 300 customers. How did one fake page get past two factors, and what login would have given it nothing?

## Why a code doesn't stop a fake page

The fake page was a relay: it passed everything to the real portal as it happened. This is an adversary-in-the-middle attack.

```mermaid
sequenceDiagram
    participant M as Mwinsoba
    participant F as Fake page
    participant R as Real portal
    M->>F: password
    F->>R: same password
    R-->>M: SMS code to his phone
    M->>F: code
    F->>R: same code
    R-->>F: signed-in session
    Note over F,R: attacker holds a session
```

Six digits say nothing about which website they're for, and a hyphen in place of a dot is easy to miss on a phone at 4 pm.

[Identification, authentication, authorisation and accountability](01-who-are-you-and-what-may-you-do.md) goes through each kind of second factor and how it fails, app codes and push prompts included. NIST's digital identity guideline, SP 800-63B-4 (July 2025), sums up the problem: any method where you type in an output, such as a one-time code, "SHALL NOT be considered phishing-resistant" (section 3.2.5).

What it asks for instead is an output "cryptographically bound to a verifier identifier": an answer that only works for one website.

## What a passkey is

A **passkey** is a sign-in credential built on the standards of the FIDO Alliance, an industry group of tech companies: a pair of keys, one private and one public, made for one website and one account. The web part is WebAuthn (Web Authentication), a standard from the W3C, the body that sets web standards.

The public key can check a signature made with the private key but can't make one. The private key stays on the **authenticator** (a phone, laptop or security key); the website gets the public key.

The spec calls the website the relying party, and the domain a passkey belongs to its **RP ID**, here `gyil.yirbuor.example`. An **origin** is the scheme (such as `https`) and host of a page, as in `https://gyil.yirbuor.example`; the browser always knows the true one, whatever the page looks like.

To register, Mwinsoba's phone makes a new key pair just for that RP ID, keeps the private key, and sends the portal the public key with a credential ID (a label to find it later).

Each sign-in then goes like this:

1. The portal makes a fresh random value, the challenge, keeps a copy and sends it.
2. The browser writes the client data: the challenge and the origin of the page that asked.
3. The phone checks it holds a passkey for this RP ID, asks for his fingerprint, and signs its own data (a hash of the RP ID and flags saying a person was present and verified) together with a hash of the client data. A hash is a short fingerprint of some data that changes completely if the data changes (see [lesson 02](02-storing-and-attacking-passwords.md)).
4. The portal checks the signature with the stored public key, and checks the challenge, origin and RP ID.

In class this was first described as the private key "encrypting" the challenge. The passkey doesn't encrypt it: it signs it, which proves who made the answer without hiding anything. The lecturer checked during the class and said the challenge is sent in plain text (131:22). HTTPS still protects the connection itself.

## Why the fake page gets nothing

Run the Thursday email again with a passkey.

```mermaid
sequenceDiagram
    participant P as Phone
    participant F as Fake: gyil-yirbuor
    participant R as Real: gyil.yirbuor
    F->>R: start a sign-in for Mwinsoba
    R-->>F: challenge C
    F->>P: please sign C
    Note over P: sees gyil-yirbuor
    P-->>F: no passkey here, nothing signed
    F->>R: nothing useful to send
```

The first barrier is the browser. A passkey can only be used on pages whose domain is its RP ID or a subdomain of it (the RP ID definition in section 4 of the spec; section 5.11 adds a way for a site to list related domains of its own). `gyil-yirbuor.example` is neither, so his phone wouldn't offer the passkey at all.

The second barrier is the server. The signed client data names the origin the browser saw. If it says `gyil-yirbuor.example`, the real portal rejects it; if the attacker edits it, the signature stops matching.

And Mwinsoba has nothing to type, so nobody can talk him into typing a secret into the wrong page.

## Fresh challenges and replays

The challenge stops a replay: someone records a real sign-in response (from a log or a proxy) and sends it again later.

WebAuthn says challenges must be random, made on the server and too hard to guess (it recommends at least 16 bytes), and the challenge in the response "MUST match what was generated" (section 13.4.3). A careful server also throws each challenge away the moment any response arrives, good or bad, so it can never match twice.

Here is a toy model of the checks with Python's `cryptography` library (real WebAuthn has more steps; see section 7.2). Run it with `uv run --with cryptography python3 passkey_toy.py`:

```python
# A toy model of a passkey sign-in. Real WebAuthn has more fields and checks.
import json, secrets
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature

REAL = "https://gyil.yirbuor.example"

# Registration: the phone makes a key pair and gives the workshop only the public key.
private_key = ec.generate_private_key(ec.SECP256R1())
public_key = private_key.public_key()

def phone_signs(challenge, origin):
    # The browser, not the person, fills in the page's origin.
    client_data = json.dumps({"challenge": challenge, "origin": origin}).encode()
    return client_data, private_key.sign(client_data, ec.ECDSA(hashes.SHA256()))

pending = set()  # challenges the server has issued and not yet used

def new_challenge():
    c = secrets.token_urlsafe(32)
    pending.add(c)
    return c

def server_checks(client_data, sig):
    data = json.loads(client_data)
    if data["challenge"] not in pending:
        return "rejected: unknown or used challenge"
    pending.discard(data["challenge"])  # use it up before anything else
    if data["origin"] != REAL:
        return "rejected: signed for " + data["origin"]
    try:
        public_key.verify(sig, client_data, ec.ECDSA(hashes.SHA256()))
    except InvalidSignature:
        return "rejected: bad signature"
    return "signed in"

c = new_challenge()
good = phone_signs(c, REAL)
print("1. real site:       ", server_checks(*good))
print("2. replay:          ", server_checks(*good))

c = new_challenge()  # a fake site asks the real one for a challenge and passes it on
print("3. fake site relay: ", server_checks(*phone_signs(c, "https://gyil-yirbuor.example")))

c = new_challenge()  # the fake site rewrites the origin before passing it on
data, sig = phone_signs(c, "https://gyil-yirbuor.example")
data = data.replace(b"gyil-yirbuor", b"gyil.yirbuor")
print("4. origin rewritten:", server_checks(data, sig))
```

```text
1. real site:        signed in
2. replay:           rejected: unknown or used challenge
3. fake site relay:  rejected: signed for https://gyil-yirbuor.example
4. origin rewritten: rejected: bad signature
```

Case 3 pretends the browser's RP ID check was skipped (a broken or rogue browser), so it tests the server's backstop: the relay got a real challenge, but the signed client data carries the fake origin. Case 4 tries to fix that. `pending.discard` runs before every other check, so even a failed attempt uses its challenge up.

## Synced and device-bound passkeys

FIDO describes two kinds. A **synced passkey** is copied across your devices by a passkey provider, such as Google Password Manager or Apple's iCloud Keychain, and FIDO says the syncing is end-to-end encrypted. A **device-bound passkey** never leaves one device, such as a security key on a keyring. WebAuthn tells the website which it got with two flags: BE (backup eligible: this passkey can be synced) and BS (backup state: it is synced now).

| | Synced | Device-bound |
|---|---|---|
| Lose the phone | Sign in to the provider on a new phone and it comes back | That passkey is gone; you need a second one already registered |
| Who protects it | Your devices and your provider account | Only that device |
| NIST SP 800-63B-4 | Up to AAL2; not AAL3, which needs a key that can't be exported (section 2.3.2) | Can reach AAL3 if the hardware meets the rest |

AAL is NIST's authenticator assurance level, from 1 to 3 (see [lesson 01](01-who-are-you-and-what-may-you-do.md)).

Both kinds resist phishing, because the origin check happens either way. But anyone who takes over the provider account and gets past its recovery checks could sync the passkeys to their own phone, so that account needs the same care.

At the workshop, customers use synced passkeys, so a lost phone doesn't cost them their orders. Mwinsoba's staff account gets two registered security keys: one on his keyring, one in the workshop's lockbox.

## Enrolment and recovery: the new weak point

Once sign-in can't be phished, attackers go for enrolment, the moment a passkey is added. If anyone can add a passkey to an account after typing an email address, the attacker adds their own. Adding one must need proof already tied to the account: an existing passkey, or a one-time setup code given in person or sent to a checked contact.

Recovery is the other door. Suppose "Lost your passkey?" sends an SMS code that lets you register a new passkey. Then the Thursday email works again: the fake page relays that code and registers the attacker's passkey. A leftover password is another way in, so switch it off once a passkey exists.

SP 800-63B-4 section 4.2 accepts recovery codes (saved at sign-up or sent to a contact on record), a recovery contact named in advance, or proving your identity again. It adds that "in all cases, account recovery SHALL cause a notification to be sent to the subscriber or their designee".

For the workshop:

- Customers get a recovery code with their first order confirmation, to print or save; at sign-up they can also name a recovery contact.
- Every recovery and new passkey sends a message to all the account's contacts: "A new passkey was added at 3:12 pm. Not you? Call the workshop."
- Staff accounts are never recovered by phone; Mwinsoba uses the key in the lockbox.

In class a student asked whether a phone caller could still trick a passkey user (119:23 to 122:53). A caller can't get a usable signature, but they can try talking the workshop's staff into "resetting" an account, so: no resets by phone.

## In the course

We met passkeys in Lecture 7, after the ways ordinary MFA gets beaten (110:06 to 111:47). It introduced them as part of FIDO2 (111:56), explained the key pair and the server's challenge (113:15 to 117:53), and said a fake website can't authenticate you (118:52 to 119:11); the exchange on encryption ran from 123:36 to 131:22. Later, slide 20 of the authentication deck named a lost device and recovery as the main risks for hardware keys and passkeys (165:56 to 168:12), and slide 21 listed replay and signing in to the wrong place (168:12 to 168:59). Slide 20 named synced passkeys, but the talk didn't cover them.

The Authentication and Access Control practical asked us to build a small student records portal with passkey sign-in using a maintained WebAuthn library, and to prove a replayed or altered sign-in response gets no session.

- Group 1's Node and Express portal ([cs-group-1-assignment-1](https://github.com/ASU-MICS-2028/cs-group-1-assignment-1)) reads the challenge out of the session and deletes it before checking anything else, at both registration and sign-in (`src/server.js` lines 185 to 188 and 313 to 316). In their replay test, the replayed response got a 400 with "Authentication rejected: Missing or already-used challenge.", a copy with a tampered signature got a 401, and no session was created (`evidence/test-run-log.json`).
- Groups 3 and 4 built the same portal in other ways; their work comes up in [Access control models](04-access-control-models.md) and [Accounts over time](05-accounts-over-time.md). Group 2's repo is empty.

## Revision

**Key points**

- Typed codes and passwords can be relayed by a fake page in real time, because none says which website it's for.
- A passkey is a key pair per website and account; the website stores only the public key.
- The browser only uses a passkey on the domain it was made for (or a subdomain), and puts the true origin into what gets signed.
- Each sign-in signs a fresh server challenge. Deleting it as soon as a response arrives stops replays.
- Synced passkeys survive a lost phone but depend on the provider account, and stop at AAL2. Device-bound ones never leave the device, so register a spare.
- Attackers then aim at enrolment and recovery. Don't fall back to a phishable code or password, and notify the owner of every recovery.

**Definitions**

- **Adversary-in-the-middle**: a relay between you and the real site that passes on what you type.
- **Phishing-resistant**: a login whose output only works for the real website.
- **Passkey**: a FIDO key pair for one site and account; the private key stays on your device.
- **RP ID**: the domain a passkey belongs to.
- **Challenge**: a random value the server makes for one sign-in.
- **Replay**: sending a recorded response again to get in.
- **Synced passkey**: one copied across your devices by a provider. **Device-bound passkey**: one that never leaves its device.

**Practice questions**

1. A rice millers' group in Kpassa moves its order portal to passkeys with the RP ID `mill.kpassa.example`. Will a member's passkey be offered on (a) `orders.mill.kpassa.example`, (b) `mill-kpassa.example`, (c) `mill.kpassa.example.offers.example`? If an attacker's page in (b) relayed a real challenge and somehow got it signed, what would the portal see?

    ??? note "Answer"
        (a) Yes, a subdomain of the RP ID. (b) No, a different domain that looks similar. (c) No, it really ends in `offers.example`. In the relay case the signed client data names `https://mill-kpassa.example`, so the portal rejects it, and editing it breaks the signature.

2. A developer keeps one challenge per account for 24 hours and deletes it only after a successful sign-in. A member's sign-in on the group's shared office computer fails halfway when the network drops. The next user copies the signed response from the browser's developer tools, which kept a record of the request. Can they use it an hour later? What should change?

    ??? note "Answer"
        Yes: the sign-in never finished, so the challenge is still stored and the response still matches. Make a new challenge for every attempt, keep it only as long as the prompt stays open, and delete it as soon as any response arrives.

3. The Kpassa millers' portal now uses passkeys, but "Lost your phone?" sends a six-digit SMS code that lets you add a new passkey. What's the weakness, and what would be better for the manager's account?

    ??? note "Answer"
        The account is only as strong as that SMS code, which a fake recovery page can relay (or a SIM swap can catch) to register the attacker's passkey. Better: two registered security keys for the manager, one kept somewhere safe; saved or in-person recovery codes; no password or SMS fallback; and a notification whenever a passkey is added or an account recovered.

## Further reading

- [W3C Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/), the standard; section 7.2 lists every check a website makes at sign-in, and 13.4.3 covers challenges
- [FIDO Alliance: passkeys](https://fidoalliance.org/passkeys/), what passkeys are, synced and device-bound, in plain terms
- [NIST SP 800-63B-4, Authentication and Authenticator Management](https://pages.nist.gov/800-63-4/sp800-63b.html), free; 3.2.5 on phishing resistance, 2.3.2 on syncable authenticators, 4.2 on recovery
- [passkeys.dev](https://passkeys.dev/), a developer guide from members of a W3C community group and the FIDO Alliance
- [SimpleWebAuthn](https://simplewebauthn.dev/), a maintained open-source WebAuthn library for JavaScript, the kind the practical asked for
