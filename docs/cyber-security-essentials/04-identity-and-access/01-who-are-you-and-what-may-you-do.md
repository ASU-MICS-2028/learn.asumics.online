---
title: "Identification, authentication, authorisation and accountability"
course: cyber-security-essentials
topic: identity-and-access
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (73:24 authentication, access control and cryptography as the toolbox; 74:48 to 78:47 identification, authentication, authorisation, accountability; 78:59 logged in and still denied; 79:15 to 79:52 identity and access management; 79:52 to 81:26 usernames are often public, the authenticator must be protected; 81:35 to 84:09 the three factors, 83:30 an OTP is something you have; 87:06 to 93:45 location is an access control attribute, not a factor; 95:32 to 97:05 password plus PIN is not MFA; 101:20 to 102:57 physical tokens and session tokens; 103:15 to 106:58 MFA, 106:17 it reduces damage when one factor is stolen; 107:53 to 109:57 identity and authenticator assurance levels, 108:36 lowest identity level needs no real-world proof; 110:06 to 111:56 MFA still fails to phishing pages, MFA fatigue, malware, relaying; 164:54 to 165:37 biometric trade-offs; 166:02 to 167:13 SMS codes and SIM swap)
  - School/Cyber Security Essentials/lectures, L06 User Authentication deck (slides 3 to 10, 18 to 20; checking only, no examples reused)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 1.md (06:35 to 06:46 tiers by account strength) and ProSit 2 Presentations 2.md (58:10 to 58:16 how a tier is chosen; 82:57 to 83:11 tiers tied to identity assurance levels)
  - School/Cyber Security Essentials/prosits/2, ProSit 2 brief (trigger 1, the problem only)
  - School/Cyber Security Essentials/prosits/2, Authentication and Access Control practical brief (the problem only)
  - School/lessons/cyber-outline.md (row 04-01, rulings 2 and 3) and cyber-taught.md (A1, C1, C2)
  - csrc.nist.gov/pubs/sp/800/63/4/final (final, published 31 July 2025)
  - pages.nist.gov/800-63-4/sp800-63.html (section 3.1 to 3.4, define the service, impact assessment, initial assurance levels, tailoring, then continuous evaluation; 3.3.1 IAL, AAL and FAL)
  - pages.nist.gov/800-63-4/sp800-63a.html (section 1, no identity proofing, IAL1, IAL2, IAL3; 2.5.1 no knowledge-based verification)
  - pages.nist.gov/800-63-4/sp800-63b.html (2.1 to 2.3 AAL1 to AAL3 and reauthentication limits; 2.2.2 a phishing-resistant option at AAL2; 3.1.1 passwords not phishing-resistant; 3.1.3 out-of-band, only methods that carry a secret between screens, compare-and-approve no longer considered acceptable, PSTN restricted; 3.2.3 biometrics only with a physical authenticator; 3.2.5 phishing resistance, manual entry is not phishing-resistant; one factor must not give you another)
  - Cloud Computing 06-02 (already covers MFA as password plus a code or key)
---

# Identification, authentication, authorisation and accountability

## What you'll learn

The four questions a system answers about every request, the three kinds of evidence a login can ask for, which second factors hold up, and how NIST's assurance levels set how much proof each kind of user needs.

## Before you start

Cloud Computing's [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) explains MFA as a password plus a code or a hardware key. This lesson goes underneath that. [What security protects](../01-security-foundations/01-what-security-protects.md) introduces accountability as a security goal.

## The test Lamnatu didn't give

Mr Dawuni Nantogma runs a driving school in Karaga with three instructors and two cars. Learners use its app to book lessons; instructors use it to record each lesson and the result of the school's own road test. Only a pass on that test gets a learner put forward for the licence test, so that one field matters most.

Signing in uses your phone number as the username. Learners then type a password. Instructors type a password, and then a second screen asks for their instructor number, the four digits printed on the badge each one wears.

On a Monday morning Dawuni saw that a learner who had failed the road test twice now showed a pass. The app's log had one line about it:

```text
Sat 21:38  login     user=lamnatu   new device
Sat 21:40  roadtest  user=lamnatu   learner=K-17  result=PASS
```

Lamnatu Salifu, the instructor in the log, says she was asleep at home and has never seen that phone. Who should Dawuni believe, and what would have to change for the next log line to mean what it says?

