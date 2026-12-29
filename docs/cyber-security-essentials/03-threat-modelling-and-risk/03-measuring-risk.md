---
title: "Measuring risk: likelihood, impact and Whitman's formula"
course: cyber-security-essentials
topic: threat-modelling-and-risk
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (03:49 to 41:10 overall; 04:02 to 05:51 identification, assessment, control; 06:52 to 08:19 risk never zero, residual risk and appetite; 08:59 deck left to read; 10:24 to 12:50 the general formula; 18:37 to 19:09 the textbook formula, spoken numbers muddled, not used; 19:39 to 19:59 the scale is your choice; 20:24 to 27:23 valuing assets; 33:14 to 34:22 how often to reassess; 40:50 to 41:10 NIST RMF)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 6.md (53:19 likelihood x impact; 53:43 muddled number, not used; 69:03 to 69:59 a 5 and a 5 scoring 25, residual risk)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 1 Presentations.md (48:22 where a score came from; 64:49 to 65:08 severity versus priority)
  - School/Cyber Security Essentials/lectures/L05 Risk Management deck (slides 8 to 10, 41 to 66, 81 to 87)
  - School/Cyber Security Essentials/lectures/Threat Modelling Process deck (slides 9 and 10)
  - School/Cyber Security Essentials/prosits/2/Threat Modelling and Risk Analysis Lab (Part D, shape only)
  - NIST SP 800-30 Rev. 1 (section 2.3.2 assessment approaches; Appendix I, Tables I-2 and I-3)
  - NIST IR 8286A Rev. 1 (SLE and ALE)
  - Whitman and Mattord, Principles of Information Security (cited only, for SLE, ARO and ALE)
---

# Measuring risk: likelihood, impact and Whitman's formula

## What you'll learn

How to score a risk from how likely it is and how bad it would be, how a risk matrix turns the scores into a priority, how Whitman's formula brings in current controls and doubt, what residual risk is, and how the money version (SLE, ARO and ALE) works.

## Before you start

[What security protects](../01-security-foundations/01-what-security-protects.md) explains asset, threat, vulnerability and control. [Threat modelling with STRIDE](01-threat-modelling-and-stride.md) and [Data flow diagrams and trust boundaries](02-data-flow-diagrams-and-trust-boundaries.md) find the threats this lesson scores. Cloud Computing's [Security goals and who is responsible for what](../../cloud-computing/06-cloud-security/01-security-goals-and-shared-responsibility.md) built a small likelihood times impact register. What to do about each risk once it's scored is [Treating risk](04-treating-risk.md).

## Five worries at the lab

Zenabu Iddrisu is a medical laboratory scientist who runs a small diagnostic lab in Walewale, with two technicians and a receptionist. Patients bring a doctor's request form, give blood or urine, and come back in the afternoon for a printed result. Patients who can't come back get their result by text.

A desktop beside the blood analyser runs the analyser's software, an old version that only works on a copy of Windows the maker no longer updates. A laptop at reception holds the patient register: a spreadsheet of every patient's name, phone number, tests and results. Each evening a technician carries the day's results from the desktop to the laptop on a USB stick, the same stick he uses at the photocopy shop.

Zenabu's list of worries:

1. A sample labelled with the wrong patient's number, so a result is filed under someone else. It happened twice last year, both on busy Mondays.
2. The reception laptop stolen. It sits near the door.
3. A power surge killing the analyser's desktop. There's no surge protector, and the lights flicker most evenings.
4. Malware on the USB stick reaching the desktop, which gets no security updates.
5. A result texted to a number the patient no longer uses, because they changed phones and the register still has the old one.

She can't fix all five this year. Which first, and how does she show her reasoning to her business partner, who says the answer is obviously "buy a new laptop"?

## The wrong way: rank by how bad it feels

