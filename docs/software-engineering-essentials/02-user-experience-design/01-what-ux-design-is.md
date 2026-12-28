---
title: "What UX design is, and why the user comes first"
course: software-engineering-essentials
topic: user-experience-design
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 1.md (66:45 to 69:25)
  - School/lessons/se-taught.md (A1 Lecture 1 row, B rows on UX and heuristics)
  - School/lessons/se-outline.md (row 02-01, ruling 4)
  - School/Software Engineering Essentials course outline (UX weeks, objectives)
  - github.com/ASU-MICS-2028/se-company-a-capstone docs/ux/evaluation/heuristic-review.md (F01)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/requirements/ux-and-requirements.md (US-10, dev branch)
  - Norman, The Design of Everyday Things (revised edition, 2013), cited only
  - ISO 9241-210:2019 and ISO 9241-11:2018, cited only
  - nngroup.com articles on usability, UX and the 10 heuristics
---

# What UX design is, and why the user comes first

## What you'll learn

What people mean by user experience (UX), and how it differs from the user interface (UI) and from usability. How user-centred design works as a loop you go round more than once, four of Don Norman's ideas for reading any design, and Jakob Nielsen's 10 rules of thumb for spotting problems. Last, why a problem found on paper costs so much less than the same problem found after release.

## Before you start

It helps to have read [how software gets built](../01-software-engineering-basics/01-how-software-gets-built.md), because UX design fits inside that life cycle, and [requirements](../01-software-engineering-basics/02-requirements.md), because usability is one of the quality requirements you write down. Neither is essential.

## The app that worked and still failed

Maame Owusu sells plantain at the market in Nkawie, a town north-west of Kumasi. Her rural bank has a new app for daily susu savings (the small daily deposits many traders make). One evening she taps "Deposit GH₵ 20". The screen goes grey and nothing seems to happen. After about eight seconds she taps again. Two deposits go through, and GH₵ 40 leaves her mobile money wallet instead of 20.

The developers found no bug. The server was slow, then did exactly what it was asked, twice. Every functional requirement passed its test.

Maame would still tell you the app is broken, and she'd have a point. So whose job was it to stop this from happening? This lesson is about that job.

## UX, UI and usability

These three words get mixed up all the time.

