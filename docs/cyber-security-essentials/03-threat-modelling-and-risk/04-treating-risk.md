---
title: "Treating risk: defend, transfer, mitigate, accept or stop"
course: cyber-security-essentials
topic: threat-modelling-and-risk
order: 4
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (03:49 identify, assess, control; 06:52 to 08:34 residual risk and risk appetite, the team's job is to bring residual risk within the tolerance limit; 48:23 to 49:26 five strategies and other standards' words; 49:37 defend; 50:30 transfer, insurance at 51:49; 52:54 mitigate with incident response, disaster recovery and continuity plans; 53:49 accept, 54:01 a control's cost against the asset's worth; 55:44 terminate; 57:17 to 57:44 choosing by threat level and asset value, then continuous monitoring)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (guest lecture; 83:12 to 83:48 the board sets risk appetite, residual risk above it can end an initiative; 120:59 to 122:23 one asset treated four ways)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 6.md (69:59 residual risk left for the next session)
  - School/Cyber Security Essentials/lectures, L05 Risk Management deck (slide 7 appetite; slides 8 to 10 residual risk; 58 to 59 residual risk against appetite; 68 to 80 risk control, five strategies, acceptance conditions with a cost-benefit analysis on slide 75, the control cycle)
  - School/Cyber Security Essentials/prosits/2/Threat Modelling and Risk Analysis Lab.pdf (Parts D and E, task shape only)
  - School/Cyber Security Essentials/prosits/1/Week2-Prosit1.pdf (the problem only, prioritised risks and controls)
  - Whitman and Mattord, Principles of Information Security (cited only, for the CBA formula)
  - nvlpubs.nist.gov NIST SP 800-39, section 3.3, Task 3-1 (accept, avoid, mitigate, share, transfer; transfer reduces neither likelihood nor harm; accepting higher risk for compelling needs)
  - csrc.nist.gov glossary, risk appetite and risk tolerance (NISTIR 8286 definitions)
  - faq.whatsapp.com How to recover a compromised account (re-registering doesn't bring past chats)
---

# Treating risk: defend, transfer, mitigate, accept or stop

## What you'll learn

The five ways the course taught for dealing with a risk once you've measured it, how to say how much risk is acceptable, how to check that a control is worth its price, and how to record each decision in a risk register.

## Before you start

[Measuring risk](03-measuring-risk.md) covers scoring, residual risk and annualised loss expectancy (ALE); this lesson starts with its ranked list in hand. [Threat modelling with STRIDE](01-threat-modelling-and-stride.md) is where the threats come from, and Cloud Computing's [Security goals and who is responsible for what](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md) builds a first risk register.

## Five risks and one budget

Sanatu Abukari runs four motor kings (cargo tricycles) out of a small yard in Kpasenkpe. Her riders carry maize, drinks and building materials from the market and the lorry stop to homes and nearby villages. Orders come in on the business's WhatsApp, on one office phone, where customers send voice notes with directions to their houses.

A friend who works in IT helped her list what could go wrong and score each risk 1 to 5 for likelihood and impact, then multiply:

| ID | Risk | Likelihood | Impact | Score |
|---|---|---|---|---|
| R1 | The office phone is dropped, broken or stolen at the lorry stop, and orders stop coming in | 2 | 4 | 8 |
| R2 | Someone takes over the business WhatsApp, gets new orders with home directions and locks Sanatu out | 3 | 5 | 15 |
| R3 | The riders' printed pickup list, with customers' names, numbers and directions, is left on a seat or dropped on the road | 4 | 4 | 16 |
| R4 | A fire destroys the office and everything in it | 1 | 5 | 5 |
| R5 | Someone defaces the business's Facebook page | 2 | 1 | 2 |

Sanatu has about GHS 1,500 to spend this year. Which risks get the money, which can she live with, and how will anyone know later what she decided?

## The five options

The course's risk management deck follows the Whitman and Mattord textbook. Once a risk is measured, you pick one option (or a mix):

- Defend: stop the attack or accident from working. The deck calls this the preferred approach and lists three ways to do it: policy (a written rule), training and education, and technology.
- Transfer: shift the risk to another organisation, by insurance or by contract, for example a service provider who takes on part of the risk.
- Mitigate: you can't stop it, so plan to make the damage smaller. The deck names three plans: an incident response plan (what to do while it's happening), a disaster recovery plan (how to get systems back) and a business continuity plan (how to keep working until then).
- Accept: do nothing more, on purpose, because protection would cost more than the risk is worth.
- Terminate: stop the activity that causes the risk, or meet the customer's need another way.

