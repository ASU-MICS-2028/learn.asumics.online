---
title: "Security design principles: thirteen rules for building safer systems"
course: cyber-security-essentials
topic: security-foundations
order: 2
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 2.md (46:25 the 13 principles; 48:30 to 48:51 Stallings section 1.4 and the reading exercise; 65:15 to 92:50 the class discussion)
  - School/Cyber Security Essentials/lectures/L02 Security Design deck (slides 3 to 7, the list and the pairs exercise; checking only, no examples reused)
  - School/Cyber Security Essentials/lectures/Software Security (Distilled) deck (slide 20, Saltzer and Schroeder; self-study)
  - Saltzer and Schroeder 1975, The Protection of Information in Computer Systems, Proceedings of the IEEE 63(9), section I.A.3 (web.mit.edu/Saltzer/www/publications/protection/Basic.html)
  - Stallings and Brown, Computer Security - Principles and Practice, section 1.4 (cited by name only)
---

# Security design principles: thirteen rules for building safer systems

## What you'll learn

The thirteen design principles in Stallings and Brown's list, where the first eight came from, and what each one means in plain words. You'll see each one fix a real mistake in a small app, and see why some of them pull against each other.

## Before you start

Read [What security protects](01-what-security-protects.md) first for the words asset, threat and control. Least privilege gets one short section here; Cloud Computing's [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) goes much deeper. Layering is defence in depth, which has its own lesson: [Attack surface and defence in depth](03-attack-surface-and-defence-in-depth.md).

## Forty bags of soya, twice

Lariba Kanton writes software in Tumu. Last year she built an app for a farmers' group that runs a grain store on the edge of town and two smaller stores in nearby villages. After harvest, farmers bring in their bags, the storekeeper counts them, and the app prints a receipt with a code. Later the store sells the grain. A buyer pays, shows the receipt code, the storekeeper presses Release, and the app asks the server one question: has this receipt already been collected? If not, the bags go out.

On a Friday morning in March a buyer collected 40 bags of soya on receipt 2291. That afternoon the mobile network dropped. A second man turned up with a photo of the same receipt. The storekeeper pressed Release. The app asked the server "already collected?", got no answer, and showed a green tick. Forty more bags went out the door.

Nobody broke in; every step did what Lariba wrote. So which rules, followed from the start, would have stopped this, and what else in the app was waiting to go wrong the same way?

## Where the thirteen come from

In 1975 Jerome Saltzer and Michael Schroeder of MIT published a long paper, *The Protection of Information in Computer Systems*. In it they listed eight design principles for the parts of a system that protect information. Nobody yet had a method for building a large system without security flaws, they wrote, so these came from experience. They said the principles "serve best as warnings": breaking one is a sign to look harder at that part of the design.

They added two more ideas from physical security that they said fit computers only imperfectly.

Stallings and Brown's textbook *Computer Security: Principles and Practice* (section 1.4) gives a list of thirteen from the US National Centers of Academic Excellence in Information Assurance/Cyber Defense. The first eight are Saltzer and Schroeder's, with the same names. The other five are isolation, encapsulation, modularity, layering and least astonishment. This course used that list, and so does Lariba's version 2 below.

## The eight from Saltzer and Schroeder

### 1. Economy of mechanism

Keep the design as small and simple as you can. A flaw that lets the wrong person in doesn't show up in normal use, because normal users don't try the wrong doors. You find it by reading the code line by line, which only works if there isn't much.

Version 1 used a big off-the-shelf admin plug-in for logins. It had a scripting box (a place to type small programs that run inside the app) and a dozen export formats (ways to download the data as spreadsheets and other files). Lariba understood perhaps a third of it, and the store needed three kinds of user. Version 2 has a short table of three roles and about forty lines of checking code, which a friend read through over one cup of tea.

### 2. Fail-safe defaults

Base access on permission, not exclusion: the answer is no unless something says yes. Saltzer and Schroeder's reason: a mistake in a list of what to allow refuses someone, who soon notices. A mistake in a list of what to refuse lets someone in, and in normal use nobody may notice.

The Friday afternoon was this mistake twice over:

```python
class Timeout(Exception):
    """The server didn't answer in time."""


def receipt_status(answer):
    # Stand-in for asking the server about a receipt.
    if answer == "no answer":
        raise Timeout()
    return answer


def may_release_v1(answer):
    """Version 1: refuse only what is known to be bad."""
    try:
        return receipt_status(answer) != "collected"
    except Timeout:
        return True  # "don't keep the buyer waiting"


def may_release_v2(answer):
    """Version 2: allow only what is known to be good."""
    try:
        return receipt_status(answer) == "valid"
    except Timeout:
        return False


for answer in ["valid", "collected", "cancelled", "unknown", "no answer"]:
    v1 = "release" if may_release_v1(answer) else "hold"
    v2 = "release" if may_release_v2(answer) else "hold"
    print(f"{answer:<10} v1: {v1:<8} v2: {v2}")

# valid      v1: release  v2: release
# collected  v1: hold     v2: hold
# cancelled  v1: release  v2: hold
# unknown    v1: release  v2: hold
# no answer  v1: release  v2: hold
```