## Four questions about every request

A system answers four questions about every request, in this order.

1. Identification: who do you claim to be? Lamnatu types her phone number, a claim and nothing more.
2. Authentication: can you prove it? The app checks the password and instructor number it stored for her.
3. Authorisation: what may you do? An instructor may record a road test; a learner may not.
4. Accountability: what did you do? The app logs the action against the account.

```mermaid
flowchart LR
    I[Identification<br/>phone number typed] --> A{Authentication<br/>password and<br/>instructor number right?}
    A -- no --> X[Refused: not signed in]
    A -- yes --> Z{Authorisation<br/>may this account<br/>record a road test?}
    Z -- no --> Y[Refused: signed in,<br/>but not allowed]
    Z -- yes --> L[Action done and<br/>written to the log]
```

Identification is public by design: Lamnatu's number is on the school's flyer, and knowing it is no breach. Stealing what proves the claim is.

Authorisation is a separate check: a learner who signs in correctly and then tries to change a road-test result should still be refused. [Access control models](04-access-control-models.md) covers how to write those rules.

Accountability depends on the steps before it. The log records which account acted; whether that was Lamnatu depends on how good the authentication was. Dawuni's log was honest about the account `lamnatu`, but it can't tell him who was holding the phone.

## Three kinds of evidence

The thing you present as proof is an **authenticator**. Authenticators come in three kinds, called **factors**:

- Something you know: a password, a PIN, a passphrase (a password made of several words).
- Something you have: a phone that receives or makes codes, a smart card, a security key you plug in or tap.
- Something you are: a fingerprint, a face, a voice. These are biometrics.

**Multi-factor authentication (MFA)** means proving yourself with at least two different factors, so a thief with one kind of evidence still lacks the other.

Where you are isn't a factor. Dawuni could have the app refuse road-test results unless the phone is on the school's Wi-Fi, but the Wi-Fi tells the app where the phone is, not whose hand it's in. That's an access rule for a signed-in account, covered in [Access control models](04-access-control-models.md).

## Why the badge number didn't help

At the start of each lesson Lamnatu signed in on her phone to record notes. A learner in the driving seat watched her type her password, and read her instructor number off the badge on her shirt. That evening he signed in on his own phone.

The second screen felt like extra security, but it asked for another thing to know, and this one was printed on her chest. More questions of the same kind add no factor: whoever learns one can usually learn the other in the same few seconds.

Had the second step been a code from an authenticator app on her phone (a code that changes every few seconds), the learner would have seen a code that soon stopped working, and needed her phone for the next.

Factors also have to stay independent: NIST says one factor must not let you get an authenticator of another. If the app emailed Lamnatu her codes and her email used the same password as the app, anyone who learns the password can read the code, and the login falls back to one factor.

## What a fake page or a stolen phone does to each

NIST's 2025 digital identity guidelines (SP 800-63-4, written for US government services but used far beyond them) are direct about each second factor. Picture two attacks on Lamnatu: a fake copy of the school's sign-in page sent to her, and someone taking her phone number or her phone.

A code by SMS falls to both. She types it into the fake page and the attacker passes it on at once, and a SIM swap (her number moved to a SIM the attacker holds) sends the codes to them. NIST calls this use of the phone network "restricted": allowed, but the service must offer another option and should watch for signs such as a recent SIM change.

An authenticator app's code never leaves her phone, so it beats the SIM swap, but she still types it into the fake page.

With a push prompt she just approves, an attacker who has her password sends prompt after prompt at night until she taps Approve to make them stop (MFA fatigue). NIST now accepts only methods where you carry a code from one screen to the other. Even "check the two numbers match, then approve" is "no longer considered acceptable" (3.1.3).

A passkey or security key beats both: it checks which website is asking, so a fake page gets nothing, and a stolen phone is no use without her fingerprint or screen lock.