NIST SP 800-39, the US standards body's guide to managing security risk, says accept, avoid, mitigate, share and transfer: "avoid" is terminate, "share" is a partial transfer, and "mitigate" in effect covers both defend and mitigate. Shostack's four in [Threat modelling with STRIDE](01-threat-modelling-and-stride.md) fold the same way: eliminate is terminate, and his mitigate does the same double job.

## Terminate: R3, the pickup list

The top risk was a sheet of paper. Every morning each rider got a printed copy of the day's jobs, and by evening copies had been left on seats at the lorry stop or blown off on the road.

She could print less, or collect the sheets back at night. But the friend first asked what the paper does that nothing else does. Nothing: every rider has a phone, and every order already arrives on WhatsApp.

So she stopped printing. Now the office forwards each job to the rider's phone, and the rider deletes it once the load is delivered. The cost of terminating is whatever the activity was worth, which here was close to nothing. It does move a small risk onto the riders' phones, so each rider keeps a screen lock on and deletes jobs after delivery. A lost phone would now expose a few jobs at most: likelihood 2, impact 2, a residual score of 4.

## Defend: R2, the WhatsApp account

The WhatsApp account stays, so the friend went for defence, using all three of the deck's methods:

- Technology: turn on WhatsApp's two-step verification, so registering the account on a new phone needs your two-step PIN or password as well as the six-digit registration code.
- Policy: a rule on the office wall. Nobody reads out or forwards a WhatsApp code, to anyone, for any reason.
- Training: ten minutes with the riders and the office on the common trick, someone posing as WhatsApp support and asking you to "verify" the account by sending them the code.

These cut the likelihood from 3 to 1, for the cost of a few minutes. The impact didn't move. Re-registering the account on another phone doesn't hand over past chats, which stay on the office phone, but an intruder would get every new order with its directions, could message customers in the business's name, and would lock Sanatu out. Likelihood 1 times impact 5 is 5.

## Mitigate: R1, the office phone

A busy lorry stop is a good place to lose a phone, and no rule stops that, so the friend planned for it. The incident response plan, on one sheet: call the network to block the SIM and get a replacement the same day, then register WhatsApp again. The continuity plan: a spare basic smartphone in the drawer, and the office laptop linked to the WhatsApp account, so orders still come in while the SIM is replaced.

Likelihood stays at 2, but a few hours without orders instead of two days drops the impact to 2. The new score is 4.

## Is the plan worth its price?

A control is worth buying when it saves more than it costs. The deck makes the point twice: the old rule that you should never spend more protecting an asset than it's worth (slide 7), and the condition that you don't accept a risk until you've done a cost-benefit analysis (CBA, slide 75). Whitman and Mattord's textbook gives it as CBA = ALE(before) − ALE(after) − ACS, the annual cost of the safeguard, using the ALE from [Measuring risk](03-measuring-risk.md).

Losing the phone with no plan would cost Sanatu about GHS 3,500 in missed orders and a new phone. At the lorry stop she guesses once in four years, so 0.25 a year, and an ALE of \(3{,}500 \times 0.25 = 875\) cedis. With the plan, a loss costs about GHS 500 (a few hours of missed orders and a new SIM), so the ALE after is \(500 \times 0.25 = 125\) cedis. The spare phone costs GHS 540 and should last three years, so GHS 180 a year:

$$
\text{CBA} = 875 \,-\, 125 \,-\, 180 = 570 \text{ cedis a year}
$$

Positive, so it's worth it. A second phone on a monthly plan at GHS 900 a year protects no better, and gives \(875 \,-\, 125 \,-\, 900 = -150\): not worth buying on these numbers.

Every figure is a guess, so treat the answer as a rough guide. Some harm has no fair price, such as a customer's directions in a stranger's hands, so R2 and R3 were decided without a sum.

## Transfer: R4, fire