Her partner ranks by damage alone. A stolen laptop exposes every patient at once, so it goes top; a mislabelled sample "only" affects two patients, so it goes near the bottom. But mislabelling happened twice last year, and the laptop has never gone missing. Sorting by damage alone spends the money on the rare thing while the common one keeps happening. You need two numbers for every risk.

## Likelihood and impact

**Likelihood** is how probable it is that the harm actually happens in a period, usually a year. **Impact** is how much harm it does when it happens.

The course deck, following Whitman and Mattord's textbook, builds each from two pieces:

- Loss frequency (likelihood) is the chance a threat comes at all, times the chance it succeeds against the controls you already have.
- Loss magnitude (impact) is the asset's value times the share of it you'd lose. A surge might wreck the whole desktop or only corrupt one day's files.

$$
\text{risk} = \text{likelihood} \times \text{impact}
$$

## Scoring on a scale

Most small teams score on a short scale. Ordered levels such as "rare" up to "almost certain" make a **qualitative** assessment. Measured numbers, such as money and real probabilities, make a **quantitative** one. NIST SP 800-30 calls numbered scales like the one below, which sit between the two, semi-quantitative.

A 1 to 3 scale is quick to agree on; a 1 to 5 scale gives more room to tell risks apart. The course deck uses five likelihood levels and six for consequence. Whatever the size, each level needs a written meaning, so two people scoring the same risk land on the same number. Zenabu's:

| Score | Likelihood | Impact |
|---|---|---|
| 1 | Less than once in ten years | A nuisance, fixed within the hour |
| 2 | About once in five to ten years | A day of disruption or a small cost |
| 3 | About once in one to five years | Several patients affected, or a few days lost |
| 4 | Once or twice a year | Many patients affected, a complaint to a regulator, or a week lost |
| 5 | Three or more times a year | The lab closes for weeks, or a patient comes to harm |

She scores each worry and multiplies:

| Risk | Likelihood | Impact | Score |
|---|---|---|---|
| Sample mislabelled, result filed under the wrong patient | 4 | 3 | 12 |
| Malware on the USB stick reaches the analyser computer | 3 | 4 | 12 |
| Reception laptop stolen | 2 | 5 | 10 |
| Power surge kills the analyser computer | 3 | 3 | 9 |
| Result texted to a patient's old number | 2 | 4 | 8 |

The stolen laptop is now third. A table like this, with what you'll do about each risk and who owns it added later, is a **risk register**.

## The risk matrix

A **risk matrix** is a grid of likelihood against impact where each cell gives a risk level, usually a word and a colour, so a manager can see priorities at a glance. Zenabu's uses the product, banded 1 to 4 Low, 5 to 9 Medium, 10 to 14 High and 15 to 25 Extreme:

| Likelihood \ Impact | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 5 | Medium | High | Extreme | Extreme | Extreme |
| 4 | Low | Medium | High | Extreme | Extreme |
| 3 | Low | Medium | Medium | High | Extreme |
| 2 | Low | Low | Medium | Medium | High |
| 1 | Low | Low | Low | Low | Medium |

The bands are her choice, and published matrices can differ a lot on things that are rare but terrible. In the course deck's matrix, the worst consequence level is Extreme even when its likelihood is Rare. In NIST SP 800-30's (Table I-2), a Very High impact with Very Low likelihood is only Low. Write down which you used. NIST also names the weakness of short scales: with few levels it's hard to tell risks apart (Zenabu has two 12s), and experts can score the same risk quite differently unless each level is clearly defined.

## Whitman's formula

A matrix ignores the protection already in place and how sure Zenabu is of her numbers. The deck gives two forms of a formula from Whitman and Mattord's textbook that take both into account.

### First form: frequency, magnitude and uncertainty

$$
R = (\text{loss frequency} \times \text{loss magnitude}) + \text{uncertainty}
$$

The uncertainty is a percentage of the first part: if you're 75% sure of your estimates, add 25%.

