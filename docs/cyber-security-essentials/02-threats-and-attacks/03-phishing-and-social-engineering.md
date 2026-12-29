---
title: "Phishing and social engineering: reading a message for evidence"
course: cyber-security-essentials
topic: threats-and-attacks
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 4.md (39:25 to 51:45; fake login site 42:09, spear phishing 43:56, the list at 44:14, phishing vs spam 44:50, watering hole 47:32, advance-fee fraud and whaling 48:50 to 49:41, vishing, smishing and pretexting 49:48; 39:44 the morning's activity)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 1.md (week 1 warm-up; social engineering in the groups' breach cases at 158:28 and 166:48)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (12:49 MFA can itself be socially engineered; 15:45 the same group's preventive, detective, corrective and response controls)
  - School/Cyber Security Essentials/prosits/1/Week2 - Workshop.pdf (task shape only; none of its ten messages or checklist wording used)
  - School/Cyber Security Essentials/prosits/1/Week2-Prosit1.pdf (the problem only)
  - attack.mitre.org/techniques/T1621 (Multi-Factor Authentication Request Generation, mitigations M1032, M1036, M1017)
  - attack.mitre.org/techniques/T1566 (Phishing)
  - cheatsheetseries.owasp.org Multifactor Authentication Cheat Sheet (MFA fatigue; number matching)
  - ncsc.gov.uk/guidance/phishing (multi-layered defence)
  - cisa.gov/secure-our-world/recognize-and-report-phishing
---

# Phishing and social engineering: reading a message for evidence

## What you'll learn

How to read an email, text or phone call for evidence instead of going on a feeling, the main kinds of social engineering, how attackers wear people down with MFA prompts, and which controls stop these attacks or catch them early.

## Before you start

[What security protects](../01-security-foundations/01-what-security-protects.md) explains authenticity (being sure a message comes from who it says), which this lesson is mostly about. [Who attacks and why](01-who-attacks-and-why.md) covers the people behind these messages, and [malware](02-malware.md) covers what a bad attachment does once opened. Cloud Computing's [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) explains MFA.

## Four messages before lunch

Dramani Jinapor runs the orders desk of an event hire business in Sawla. It rents out canopies, chairs and sound systems for weddings and Easter programmes, booked through an online system called HireDesk. It's the Thursday before Easter, his busiest week, and by 11 in the morning four things have landed on his desk and phone:

1. An email from a customer about an Easter Monday wedding.
2. An email saying someone has shared a document with him on HireDesk.
3. Two texts about mobile money sent to him by mistake.
4. A call from "support" about the sign-in prompts that woke him the night before.

Some are real and some are attacks. Dramani has no security team. How does he decide which to trust, using only what's in front of him?

## What social engineering is

**Social engineering** means tricking a person into giving away information, or into doing something that weakens security, by working on their trust instead of breaking the technology.

**Phishing** is the most common form: a message that pretends to come from someone you trust, so that you click a link, open a file, hand over a password or send money. Spam is different: unwanted bulk mail, often just advertising. Phishing wants something specific and lies about who is asking.

Its variants are named mostly by channel or target:

- Spear phishing is aimed at one person or a small group, using details about them to look believable.
- Smishing is phishing by SMS (text message).
- Vishing is phishing by voice, usually a phone call.
- Pretexting is building a made-up story (the pretext) that gives the attacker a reason to ask: "I'm from IT and we're fixing your account".

You'll also meet whaling (spear phishing aimed at the boss), advance-fee fraud (a big payout if you first pay a small fee) and the watering hole attack, which skips the message: the attacker breaks into a website a particular group visits often and waits.

## Four things to read in any message

A good phishing message is built to feel normal, so a gut reaction won't catch it. Read four things instead, and note what you find in each.

| Read the | Ask yourself |
|---|---|
| Sender | Who really sent this? A display name is text anyone can type; what counts is the domain at the end of the address, or the actual phone number. |
| Link (or attachment) | Where would this take me, and was I expecting a file at all? |
| Urgency | Why the hurry? Deadlines, threats, prizes and sad stories are all there to stop you thinking. |
| Request | What am I being asked to do, and does this person normally ask for it this way? |

If anything feels wrong, don't use the phone number or link in the message to check it. Look the number up yourself, or open the app or website the way you normally do. A real message survives a two-minute check.

Spelling mistakes are now a weak sign: AI tools write clean English. A misspelled address or link still matters.

## Message 1: the wedding order

> From: the bride's aunt (her personal address, the one Dramani has used for this booking since January)<br>
> Subject: Re: Easter Monday wedding, 250 chairs<br>
> Good morning Mr Jinapor, the venue has changed to the family house near the market, same date. Can your boys deliver the chairs and two canopies by 7 a.m.? We will pay the balance on the day as agreed.

Same sender and thread as the rest of the booking, no link or attachment, and an ordinary customer request. Verdict: trustworthy.

(Every made-up domain in this lesson ends in `.example`, a name reserved for examples that can never belong to a real company.)

## Message 2: "a document has been shared with you"

> From: HireDesk (address on hiredesk.example.doc-share.example)<br>
> Subject: Dramani, a customer shared "Easter payment receipt.pdf"<br>
> Hi Dramani, a customer has shared a payment receipt with you about an Easter booking. Sign in with your HireDesk account to view it.<br>
> [View document]

The business's HireDesk account really lives at `hiredesk.example`.

The sender: the display name says HireDesk, but the domain is `hiredesk.example.doc-share.example`. Read a domain from the right. The part that matters is the end, `doc-share.example`: somebody else's domain with HireDesk's name stuck on the front as decoration.

The link: hovering over the button (or pressing and holding on a phone) shows the same `doc-share.example` address. It opens a copy of HireDesk's sign-in page that keeps whatever he types.

The urgency: none in the words, but in Easter week a payment receipt is exactly what he's waiting for.

The request: sign in through an emailed link to see a document.

This is spear phishing. It uses his name and his line of work, and his name is printed as the contact on the business's public HireDesk booking page. Verdict: suspicious. He opens HireDesk from his own bookmark and finds no shared document.

### The trap of "the name is in there somewhere"

Programs get this wrong too. Here's the wrong check and the right one in Python:

```python
from urllib.parse import urlsplit

links = [
    "https://hiredesk.example/login",
    "https://hiredesk.example.doc-share.example/view",
    "https://help.hiredesk.example/reset",
    "https://xhiredesk.example/login",
]

for link in links:
    host = urlsplit(link).hostname
    naive = "hiredesk.example" in host
    real = host == "hiredesk.example" or host.endswith(".hiredesk.example")
    print(f"{host:35} naive={naive!s:5} real={real}")

# hiredesk.example                    naive=True  real=True
# hiredesk.example.doc-share.example  naive=True  real=False
# help.hiredesk.example               naive=True  real=True
# xhiredesk.example                   naive=True  real=False
```

The naive check asks "does the name appear anywhere?" and passes both fakes. The real check accepts the domain itself or a subdomain like `help.`, and the leading dot in `".hiredesk.example"` is what stops `xhiredesk.example`, a different domain someone else can register.

## Message 3: money "sent by mistake"

Two texts arrive a minute apart:

> MobileMoney: You have received GHS 380.00. Ref: hospital bill. Your new balance is GHS 1,412.50.

> (from a number starting 055) Good morning sir, please I sent my mother's hospital bill to your number by mistake. Kindly send back the 380 cedis, she is at the hospital waiting. God bless you.

This is smishing, a trick many Ghanaians have seen. The sender: the first text claims to be a mobile money alert, but the names texts come from can be faked, and the second is an ordinary number. The link: none; the attack is all in the request. The urgency: a sick mother waiting. The request: send 380 cedis.

The check needs no one's help. Dramani dials his mobile money menu himself and reads his real balance: no 380 cedis arrived. The first text was fake, there to make the second believable. If money ever really does arrive by mistake, ask your network to reverse it. Verdict: suspicious.

## Message 4: the late-night prompts and the helpful caller

At about 10:45 the night before, Dramani's phone buzzed with a HireDesk prompt: "Approve sign-in?" He tapped Deny. Then another came, and another: eleven in twenty minutes, until he turned the phone face down.

At 10:40 the next morning the phone rings.

> "Good morning, this is HireDesk support. We're moving accounts to a new server before Easter, and yours got stuck halfway. That's why you got those prompts last night. When I send the next one, just tap Approve and it'll finish the move. Otherwise your Easter bookings could be lost."

The sender: a voice, nothing more, and caller ID can be faked. The link: none, but the Approve button does the same job. The urgency: bookings lost at Easter. The request: approve a sign-in he didn't start, the one thing a prompt should never get. This is vishing, with a pretext (the server move), on top of MFA push fatigue.

## MFA push fatigue

Many systems do MFA (multi-factor authentication) with a push: after the password, you tap Approve on your phone. A prompt that only says "Approve?" can't tell you whether you started this sign-in or someone else did.

**MFA push fatigue** (also called MFA bombing) uses that weakness. An attacker who has the password signs in again and again, hoping the owner taps Approve to make it stop, by accident, or because a "support" caller says to. MITRE ATT&CK, a public catalogue of attacker techniques, lists it as technique T1621 and names groups such as LAPSUS$ and Scattered Spider that have used it.

The prompts were the evidence. A prompt Dramani didn't start almost certainly means someone has his HireDesk password, perhaps from a page like message 2, or a reused password from a breached site.

```mermaid
sequenceDiagram
    participant A as Attacker (has the password)
    participant S as HireDesk sign-in
    participant P as Dramani's phone
    A->>S: Sign in with Dramani's password
    S->>P: Approve sign-in?
    P-->>S: Deny
    A->>S: Again, and again (11 times)
    S->>P: Approve? Approve? Approve?
    Note over A,P: Next morning: "HireDesk support" calls
    A->>P: "Just tap Approve to finish the move"
    Note over P,S: If he taps Approve
    P-->>S: Approve
    S-->>A: Signed in as Dramani
```

Dramani should hang up, deny every prompt, change his HireDesk password, sign out every other session (a password change doesn't always end one that's already open) and report it through HireDesk's real website.

The system can help too. ATT&CK's mitigations include making the user type a code shown on the sign-in screen into the phone, so nobody can approve a sign-in they can't see; OWASP calls one version of this number matching (the screen shows 47, you type 47). They also include a cap on how many prompts can be sent in a short time, and blocking sign-ins from unusual places or unknown devices.

Better still are phishing-resistant methods such as passkeys, covered later in this course. A passkey only works on the real site, so a fake page gets nothing and there's no prompt to bomb.

## Stopping it and spotting it

A **preventive control** makes an attack less likely to succeed. A **detective control** notices one that's happening or has happened, so you can limit the harm. Responsive (or corrective) controls clean up afterwards: the password reset, the signed-out sessions. Here's Dramani's morning:

| Message | Preventive | Detective |
|---|---|---|
| Fake HireDesk email | Link checking that tests a URL before it opens; flagging mail from newly registered or lookalike domains; a password manager, which won't fill a password into the wrong domain; passkeys | A "report phishing" button; alerts for sign-ins from a new device or place |
| Fake mobile money texts | A written office rule: never send money back without checking the balance through the menu | The network's transaction history |
| Push prompts and the call | Number matching; a prompt limit; a rule that support never asks you to approve a prompt | Alerts on many denied prompts; a log of who signed in from where |

SPF, DKIM and DMARC (standards that let a domain prove which mail really came from it) stop a different attack: mail forged as if from `hiredesk.example` itself. They don't stop a lookalike domain, which can pass all three for its own name.

Most of these don't depend on Dramani being clever, because the attacker only has to win once. So training helps but isn't enough: people will click sometimes, and the system has to limit what one click can do (the UK's National Cyber Security Centre's phishing guidance makes this case). [Attack surface and defence in depth](../01-security-foundations/03-attack-surface-and-defence-in-depth.md) covers the idea in general.

## In the course

In the week 1 warm-up, groups researched recent real breaches, and social engineering came up in more than one, once through a company's IT services partner (Lecture 1, around 158:28 and 166:48).

The week 2 phishing workshop was a one-hour session. We classified ten messages as trustworthy or suspicious with specific evidence for each, using a checklist much like the four things above. Then we took two suspicious ones further, from the asset at risk and the weakness used to preventive and detective controls. This lesson's messages are all new.

Lecture 4 came later that day and treated social engineering as one of the textbook's threat categories (39:25 to 51:45). It covered the fake login page (42:09), spear phishing (43:56), the other variants from 44:14, how phishing differs from spam (44:50), the watering hole (47:32), advance-fee fraud and whaling (48:50 to 49:41), and pretexting, vishing and smishing (49:48). Push fatigue wasn't lectured; that section comes from MITRE ATT&CK and OWASP.

ProSit 1 was about a fictional Ghanaian label and logistics company whose Monday starts with a staff member typing his password into a fake login page, then slow laptops, unreadable files and a flood of failed logins. In the presentations, one group pointed out that MFA itself could be socially engineered (12:49), and the same group then sorted its controls into preventive, detective, corrective and response (15:45).

## Revision

**Key points**

- Social engineering attacks the person, not the technology. Phishing pretends to be someone you trust to get a click, a password or money.
- Read four things: the sender (the real domain, read from the right, or the number), the link, the urgency and the request. Then check through a channel you already trust.
- Spear phishing uses details about you; smishing comes by text, vishing by phone; pretexting is the made-up story behind the request.
- An MFA prompt you didn't start almost certainly means someone has your password. Deny it, change the password, sign out other sessions and report it.
- Preventive controls make attacks fail; detective controls catch them. Training helps, but the system must limit what one mistake can do.

**Definitions**

- **Social engineering**: tricking a person into giving information or doing something that weakens security.
- **Phishing**: a message that pretends to come from someone trusted, to get you to click, reveal information or pay.
- **Spear phishing**: phishing aimed at one person or a small group, using details about them.
- **Smishing** and **vishing**: phishing by SMS and by voice call.
- **Pretexting**: inventing a believable story to justify a request.
- **MFA push fatigue**: flooding someone with sign-in prompts until they approve one.
- **Number matching**: an MFA design where you type a number shown on the sign-in screen into your phone.
- **Preventive** and **detective controls**: measures that stop an attack succeeding, or notice it during or after.

**Practice questions**

1. Dramani gets an email whose display name is the business owner's, sent from an address on `quickmail.example`, saying: "I'm in a meeting in Tamale and can't talk. Buy four GHS 200 phone credit vouchers and text me the codes, I'll explain later." The owner always writes from the business's own domain. Read the four things and give a verdict.

    ??? note "Answer"
        Sender: the display name says the owner, but the domain isn't the business's. Link: none. Urgency: "in a meeting, can't talk, I'll explain later" cuts off any check. Request: voucher codes, which are as good as cash and can't be taken back. Verdict: suspicious, an impersonation of the boss. Call the owner on the saved number; "can't talk" is exactly why you call.

2. A bank's security team adds a rule that says "if one account denies more than five sign-in prompts in ten minutes, alert the security team". Is that preventive or detective? Name one preventive control that would make the same attack fail.

    ??? note "Answer"
        Detective: it doesn't stop the prompts, it notices the pattern so someone can act. Preventive options: number matching, a cap on prompts, or passkeys, which a stolen password can't get past.

3. Which of these is the strongest evidence that a message is phishing: a spelling mistake, a link, a request to sign in, or a sender domain that doesn't match the organisation? Explain why the others are weaker.

    ??? note "Answer"
        The mismatched domain, because it shows the message didn't come from who it says. Spelling mistakes appear in real emails and are missing from many phishing ones. Real emails contain links all the time. A sign-in request can be genuine if you reach the page through your own bookmark.

## Further reading

- [Phishing attacks: defending your organisation](https://www.ncsc.gov.uk/guidance/phishing), the UK NCSC's guide to layered defences, and why training alone falls short
- [Know how to spot phishing](https://www.cisa.gov/secure-our-world/recognize-and-report-phishing), CISA's short guide to the signs
- [MITRE ATT&CK T1566: Phishing](https://attack.mitre.org/techniques/T1566/), how attackers use phishing, with real examples
- [MITRE ATT&CK T1621: Multi-Factor Authentication Request Generation](https://attack.mitre.org/techniques/T1621/), push fatigue, with mitigations and detection
- [OWASP Multifactor Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html), the strengths and weaknesses of each kind of second factor, including push fatigue
- [Cyber Security Authority, Ghana](https://csa.gov.gh/), Ghana's national cyber security agency, with awareness material and a page for reporting incidents