Version 1 refuses only the one answer Lariba thought of. A cancelled receipt, a code the server has never seen and no answer at all get the grain. On a bad network day version 2 makes the buyer wait an hour. Version 1 cost 40 bags.

### 3. Complete mediation

Every access to every object must be checked for authority. In plainer words: every request to use anything, a record or a button, is checked against what that person may do. The check runs on every request, on the server, where the person can't skip it.

Version 1 checked each user's role once, at login, then trusted that answer for the whole session (the time between logging in and logging out), which could last twelve hours. Saltzer and Schroeder warn about exactly this: a remembered check must be updated when someone's rights change. If the manager disabled a storekeeper at 9:00, he could still release bags until evening.

In version 2 the server checks the account's rights again at the moment of each release.

### 4. Open design

The design should not be secret. Security should rest on small secrets that are easy to guard and change, such as keys, passwords and codes, not on attackers not knowing how the system works. Auguste Kerckhoffs said much the same about military ciphers in 1883.

Version 1 made receipt codes with a "secret" formula: the receipt number backwards, plus a fixed number Lariba chose. Anyone who saw a few receipts side by side could work it out and make a code for grain that wasn't theirs. In version 2 each receipt gets eight random characters, stored and checked on the server, so knowing how codes are made doesn't help anyone guess one.

### 5. Separation of privilege

Where you can, make an important action need two separate conditions, so no single mistake, lie or stolen password is enough.

In version 2, releasing more than 10 bags needs the storekeeper to enter the buyer's code and the manager to approve from her own phone.

### 6. Least privilege

Every user and every program should work with the fewest rights that get the job done.

In version 2 a storekeeper can release grain only from the store he is assigned to, so a stolen login at one village store can't empty the main one. The service that texts farmers when their grain sells can send messages and nothing else. And version 1's one shared staff login is gone: each person has their own.

### 7. Least common mechanism

Share as little machinery between users as you can. Anything several users share and all depend on is a possible path from one user's data to another's, and one flaw in it hurts everyone.

All three stores shared one folder of weighbridge slip photos (the printed weight of each load), so any storekeeper could delete any store's slips. In version 2 each store has its own folder.

### 8. Psychological acceptability

Make the safe way the easy way, or people will go around it. Saltzer and Schroeder add that controls should match how people already think about what they protect.

Lariba's first idea for the two-person release was for the manager to type her password into the storekeeper's phone. She is often away at the district office, so the staff would soon have known it. The version 2 approval is a message on the manager's own phone, worded the way she thinks about a sale: "Release 40 bags of soya?" She taps Approve or Refuse.

## The other five

### 9. Isolation

Keep things apart so damage in one place stays there, and keep the security machinery where nobody can tamper with it.

Buyers wanted a page showing today's grain prices. In version 2 it runs on a small separate server that holds a copy of the price list and nothing else. The log of releases is written somewhere the app can add lines but can't change or delete them. That gives the store a little of what Saltzer and Schroeder called compromise recording: if you can't stop every loss, at least make sure you'll know it happened.

### 10. Encapsulation

Encapsulation is isolation borrowed from object-oriented programming, a way of writing code where data is packed together with the only functions allowed to change it. The protected data sits inside, and it can only change through a few known entry points.

In version 1, five screens wrote straight to the stock table, and a "fix count" screen could set any number. In version 2 stock changes only through two functions, one for a deposit and one for a release. Each updates the receipt and the stock together and writes the log line.

### 11. Modularity

Build security as separate parts, so a flaw is found and fixed in one place.

In version 1 the payment, stock and SMS code were tangled together in one long file. When Lariba changed the wording of the farmers' texts, she renamed a value the stock code also used, and deposits stopped saving for a morning. In version 2 each has its own module, and the release check is one module that every request goes through.

### 12. Layering

Put several different defences in a row, so someone who gets past one meets the next. This is defence in depth, covered properly in [the next lesson](03-attack-surface-and-defence-in-depth.md).

The store's layers are different kinds of check on purpose: the server's rules, the manager's approval for big releases, and a spot count each week by a member of the farmers' group who doesn't work at any store. She picks ten receipts at random and checks the real bags against them. A software bug can't fool a count of real bags.

### 13. Least astonishment

A program should behave in the way least likely to surprise the people using it, because people act on what the screen tells them.

In version 1's offline mode, Release saved the request on the phone to send later, and showed the same green tick as a finished release. Staff read it as "done" and handed over the bags. In version 2 a queued release shows an amber box: "Not released yet: waiting for the server. Don't hand over." The green tick appears only when the server says yes.

## One release in version 2

```mermaid
flowchart TD
    R[Storekeeper enters a receipt code] --> M{"Server: does this account<br/>still have the right to release,<br/>from this store?<br/>(complete mediation, least privilege)"}
    M -- no --> X[Refused and logged]
    M -- yes --> P{"Server says the receipt is 'valid'?<br/>Anything else is no<br/>(fail-safe defaults)"}
    P -- no --> X
    P -- yes --> B{More than 10 bags?}
    B -- no --> F["Record the release<br/>(the only way to change stock)"]
    B -- yes --> A{"Manager approves on her phone<br/>(separation of privilege)"}
    A -- no --> X
    A -- yes --> F
    F --> L["Add a line to a log the app<br/>can't edit (isolation)"]
```

