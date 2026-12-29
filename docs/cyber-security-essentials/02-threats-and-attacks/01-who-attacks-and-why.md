---
title: "Who attacks and why: threat actors and the twelve threat categories"
course: cyber-security-essentials
topic: threats-and-attacks
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 3 part 2.md (01:08 why Whitman's list; 03:08 to 14:10 the twelve categories in one pass; 12:13 to 12:29 overlaps, file under the main intention)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 4.md (03:32 quality of service; 12:41 espionage; 16:35 to 21:37 script kiddie to grey hat and who writes exploits; 22:34 to 22:53 experiment only in a lab; 24:38 forces of nature; 26:43 human error; 53:27 extortion; 59:15 sabotage; 63:18 software attack vs software failure)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 5.md (00:14 to 22:54 last categories; 18:02 to 21:05 hardware failure vs obsolescence; 24:24 to 25:42 CAPEC; 75:55 to 77:16 actors, motive, means and opportunity)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 1.md (48:28 MITRE ATT&CK named as a reference)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (60:20 to 61:58 one group's hypotheses)
  - School/Cyber Security Essentials/lectures/L03 Threats and Attacks deck (slides 3 to 28)
  - School/Cyber Security Essentials/lectures/L14 Practical Network Security deck (slide 34 kill chain, not presented)
  - cyber.gc.ca/en/guidance/introduction-cyber-threat-environment (six actor types and motives, modified 2022-10-28)
  - attack.mitre.org/tactics/enterprise/ (15 tactics in ATT&CK v20.2) and techniques T1593.001, T1566.002, T1078, T1114.003 (rules survive a password reset), T1657
  - lockheedmartin.com/en-us/capabilities/cyber/cyber-kill-chain.html (seven phases)
  - capec.mitre.org
---

# Who attacks and why: threat actors and the twelve threat categories

## What you'll learn

The main kinds of attacker and what each usually wants, the twelve threat categories this course used to sort anything that can go wrong, and two public maps of how an attack unfolds: the Cyber Kill Chain and MITRE ATT&CK.

## Before you start

Read [What security protects](../01-security-foundations/01-what-security-protects.md) first: this lesson uses its words asset, threat, vulnerability, threat agent and control. Cloud Computing's [Security goals and who is responsible for what](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md) covers the CIA triad and the four threat modelling questions, which we won't repeat.

## Three problems before the festival

Asibi Akanyele runs a batakari workshop in Sandema. Batakari is the woven northern smock, and in the weeks before the Feok festival in December everyone wants a new one. Four weavers make the cloth and she does the cutting and fittings. Customers order by email or on her small website, with measurements and a mobile money deposit. Orders, sizes and phone numbers sit in the workshop's email account and an order sheet on the office laptop.

In the first week of December, three things go wrong.

On Monday an email arrives from a stranger. It lists the names, phone numbers and measurements of a dozen of her customers, and says the whole list will go up on a Facebook group unless she pays. Nothing on her laptop is locked or missing. On Wednesday she finds fourteen orders with every size box blank: since an update on Saturday, the website's order form saves the order but drops the measurements. On Friday eleven festival orders are gone from the order sheet. The sheet's history says they were deleted by the login the weavers share.

Asibi wants to know who did this to her. For one of the three, nobody did. Which is which, and what would any "who" want from a smock workshop in the Builsa district?

## Threats, actors and motives

A **threat** is anything that could exploit a vulnerability and harm an asset. [What security protects](../01-security-foundations/01-what-security-protects.md) called whatever brings a threat about a threat agent: a person, a program, a storm, a worn-out part. A **threat actor** is what that lesson called an adversary: a threat agent acting on purpose. Their **motive** is why they do it.

Monday has an actor. Wednesday has none: it's a bug. Friday might have one, who already had a password. Ask only "who attacked us?" and you'll spend Wednesday hunting a hacker while the form keeps eating measurements.

## Who attacks

The Canadian Centre for Cyber Security sorts threat actors into six kinds, each with the motive that most often drives it.

| Actor | Usual motive | What they might want from Asibi |
|---|---|---|
| Nation-state actors (spies and military units working for a government) | Geopolitical | Almost certainly nothing |
| Cybercriminals | Money | Payment to keep her customer list quiet, or the phone numbers to scam |
| Hacktivists (people who attack to make a political point) | Ideology | Little, unless her business lands in a public dispute |
| Terrorist groups | Ideological violence | Nothing in a smock order book |
| Thrill-seekers | Satisfaction (showing they can) | A rude message on her website's front page |
| Insiders (people already trusted with access) | Discontent | Nothing to break in for: her weavers already have the passwords |

