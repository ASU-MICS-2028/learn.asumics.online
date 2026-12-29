---
title: "Attack surface and defence in depth"
course: cyber-security-essentials
topic: security-foundations
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 3 part 1.md (04:10 to 19:33 attack surface, its three kinds, the layering and surface quadrant at 12:38 to 14:22, identification 14:31 to 17:58, shrinking it 17:58 to 19:15; 42:40 to 47:01 monitoring and response; 47:20 to 51:10 policy, mechanisms, assurance, prevention, detection, response, recovery; 52:33 to 56:12 standards bodies)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 2.md (46:25 defence in depth as a common strategy; 85:45 to 88:05 layered controls)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 13.md (58:00 to 58:15 defence in depth again)
  - School/Cyber Security Essentials/lectures, L02 Security Design deck (slides 8 to 25)
  - School/Cyber Security Essentials/lectures, L15 Web Security deck (slides 7 to 9)
  - School/Cyber Security Essentials/prosits/1/Week2-Prosit1.pdf (task on exposed attack surfaces and existing controls)
  - School/Cyber Security Essentials/prosits/1/Week2 - Workshop.pdf (layered preventive, detective and responsive controls; defence in depth question)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (77:20, 82:23)
  - schneier.com/academic/archives/1999/12/attack_trees.html (Schneier, Attack Trees, Dr. Dobb's Journal, December 1999)
  - Stallings and Brown, Computer Security, Principles and Practice (layering and attack surface figure; cited only)
  - pages.nist.gov/800-63-4/sp800-63b.html (one-time codes are not phishing-resistant)
  - cheatsheetseries.owasp.org Attack Surface Analysis Cheat Sheet
  - csrc.nist.gov glossary (attack surface, defense-in-depth)
---

# Attack surface and defence in depth

## What you'll learn

How to list every way into a system (its attack surface), how to draw an attacker's options as an attack tree and find the cheapest one, and how to stack defences so one failure doesn't become a loss.

## Before you start

Read [What security protects](01-what-security-protects.md) for asset, threat, vulnerability and control, and [Security design principles](02-security-design-principles.md), where layering is one of the thirteen rules. Cloud Computing's [Security goals and who is responsible for what](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md) and [VPCs, subnets and CIDR](../../cloud-computing/05-networking/01-vpcs-subnets-and-cidr.md) cover the security goals, ports and security groups.

## The milling card nobody paid for

Mr Labik Kombat runs a grinding mill near the market in Bunkpurugu. On market day women queue with basins of maize, millet and dried pepper, so he sells prepaid milling cards: pay up front, and each basin comes off your card. A laptop at the counter runs the card app. Customers can check their balance on a small website by typing their card number into a lookup box. On busy days his two operators top up cards from their phones through a staff page on the same website.

The staff page and the laptop open with the same password, which both operators use. It's on a note taped under the counter. Customers waiting for their flour can use the mill's free Wi-Fi, on the same router as the laptop.

Mr Kombat is careful with money. Every evening he counts the cash box and checks the mobile money statement against the day's top-ups.

In February one card shows GH₵ 1,850 in top-ups over three weeks. None of it is in the cash box or on the statement, and the owner says she paid GH₵ 100.

How many ways into the card app were there, which one would an attacker pick, and how should he defend it so one slip doesn't cost him GH₵ 1,850 again?

## What an attack surface is

A system's **attack surface** is every point where someone who shouldn't be there can try to get data in or out. Our deck called it the reachable and exploitable vulnerabilities in a system. Reachable means an outsider can actually get to the weakness; exploitable means they can use it to do harm.

When the cards were paper, changing a balance meant getting past Mr Kombat at the counter. The app added the laptop, the website, the staff page, the router and everyone who can read the note.

### Three kinds of surface

The course sorted surfaces into three kinds. Here is the mill through each one.

| Kind | In plain terms | At the mill |
|---|---|---|
| Network | Anything that can talk to your machines over a network: open ports, admin pages, Wi-Fi, and the protocols (agreed rules) machines use to talk | The router's admin page still has the password printed on its sticker, and anyone on the free Wi-Fi can reach it. |
| Software | Mistakes in the code you run: your app, its add-ons, the operating system | The lookup box passes what you type straight into the database query. Windows on the laptop hasn't updated since October. |
| Human | People who can be tricked, bribed or just slip up | One shared password on a note under the counter. |

A **port** is a numbered door on a machine that one program listens behind; a router's admin page usually sits behind port 80 or 443.

The human row is the one people forget, and it's often the cheapest ([Phishing and social engineering](../02-threats-and-attacks/03-phishing-and-social-engineering.md) covers it).

## Finding the surface

You can't shrink what you haven't listed. The lecture named three ways to find it:

- an audit, a regular, planned check that accounts, services and settings are what they should be;
- a vulnerability scan, where a tool checks machines against a list of known flaws;
- a penetration test, a simulated attack by people you hire and give written permission to, who report how they got in.

You can start on your own laptop. These list every program waiting for TCP connections (TCP is the protocol most services use). `sudo` lets the command see programs run by other users:

```bash
# macOS
sudo lsof -nP -iTCP -sTCP:LISTEN
# Linux
sudo ss -tlnp
# Windows (Command Prompt), then look up a process ID from the last column
netstat -ano | findstr LISTENING
tasklist /fi "PID eq 1234"
```

Look at the address each program listens on. `127.0.0.1` and `::1` are loopback addresses, your machine talking to itself, so only your own laptop can reach them. `*`, `0.0.0.0` and `[::]` (its IPv6 form) mean every network the laptop is on, and a local address such as `192.168.x.x` means that network. On shared Wi-Fi, everyone in the room can reach those, unless your firewall blocks them. Those lines are your network surface.

Only check machines you own, or have written permission to test. Scanning or breaking into other people's systems can break the law (in Ghana, the Electronic Transactions Act 2008 (Act 772) and the Cybersecurity Act 2020 (Act 1038)).

## Shrinking the surface

The lecture gave four ways to cut the surface down. Each fits a row of the mill's table.

1. Turn off or lock what you don't need open: change the router's admin password and put customers on a guest network that can't reach the laptop.
2. Patch: turn on Windows updates and update the website's software.
3. Give each person only the access their job needs: one login per operator, allowed to top up cards but not to delete a top-up.
4. Train people, briefly and often.

The surface never reaches zero, so the lecture's last point was to keep watching and plan for when something gets through. Big organisations use tools that gather logs and raise alerts; for one mill, an evening SMS listing every top-up may be enough.

## Attack trees: which way in would an attacker pick?

A list of entry points doesn't say where to start; an **attack tree** does. Put the attacker's goal at the top and the ways to reach it below, down to single actions. Bruce Schneier made the method widely known in a 1999 article. Each branch is either OR (any one child is enough) or AND (the attacker needs every child).

```mermaid
flowchart TD
    G["Top up a card without paying (OR)"]
    G --> S["Staff page (AND)"]
    G --> L["Counter laptop (AND)"]
    G --> Q["Type crafted text into the lookup box"]
    G --> R["Router (AND)"]
    G --> B["Bribe an operator"]
    S --> S1["Find the staff page"]
    S --> P["Get the staff password (OR)"]
    L --> L1["Reach it while staff are busy"]
    L --> P
    P --> P1["Read the note under the counter"]
    P --> P2["Guess the password"]
    P --> P3["Send a fake login link"]
    R --> R1["Join the free Wi-Fi"]
    R --> R2["Sign in with the default router password"]
    R --> R3["Send the staff page's address to a fake copy"]
```

The lookup-box leaf is **SQL injection**: text written so the database runs it as a command instead of reading it as a card number (lesson 07-02, on SQL injection, covers it).

Now guess what each leaf would cost the attacker. An OR branch costs its cheapest child, an AND branch the sum of its children, and the top gives the cheapest attack. The guesses only need to put the paths in order.

```python
import math

# A leaf is (step, cost to the attacker in cedis, a rough guess).
# A branch is ("OR" or "AND", goal, [children]).
def tree(note=5, guess=60, fake_link=100, lookup=80, router=0):
    password = ("OR", "get the staff password", [
        ("read the note under the counter", note),
        ("guess the password", guess),
        ("send a fake login link", fake_link)])
    return ("OR", "top up a card without paying", [
        ("AND", "staff page", [("find the staff page", 0), password]),
        ("AND", "counter laptop", [("reach it while staff are busy", 20), password]),
        ("type crafted text into the lookup box", lookup),
        ("AND", "router", [("join the free Wi-Fi", 0),
                           ("sign in with the default router password", router),
                           ("send the staff page's address to a fake copy", 150)]),
        ("bribe an operator", 300),
    ])

def cheapest(node):
    if len(node) == 2:                                   # leaf
        return node[1], [node[0]]
    kind, _, children = node
    results = [cheapest(c) for c in children]
    if kind == "OR":                                     # any one child
        return min(results, key=lambda r: r[0])
    return sum(r[0] for r in results), [s for r in results for s in r[1]]  # AND: all

no = math.inf
for label, t in [("As things are", tree()),
                 ("One login each, no note", tree(note=no, guess=400)),
                 ("Plus safe lookup query", tree(note=no, guess=400, lookup=no)),
                 ("Plus SMS login code", tree(note=no, guess=no, lookup=no, fake_link=250))]:
    cost, steps = cheapest(t)
    print(f"{label}: GH₵ {cost:g}, {' + '.join(steps)}")

# As things are: GH₵ 5, find the staff page + read the note under the counter
# One login each, no note: GH₵ 80, type crafted text into the lookup box
# Plus safe lookup query: GH₵ 100, find the staff page + send a fake login link
# Plus SMS login code: GH₵ 150, join the free Wi-Fi + sign in with the default router password + send the staff page's address to a fake copy
```

The cheapest attack needs no computer skills: read a note under the counter. The evening count couldn't catch it, because a top-up made with a staff login looks like a real one.

Close one path and the attacker moves to the next, so fix them in order. Look at the tree: the staff password sits under two branches, the staff page and the counter laptop. One change, a login of their own for each operator with no note, closes both. A leaf that turns up in several places is usually the best place to spend.

The last two lines show where to look next. An SMS code at login makes a guessed password useless and a fake link harder to use, but not useless: a fake page can pass the code on to the real one while it's still valid, so NIST (SP 800-63B) doesn't count one-time codes as phishing-resistant. The passkeys lesson in topic 04 covers sign-ins that are. After the code, the router is cheapest.

## Defence in depth

**Defence in depth** means putting several separate controls in a row, so an attacker has to beat all of them and a failure in one is caught by the next. Here is a layered plan for the card app.

| Layer | Control | What it stops or catches |
|---|---|---|
| Network | Router password changed; guest network for customers | Strangers reaching the laptop or router |
| Device | Updates on; screen locks after a minute | Old flaws; someone at an open screen |
| App | One login each, plus an SMS code; parameterised queries (the database treats what you type as data, never as a command) | Guessed or stolen passwords; crafted text in the lookup box |
| Rights | Operators can top up at most GH₵ 200 per card per day; more needs Mr Kombat | A stolen login doing the worst thing |
| Watching | Every evening the app texts Mr Kombat each top-up, with who made it | Anything the layers above missed |
| Recovery | Top-ups can be reversed but never edited; a nightly copy goes where the app can add but not delete | A bad top-up; a wiped database |

Our slides split security work into prevention, detection, response and recovery. The first four rows prevent and the evening SMS detects. Mr Kombat responds by asking about any top-up he doesn't recognise, and the reversible records recover the balance.

### Layers should fail for different reasons

Two controls only count as two layers if one failure can't beat both. The old setup is the warning: the laptop and the staff page looked like two locks, but one password on one note opened both.

So for each pair, ask what single mistake or stolen thing would beat both. A password and an SMS code fail differently: one is something you know, the other something you hold.

### Surface and depth together

Shrinking the surface cuts the ways in; layering makes each way in pass several checks. Stallings and Brown's textbook draws the two as a grid, and the lecture talked through its corners: a large surface behind shallow layers is high risk, a small one behind deep layers low. Mr Kombat started at the high-risk corner; the router fix shrinks his surface, and the limit, SMS and reversible records add depth.

## In the course

Lecture 3 (part 1) taught attack surface from 04:10 to 19:33: its three kinds, the grid (12:38 to 14:22), finding it (14:31 to 17:58) and shrinking it (17:58 to 19:15). From 42:40 it covered monitoring and response, then policy, mechanisms and assurance (47:20 to 51:10). Lecture 2 introduced defence in depth as a common strategy (46:25) and walked through layers of separate controls (85:45 to 88:05); Lecture 13 came back to it (58:00). Attack trees weren't taught in lectures or slides; that section comes from Schneier.

We practised both ideas early. The week 2 phishing workshop asked how defence in depth could lower the chance or damage of a phishing click, beyond awareness training alone. ProSit 1, a fictional Ghanaian label and logistics company whose Monday begins with a phishing click and a night of failed logins, asked for its exposed attack surfaces and where protection was thin. In the feedback session, attack surface was raised as something groups should cover (77:20), and one group sorted the company's exposure into network, software and human surfaces (82:23).

## Revision

**Key points**

- The attack surface is every reachable, exploitable way in: network, software and human. The human surface is often the cheapest.
- Find it with audits, scans and penetration tests (only on what you may test); shrink it by turning things off, patching, limiting access and training.
- In an attack tree, OR branches cost their cheapest child and AND branches the sum. Fix the cheapest path first, and look for leaves under several branches.
- Defence in depth stacks separate controls so one failure is caught by the next. Layers count only if they fail for different reasons.
- Plan for detection, response and recovery as well as prevention.

**Definitions**

- **Attack surface**: the reachable and exploitable vulnerabilities in a system; every point where an attacker can try to get data in or out.
- **Vulnerability scan**: an automated check of machines against a list of known flaws.
- **Penetration test**: a simulated attack, done with written permission, to find how an attacker could get in.
- **Attack tree**: a diagram with an attacker's goal at the top and the ways to reach it below, joined by AND and OR branches.
- **SQL injection**: typing text that a database runs as a command instead of treating as data.
- **Defence in depth**: several separate security controls in layers, so an attacker must beat all of them.

**Practice questions**

1. A welding workshop in Chereponi keeps job orders in a web app on one PC. Its printer's admin page is on the factory password and reachable from the customer Wi-Fi. The app's login page says whether the username or the password was wrong. An apprentice opens a WhatsApp link "from the steel supplier" and types in the app password. Sort each item into network, software or human surface.

    ??? note "Answer"
        The printer admin page on a factory password, reachable from customer Wi-Fi: network. The login page that gives away which usernames exist: software. Typing the password into a link from a message: human.

2. An attack tree has the goal "read a customer's order history" and two ways in: (a) an AND branch, "steal a staff laptop" (GH₵ 800) and "crack its password" (GH₵ 300); (b) an OR branch, "phish a staff password" (GH₵ 150) or "use an old admin account nobody closed" (GH₵ 20). What does the cheapest attack cost, and what would you fix first?

    ??? note "Answer"
        Branch (a) is AND, so 800 + 300 = GH₵ 1,100. Branch (b) is OR, so GH₵ 20, its cheapest child. Close the old admin account first; phishing at GH₵ 150 is then cheapest, so a stronger sign-in comes next.

3. A shop owner says, "I have three layers: a strong Windows password, a strong app password and a strong email password, all the same so I don't forget." Is that defence in depth? What would you change?

    ??? note "Answer"
        No. One guessed or phished password beats all three, so it's one layer. Use different passwords (a password manager helps), and add a control that fails for a different reason, such as a daily report of what changed.

## Further reading

- [Attack Trees](https://www.schneier.com/academic/archives/1999/12/attack_trees.html), Bruce Schneier's 1999 article
- [Attack Surface Analysis Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Attack_Surface_Analysis_Cheat_Sheet.html), from OWASP
- [NIST glossary: attack surface](https://csrc.nist.gov/glossary/term/attack_surface) and [defense-in-depth](https://csrc.nist.gov/glossary/term/defense_in_depth), the standard definitions
- [NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html), NIST's guidance on sign-in methods and which resist phishing
- [Port scanning basics](https://nmap.org/book/man-port-scanning-basics.html), from the Nmap documentation