Take the reception laptop. Zenabu values it, with the register, at 80 on a scale of 0 to 100. Only the organisation can say what an asset is worth to it, as the lecture stressed (20:24 to 27:23). She puts the chance that someone tries to take it this year at 0.3, and the chance a try succeeds at 0.4, since it goes in a locked drawer at night. A theft would lose about 90% of the asset (the paper request forms survive).

$$
(0.3 \times 0.4) \times (80 \times 0.9) = 0.12 \times 72 = 8.64 \qquad R = 8.64 + 0.25 \times 8.64 = 8.64 + 2.16 = 10.8
$$

### Second form: R = P × V × (1 − CC + UK)

The deck labels this one Whitman's risk formula:

$$
R = P \times V \times (1 - CC + UK)
$$

- \( P \) is the probability that the attack or threat happens.
- \( V \) is the value of the asset to the organisation.
- \( CC \) is the fraction of the risk that current controls already deal with.
- \( UK \) is the uncertainty of knowledge, the fraction you don't know. If you're 75% sure, \( UK = 0.25 \).

Controls pull the risk down; uncertainty pushes it back up. When an asset has several weaknesses, work out each and add them.

Zenabu values the analyser's desktop at 70, with \( UK = 0.25 \). It has two weaknesses:

- A damaging surge: \( P = 0.3 \) a year, nothing in place, so \( CC = 0 \).
- Malware from the USB stick: \( P = 0.2 \) a year. The technician scans the stick with the laptop's antivirus first, which she reckons deals with 30% of it, so \( CC = 0.3 \).

$$
R_{\text{surge}} = 0.3 \times 70 \times (1 - 0 + 0.25) = 21 \times 1.25 = 26.25
$$

$$
R_{\text{USB}} = 0.2 \times 70 \times (1 - 0.3 + 0.25) = 14 \times 0.95 = 13.3
$$

The desktop's risk is \( 26.25 + 13.3 = 39.55 \). Two thirds of it is the flickering power. A new laptop would touch neither.

The same sum in Python, which also runs the changes in the next section:

```python
# Whitman: R = P x V x (1 - CC + UK), added up over an asset's weaknesses
def whitman(value, weaknesses, uk):
    return sum(p * value * (1 - cc + uk) for p, cc in weaknesses)

desktop = 70  # Zenabu's value for the analyser's desktop, out of 100
uk = 0.25     # she is about 75% sure of her numbers
before = whitman(desktop, [(0.3, 0.0), (0.2, 0.3)], uk)  # (P, CC): surge, USB
after = whitman(desktop, [(0.3, 0.8), (0.2, 0.5)], uk)
print(f"Desktop risk before: {before:.2f}, after: {after:.2f}, appetite: 25")

# Desktop risk before: 39.55, after: 19.95, appetite: 25
```

## Residual risk and risk appetite

**Residual risk** is what's left after your controls are in place. The lecture said risk can never be made zero (06:52 to 08:19), so the aim is to bring what remains within what the organisation can live with. That limit is the **risk appetite**. Zenabu, as owner, sets hers: no single asset should score above 25.

She plans two changes. A UPS (a surge protector with a battery, which also rides out short power cuts) raises the surge control to \( CC = 0.8 \). A USB stick kept only for moving results, which never goes to the photocopy shop, raises the malware control to \( CC = 0.5 \).

$$
R_{\text{surge}} = 0.3 \times 70 \times (1 - 0.8 + 0.25) = 9.45 \qquad R_{\text{USB}} = 0.2 \times 70 \times (1 - 0.5 + 0.25) = 10.5
$$

The residual risk is \( 9.45 + 10.5 = 19.95 \), under her appetite of 25. Even with perfect controls (\( CC = 1 \)) the bracket stays at \( 0.25 \), so on this formula residual risk can't reach zero while there's doubt in the numbers.