These are tendencies, but a motive usually tells you what they'll go for (a criminal wants what can be sold or held to ransom, a thrill-seeker what others will see) and how hard they'll push. A criminal sending thousands of fake emails tends to move on when one target is harder than the rest. A government team after one target can keep going for months. Asibi is very unlikely to face the second kind.

### Hats and skill

The course also sorted hackers by permission and skill:

- A white hat breaks into systems with the owner's written permission and reports what they find.
- A black hat breaks in without permission, to do harm or make money.
- A grey hat breaks in without permission, then tells the owner instead of using the hole. Good intent doesn't make the break-in legal.
- A script kiddie runs attack tools other people wrote, without understanding them well. Low skill, but there are a lot of them and the tools work.

Getting into someone else's system without permission can be a crime in Ghana, as in most countries, whatever your intent. Test only what you own or have written permission to test.

### Thinking from the attacker's side

One way to find threats is to start from an asset and ask who would want it, why, how, and what openings they'd find. For Asibi's orders:

| Question | Answer |
|---|---|
| Asset | The festival orders: names, phone numbers, measurements, deposits paid |
| Who | A criminal; a rival workshop; a weaver taking orders on the side |
| Motive | Payment for silence; her customers; hiding the side orders. Money, in all three |
| Means | A fake sign-in page for her email; a look at the laptop while it's left unlocked; the shared weavers' login |
| Opportunity | One email password, no second sign-in step, one login for four weavers |

The last row is where the controls go: a second sign-in step on the email, a login for each weaver, and a laptop that locks itself.

## The twelve threat categories

Actors only cover threats with a person behind them. To sort *everything* that can harm a system, the course used the twelve categories from Whitman and Mattord's textbook *Principles of Information Security*. For each one it asked which goal is hurt most: confidentiality (only the right people can read it), integrity (nobody has changed it unnoticed) or availability (it's there when needed).

| # | Category | What it means | At Asibi's | Goal hurt most |
|---|---|---|---|---|
| 1 | Compromises to intellectual property | Using someone's ideas, designs or software without the right to | A rival starts selling smocks in a stripe pattern Asibi worked out herself and has never shown outside the workshop | Confidentiality |
| 2 | Deviations in quality of service | A service you rely on isn't delivered as promised | Her web host is down for a day in festival week | Availability |
| 3 | Espionage or trespass | Getting at information or places you have no right to | A visitor reads the order sheet on the laptop the weavers left unlocked over lunch | Confidentiality |
| 4 | Forces of nature | Weather, fire, flood, dust | Harmattan dust clogs the laptop's fan until it overheats and shuts down | Availability |
| 5 | Human error or failure | Mistakes with no bad intent | A weaver writes a customer's chest size in the sleeve column | Integrity |
| 6 | Information extortion | Taking or locking information and demanding payment | Monday's email | Confidentiality |
| 7 | Sabotage or vandalism | Deliberately damaging a system or a reputation | A rival's friend places fake festival orders to fill her week, then never collects | Availability |
| 8 | Software attacks | Harm done with malicious software (malware) | A fake "parcel tracking" app on her phone quietly reads her text messages | Any |
| 9 | Technical hardware failures or errors | Equipment failing through a defect or wear | The laptop's hard drive dies | Availability |
| 10 | Technical software failures or errors | Bugs: honest mistakes in code | Wednesday's order form | Integrity |
| 11 | Technological obsolescence | Kit or software too old to be supported or patched | The photo gallery plug-in on her website comes from a maker who has closed and stopped issuing fixes | Any |
| 12 | Theft | Taking physical or electronic property | The office laptop disappears during a crowded evening of fittings | Availability, or confidentiality if the disk isn't encrypted |

Four pairs get mixed up:

- Human error and sabotage can look the same in the logs. The difference is intent.
- A software attack uses code written to do harm. A software failure is a bug in code written to do good. The tracking app is an attack; Wednesday is a failure.
- Hardware can fail when it's brand new. Obsolescence is about age and support: the plug-in still works, but nobody will fix its holes.
- Extortion often rides on another category. Ransomware (malware that locks your files until you pay, see [Malware](02-malware.md)) is a software attack used for extortion. The course's advice was to file an incident under its main intention and note the other.

