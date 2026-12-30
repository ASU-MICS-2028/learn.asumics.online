---
title: "Biometric error rates: false accepts, false rejects and the crossover point"
course: information-security-and-incident-response
topic: detection
order: 5
kind: pointer
video: {type: animation, youtube: null}
sources:
  - ProSit 04 lab pack, the biometrics supplement (a short reading set beside the week 8 machine learning lab; its references list ISO/IEC 19795-1, ISO/IEC 30107-1 and 30107-3 and MITRE ATLAS AML.CS0033). Checked only, its wording, worked case, scores and questions not reused
  - pages.nist.gov/800-63-4/sp800-63b.html, Use of Biometrics (FNMR and FMR defined around an acceptance threshold; threshold usually set for low FMR since false non-matches can be retried; FMR alone does not account for active impersonation; biometrics only with a physical authenticator; FMR of one in 10000 or better for all demographic groups under zero-effort impostor attempts; FNMR should be under 5 percent; tested per ISO/IEC 19795-1; fixed threshold; PAD shall for face, should for iris and fingerprint; IAPAR under 0.07 per ISO/IEC 30107-3 clause 13; failed-attempt limits; checking the sensor to catch injection attacks)
  - pages.nist.gov/frvt/html/frvt11.html, FRTE one-to-one verification (FNMR and FMR defined against one threshold; ongoing evaluation open since February 2017; demographic differentials, NIST IR 8429)
  - pages.nist.gov/frvt/html/frvt_pad.html, FATE PAD (ISO/IEC 30107 definition of a presentation attack as quoted by NIST; impersonation and evasion; gummy fingers, replayed photos or video, iris photos and contact lenses; NIST IR 8491 of 20 September 2023 on 82 passive software PAD algorithms)
  - pages.nist.gov/biometrics-edu/presentations/id4africa_nist_biometrics.pdf, slide 20 (FMR and FNMR under matching, FAR and FRR under transactional results, FTE and FTA, APCER and BPCER for attack detection)
  - nist.gov/itl/tted/btg/irex-10-performance-metrics (equal error rates deprecated in IREX 10, thresholds far from those used in practice)
  - csrc.nist.gov/glossary/term/det (detection error tradeoff, FRR against FAR or FNMR against FMR, from NIST SP 800-76-2)
  - MITRE ATLAS AML.CS0033, read in MITRE's own atlas-data repository (dist/v6/ATLAS-2026.12.yaml and the older dist/ATLAS.yaml) because the atlas.mitre.org page renders only in a browser (type Exercise, iProov Red Team, 2024, created 7 November 2025; face-swap video streamed through a virtual camera app on a non-rooted Android phone; evaded face recognition and passive and active liveness checks)
  - iso.org pages for ISO/IEC 19795-1 and 30107-3 refused automated requests (403), so both are described only as NIST cites them
  - Cyber 04-01 and ML 04-02 (linked, not repeated)
---

# Biometric error rates: false accepts, false rejects and the crossover point

## What it is

[Who are you, and what may you do?](../../cyber-security-essentials/04-identity-and-access/01-who-are-you-and-what-may-you-do.md) in Cyber Security Essentials covers biometrics as "something you are" and why NIST allows them only alongside something you have. This page adds how their errors are measured.

A fingerprint reader or face check never gets an exact match. Each time, it measures you a little differently, compares that with the template it stored when you enrolled (signed up), and gives a similarity score. It lets you in if the score clears a threshold, which means it can go wrong in two ways.

### False accepts and false rejects

NIST's face recognition evaluation defines the two rates against one threshold. The false match rate (FMR) is the share of impostor comparisons that score at or above it. The false non-match rate (FNMR) is the share of genuine comparisons that fall below it. You'll also see false accept rate (FAR) and false reject rate (FRR), often used as if they meant the same. A NIST teaching deck separates them: FMR and FNMR count single comparisons of two templates, while FAR and FRR count whole sign-in attempts. The slide also lists failure to acquire, when the sensor doesn't capture a usable sample.

