---
title: "Ethics in software engineering: a short map"
course: software-engineering-essentials
topic: testing-data-and-ethics
order: 4
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - School/Software Engineering Essentials course outline (topic "Ethical Practice"; week 14, 8 to 12 Dec, reading Gogoll et al. 2021)
  - School/Software Engineering Essentials/Final Project/SEE Fall 2026 Final Project Description.pdf (proposal "Ethical, Legal & Social Considerations"; paper "Ethical analysis/Threat to research validity"; "All data used must comply with ethical standards and privacy guidelines")
  - Gogoll, Zuber, Kacianka, Greger, Pretschner and Nida-Rümelin (2021), Ethics in the Software Development Process, Philosophy & Technology 34, 1085 to 1108, https://doi.org/10.1007/s13347-021-00451-w (CC BY 4.0); read in the arXiv preprint https://arxiv.org/abs/2011.03016 (sections 2, 4.1 to 4.3, 5, 6)
  - ACM Code of Ethics and Professional Conduct (adopted 22 June 2018), https://www.acm.org/code-of-ethics (preamble; principles 1.1 to 4.2; 1.4 on inclusiveness and accessibility), checked against a copy of the ACM PDF
  - github.com/ASU-MICS-2028/se-company-a-capstone decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md (lines 16, 20, 24)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/requirements/ux-and-requirements.md (US-09, line 100, dev branch)
---

# Ethics in software engineering: a short map

## What it is

Wunnam is building a small app for a group of guinea fowl sellers in Nalerigu. Buyers order birds, pay by mobile money, and collect them on market day. Should buyers see each seller's phone number? What happens to a seller who reads Mampruli but not English? If a payment message is lost, who ends up out of pocket: the buyer, or the seller who has already handed over the birds?

Ethics in software engineering is about choices like these. There are two broad ways to handle them: follow a code of conduct, or think the case through as a team. The course's set reading argues for the second.

### Codes of conduct

A code of conduct (or code of ethics) is a written list of principles a profession agrees to follow. The best known in computing is the [ACM Code of Ethics and Professional Conduct](https://www.acm.org/code-of-ethics), adopted in 2018 by the ACM (Association for Computing Machinery). It has four parts.

1. General ethical principles (1.1 to 1.7). Contribute to society and to people's well-being, keeping in mind that everyone affected by computing has a stake in it. Avoid harm. Be honest. Be fair and don't discriminate. Respect other people's work and ideas. Respect privacy. Keep confidences.
2. Professional responsibilities (2.1 to 2.9), among them: aim for high quality, work only where you're competent, ask for and give review, include risks when you assess a system, and build security people can actually use.
3. Professional leadership principles (3.1 to 3.7), among them: keep the public good as the central concern.
4. Compliance (4.1 and 4.2): uphold the code.

The code links straight to accessibility. Under principle 1.4 it says: "Failure to design for inclusiveness and accessibility may constitute unfair discrimination."

### Ethical deliberation

The set reading is Gogoll and colleagues (2021), "Ethics in the Software Development Process: from Codes of Conduct to Ethical Deliberation". Deliberation here means the team reasoning through one specific case: which values are at stake, how they pull against each other, and what you can actually build.

Their argument goes like this. Most codes agree on values such as privacy, transparency and accountability, and few would argue with them. But in a real product the values clash. Their example is location tracking: we might accept that professional athletes give up some privacy to an anti-doping system, and still be appalled if a navigation app tracked ordinary users all the time. A code lists both privacy and transparency and can't tell you where the line falls in your case. The ACM code itself says it "is not an algorithm for solving ethical problems" but "a basis for ethical decision-making".

When a list of values gives no clear answer, the authors say, teams pick whichever value suits what they wanted anyway (cherry-picking), stop caring (indifference), check ethics only once the product is built (ex-post orientation), or go with their gut (gut feeling).

Their fix is to move the thinking inside the development process, done by the developers who understand the system. They call their framework EDAP (Ethical Deliberation in Agile Processes), and they stress that this can't be handed over to a checklist. Whether a product should exist at all is for management and society; the team owns the choices left while building it, and raises the alarm about problems beyond its reach.

### Everyday questions for a team

Questions Wunnam's team could ask while planning a sprint (a short, fixed stretch of work), rather than at the end:

- Privacy. What personal data do we collect, does each item have a purpose, and when do we delete it? A buyer needs to find a seller's stall, not her phone number. Cloud Computing's lesson on [sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) covers Ghana's Data Protection Act, collecting less and keeping data only as long as you need it.
- Accessibility. Who can't use this as designed? A seller who reads Mampruli, an older seller with poor eyesight, someone on a cheap phone with little data. [Designing for people with different needs](../02-user-experience-design/02-inclusive-and-accessible-design.md) covers this in full.
- Who is harmed by a failure? A lost payment message can cost the seller; an app that's down on market day costs everyone. That tells you what to test first ([testing](01-testing-and-quality-assurance.md)) and how much downtime you can live with ([availability and the nines](../06-software-quality/02-availability-and-the-nines.md)).

If the product uses a language model, such as a chatbot that answers buyers, NLP's lesson on [what can go wrong with language models](../../natural-language-processing/04-adapting-llms/05-llm-ethics.md) covers made-up answers, bias and private data leaking.

## In the course

The course outline lists ethical practice as a topic and puts it in week 14 (8 to 12 December), with the Gogoll paper as the reading. No session on it ran.

The final project still asked for ethics: the proposal had to cover ethical, legal and social considerations, the paper needed an ethical analysis (next to threats to validity), and the brief said all data used "must comply with ethical standards and privacy guidelines".

- Company A built Twɛn, a virtual queue for outpatient departments that keeps working offline. Their proposal promised to hash patients' phone numbers for analytics (a hash scrambles a value one way, so you can match it but not read it). Later they dropped the hashing. Their analytics need only ticket and event history, and the numbers are removed 30 days after the service day anyway. They also noted that "A hash of a Ghana mobile number is also easy to reverse by trying all of them, so it would protect less than it seems." [Company A's repo](https://github.com/ASU-MICS-2028/se-company-a-capstone)
- Company B built Nkenten AutoCare, service reminders and checked mechanics for drivers in Accra. One of their user stories reads: "As a driver, I want to share my location only when I choose, so that my privacy is kept." The acceptance criteria let a driver type a neighbourhood instead, with no location prompt. [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Further reading

- [ACM Code of Ethics and Professional Conduct](https://www.acm.org/code-of-ethics), free online, with a short guide under each principle.
- [Ethics in the Software Development Process: from Codes of Conduct to Ethical Deliberation](https://doi.org/10.1007/s13347-021-00451-w) by Gogoll and colleagues (2021), open access. A free [preprint is on arXiv](https://arxiv.org/abs/2011.03016).
- [Data Protection Commission, Ghana](https://dpc.gov.gh), for the law behind the privacy questions above.
