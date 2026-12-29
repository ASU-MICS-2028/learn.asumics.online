---
title: "Storing passwords, and how they get cracked"
course: cyber-security-essentials
topic: identity-and-access
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (135:13 core design question; 135:48 to 141:49 plain text, salt, slow hash, adjustable work factor; 142:08 to 146:06 offline dictionary attack, 142:34 "it transmits a hash" (corrected in the lesson), 144:35 rainbow table named; 146:16 online guessing; 148:52 to 151:44 Have I Been Pwned; 151:56 to 152:17 periodic change called a good idea; 152:55 to 153:30 rate limits and lockout; 153:30 to 155:32 spraying, mixed with leaked passwords at 153:41 to 154:06; 155:53 to 157:02 social engineering, MFA, passkeys; 157:02 reuse and leaked passwords; 158:29 to 158:50 layered countermeasures; 159:03 policy slide shown without discussion; 159:13 to 164:24 four-scenario exercise)
  - School/Cyber Security Essentials/lectures/L06 User Authentication deck (slides 11 to 17)
  - School/Cyber Security Essentials/prosits/2/Authentication and Access Control Assignment (passkey sign-in; don't log passwords; problem only)
  - NIST SP 800-63B-4, sections 3.1.1.1, 3.1.1.2 and 3.2.2 (pages.nist.gov/800-63-4/sp800-63b.html; CSRC gives July 2025)
  - OWASP Password Storage Cheat Sheet (Argon2id 19 MiB, t=2, p=1; scrypt N=2^17, r=8, p=1; bcrypt legacy, cost 10 or more, 72 bytes; PBKDF2 600,000 for FIPS)
  - OWASP Credential Stuffing Prevention Cheat Sheet
  - MITRE ATT&CK T1110 and sub-techniques .001 to .004
  - RFC 7914 (scrypt)
  - Code run with uv run python3 on an Apple M3, 29 Dec 2026 (SHA-256 about 0.2 microseconds, scrypt N=2^17 about 0.16 seconds)
---

# Storing passwords, and how they get cracked

## What you'll learn

What a thief can do with a copied password table kept in plain text, as a fast hash or as a salted slow hash; how dictionary attacks, brute force, rainbow tables, credential stuffing and password spraying work; and what NIST SP 800-63-4 says password rules should demand.

## Before you start

[Identification, authentication, authorisation and accountability](01-who-are-you-and-what-may-you-do.md) explains what a password is meant to prove. Cloud Computing's [Encryption at rest and in transit, keys and secrets](../../cloud-computing/06-cloud-security/03-encryption-and-secrets.md#passwords-are-hashed-not-encrypted) shows why passwords are hashed, not encrypted, and salts one with PBKDF2; this lesson plays the attacker. [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) covers MFA.

## A table on sale

Tiyumba Wumbei runs a gym in Gushegu with about 300 members. Members use a small app to book the 6 a.m. circuit class.

On a Tuesday a member sends her a screenshot from a Telegram group. Someone is selling "Gushegu gym members" as a file: usernames, members' email addresses, and a column of 64-character strings full of letters and digits.

Her developer says not to worry: "The passwords are hashed. Nobody can read them." Is he right, and what should Tiyumba tell 300 people?

## Three ways to keep a password

### Plain text

The app's first version kept passwords exactly as typed, so anyone with the file could read and use every one.

### A fast hash

The current version runs each password through SHA-256 before storing it. A **hash function** turns any input into a fixed-length fingerprint, and you can't run it backwards. SHA-256 gives 64 hex characters (the digits 0 to 9 and letters a to f), which is the column in the screenshot.

The developer is right that nobody can reverse it, but SHA-256 was designed to be fast, and that helps the attacker: guess a password, hash the guess, see whether it matches. The OWASP Password Storage Cheat Sheet says fast hashes such as SHA-256 aren't suitable for passwords.

With no salt, two members with the same password also get the same stored string, and the most repeated string is almost certainly a very common password.

### A salted slow hash

A **salt** is a random value made for each member when they set a password and stored next to their hash. It needn't be secret; it makes the attacker work on each member separately.

A **slow hash**, or password hashing function, is built to be expensive on purpose, often in memory as well as time, with a cost setting you can raise as computers get faster. OWASP's order of preference:

| Choice | OWASP's setting | When |
|---|---|---|
| Argon2id | 19 MiB of memory, 2 iterations (passes over that memory), 1 degree of parallelism (threads working at once) | First choice |
| scrypt | \( N = 2^{17} \) (128 MiB), \( r = 8 \), \( p = 1 \) | If Argon2id isn't available |
| bcrypt | Cost of at least 10; most versions only read the first 72 bytes | Older systems only |
| PBKDF2 with HMAC-SHA-256 | 600,000 iterations or more | When FIPS-140 (US government rules for approved cryptography) applies |

```mermaid
flowchart TB
    subgraph S["Setting a password"]
        P1["Password typed"] --> H1["scrypt(password, salt)"]
        R["New random salt"] --> H1
        H1 --> DB[("Store username,<br/>salt and hash")]
    end
    subgraph L["Signing in"]
        P2["Password typed"] --> H2["scrypt(password, stored salt)"]
        DB --> H2
        H2 --> C{"Same as<br/>stored hash?"}
    end
```

## Playing the thief

Here is the thief's side, on five invented members. Run it with `uv run python3 crack.py` (the slow part takes a few seconds).

```python
import hashlib, os

# An invented copy of the gym's member table: username -> password
members = {
    "napaga": "gushegu123",
    "nashiru": "password1",
    "azara": "gushegu123",      # same as napaga
    "saaka": "Circuit6am!",
    "damba": "groundnut soup after leg day",
}

# The attacker's word list: common passwords plus guesses about this gym
guesses = ["123456", "password1", "gushegu123", "Circuit6am!", "letmein", "gym12345"]

# Version 2 of the app: one fast SHA-256, no salt
fast = {u: hashlib.sha256(p.encode()).hexdigest() for u, p in members.items()}
print("different stored values:", len(set(fast.values())), "for", len(fast), "members")

table = {hashlib.sha256(g.encode()).hexdigest(): g for g in guesses}  # built once
cracked = [u for u, h in fast.items() if h in table]
print("fast: hashes computed:", len(table), "| cracked:", cracked)

# The fix: scrypt with a random 16-byte salt for each member (OWASP's first scrypt setting)
def slow(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**17, r=8, p=1,
                          maxmem=2**28, dklen=32)

stored = {}
for u, p in members.items():
    salt = os.urandom(16)
    stored[u] = (salt, slow(p, salt))
print("different stored values:", len(set(h for s, h in stored.values())), "for", len(stored), "members")

count, cracked = 0, []
for u, (salt, h) in stored.items():
    for g in guesses:  # every guess must be redone with this member's salt
        count += 1
        if slow(g, salt) == h:
            cracked.append(u)
            break
print("slow: hashes computed:", count, "| cracked:", cracked)

# different stored values: 4 for 5 members
# fast: hashes computed: 6 | cracked: ['napaga', 'nashiru', 'azara', 'saaka']
# different stored values: 5 for 5 members
# slow: hashes computed: 18 | cracked: ['napaga', 'nashiru', 'azara', 'saaka']
```

The fast table shows that two members share a password before anything is cracked.

With no salt, the thief hashed each guess once (6 hashes) and checked everyone against that one table. With salt, each guess is redone per member: 18 hashes here, and 300 times the work for 300 members.

Each hash also costs far more. On one laptop (an Apple M3), a single SHA-256 took about 0.2 microseconds and a single scrypt at OWASP's setting about 0.16 seconds: hundreds of thousands of times slower.

And the slow hash still lost four members. It makes each guess expensive, but it can't save a password that's on the attacker's list. Only Damba's long, odd phrase survived.

## Offline attacks: guessing at home

That was an **offline attack**: the thief has the hashes on their own machine, so no login page counts, blocks or logs the guesses.

### Dictionary attack

A **dictionary attack** tries words from a list: real words, names and, above all, passwords from earlier leaks, plus small changes such as a year on the end. People pick the same passwords again and again, so "gushegu123" falls early.

### Brute force

A **brute-force attack** tries every combination up to some length. Say a cracking machine manages 10 billion fast hashes a second (an assumed figure):

$$
95^{8} \approx 6.6 \times 10^{15} \text{ guesses} \div 10^{10} \text{ per second} \approx 6.6 \times 10^{5} \text{ seconds} \approx 7.7 \text{ days}
$$

That's every 8-character password made of the 95 printable keyboard characters. Make it 15 lowercase letters instead and the count is \( 26^{15} \approx 1.7 \times 10^{21} \), about 5,300 years at the same speed. And if each guess costs 800,000 times more, as it did on that laptop, the 7.7 days for 8 characters becomes roughly 17,000 years (roughly, if the slowdown is the same on the cracking machine).

### Rainbow tables

An attacker can hash a huge list of passwords once, keep the results, and then look up any stolen unsalted hash instead of computing it. A **rainbow table** stores such precomputed results in far less space, at the cost of some computing at lookup time. Salt kills them: the attacker would need a separate table for every possible salt.

## Online attacks: guessing at the front door

### Credential stuffing

Cracking gives the thief pairs: an email address and a password. **Credential stuffing** tries pairs from one leak, in bulk, on other sites. Napaga signs into the gym app with the same email address and the same "gushegu123" she uses for her email account. The thief tries that pair on her email, then elsewhere (ATT&CK T1110.004). Each pair is tried once or twice per site, so lockouts don't catch it. The OWASP Credential Stuffing Prevention Cheat Sheet starts with MFA: a stolen password alone then isn't enough.

### Password spraying

In **password spraying**, instead of trying thousands of passwords on one account, which trips a lockout, the attacker tries one common password, say "Gym12345", on every username, then waits and tries the next. Each account sees one failure, staying under lockout limits (ATT&CK T1110.003), so detection has to look across accounts.

Plain guessing at one account (T1110.001) is what lockouts are for. NIST's section 3.2.2 allows no more than 100 failed attempts in a row on one account before that sign-in method is switched off, and suggests bot checks or waits that grow as the account nears its limit.

## What NIST SP 800-63-4 says about password rules

The gym app's rules: at least 8 characters with a capital, a number and a symbol, changed every 90 days. Members meet them with "Circuit6am!" and, three months later, "Circuit6am@": harder to remember, no harder to guess.

NIST SP 800-63B-4 (the fourth revision of the Digital Identity Guidelines), section 3.1.1.2:

- A password that is the only factor must be at least 15 characters; one used only with MFA, at least 8.
- Allow at least 64 characters, including spaces and Unicode (letters from any language, such as Dagbani's ŋ).
- No other composition rules, such as a mix of character types.
- No forced periodic changes, but force one when there's evidence of compromise.
- No hints visible before sign-in, and no security questions.
- Check new passwords, whole, against a blocklist of common, expected or leaked ones, including words tied to the service, so "gushegu123" is refused.
- Allow password managers and autofill; pasting should work.
- Store passwords salted and hashed with a cost factor, raised over time, and a salt of at least 32 bits. Systems should also add a keyed step with a secret key kept apart from the hashes (a **pepper**).

NIST also says passwords aren't phishing-resistant, which is why [Passkeys and logins that phishing can't steal](03-passkeys-and-phishing-resistant-login.md) exists.

## What Tiyumba does on Tuesday

With unsalted SHA-256 in the file, she treats every password as known:

1. Switch off every old password and end every signed-in session at once (NIST's evidence of compromise).
2. Tell members their gym password may be known, and to secure their email first, since some, like Napaga, use the same password there.
3. Only then send reset links, with a second check such as a code shown at the gym's front desk.
4. Store scrypt (or Argon2id) with a salt per member and a note of the scheme and cost, and keep the pepper in a secret store ([Cloud 06-03](../../cloud-computing/06-cloud-security/03-encryption-and-secrets.md#secrets-stay-out-of-code)).
5. Drop the symbol rule and the 90-day change, ask for 15 characters (8 with a second factor), and check new passwords against a leaked list such as Pwned Passwords.
6. Rate-limit sign-ins and watch for many accounts failing once each.

How the file got out is the next job.

## In the course

Lecture 7 went quickly through slides 11 to 17 of the user authentication deck after passkeys. It set the design question (135:13), then covered no plain text, a salt per user, a slow hash and a work factor you can raise (135:48 to 141:49). Next came the offline dictionary attack, with rainbow tables named at 144:35 (142:08 to 146:06). At 142:34 the lecture said the system transmits a hash. In most web logins the password travels inside TLS (the encryption that protects web traffic) and the server does the hashing; an offline attacker steals the stored hashes.

Online guessing followed (146:16). The lecturer showed Have I Been Pwned (148:52 to 151:44). He called periodic password changes a good idea with some downsides (151:56 to 152:17); the deck's policy slide warns against forced changes without reason, and NIST now says not to require them. Rate limits and lockouts came next (152:55 to 153:30), then spraying (153:30 to 155:32), which the lecture mixed with leaked passwords tried elsewhere (153:41 to 154:06); this lesson, like ATT&CK, calls that credential stuffing. Social engineering, MFA and passkeys followed (155:53 to 157:02), then reuse of leaked passwords (157:02). The section closed with layered countermeasures (158:29 to 158:50), the policy slide shown without discussion (159:03), and a short exercise on four scenarios, picking a control for each (159:13 to 164:24).

The authentication and access control practical had us build a sign-in with passkeys, so there was no password table to steal, and told us never to write passwords into logs.

## Revision

**Key points**

- Never store plain text. A fast hash can't be reversed, but guesses can be hashed and compared very quickly.
- A per-user salt hides shared passwords, forces account-by-account work and defeats rainbow tables. A slow hash (Argon2id, scrypt, bcrypt, or PBKDF2 for FIPS) makes each guess expensive. Neither saves a password on the word list; a blocklist does.
- Offline attacks (dictionary, brute force, rainbow tables) run on stolen hashes with no limits. Stuffing and spraying hit live login pages.
- NIST SP 800-63-4 asks for length (15 characters alone, 8 with MFA) and a blocklist, not symbols or forced changes.

**Definitions**

- **Salt**: a random value made for each password and stored with its hash, so equal passwords give different hashes.
- **Slow hash (password hashing function)**: a hash made deliberately costly in time and often memory, with a cost setting, such as Argon2id, scrypt or bcrypt.
- **Pepper**: a secret key used in an extra hashing step, kept apart from the database.
- **Offline attack**: guessing against stolen hashes on the attacker's own machine.
- **Dictionary attack**: guessing from a list of likely passwords, such as words and earlier leaks.
- **Brute-force attack**: trying every possible combination up to some length.
- **Rainbow table**: a compact store of precomputed hashes, used to look up unsalted hashes.
- **Credential stuffing**: trying username and password pairs from one leak on other sites.
- **Password spraying**: trying one or a few common passwords against many accounts, to stay under lockout limits.

**Practice questions**

1. A pito brewer in Lawra opens an online shop. Its sign-in rules: passwords of 8 to 16 characters, at least one symbol, a change every 60 days, and a security question about your mother's maiden name. The password is the only factor. Which of these does NIST SP 800-63-4 rule out, and what should replace them?

    ??? note "Answer"
        All four. A password used alone must be at least 15 characters, so the minimum alone rules out the 8 to 16 range; the 16 cap also goes against NIST's advice (a SHOULD) to allow at least 64. The symbol rule is a composition rule, which isn't allowed. Forced changes every 60 days aren't allowed; change only on evidence of compromise. Security questions aren't allowed. Instead: 15 characters (8 with a second factor), a blocklist and rate limits.

2. The same brewer's sign-in log shows this one night (each account had signed in normally the week before):

    ```text
    02:14:03  fail     user=bayor    from 192.0.2.17
    02:14:05  fail     user=dery     from 203.0.113.4 
    02:14:08  fail     user=puobe    from 192.0.2.88
    02:14:10  success  user=kanyiri  from 203.0.113.4 
    02:14:13  fail     user=yirkuu   from 192.0.2.17
    02:44:01  fail     user=bayor    from 203.0.113.9
    02:44:04  fail     user=dery     from 192.0.2.88
    ```

    Which attack is this, and which defence would have fired first: a lockout after five failures on one account, or an alert on many accounts failing within a few minutes?

    ??? note "Answer"
        Password spraying: real usernames tried in turn, one attempt each, from a few rotating addresses, then a second round 30 minutes later. No account fails more than twice, so the five-failure lockout never fires. The cross-account alert fires at once: four accounts fail within ten seconds at 02:14. Kanyiri's password was common enough to be on the list; a blocklist would have refused it.

3. A stolen file holds unsalted SHA-256 hashes. Take the lesson's assumed speed of 10 billion hashes a second. How long does it take to try every 10-letter lowercase password? How long on the same machine if they'd been stored with scrypt, taking the laptop's slowdown of 800,000 times per guess?

    ??? note "Answer"
        \( 26^{10} \approx 1.41 \times 10^{14} \) passwords. At \( 10^{10} \) a second that's about 14,100 seconds, roughly 3.9 hours. With each guess 800,000 times dearer it's about \( 1.13 \times 10^{10} \) seconds, roughly 360 years (if the slowdown holds on that machine). A 10-letter real word would fall to a word list long before either.

## Further reading

- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): which algorithm, which settings, salting, peppering and upgrading old hashes
- [NIST SP 800-63B-4: Authentication and Authenticator Management](https://pages.nist.gov/800-63-4/sp800-63b.html), section 3.1.1 for passwords and 3.2.2 for rate limits ([CSRC page](https://csrc.nist.gov/pubs/sp/800/63/b/4/final))
- [OWASP Credential Stuffing Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html)
- [MITRE ATT&CK T1110: Brute Force](https://attack.mitre.org/techniques/T1110/), with guessing, cracking, spraying and stuffing as sub-techniques
- [Have I Been Pwned: Pwned Passwords](https://haveibeenpwned.com/Passwords), a free list of leaked passwords that sign-up forms can check against
- [RFC 7914: the scrypt function](https://www.rfc-editor.org/rfc/rfc7914) and [RFC 9106: Argon2](https://www.rfc-editor.org/rfc/rfc9106)