A fire is unlikely but would take the office and everything in it. Sanatu rents the office, and no plan saves its contents from a fire. What she can do is move the money loss: she'll ask insurers for quotes on cover for the office contents, and buy it if the premium fits in the GHS 1,320 left after the spare phone.

NIST SP 800-39 is blunt about the limits: transferring a risk "reduces neither the likelihood of harmful events occurring nor the consequences". Insurance turns a loss that could finish the business into one she can recover from, but the fire and the missed jobs still happen. Until the cover is bought, nothing has changed, so R4 stays at 5; once insured, the impact is lower in money terms only.

## Accept: R5, the Facebook page

A defaced page would cost an annoying afternoon: a few people see a silly post before Sanatu deletes it and changes the password. Call it GHS 50 of her time, about once every two years, an ALE of 25 cedis. A page-monitoring service at GHS 600 a year would give \(25 \,-\, 0 \,-\, 600 = -575\), well below zero.

So she accepts the risk, which the deck allows only after you've measured it and done the cost-benefit sum. Accepting without that work is ignoring the risk, and the difference shows on paper: an accepted risk is written down, with who accepted it and when it'll be looked at again.

## Appetite, tolerance and the second round

[Measuring risk](03-measuring-risk.md) explains residual risk and risk appetite. The deck uses "risk appetite" and "risk tolerance" for the same thing. Some NIST documents split them: appetite is the broad statement ("the types and amount of risk, on a broad level" an organisation will accept, in NISTIR 8286's words), and tolerance is the readiness to carry the risk that remains after you've responded, usually set for a programme or system rather than the whole organisation.

Sanatu's appetite, in one line: "I'll take small risks with the business's own money, but not with customers' details." Her tolerance, as numbers:

- any risk scoring 6 or less after treatment can stay as it is;
- anything that could expose a customer's details must end at 4 or less.

R2's 5 is still over its limit of 4. The deck says what to do (slide 59): when residual risk is bigger than the appetite, look for more ways to reduce it. So the friend added a mitigation aimed at the impact: a recovery email on two-step verification and written steps to win the account back within hours, plus a standing notice on the WhatsApp profile and Facebook page giving the spare phone's number to call if a message looks odd. Impact drops from 5 to 3, and the residual score is \(1 \times 3 = 3\), under the limit.

Choosing a control isn't the end, as the deck's last risk-control slides say: you keep checking whether it works for as long as the business runs.

## Writing it down: the risk register

A **risk register** is the table where all this lives. Treating risk adds columns to Cloud Computing's version for the choice, what's left, who agreed and when to look again:

| ID | Risk | Owner | Before | Option | Action | After | Decided by | Review |
|---|---|---|---|---|---|---|---|---|
| R1 | Office phone lost or broken | Office | 8 | Mitigate | SIM-replacement steps; spare phone; laptop linked to WhatsApp | 4 | Sanatu, 6 Jan | July, or after any loss |
| R2 | WhatsApp taken over | Sanatu | 15 | Defend, then mitigate | Two-step verification; never share codes; recovery email and steps; notice to customers | 3 | Sanatu, 6 Jan | April |
| R3 | Pickup list lost on the road | Sanatu | 16 | Terminate | No printing; jobs on riders' locked phones, deleted after delivery | 4 | Sanatu, 6 Jan | July |
| R4 | Fire in the office | Sanatu | 5 | Transfer | Get quotes for contents cover; buy if it fits the budget | 5 until insured | Sanatu, 6 Jan | When bought, then yearly |
| R5 | Facebook page defaced | Office | 2 | Accept | Strong password only | 2 | Sanatu, 6 Jan | Next January |

Tolerance: 6 or less, and 4 or less for anything touching customers' details (R2, R3). Every "After" is now within it.

If the business changes, say by collecting payments for customers, R2's impact rises and the review comes early.

## In the course

We met risk treatment in two lectures. Lecture 7 said the risk team's job is to bring residual risk within the organisation's tolerance limit (06:52 to 08:34). Later it gave the five strategies (48:23), noted that NIST and ISO use other words (48:37 to 49:26), and took each in turn: defend (49:37), transfer with insurance as the example (50:30, 51:49), mitigate through the three plans (52:54), accept (53:49) and terminate (55:44). The choice depends on the threat level and the asset's value, and monitoring never stops (57:17 to 57:44).

The governance guest lecture in Lecture 16 came at it from the top: the board sets the risk appetite, and residual risk above it can end an initiative (83:12 to 83:48). The speaker then took one asset through mitigate, transfer, avoid and accept (120:59 to 122:23). Lecture 7 compared a control's cost with the asset's worth when explaining accept (54:01), but neither lecture worked a cost-benefit sum; the deck names one as a condition for accepting a risk (slide 75), and the sums here are our own.

In the threat model and risk analysis lab, in pairs, on a mobile banking app, we scored and ranked threats, picked the top three, and proposed a control for each significant threat, explaining for the top three how it lowered likelihood, impact or both. ProSit 1, about a fictional Ghanaian label and logistics company with a Monday full of warning signs, asked for prioritised risks and controls.

## Revision

**Key points**

- The course's five options: defend (less likely), transfer (someone else carries the loss), mitigate (plan so it hurts less), accept (live with it, on purpose) and terminate (stop the activity). NIST SP 800-39 says accept, avoid, mitigate, share and transfer.
- Ask first whether the activity is worth keeping. Terminating removes the risk but costs whatever the activity was worth, and can move a smaller risk somewhere else.
- Transfer moves the money loss; it doesn't make the event less likely or stop the harm.
- A control is worth buying when ALE before minus ALE after minus its yearly cost is positive. The inputs are guesses.

**Definitions**

- **Risk appetite**: how much risk, and what kinds, an organisation will accept, stated broadly.
- **Risk tolerance**: the readiness to carry the risk that remains after a response, often set as a limit for one system or risk.
- **Cost-benefit analysis (CBA)**: ALE before a control, minus ALE after, minus the control's yearly cost.
- **Risk register**: a table of risks with scores, chosen treatment, residual risk, owner and review date.

**Practice questions**

1. Name the option for each: (a) a seamstress stops taking customers' measurements and phone numbers on a sign-up sheet by the door; (b) a printing shop buys cover against theft of its machines; (c) a clinic writes down how to keep booking patients on paper when its system is down; (d) a chop bar decides not to protect its printed menu; (e) a trader turns on two-step verification on her email.

    ??? note "Answer"
        (a) Terminate: the activity is stopped. (b) Transfer: the money loss moves to the insurer, though theft is just as likely. (c) Mitigate: a continuity plan makes an outage hurt less. (d) Accept, and it should go in the register. (e) Defend: technology makes a takeover less likely.

2. A trotro station's ticket printer jams about twice a year, and each jam costs about GHS 800 in lost sales and repairs. A new printer costs GHS 3,000, would last five years and jam about once every two years, each costing the same. Is it worth buying on these numbers?

    ??? note "Answer"
        ALE before: \(800 \times 2 = 1{,}600\) cedis a year. ALE after: \(800 \times 0.5 = 400\). Yearly cost: \(3{,}000 / 5 = 600\). CBA: \(1{,}600 \,-\, 400 \,-\, 600 = 600\) cedis a year, so yes. But at one jam a year the CBA would be \(800 \,-\, 400 \,-\, 600 = -200\).

3. After a control, a risk's residual score is 8, and the tolerance says anything above 6 needs more treatment. Give two things the organisation can do next, and say what the register must show.

    ??? note "Answer"
        Add another control (to lower the likelihood or the impact), transfer some of the loss, or terminate the activity. Either way the register records the new option, residual score, who decided and the review date.

## Further reading

- [NIST SP 800-39, Managing Information Security Risk](https://csrc.nist.gov/pubs/sp/800/39/final), free; section 3.3 explains accept, avoid, mitigate, share and transfer, with examples
- [NIST SP 800-30 Rev. 1, Guide for Conducting Risk Assessments](https://csrc.nist.gov/pubs/sp/800/30/r1/final), free; how the assessment behind these decisions is done
- [NISTIR 8286, Integrating Cybersecurity and Enterprise Risk Management](https://csrc.nist.gov/pubs/ir/8286/final), free; risk appetite, risk tolerance and risk registers for whole organisations
- [NIST glossary: risk tolerance](https://csrc.nist.gov/glossary/term/risk_tolerance) and [risk appetite](https://csrc.nist.gov/glossary/term/risk_appetite), every NIST definition side by side