**Phishing resistance** means the login itself stops your secrets reaching a fake site, without relying on you to spot the fake. NIST says any method where you type in a code it gives you, such as an SMS or app code, isn't phishing-resistant, because the code isn't tied to the site you typed it into (3.2.5). Passwords are ruled out separately (3.1.1). [Passkeys and logins that phishing can't steal](03-passkeys-and-phishing-resistant-login.md) explains how a security key does it.

NIST allows a biometric only with a physical authenticator, never on its own: when Lamnatu opens a passkey with her thumb, the phone is the something-you-have. A fingerprint alone would be a secret she leaves on every door handle and can never change. Readers also let in the wrong person (a false accept) or turn away the right one (a false reject), so NIST says to always offer a way in that isn't a biometric.

## Asking again for the risky step

The learner's first move was to sign in from a phone the school had never seen. Adding a new phone to an instructor's account is the step worth guarding, because everything after rides on it, so the app can ask for fresh proof then, from a phone already on the account. This is called **step-up authentication**: a fresh check, and maybe a stronger factor, just before one action. Then the log's "new device" line would sit beside one saying whether Lamnatu's own phone approved it.

A **session** is the time after you sign in when the app trusts you without asking again, and it needs a limit. At AAL2 (see the next section) NIST says a sign-in should last at most 24 hours, and at most an hour without use.

## How much proof is enough: assurance levels

The question is how much proof each kind of user needs, and NIST SP 800-63-4 answers it with three kinds of level:

- Identity assurance level (IAL): how carefully you checked, before creating the account, that it belongs to a real, particular person (identity proofing).
- Authenticator assurance level (AAL): how strongly each login proves the person controls their authenticators.
- Federation assurance level (FAL): how far you can trust a login passed from one system to another, as with "Sign in with" buttons. Dawuni's app has none.

The authenticator levels, from 800-63B: AAL1 allows one factor. AAL2 needs two distinct factors, and the service must offer a phishing-resistant option and should encourage it, though users can still pick another. AAL3 needs a phishing-resistant authenticator with a private key that can't be copied out of it, such as a hardware security key. (A private key is a secret number kept on the device that signs each login; the site checks it with a matching public key.)

The identity levels, from 800-63A: IAL1 checks that the claimed person really exists, IAL2 asks for more evidence checked more strictly, and IAL3 adds a trained proofing agent dealing with the applicant directly. In the lecture the lowest identity level needed no real-world ID proof (108:36). In the 2025 revision that's "no identity proofing", below IAL1, and IAL1 does check something.

The base volume, 800-63, sets out how to choose:

1. Describe the service and who uses it, in groups.
2. Rate, for each group, how bad it would be if the wrong person acted as one of them: low, moderate or high.
3. Start from the matching levels: low gives IAL1 and AAL1, moderate gives IAL2 and AAL2, high gives IAL3 and AAL3.
4. Adjust where you have a reason (tailoring), add other controls if a level is hard to meet, and write it down in a Digital Identity Acceptance Statement.
5. Keep checking how it works in practice, and improve it.

Here's that work for the driving school, with Dawuni's own ratings:

| Users | Worst case if someone else acts as them | Impact | Starting AAL | Dawuni's choice |
|---|---|---|---|---|
| Learners | Someone books or cancels their lessons | Low | AAL1 | Password, with an app code offered. No formal proofing; his own lighter check is seeing a national ID at enrolment |
| Instructors | False road-test results send unready drivers to the licence test | Moderate | AAL2 | A passkey on their own phone; step-up when a new phone is added |
| Dawuni (owner) | Someone adds instructors, changes any result or exports every learner | Moderate, tailored up | AAL3 for this one account | A hardware security key, plus a spare locked away |

## Back in Karaga

The log can't settle who to believe, and one line is no reason to blame Lamnatu. What Dawuni can say is that the account was used from an unknown phone, and the "second step" was a number anyone beside her could read. He resets the result, retests the learner and changes the app:

- Instructors sign in with a passkey on their own phone, so watching gives nobody anything to reuse.
- Adding a new phone to an instructor account needs approval from a phone already on it.
- The log records the authenticator used and the step-up, and instructors can read it but not edit it.

The next line would name her passkey and the step-up. That still doesn't prove nobody forced her hand, but it means far more than a password and a second secret.

## In the course

In Lecture 7 the lecturer laid out identification, authentication, authorisation and accountability as a chain (74:48 to 78:47), stressing that a user can log in and still be denied an action (78:59) and that usernames can be public (79:52 to 81:26). He gave the three factors, counting a one-time code as something you have (81:35 to 84:09). A long discussion settled that location is an access control attribute, not a factor (87:06 to 93:45). Password then PIN isn't MFA, he said, because both are knowledge (95:32 to 97:05).

He covered MFA (103:15 to 106:58), NIST's identity and authenticator assurance levels (107:53 to 109:57), how MFA still fails (110:06 to 111:56), and later biometric trade-offs (164:54 to 165:37) and SIM swaps (166:02 to 167:13).

ProSit 2's first trigger, at a fictional Ghanaian label and logistics company, asked how strongly different users should be checked: its help desk used one identity check for every account's reset, and management's fix was one login with MFA for everyone. In the presentations, groups sorted staff into tiers, with stronger sign-in for riskier accounts (part 1, 06:35 to 06:46), and the follow-up question was how you decide which tier someone needs (part 2, 58:10 to 58:16); one answer tied the tiers to the identity assurance levels (82:57 to 83:11).

## Revision

**Key points**

- Every request answers four questions: who do you claim to be, can you prove it, what may you do, what did you do. A log is only as believable as the login behind it.
- The three factors are something you know, have and are. MFA needs two different, independent factors; two secrets are still one factor. Location isn't a factor; it's a condition for authorisation.
- Typed codes can be phished, SMS codes are restricted, approve-only push is no longer acceptable, and passkeys and security keys are phishing-resistant.
- NIST SP 800-63-4 picks levels by impact: describe user groups, rate the harm, start from IAL and AAL 1, 2 or 3, tailor with reasons, write it down and keep checking.

**Definitions**

- **Identification**: claiming an identity, such as typing a username.
- **Authentication**: proving the claim with one or more authenticators.
- **Authorisation**: deciding whether a signed-in identity may do a particular action.
- **Accountability**: tracing each action back to the identity that did it.
- **Factor**: a kind of authenticator: something you know, have or are.
- **Multi-factor authentication (MFA)**: proving an identity with at least two different factors.
- **Phishing resistance**: a login that keeps secrets from a fake site without the user spotting it.
- **Step-up authentication**: asking for fresh or stronger proof just before a high-risk action.
- **IAL, AAL and FAL**: NIST's levels for identity proofing, logins and logins passed between systems.

**Practice questions**

1. Name the factor, or say "not a factor", for each: (a) a code from an authenticator app; (b) the answer to "what was your first school?"; (c) being connected to the office Wi-Fi; (d) a face scan that opens a key stored on a phone.

    ??? note "Answer"
        (a) Something you have: the code proves you hold the phone. (b) Something you know, and weak, since such answers are often easy to find out. (c) Not a factor; it's a condition an access rule can check. (d) Something you are, used with the phone (something you have), which is how NIST allows biometrics.

2. A groundnut farmers' group in Tatale lets members check what they're owed in an app. Sign-in is a password, then a code sent to the member's email. Most members set up their email with the same password they use for the app. The secretary says it's two-factor. Is she right, and what would you change?

    ??? note "Answer"
        Not for those members. Anyone who learns the app password can open the email with it and read the code, so one factor gives you the other and the login is really one factor. Use something that doesn't depend on that password, such as an authenticator app or a passkey on the member's phone.

3. The same group's app has three kinds of user: members who check what they're owed, two clerks who record the groundnuts delivered and the money owed, and the secretary, who can add clerks and export every member's records. Rate each group's impact and give a starting AAL, and say where you'd tailor.

    ??? note "Answer"
        A reasonable answer: members low, AAL1 with MFA offered; clerks moderate, since false records cost members money, so AAL2; the secretary tailored up to AAL3 with a hardware key and a spare, because one account can change and export everything. Other ratings are fine if the reasons hold and are written down.

## Further reading

- [NIST SP 800-63-4, Digital Identity Guidelines](https://pages.nist.gov/800-63-4/sp800-63.html), section 3 on choosing levels
- [NIST SP 800-63B-4, Authentication and Authenticator Management](https://pages.nist.gov/800-63-4/sp800-63b.html), the AAL rules and each authenticator type
- [NIST SP 800-63A-4, Identity Proofing and Enrollment](https://pages.nist.gov/800-63-4/sp800-63a.html), what each IAL asks for
- [OWASP Multifactor Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html), from a developer's side
- [CISA, Implementing phishing-resistant MFA](https://www.cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf), a short fact sheet