```mermaid
flowchart LR
    A["Find threats<br/>(STRIDE, data flows)"] --> B["Score likelihood<br/>and impact"]
    B --> C["Risk level<br/>(matrix or formula)"]
    C --> D{"Above the<br/>risk appetite?"}
    D -->|Yes| E["Treat it<br/>(next lesson)"]
    E --> F["Score the<br/>residual risk"]
    F --> D
    D -->|No| G["Record, monitor,<br/>review later"]
```

How often to go round this loop is the organisation's call too; the lecture suggested every six months to a year for a smaller organisation (33:14 to 34:22).

## Money: SLE, ARO and ALE

Scores can't say whether a UPS is worth its price; for that you need money. Three figures are standard in security risk textbooks, Whitman and Mattord's among them; NIST IR 8286A Rev. 1 uses SLE and ALE in the same sense. The course deck names only ARO, as another name for loss frequency.

The single loss expectancy (SLE) is what one incident costs: the asset's value in money times the **exposure factor**, the share of it you'd lose. The annualised rate of occurrence (ARO) is how many times a year you expect it; three times in ten years is 0.3. The annualised loss expectancy (ALE) is the average cost per year.

$$
\text{SLE} = \text{asset value} \times \text{exposure factor} \qquad \text{ALE} = \text{SLE} \times \text{ARO}
$$

Zenabu prices two risks, using the laptop's loss frequency from above as its ARO:

| Risk | SLE | ARO | ALE |
|---|---|---|---|
| Laptop stolen (a new laptop GH₵ 6,000, plus GH₵ 3,000 of staff time rebuilding the register) | GH₵ 9,000 | 0.12 | GH₵ 1,080 |
| Sample mislabelled (two free repeat tests, calling both patients back, staff time) | GH₵ 700 | 2 | GH₵ 1,400 |

A patient handed someone else's test result suffers harm that GH₵ 700 doesn't measure, and Ghana's [Data Protection Act, 2012 (Act 843)](https://dpc.gov.gh/regulation/instruments/act-843/) makes a leaked health result a legal matter too (Cloud Computing's [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) explains it). NIST SP 800-30 warns that quantitative results lose their rigour when guesses are buried inside them. So many teams use money for what they can price and a scale for the rest. Whether a control pays for itself is the sum in [Treating risk](04-treating-risk.md).

## In the course

Lecture 7 (03:49 to 41:10) taught this as a quick pass over the risk management deck, leaving the detail for us to read (08:59). It went through identification, assessment and control, with threat modelling as part of assessment (04:02 to 05:51); residual risk and appetite (06:52 to 08:19); and likelihood times impact, refined into frequency times magnitude plus uncertainty (10:24 to 12:50). Asked whether there's a standard bar for "too high", the lecture said you choose your own scale and threshold (19:39 to 19:59). It then covered valuing assets, how often to reassess and the NIST Risk Management Framework (40:50 to 41:10).

Lecture 6 met likelihood times impact (53:19), and later called a 5 and a 5, scoring 25, high-high, with residual risk the step after controls (69:03 to 69:59).

In the threat model and risk analysis lab, in pairs, we threat-modelled a student mobile banking app, scored each threat's likelihood and impact on a three-point scale, multiplied them, classed each risk as low, medium or high, and justified our top three. ProSit 1, a confusing Monday morning at a fictional Ghanaian label and logistics company, asked for ranked risks. In the presentations one group was asked to show that its score came from likelihood and impact (48:22), and another separated severity from priority (64:49 to 65:08).

## Revision

**Key points**

- Risk combines likelihood (how probable in a period) with impact (how much harm). Ranking by impact alone overlooks common, smaller losses.
- Scales (1 to 3, 1 to 5) need a written meaning for each level. A risk matrix turns the two scores into a level; organisations band them differently, so say which you used.
- Whitman's formula, \( R = P \times V \times (1 - CC + UK) \), takes off what current controls deal with and adds back what you don't know. Add up the risk for each weakness of an asset. What's left after controls is the residual risk; if it's above the risk appetite, treat it further.
- ALE \( = \text{SLE} \times \text{ARO} \) is the average yearly cost of a risk. Some harms can't be priced fairly.

