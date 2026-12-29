---
title: "Governing AI inside a company: councils, human oversight and who is to blame"
course: leadership-and-ethics
topic: power-and-governance
order: 2
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Leadership and Ethics Seminar/Lectures/Lecture 9.md (the last class, 02:49; 19:47 to 20:17 a decision made entirely by an AI system with no human input would be judged against the EU AI Act, should count as high risk and needs a human in it; 22:04 to 22:37 companies should have AI committees or councils with heads of different functions on them, so it is clear who is accountable; 22:37 to 23:06 it is often unclear whether the developer, the employer or the employee is at fault, so a company needs a policy and guardrails; paraphrased, nothing quoted; the lending company, the staff pasting data into public tools and the calculator story at 18:54 to 19:43 and 23:06 to 23:50 are C1 and not reused; 24:18 onwards not read for this lesson)
  - KB/ashesi/notes/Leadership and Ethics Seminar/Lectures/Lecture 8.md (65:18 to 65:43 the guest says many companies are setting up ethics committees and new roles such as an AI ethics officer, and working out company values on AI; paraphrased; the client example from 65:43 is C1 and not used)
  - School/Leadership and Ethics/prosit/Final project final assessment brief, tasks 3.4 and 5 (shape checked only so the lesson avoids it; one general line in In the course, no names, figures or task wording)
  - ~/Projects/School/lessons/leadership-outline.md row 05-02; leadership-taught.md table B row "AI governance inside a company", C1 rows L9 18:54 and 23:06, C2
  - Regulation (EU) 2024/1689 (the AI Act). EUR-Lex returned an empty page to automated requests (HTTP 202, no body), so the text was read from the European Commission's AI Act Service Desk (ai-act-service-desk.ec.europa.eu), which says it is based on the EUR-Lex consolidated version as at 27 July 2026; article 14(1) to (5); article 26(1), (2) and (5) (oversight assigned to people with the necessary competence, training and authority, and support; suspend use and inform provider and authority on risk); Annex III point 5(b) credit scoring, excluding fraud detection, and 5(c) risk assessment and pricing for natural persons in life and health insurance; article 113(c)(i) as amended by the Digital Omnibus on AI, Annex III high-risk obligations apply from 2 December 2027
  - NIST AI Risk Management Framework 1.0 (2023), GOVERN function, airc.nist.gov (GOVERN 2.1 roles documented, 2.3 executive leadership responsible for AI risk decisions, 3.2 human-AI roles defined and separated, 4.3 testing, incident identification and information sharing, 1.7 decommissioning)
  - Microsoft Learn, "Put responsible AI frameworks in action" (sensitive uses, including denial of consequential services such as insurance; Responsible AI Champs, Office of Responsible AI, Aether Sensitive Uses Working Group, Responsible AI Council decides novel high-impact cases; some projects advised not to proceed)
  - Elish, M. C. (2019), Moral crumple zones, cautionary tales in human-robot interaction, Engaging Science, Technology, and Society 5, doi 10.17351/ests2019.260 (abstract, open access)
  - Nissenbaum, H. (1996), Accountability in a computerized society, Science and Engineering Ethics 2(1), 25 to 42, doi 10.1007/BF02639315 (four barriers from the abstract, which the coordinator's review confirms loads on Springer, and from the abstract of Cooper, Moss, Laufer and Nissenbaum 2022 on arXiv; full text not read)
  - Thompson, D. F. (1980), Moral responsibility of public officials, the problem of many hands, American Political Science Review 74(4), 905 to 916 (cited only, not read)
  - Data Protection Act, 2012 (Act 843), section 41, rights in relation to automated decision-taking (title and gist from the Data Protection Commission's rights page and secondary summaries; statute text not read, GhaLII not fetched)
  - Regulation (EU) 2026/1744, the Digital Omnibus on AI, Official Journal 24 July 2026, in force 27 July 2026 (details from the coordinator's review; the AI Act Service Desk marks article 113(c)(i) as amended by it)
  - National Insurance Commission, Ghana's insurance regulator under the Insurance Act, 2021 (Act 1061) (named only)
---

# Governing AI inside a company: councils, human oversight and who is to blame

## What you'll learn

What it means for a company to govern the AI tools it uses, what an AI council or committee is for, what "human oversight" asks of the people beside the machine (using article 14 of the EU AI Act as a checklist), and how to think about blame when a tool harms a customer and everyone points at someone else.

## Before you start

[Boards, founders and who checks the boss](01-boards-founders-and-accountability.md) explains who checks the people at the top; this lesson asks the same question about a piece of software. Cyber Security's [Governance, policies, frameworks and people](../../cyber-security-essentials/08-incident-response-and-governance/03-governance-policies-and-people.md) separates governance from management; this lesson doesn't repeat it. For checking whether a tool works equally well for different groups of people, see Natural Language Processing's [What can go wrong with language models](../../natural-language-processing/04-adapting-llms/05-llm-ethics.md#test-each-group-not-just-the-average) and Machine Learning's [Fairness and responsible machine learning](../../machine-learning-essentials/04-evaluating-models/03-fairness-and-responsible-ml.md).

## A claim that waited nine weeks

A small insurance company in Somanya, in the Yilo Krobo hills, sells motor cover to taxi owners and drivers.

When the claims team fell behind last year, Mr Kabutey, the managing director, bought a claims-checking tool from a software firm in Accra. It reads each claim form, repair estimate and set of photos, and gives the claim a fraud score from 0 to 100. Claims scoring above 70 go straight to the fraud desk; the rest go to the claims officers to pay. Nobody at the insurer sees the score itself. For the first five months, about one claim in twenty went to the fraud desk, and the backlog cleared.

In March the software firm pushed out an update to "improve detection". It sent an email about it to the address on the contract, which belonged to an IT officer who had since left. From that week, about one claim in five went to the fraud desk.

Dzidefo Dugbatey runs the fraud desk with one assistant. Her queue went from a few days to six weeks, then nine. She emailed the head of claims twice to say something had changed. He replied that the tool was working and the desk needed to move faster.

Tsatsu Sakitey drives a taxi on a "work and pay" deal: he pays the owner a fixed sum every week, and after three years the car is his. In April another car crushed his front wing on the Kpong road. His claim scored 74. For nine weeks the taxi sat at the fitter's, he missed his payments, and the owner gave the car to another driver. When Dzidefo finally reached his file, the claim was paid in full.

Tsatsu complained to the National Insurance Commission, which regulates insurers in Ghana. Mr Kabutey called a meeting and asked whose fault it was.

The software firm said it had sent a notice. The head of claims said he'd been told the tool was tested. Dzidefo said she'd warned him twice. Mr Kabutey said he'd bought a tool, not a problem. Each was telling the truth.

## What governing an AI tool means

Governing a tool means deciding, before anything goes wrong, who may bring it in, what it's for, who watches it, who may overrule or switch it off, and who answers when it hurts someone.

In Somanya the tool came in like a new printer. Nobody owned it after the contract was signed, nobody had written down how many claims it normally sent to the fraud desk, and nobody had agreed what would happen when the software firm changed it.

The US National Institute of Standards and Technology (NIST) publishes a free AI Risk Management Framework. Its Govern function (a different thing from the Govern function in NIST's Cybersecurity Framework 2.0 that the Cyber Security governance lesson covers) reads like a list of what Somanya skipped: write down who is responsible for AI risks, make senior leaders answerable for them, define the roles of people working alongside the system, have a way to spot and report incidents, and plan how a tool will be retired.

## An AI council or committee

Many companies now give these decisions to a standing group, often called an AI council or AI committee. A council that works usually has three powers. It sees every AI tool before it goes live, including tools bought from outside, so that nothing arrives as "just a printer". It can say no, or yes with conditions, such as "only if the supplier tells us before any update and we test it on last month's claims first". And it keeps a register: a list of each tool in use, what it's for, who owns it, how it's been tested and when it was last checked.

It should include someone who speaks for customers and someone who uses the tool every day, as well as people who know the technology and the law. In Somanya that might be whoever handles complaints, Dzidefo or a claims officer, the person who looks after the company's systems, and its lawyer.

Microsoft describes its own version publicly. Staff are trained to flag "sensitive uses", and the first kind is AI that might deny someone an important service, with insurance named in the list. Hard cases can climb to a senior council, and Microsoft says some projects were advised not to go ahead. A small insurer doesn't need four layers, but it needs the same trigger.

Some firms also name an AI ethics officer to keep the register. That helps if the role can delay a launch; an officer who can only advise is easy to ignore.

A council can also become a rubber stamp, or the place where responsibility disappears ("the committee approved it"). The fix is one named owner per tool, who answers for it between meetings.

## Human oversight: what article 14 asks for

Topic 06's lesson on responsible AI explains the risk levels in the European Union's AI Act (Regulation (EU) 2024/1689); here we need only article 14.

Article 14 is about **human oversight**: people being able to watch over an AI system in use and step in when it goes wrong. It applies to systems the Act classes as high-risk, which must be designed so that real people can oversee them effectively, to prevent or reduce risks to health, safety and fundamental rights. Its heart is a list. In plain words, the person doing the oversight must be able to:

- understand what the system can and can't do, and keep an eye on it, so that odd results and failures get noticed;
- stay aware of their own tendency to trust its outputs too much;
- read its outputs correctly, using whatever tools come with it;
- decide not to use it in a particular case, or set its answer aside, overrule it or reverse it;
- step in, or stop it safely, for example with a stop button.

The second item is **automation bias**: trusting a machine's output over your own judgement, especially when tired or busy.

Article 14 mostly puts duties on the company that builds the system (the Act calls it the provider). The company that uses it (the deployer) has its own duty in article 26: it must give the oversight job to people who have the competence, training and authority to do it, and the support they need. If it has reason to think the system presents a risk, it must suspend use and tell the provider and the market regulator.

Now hold the Somanya tool up to that list. Nobody could see a score or why a claim was sent on, so nobody could read its outputs. The one person who noticed the odd results, Dzidefo, had no authority to act on them, and the head of claims trusted the tool over her report. Nobody had a way to set the update aside and go back to the old version. Almost none of the five things on the list was really in place.

### Where the law does and doesn't reach

The AI Act is EU law, so a Somanya insurer selling motor cover in Ghana is outside it. Even inside the EU, the Act's list of high-risk uses (Annex III) names AI used for risk assessment and pricing in life and health insurance, not motor claims. And the duties for systems on that list now apply from 2 December 2027, after a later amendment (the Digital Omnibus on AI) pushed the date back.

Article 14 is still a clear public checklist for real oversight, and a leader can adopt it as company policy without a law to force it. In Ghana, section 41 of the Data Protection Act, 2012 (Act 843) gives people some rights over decisions taken by automated means alone; check the current text, and see Cyber Security's [Privacy, cyber law and ethics](../../cyber-security-essentials/08-incident-response-and-governance/04-privacy-cyber-law-and-ethics.md) for Ghana's data laws.

## A human in the loop, or a human in the way?

Madeleine Clare Elish, who studied accidents in systems where people and automation share control, has a name for one way this goes wrong. A car's crumple zone is the part built to crush in a crash so that the driver is protected. A **moral crumple zone** works the other way round: the person closest to the machine takes the blame for a failure they had little power to prevent, and the system itself is protected.

The delay showed at the fraud desk, so Dzidefo is the easiest person to blame. But she didn't choose the tool, couldn't see its scores, didn't receive the update notice and was told to work faster when she raised the alarm.

## Who is to blame

The Somanya meeting hit an old problem. Dennis Thompson called it the **problem of many hands** in 1980, writing about public officials: when many people each contribute a small part to a harm, it becomes hard to say any one of them caused it, so nobody is held responsible.

Helen Nissenbaum applied the idea to computer systems in 1996 and named four things that get in the way of accountability: many hands, bugs (errors treated as unavoidable, so nobody owns them), the computer as scapegoat (blaming the machine as if it could be responsible), and ownership without liability (firms selling software while disclaiming responsibility for it). "We sent a notice" and "I bought a tool, not a problem" both lean on the last one.

Two things help. First, separate legal liability from moral responsibility. The insurer's contract is with Tsatsu, so whatever went on between it and the software firm, the insurer answers to him and to the regulator.

Second, inside the company, ask three questions in turn. Who could have prevented the harm? Who knew, or should have known, the risk? The lesson on [dirty hands and the greater good](../03-ethics-for-hard-choices/03-dirty-hands-and-the-greater-good.md) uses the same "knew or ought to have known" test for public leaders. And what duties had been set in advance? That last question decides most cases, because blame is only easy to place when the register already says: this tool, this owner, these limits, this is what happens when it changes. Then a failure points to a broken duty instead of a crowd.

Somanya's register might look like this in practice:

```mermaid
flowchart LR
    A[Supplier announces<br/>an update] --> B[Tool owner tests it on<br/>last month's claims]
    B --> C{Council approves?}
    C -- No --> D[Stay on the old version]
    C -- Yes --> E[Update goes live]
    E --> F[Owner checks the share<br/>sent to the fraud desk<br/>every week]
    F -- More than double<br/>the usual --> G[Owner may switch back<br/>at once and tells the council]
```

The owner can roll the tool back alone, but only to the last approved version, and must tell the council within the week. The trigger is a number written down in advance, so nobody has to win an argument to act, and the update that hurt Tsatsu would have been caught in its first week. Without them, the questions above point first at the people who brought the tool in with no owner, and then at a head of claims who was warned twice and chose to trust the tool, not the person in front of him.

## In the course

AI governance came up in the last session (Lecture 9), during a recap of the guest session on AI. The lecturer said that a decision taken entirely by an AI system, with no human input, could be judged against the EU AI Act as high risk and should have a person involved (19:47 to 20:17). Under the Act, what makes a system high-risk is what it's used for (credit scoring is on the list), not whether a person takes part. The lecturer then argued that companies should have AI committees or councils, with the heads of different functions on them, so that it is clear who answers when something goes wrong (22:04 to 22:37), since otherwise it is often unclear whether the developer, the employer or the employee is at fault (22:37 to 23:06). The lecturer's examples aren't reused here.

In the guest session on AI at work (Lecture 8), the guest mentioned that many companies are setting up ethics committees and new roles such as AI ethics officers, and working out their own values on AI (65:18 to 65:43).

Article 14 wasn't read in class. The final assessment, a case about an Accra health startup whose AI triage tool misses urgent cases more often for some patients, raised the same questions of responsibility. The ideas above come from the public sources cited, not from any group's report.

## Revision

**Key points**

- Governing an AI tool means deciding in advance who may bring it in, what it's for, who watches it, who can overrule or stop it, and who answers for harm.
- An AI council works when it sees every tool before launch, can say no or set conditions, keeps a register, and gives each tool one named owner.
- Article 14 of the EU AI Act asks that overseers can understand the system, watch for automation bias, read its outputs, overrule it and stop it; article 26 asks deployers to give them the training, authority and support to do so.
- A person with no time, information or authority to act provides no real oversight and risks becoming a moral crumple zone.
- Blame spreads across many hands unless the company set duties beforehand; legally, the company that uses the tool still answers to its customer.

**Definitions**

- **AI governance**: the rules and roles a company sets for choosing, using, watching and retiring its AI tools, and for answering when they cause harm.
- **AI council**: a standing group inside a company that reviews AI tools before and during use and can approve, attach conditions or refuse.
- **Human oversight**: people being able to monitor an AI system in use, overrule its outputs and stop it.
- **Automation bias**: the tendency to trust a machine's output over your own judgement.
- **Moral crumple zone**: Elish's term for a person who takes the blame for a failure of a system they had little power to control.
- **Problem of many hands**: when many people each contribute a little to a harm, so that no one is held responsible.

**Practice questions**

1. A youth skills programme in Dzodze pays trainees a monthly allowance. Its app stops the allowance when its phone check-in suggests a trainee has missed days. One trainee loses a month's pay because her phone was being repaired. The programme head says the app did it, not him. Is he right?

    ??? note "Answer"
        Partly: he didn't stop it himself. But the programme chose a rule with no human review and no appeal, so he answers for how it's used. Add a named person who reviews stops within a week, and an appeal.

2. A company forms an AI committee of five senior managers. It meets once a year, reads a report and has no power to stop a tool. Is that governance? Argue both sides.

    ??? note "Answer"
        For: it gives leaders a regular look and a record. Against: it can't refuse, it misses daily problems, and it may soak up blame. Give it a veto, add users and a named owner per tool.

3. A moderator on a classifieds website overrules the tool that flags fake listings far more often than her colleagues do. Her manager says she's slowing the team and should trust the tool. What should a leader do before deciding who is right?

    ??? note "Answer"
        Check outcomes first: were the listings she let through genuine? If so, she's catching the tool's errors and others may have automation bias. If not, she needs training. Either way, track overrules openly; don't punish them.

## Further reading

- [AI Act Service Desk, article 14](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-14), the European Commission's free text of the human oversight article
- [The EU AI Act on EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng), the official text of Regulation (EU) 2024/1689
- [NIST AI Risk Management Framework](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/), the free framework, including its Govern function
- [Put responsible AI frameworks in action](https://learn.microsoft.com/training/modules/embrace-responsible-ai-principles-practices/7-put-responsible-ai-frameworks), Microsoft's description of its sensitive-uses review
- [Moral crumple zones](https://estsjournal.org/index.php/ests/article/view/260), Elish's open-access paper