The course sorted each category's controls into administrative (policies, training), technical (backups, encryption) and operational or physical (supervision, locks, surge protectors). Malware and social engineering get their own lessons: [Malware](02-malware.md) and [Phishing and social engineering](03-phishing-and-social-engineering.md).

### Sorting Asibi's week

Monday is information extortion by a cybercriminal, for money; nothing was encrypted, so the threat is to confidentiality. Wednesday is a software failure with no actor, so the fix goes in the order form, not in a police report.

Friday could be a weaver deleting the wrong rows (human error), a weaver hiding side orders (an insider after money), or someone outside who learned the password (trespass). The sheet's history can't tell them apart, because four people share that login.

## Two maps of how an attack unfolds

The categories sort *what* happened. Defenders also want to know *how* an attack gets from first contact to damage, because every step is a chance to stop it.

### The Cyber Kill Chain

Lockheed Martin's **Cyber Kill Chain** splits an outsider's attack into seven steps, on the idea that breaking any link stops the chain. Monday's attack started with **phishing**, a message pretending to come from someone you trust so that you hand something over ([Phishing and social engineering](03-phishing-and-social-engineering.md) covers how to spot one). Here it is along the chain:

```mermaid
flowchart TD
    R["1. Reconnaissance<br/>finds the workshop email<br/>on its Facebook page"] --> W["2. Weaponisation<br/>builds a fake sign-in page<br/>that looks like her email's"]
    W --> D["3. Delivery<br/>emails 'your mailbox is full,<br/>sign in to keep your messages'"]
    D --> E["4. Exploitation<br/>Asibi types her password<br/>into the fake page"]
    E --> I["5. Installation<br/>no malware: the attacker signs in<br/>and adds a forwarding rule"]
    I --> C["6. Command and control<br/>no software to control:<br/>the rule sends copies of new mail"]
    C --> A["7. Actions on objectives<br/>sorts out the customer list<br/>and sends the demand"]
```

Steps 5 and 6 barely exist here: the chain was drawn for attackers who plant software, and someone with a stolen password just signs in. The forwarding rule does installation's job, and ATT&CK notes such rules can keep working after the password is changed.

At each step, ask what would have broken the chain: email filtering at step 3, reaching her email by typing its address rather than following a link at step 4, and a second sign-in step so the password alone gets nobody in. After any scare, check the forwarding rules as well as changing the password.

### MITRE ATT&CK

**MITRE ATT&CK** (Adversarial Tactics, Techniques and Common Knowledge) is a free catalogue of what real attackers have been seen doing. MITRE is a US non-profit that does research for the US government. ATT&CK has two main levels:

- A tactic is the attacker's goal at that step, the *why*: getting in, staying in, taking data.
- A technique is *how* they do it. Each has an ID and a page with real cases and defences.

The Enterprise version (v20.2 as we write) has fifteen tactics: Reconnaissance, Resource Development, Initial Access, Execution, Persistence, Privilege Escalation, Stealth, Defense Impairment, Credential Access, Discovery, Lateral Movement (hopping from the first machine to others), Collection, Command and Control, Exfiltration (copying data out) and Impact.

Asibi's week in ATT&CK's terms:

| What happened | Tactic | Technique |
|---|---|---|
| Reading the workshop's Facebook page for an email address | Reconnaissance | Search Open Websites/Domains: Social Media (T1593.001) |
| The "mailbox full" email with its link | Initial Access | Phishing: Spearphishing Link (T1566.002) |
| Signing in with the stolen password | Initial Access, Persistence, Privilege Escalation, Stealth | Valid Accounts (T1078) |
| The forwarding rule | Collection | Email Collection: Email Forwarding Rule (T1114.003) |
| The demand for payment | Exfiltration, Impact | Financial Theft (T1657), which covers extortion |

Friday, if it was deliberate, is Valid Accounts too: a shared login is still a real one.

## In the course

The twelve categories took three lectures. Lecture 3 (second part) ran through all twelve as a signpost (03:08 to 14:10), with the advice to file an incident under its main intention (12:13 to 12:29). Lecture 4 took each in turn with the goal it breaks and its controls, from quality of service (03:32) to software attacks (63:18), with hacker types at 16:35 to 21:37 and the rule to try what you learn only in a lab (22:34 to 22:53). Lecture 5 finished the list (00:14 to 22:54), introduced MITRE's CAPEC catalogue of attack patterns (24:24 to 25:42), and later covered finding threats from the attacker's side: actors, motive, means, opportunity (75:55 to 77:16).

MITRE ATT&CK was only named, in Lecture 1, as a practitioner reference (48:28). The kill chain had one slide in the network tools deck, in a section that was never presented. The maps here come from their public pages.