The **user interface (UI)** is the part she can see and touch: screens, buttons, words, colours and, on a basic phone, the USSD menu (the menus you reach by dialling a short code like *123#).

**Usability** is how easily particular people can reach a particular goal with the product, in a particular setting. The international standard on usability (ISO 9241-11) breaks it into three things you can check: whether people manage to do the task at all, how much time and effort it takes them, and how they feel about it. So "can a trader with a cheap Android phone, at the end of a market day, save GH₵ 20 once and know it worked?" is a usability question, and you can start answering it by watching a few traders try.

**User experience (UX)** is bigger. The standard on human-centred design (ISO 9241-210) describes it as a person's perceptions and responses from using a product, or from expecting to use it. That covers what happens around the screens too: whether the bank's text message matches the app, whether the branch can explain a double deposit, and whether Maame trusts the app enough to keep saving with it.

So UI is one part of UX, and usability is one quality of the whole thing that you can measure. A beautiful UI can still have poor usability (lovely screens, no one finds the withdraw button). And good usability can still sit inside a poor experience.

**UX design** is shaping all of this on purpose, starting from the people who will use the product.

## Where UX sits in the life cycle

In the life cycle from the [first lesson](../01-software-engineering-basics/01-how-software-gets-built.md), UX design starts during requirements, when you ask who will use the system, and it carries on through design, testing and after release.

The first step is listing your users properly. For the susu app, the obvious ones are traders. Less obvious ones are the trader's daughter who sets up the app for her, the bank's field agent who collects cash from people with no smartphone, the branch officer who handles complaints, and the auditor who checks the deposit records once a year. Miss one and you'll design something that fails them.

## User-centred design as a loop

**User-centred design** (ISO 9241-210 calls it human-centred design) means you base the design on a clear picture of the users, their tasks and their surroundings, you involve them all the way through, and you keep checking the design with them and changing it. The standard describes four activities, and you go round them as many times as you need:

```mermaid
flowchart LR
    A["Understand who uses it,<br/>for what, and where"] --> B["Write down what<br/>those users need"]
    B --> C["Sketch and build<br/>a design"]
    C --> D["Check the design<br/>with real users"]
    D -->|"problems found"| A
    D -->|"needs met"| E["Ship it"]
```

For the susu app, one trip round might look like this.

1. Understand: spend a morning at Nkawie market. You notice traders use the app between customers, often with one hand.
2. Write down needs: "A trader must be able to tell, within two seconds of tapping Deposit, that her deposit is being processed." "A deposit must never be taken twice from one tap."
3. Design: a paper sketch where the button changes to "Saving GH₵ 20..." and can't be tapped again, followed by a receipt screen.
4. Check: show the sketch to five traders and ask each to save GH₵ 20 while you watch and say nothing.

If three of the five look for the receipt in their SMS inbox instead of the app, you've learnt something, and you go round again. The [Double Diamond lesson](04-double-diamond-and-testing-with-users.md) covers research and testing, and [personas and scenarios](03-personas-and-scenarios.md) covers describing your users.

## Four ideas from Don Norman

Don Norman's book *The Design of Everyday Things* (first published in 1988 as *The Psychology of Everyday Things*, retitled in 1990 and revised in 2013) gave designers words for why things confuse people. Four of his ideas are enough to start reading any design.

### Affordances

An **affordance** is what a thing lets a particular person do with it. A chair affords sitting for an adult and climbing for a toddler. A text box on a screen affords typing. Affordances depend on the person too: a tiny Deposit button affords tapping to a steady hand, but not reliably to someone with a hand tremor.

### Signifiers

A **signifier** is a sign that shows people where and how to act. Norman started using this word from about 2008 (in an essay called "Signifiers, not affordances") because people kept using "affordance" for the sign, and he added it to the 2013 edition. On a screen, signifiers include a button that looks raised, an underlined link or a "Tap to deposit" label. If the Deposit button in Maame's app looked exactly like the plain text around it, the app would still afford depositing, but nothing would signal it.

### Feedback

**Feedback** tells people what happened after they acted, quickly and clearly. This is where Maame's app failed: the grey screen gave no sign her tap had been received, so she tapped again. Good feedback would have been immediate ("Saving GH₵ 20...") and complete ("Saved. Your balance is GH₵ 310").

### Mapping

**Mapping** is the link between a control and what it changes. A good mapping is one people can guess. A volume slider that goes up for louder maps well. Picture a transfer screen with the susu balance on the left, the wallet on the right, and a "Move money" arrow pointing left to right when it actually moves money into susu. People will follow the arrow and move money the wrong way.

Norman has more ideas, such as **constraints**: making the wrong action impossible, like a SIM card that only fits one way round. Greying out the Deposit button after the first tap is a constraint, and it would have saved Maame GH₵ 20.

## Nielsen's 10 heuristics

A **heuristic** is a rule of thumb that tells you where problems often hide. In the early 1990s, Jakob Nielsen (working first with Rolf Molich) put together 10 such rules for interface design. In our own words, with a susu-app example for each:

1. Show what's going on. The app should always tell people what state it's in, soon after anything changes. ("Saving..." after the tap.)
2. Use the words people already use. Say "susu" and "deposit", the way traders talk at the market, instead of "credit transaction".
3. Let people back out. A "Cancel" on the confirm screen means a trader who picked the wrong amount can leave with nothing changed.
4. Be consistent. The same word or icon should mean the same thing everywhere, and follow the habits people bring from other apps. (Green means money in on every screen.)
5. Stop mistakes before they happen. A Deposit button that can't be tapped twice beats any apology message about a double deposit.
6. Let people recognise, not recall. Show options instead of making people remember them. (Show the last three amounts saved, rather than asking her to type one.)
7. Allow shortcuts. Let regular users go faster without confusing new ones. (A "Same as yesterday" button.)
8. Show only what the task needs. An advert on the deposit screen is one more thing a busy trader has to look past.
9. When something fails, say so plainly and say what to do. "Network is slow. Your GH₵ 20 has not left your wallet. Try again." tells Maame she's safe and what her next step is.
10. Offer help. The best design needs little explaining, but where help is needed, put it close to the task. (A "What is susu?" link on the first screen.)

In a **heuristic evaluation**, someone who knows the list goes through each screen, notes every broken rule and rates how bad each problem is. Nielsen Norman Group suggests three to five reviewers, because one misses a lot. It's cheap, but it's opinion, so it doesn't replace watching real users.

## Why put the user first: the cost of fixing late

Think about where the double-deposit problem could have been caught, and what fixing it would have cost.

- On a paper sketch: a pencil note saying "button turns grey and says Saving...". A few minutes.
- In a clickable prototype: one changed screen and a retest with five traders. An afternoon.
- During development: a change to the app and to the server so a repeated tap can't save twice, plus new tests. A few days.
- After release: the same code change, plus an app update that people on small data bundles may not download, refunds for every trader charged twice, angry calls to the branch, and traders who quietly go back to their old susu collector.

Software engineers have said for decades that a problem costs more the later you find it. Barry Boehm's data showed that on large projects, a fix after delivery could cost up to about 100 times more than one made during requirements and design, but nearer 5 times on small ones (Boehm and Basili, 2001). Some tables quoted online, such as the one credited to the "IBM Systems Sciences Institute", can't be traced to a study. There's good reason to expect UX problems to follow the same pattern, because a wrong idea about users gets built into the requirements, then the design, then the code, and each layer has to be undone.

## In the course

In Software Engineering Essentials, UX got a short slot in the first lecture. After going through requirements, the lecture placed UX design in the life cycle (Lecture 1, 66:45 to 69:25) and stressed that you must list everyone who will use a system, and not stop at the obvious users. The rest of this lesson's material was left to set textbook chapters for weeks 2 and 3 (the Double Diamond came up later in prosit feedback; see [lesson 04](04-double-diamond-and-testing-with-users.md)). Usability heuristics are named in the course's aims, but there was no session on them. The [designing for people with different needs](02-inclusive-and-accessible-design.md) lesson picks up the inclusion side, which got much more class time.

The first prosit (a problem-based group exercise), an inclusive ordering system for a campus cafeteria, for students with visual impairment or ADHD, asked each team for Figma (a screen design tool) prototypes and a quick UX evaluation of them. In the final project, both companies recorded UX lessons in their repos.

- Company A built [Twɛn](https://github.com/ASU-MICS-2028/se-company-a-capstone), a virtual queue for hospital outpatient departments that keeps working offline. They ran a heuristic review, done with an AI tool, of their built screens and the USSD menu as the code draws it. One problem rated 3 ("major") on a 0 to 4 scale: on "Check my ticket", pressing 1 cancelled the ticket at once, with no "are you sure?", and 1 is also "Join" on the first screen. Their fix was one extra screen asking the patient to confirm.
- Company B built [Nkenten AutoCare](https://github.com/ASU-MICS-2028/se-company-b-capstone), service reminders and checked mechanics for drivers in Accra. They wrote a user story so the driver is "not stuck": when a mechanic search finds no match, the driver sees "No assessed mechanics here yet" and a button to widen the area, up to 40 km.

## Revision

**Key points**

- The UI is what people see and touch. Usability is how easily specific people reach specific goals with it. UX covers the whole experience, including before and after the screens.
- UX design starts in requirements, with a full list of who will use the system, and runs through the whole life cycle.
- User-centred design is a loop: understand users, write down their needs, design, check with users, and go round again.
- Norman's ideas: affordances (what you can do), signifiers (signs of where to act), feedback (what just happened) and mapping (which control changes what).
- Nielsen's 10 heuristics are rules of thumb for finding problems. A heuristic review is quick but doesn't replace testing with users.
- A problem caught on paper costs minutes. The same problem after release costs code, refunds, support time and trust.

**Definitions**

- **User experience (UX)**: a person's perceptions and responses from using a product, or expecting to use it, from first hearing of it to getting help afterwards.
- **User interface (UI)**: the parts of a product people see, hear and touch to use it.
- **Usability**: how well specific users can reach specific goals with a product in a specific setting: whether they succeed, how much effort it takes, and how they feel about it.
- **User-centred design**: designing from a clear understanding of users, their tasks and surroundings, involving them throughout and checking the design with them again and again.
- **Affordance**: what a thing lets a particular person do with it.
- **Signifier**: a sign that shows where or how to act.
- **Feedback**: information that tells a person what happened after they acted.
- **Mapping**: the link between a control and the thing it changes.
- **Heuristic evaluation**: a review where someone checks a design against a list of rules of thumb and rates each problem they find.

**Practice questions**

1. A ride booking app has gorgeous screens, but in testing 4 of 6 people couldn't find how to cancel a booking. A teammate says "the UX is great, it's only the usability that's weak". What's wrong with that?

    ??? note "Answer"
        The teammate is mixing up UI and UX. The gorgeous screens are the UI. Usability is part of the experience: if most testers can't cancel a booking, that's a UX problem too, because the experience of using the app includes being stuck. The fix is a clear way to back out (Nielsen's heuristic 3) and a visible signifier for cancelling, then a retest.

2. On a water-bill payment page, the "Pay" button stays active while the payment loads, and some customers pay twice. Name the Norman idea and the Nielsen heuristic most involved, and suggest a fix.

    ??? note "Answer"
        Feedback (Norman), because nothing tells people their tap was received, and stopping mistakes before they happen (Nielsen's heuristic 5), because the design lets the same payment go through twice. Fix: change the button to "Paying..." and disable it after the first tap, then show a clear receipt. Also make the server refuse a second payment from the same tap, so the protection doesn't depend on the screen alone.

3. Your team is about to start coding a school fees app. One teammate wants to skip talking to parents "because we can fix things after launch". Give two reasons from this lesson to talk to them first.

    ??? note "Answer"
        First, the later a problem is found, the more it costs: a change on a paper sketch takes minutes, but after launch it needs code changes, an update people may not install, and support time. Second, user-centred design starts with understanding who uses the system. Without talking to parents (and the bursar), the team writes requirements for users it has imagined, and every later layer gets built on that guess.

## Further reading

- [10 usability heuristics for user interface design](https://www.nngroup.com/articles/ten-usability-heuristics/), Nielsen Norman Group's own list with examples
- [Usability 101: introduction to usability](https://www.nngroup.com/articles/usability-101-introduction-to-usability/), a short article on what usability is and how to test it cheaply
- [The definition of user experience](https://www.nngroup.com/articles/definition-user-experience/), Norman and Nielsen's short take on UX versus UI and usability
- [Affordances and design](https://jnd.org/affordances-and-design/), Don Norman's own essay on affordances and signifiers