Watch the word "positive". In a detector, a "positive" is an alarm. In biometrics, a "positive" is a match, and a match lets someone in. So a biometric false positive (a false accept) is the error that lets an attacker in, the same as a detector's false negative (a missed attack). A false reject is the one that behaves like a false alarm.

### The threshold trade-off

Raise the threshold and fewer impostors get in, but more real users are turned away. Lower it and the reverse happens. The threshold can't push both rates down at once; only a better sensor or better matching software does that. A plot of one rate against the other across every threshold is a detection error tradeoff (DET) curve, which NIST's glossary ties to weighing security against convenience. [Confusion matrix, precision, recall and imbalanced data](../../machine-learning-essentials/04-evaluating-models/02-precision-recall-and-imbalance.md) teaches the same choice for any classifier.

NIST's 2025 digital identity guidelines (SP 800-63B-4) say the threshold usually favours a low FMR, because a real user who is turned away can try again or use another method. For US government services the system must reach an FMR of one in 10,000 or better for every demographic group, should keep FNMR under 5%, and must use one fixed threshold rather than one per group.

### The equal error rate

As the threshold rises, one rate falls while the other climbs, and at one threshold they meet. The error rate at that meeting point is the equal error rate (EER), and some books call it the crossover error rate (CER). It's handy as a single number for comparing systems (lower is better), but real systems rarely run there. NIST's iris evaluation, IREX 10, deprecates the EER because it reports accuracy at thresholds far from those used in practice. When a vendor quotes one, ask instead for FNMR at the FMR you need.

### Presentation and injection attacks

All those rates come from what NIST calls zero-effort impostors: other people's real fingers or faces, with nobody cheating. A presentation attack is the cheating case. NIST's evaluation page quotes the definition in ISO/IEC 30107, which comes down to showing the sensor a fake or a body part in order to get round the system's rules. Its examples include "gummy" fingers and a photo or video of a face held up to the camera. Presentation attack detection (PAD), often called liveness detection, tries to spot these. SP 800-63B requires PAD for face recognition, and NIST tested 82 software-only face PAD algorithms in [NIST IR 8491](https://doi.org/10.6028/NIST.IR.8491). ISO/IEC standards are paid, so here they appear only as NIST uses them: performance tested under ISO/IEC 19795-1, and PAD tested under ISO/IEC 30107-3.

An injection attack skips the camera and feeds fake video straight into the app. MITRE ATLAS, a knowledge base of attacks on AI systems, records one as case study AML.CS0033. In 2024, in an exercise by iProov's own red team (attackers hired to test defences), the team made live face-swap video from photos of the person they posed as and streamed it through a virtual camera app on an ordinary Android phone with its protections still in place. During a financial app's know-your-customer (KYC) identity check, it got past face recognition and both passive and active liveness checks (passive checks judge the image alone; active ones ask you to move or blink). SP 800-63B says the verifier should check the sensor itself, for example by confirming it is a known sensor.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Nothing in the course files shows a lab or brief task on biometrics, though the ProSit 04 brief itself isn't among those files. The topic came as a supplementary reading in the ProSit 04 lab pack, set around week 8 beside the lab on spotting a beacon with machine learning. The reading set out the error rates used for fingerprint and face checks and compared them with how students were asked to judge their own detector.

## Further reading

- [NIST SP 800-63B-4, Use of Biometrics](https://pages.nist.gov/800-63-4/sp800-63b.html#biometric_use), free, a short, plain statement of why biometrics are a weak factor on their own.
- [NIST FRTE 1:1 Verification](https://pages.nist.gov/frvt/html/frvt11.html), NIST's ongoing face verification results, given as FNMR at fixed FMR.
- [NIST IREX 10 performance metrics](https://www.nist.gov/itl/tted/btg/irex-10-performance-metrics), on why IREX 10 deprecates the EER.
- [MITRE ATLAS AML.CS0033](https://atlas.mitre.org/studies/AML.CS0033), the injection attack case study (the page needs JavaScript to load), or read the entry in MITRE's [atlas-data repository](https://github.com/mitre-atlas/atlas-data).