The principles also pull against each other. Complete mediation and separation of privilege add steps, and every step pushes against psychological acceptability. Lariba put the heavy checks only where the harm is big (releases over 10 bags) and made the approval one tap.

## In the course

We met these in Lecture 2. The lecture named all thirteen (46:25 to 48:11) and pointed us to section 1.4 of Stallings and Brown (48:30). Then came a reading exercise (from 48:51): in pairs, read the section, pick two principles and find an example of each in a system we knew. From 65:15 the pairs shared examples. Most time went on economy of mechanism, fail-safe defaults (which one student tied to least privilege), complete mediation and how it can clash with psychological acceptability (around 73:14), open design (74:20 to 82:00), least privilege (83:43 to 85:05) and layering as defence in depth (85:45 to 90:52). Complete mediation and psychological acceptability came back briefly at 85:15 to 85:44. Separation of privilege was named at 82:29, but the talk moved straight to least common mechanism. Isolation, encapsulation and modularity got a quick run-through (90:52 to 92:37) and least astonishment one line (92:50) as time ran out.

The first problem-based scenario, a Monday-morning incident at a fictional logistics company, was due out after the break in the same class. It didn't ask for the principles by name, though its reading list included chapter 1 of Stallings and Brown, where the principles are. The self-study software security deck came back to Saltzer and Schroeder's principles on slide 20.

## Revision

**Key points**

- Saltzer and Schroeder (1975) gave eight design principles. Stallings and Brown's list of thirteen adds five more.
- Fail-safe defaults: allow only what's known to be good. Refusing only what's known to be bad lets surprises through, including "no answer".
- Complete mediation: check every request on the server when it happens, and don't trust a remembered answer after someone's rights change.
- The principles pull against each other. Put heavy checks where the harm is greatest, and make the safe path easy.

**Definitions**

- **Economy of mechanism**: keep the protection small enough to check line by line.
- **Fail-safe defaults**: no access unless the design says when access is allowed.
- **Complete mediation**: every request to use anything is checked against what that person may do.
- **Open design**: the design isn't secret; protection rests on keys, passwords or codes.
- **Separation of privilege**: an important action needs two separate conditions, often two people.
- **Least privilege**: each user and program has only the rights its job needs.
- **Least common mechanism**: share as little machinery between users as possible.
- **Psychological acceptability**: security is easy to use and matches how people think.
- **Isolation**: parts are kept apart so damage stays in one place.
- **Encapsulation**: protected data changes only through a few known entry points.
- **Modularity**: security is built as separate parts, each fixed in one place.
- **Layering**: several different defences in a row (defence in depth).
- **Least astonishment**: the system behaves the way its users expect.

**Practice questions**

1. A tailoring shop's order app lets front-desk staff cancel orders. To stop abuse, the developer wrote: "refuse cancellation if the user's role is `customer`". Later the shop adds a role, `apprentice`, for the young tailors learning the trade. Which principle does the rule break, and what goes wrong?

    ??? note "Answer"
        Fail-safe defaults. The rule lists who to refuse instead of who to allow, so any role nobody thought of (here `apprentice`) can cancel orders. Write it the other way: allow cancellation only for roles on an explicit list, such as `front-desk`, and refuse everything else.

2. A car spare-parts shop's accounts app lets any one cashier add a new supplier and also pay that supplier, with no limit. Which principle is missing, and what could go wrong? How would you fix it?

    ??? note "Answer"
        Separation of privilege. One cashier could add a made-up supplier with their own mobile money number and pay it, and no second person would ever see it. Split the two steps so the person who adds a supplier can't also pay it, or have the owner approve every new supplier and any payment above a set amount.

3. An equipment-hire company's app asks "Are you sure?" before every action, even opening a booking. After a few weeks staff tap Yes without reading. One morning a clerk taps through "Delete all bookings for May?". Which principle was ignored, and how would you fix it?

    ??? note "Answer"
        Psychological acceptability (and least astonishment too: nobody expected that tap to wipe a month). Prompts on everything train people to ignore them. Ask only before rare, harmful actions, say plainly what will happen ("This deletes 63 bookings"), and give everyday actions an undo instead of a prompt.

## Further reading

- [The Protection of Information in Computer Systems](https://web.mit.edu/Saltzer/www/publications/protection/), Saltzer and Schroeder's 1975 paper, free on Saltzer's MIT page. The eight principles are in section I.A.3, "Design Principles", and take about ten minutes to read.
- [NIST SP 800-160 Volume 1 Revision 1](https://csrc.nist.gov/pubs/sp/800/160/v1/r1/final), NIST's free guide to engineering trustworthy systems, with an appendix of principles for trustworthy secure design.
- [Secure Product Design Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Product_Design_Cheat_Sheet.html), OWASP's short page on least privilege, defence in depth, zero trust and secure defaults.