**Definitions**

- **Likelihood**: how probable it is that a threat happens and succeeds within a period, usually a year.
- **Impact**: how much harm an incident does, often the asset's value times the share lost.
- **Qualitative assessment**: scoring risk with ordered levels such as low, medium and high.
- **Quantitative assessment**: scoring risk with measured numbers such as money and probabilities.
- **Risk matrix**: a grid of likelihood against impact that gives each combination a risk level.
- **Risk register**: a table of risks with their scores, levels, owners and planned responses.
- **Residual risk**: the risk that remains after controls are in place.
- **Risk appetite**: how much risk an organisation is willing to accept.
- **Annualised loss expectancy (ALE)**: the expected yearly cost of a risk, single loss expectancy times annualised rate of occurrence.

**Practice questions**

1. A carpentry workshop in Saboba scores two risks on a 1 to 5 scale. The card machine's power pack fails: likelihood 4, impact 2. A night break-in takes the office computer and its backup drive: likelihood 1, impact 5. Using Zenabu's bands, which ranks higher? What might change with a matrix like the course deck's?

    ??? note "Answer"
        The power pack scores \( 4 \times 2 = 8 \) and the break-in \( 1 \times 5 = 5 \), both Medium, so the power pack ranks higher. If 5 is the worst level, like the deck's Doomsday, the break-in is Extreme even at Rare and jumps above the power pack (High).

2. A shoe shop in Wulensi values the laptop that holds its stock and orders at 80. Theft of the laptop has probability 0.4 a year, and current controls deal with 60% of it. The owner is 85% sure of these numbers. Work out the risk with Whitman's formula. Then work it out if the controls were perfect.

    ??? note "Answer"
        \( R = 0.4 \times 80 \times (1 - 0.6 + 0.15) = 32 \times 0.55 = 17.6 \). With perfect controls, \( CC = 1 \): \( R = 32 \times (1 - 1 + 0.15) = 4.8 \). The 4.8 is the part left by the owner's uncertainty, which no control removes.

3. A barbering shop in Chamba has two worries. Its solar inverter is worth GH₵ 15,000; a lightning strike nearby would ruin about 30% of it, and the owner expects one about every four years. Its hair clippers cost GH₵ 600 a set, and a set goes missing about three times a year. Work out the SLE, ARO and ALE for each. Which costs the shop more per year?

    ??? note "Answer"
        Inverter: SLE \( = 15{,}000 \times 0.3 = \) GH₵ 4,500, ARO \( = 1/4 = 0.25 \), ALE \( = 4{,}500 \times 0.25 = \) GH₵ 1,125 a year. Clippers: SLE = GH₵ 600 (the whole set is lost), ARO = 3, ALE \( = 600 \times 3 = \) GH₵ 1,800 a year. The clippers cost more per year, though lightning is the bigger single blow.

## Further reading

- [NIST SP 800-30 Rev. 1: Guide for Conducting Risk Assessments](https://csrc.nist.gov/pubs/sp/800/30/r1/final), free; section 2.3.2 compares qualitative, quantitative and semi-quantitative approaches, and Appendices G to I hold example likelihood, impact and risk scales
- [NIST IR 8286A Rev. 1: Identifying and Estimating Cybersecurity Risk for Enterprise Risk Management](https://csrc.nist.gov/pubs/ir/8286/a/r1/final), which uses single and annualised loss expectancy
- [NIST SP 800-37 Rev. 2: Risk Management Framework](https://csrc.nist.gov/pubs/sp/800/37/r2/final), the framework the lecture pointed to
- [NIST Risk Management project page](https://csrc.nist.gov/projects/risk-management), an overview with links to the related guides
- [Ghana's Data Protection Act, 2012 (Act 843)](https://dpc.gov.gh/regulation/instruments/act-843/), the Data Protection Commission's page for the law