The first ProSit was a messy Monday at a made-up Ghanaian label and logistics firm: a staff password typed into the wrong page, a night of failed logins, and remote access a vendor had set up and nobody owned. When groups presented, one set out competing explanations (60:20 to 61:58): phishing; password spraying (trying one or two common passwords against many accounts) through the vendor's connection; malware or ransomware; an insider editing a finance spreadsheet over the weekend; and a plain system failure with no attacker at all.

## Revision

**Key points**

- A threat could exploit a vulnerability and harm an asset. A threat actor (an adversary) is a threat agent acting on purpose; their motive is why.
- Six common actors and their usual motives: nation-states (geopolitical), cybercriminals (money), hacktivists (ideology), terrorist groups (ideological violence), thrill-seekers (satisfaction), insiders (discontent).
- Whitman's twelve categories also cover threats with no actor: nature, hardware and software failures, obsolescence, human error.
- Intent separates human error from sabotage, and attacks from bugs. Age and support separate obsolescence from hardware failure.
- The Cyber Kill Chain splits an outsider's attack into seven steps. ATT&CK catalogues real attacks as tactics (why) and techniques (how), including signing in with a stolen or shared password.

**Definitions**

- **Threat**: anything that could exploit a vulnerability and harm an asset.
- **Threat actor**: a threat agent acting on purpose; what [What security protects](../01-security-foundations/01-what-security-protects.md) calls an adversary.
- **Script kiddie**: someone who runs attack tools written by others without understanding them well.
- **Cyber Kill Chain**: Lockheed Martin's seven-step model of an outsider's attack, from reconnaissance to actions on objectives.
- **MITRE ATT&CK**: a free catalogue of attacker tactics and techniques seen in real attacks.
- **Tactic**: in ATT&CK, the attacker's goal at a step.
- **Technique**: in ATT&CK, how the attacker reaches that goal.

**Practice questions**

1. A photo studio in Fumbisi has three bad days. (a) The receptionist books a wedding shoot for the 14th when the couple said the 21st. (b) Overnight someone breaks in and takes the camera and the tablet holding the client list. (c) The paid online gallery the studio uses to deliver photos is down for two days. Give the category and the goal hurt most for each, and say whether each has a threat actor.

    ??? note "Answer"
        (a) Human error; integrity, because the record is wrong. No actor, since there was no intent. (b) Theft; availability, plus confidentiality if the tablet's data isn't encrypted. There's an actor, most likely a criminal after money. (c) A deviation in quality of service; availability. No actor on the studio's side.

2. Asibi buys two card machines for buyers who pay by bank card. The first stops working at a month old, for no reason anyone can find. The second, bought second-hand, still powers on, but its maker no longer updates it and her bank has switched off the old connection standard it uses. Which category is each, and why aren't they the same?

    ??? note "Answer"
        The first is a technical hardware failure, which can happen to new kit. The second is technological obsolescence: the machine works but is too old to be supported, so it can't meet the bank's current rules. Age and support separate them, not whether the machine is broken.

3. An attacker finds a clinic manager's email on the clinic's website, sends her a fake "new staff rota" document, and when she opens it, the attacker's program runs and later copies patient records out. Name the kill chain step where the email arrives and the ATT&CK tactic for copying the records out. Name one control that would break the chain before the records leave.

    ??? note "Answer"
        The email arriving is Delivery (Initial Access, through Phishing, in ATT&CK). Copying the records out is Exfiltration. Any one would do: email filtering, checking with the sender through a channel she already trusts, an up-to-date system, or blocking the laptop from calling out to unknown servers.

## Further reading

- [An introduction to the cyber threat environment](https://www.cyber.gc.ca/en/guidance/introduction-cyber-threat-environment), the Canadian Centre for Cyber Security on threat actors and their motives
- [MITRE ATT&CK](https://attack.mitre.org/), the full catalogue; start with the [Enterprise tactics](https://attack.mitre.org/tactics/enterprise/) and the [getting started resources](https://attack.mitre.org/resources/)
- [The Cyber Kill Chain](https://www.lockheedmartin.com/en-us/capabilities/cyber/cyber-kill-chain.html), Lockheed Martin's page on the seven steps
- [CAPEC](https://capec.mitre.org/), MITRE's catalogue of attack patterns
- [Cyber Security Authority, Ghana](https://csa.gov.gh/), the regulator under the Cybersecurity Act 2020 (Act 1038)
