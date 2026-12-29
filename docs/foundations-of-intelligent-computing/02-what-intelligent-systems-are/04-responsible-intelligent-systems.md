---
title: "Designing intelligent systems responsibly: a short map"
course: foundations-of-intelligent-computing
topic: what-intelligent-systems-are
order: 4
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - "~/Projects/School/lessons/foundations-outline.md (row 02 04, ruling 6, ethics is a pointer; cross-course links)"
  - "~/Projects/School/lessons/foundations-taught.md (B, ethics and responsible design, READING and PROSIT light; C2 keep-out list)"
  - "KB Details about the PROSIT for the Foundations Seminar.md (brief p2 references 4 and 5; Jedličková abstract, keywords, section 4 headings and section 9 conclusion; De Micco abstract only)"
  - "KB Group Work for Foundations Seminar.md (Seminar One p1, legal and ethical skills, data protection outcomes; Research Findings p5 outcomes 7 and 8; general terms, no names)"
  - "KB PROSIT Capacity Building Group Recording (Transcribed).md L272-357 (legal and ethics kept apart from leadership, data protection, audit and compliance, learning outcomes; no voices used)"
  - "Jedličková A (2025), Ethical approaches in designing autonomous and intelligent systems, a comprehensive survey towards responsible development, AI & Society 40, 2703-2716, doi 10.1007/s00146-024-02040-9 (open access)"
  - "De Micco F et al. (2025), Artificial intelligence in healthcare, transforming patient safety with intelligent systems, a systematic review, Frontiers in Medicine 11, 1522554, doi 10.3389/fmed.2024.1522554 (open access, CC BY)"
  - "UNESCO, Recommendation on the Ethics of Artificial Intelligence, unesco.org/en/artificial-intelligence/recommendation-ethics (read with WebFetch: adopted November 2021 by 193 member states; four values; ten principles); unesdoc copy returned 403 and was not read"
  - "Site pages linked: ML 04-03, NLP 04-05, Cyber 08-04, Cloud 06-04, SE 07-04, Leadership and Ethics 03-03, 03-04, 05-02, 06-02, 07-02"
---

# Designing intelligent systems responsibly: a short map

## What it is

An intelligent system makes or shapes decisions about people: who gets a loan, which complaint is answered first, which patient a nurse checks next. Besides the model, it has an objective, an interface people use, and a loop that keeps feeding it new data ([What an intelligent system is](01-what-an-intelligent-system-is.md)). Each of those parts can harm someone. Designing it responsibly means asking, at every stage, who could be hurt and who has to answer for it.

Other courses on the site already cover most of this, so this page is a map to them.

### What the two set readings say

Anetta Jedličková's 2025 paper in *AI & Society* surveys ways to build ethics into how autonomous and intelligent systems are made. One section walks through the main schools of moral thinking applied to AI: judging an action by its results ([utilitarian ethics](../../leadership-and-ethics/03-ethics-for-hard-choices/03-dirty-hands-and-the-greater-good.md)), by the duties it keeps or breaks (deontological ethics), or by the character it shows (virtue ethics), then approaches that mix them. Her conclusion names practical tools such as ethical assessments, audits, AI ethics certification and risk management, and says trustworthy AI aligns with the OECD's AI Principles (listed in [Responsible AI](../../leadership-and-ethics/06-ai-and-leadership/02-responsible-ai-and-the-eu-ai-act.md#what-responsible-ai-asks-of-a-leader)). Her abstract starts from models that have grown harder to see inside, and argues that ethical checks belong at every stage of building a system and in the organisation's own procedures.

The second reading, by Francesco De Micco and seven colleagues (2025, *Frontiers in Medicine*), is a systematic review (the authors searched published studies by a fixed method and summarised every one that met their rules) of AI and patient safety in hospitals. According to its abstract, machine learning and language processing show promise for spotting adverse events (harm caused by care itself), predicting medication errors, judging who is likely to fall and preventing pressure sores, though problems fitting the tools into hospital work, barriers to putting them in place and a lack of common standards remain.

### UNESCO's Recommendation (2021)

UNESCO's 193 member states adopted the [Recommendation on the Ethics of Artificial Intelligence](https://www.unesco.org/en/artificial-intelligence/recommendation-ethics) in November 2021. UNESCO calls it the first global standard on AI ethics. It rests on four values: human rights and dignity, just and peaceful societies that are connected to each other, diversity and inclusion, and a flourishing environment. Under them sit ten principles. Seven of them are things a designer can act on directly: do no more than the purpose needs and avoid harm, keep it safe and secure, protect privacy and data, treat people fairly and don't discriminate, keep humans overseeing it and deciding, make how it works open and explainable, and make sure someone is accountable for it. Ghana's National AI Strategy says it follows this Recommendation, as [Leading with technology in Africa](../../leadership-and-ethics/07-further-topics/02-leading-with-technology-in-africa.md) explains.

### Where the site covers each part

- Whether a model treats groups of people equally, how to measure that, and why different kinds of fairness can't all hold at once: Machine Learning Essentials, [Fairness and responsible machine learning](../../machine-learning-essentials/04-evaluating-models/03-fairness-and-responsible-ml.md).
- What goes wrong with language models (made-up answers, leaked private data, copied work, energy use) and the habits that lower each risk: Natural Language Processing, [What can go wrong with language models](../../natural-language-processing/04-adapting-llms/05-llm-ethics.md).
- Ghana's Data Protection Act, 2012 (Act 843) and the Cybersecurity Act, and how to judge a choice that is legal but wrong: Cyber Security Essentials, [Privacy, cyber law and ethics](../../cyber-security-essentials/08-incident-response-and-governance/04-privacy-cyber-law-and-ethics.md). For where the data sits and who looked at it, see Cloud Computing's [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md).
- Codes of conduct against thinking a case through as a team: Software Engineering Essentials, [Ethics in software engineering](../../software-engineering-essentials/07-testing-data-and-ethics/04-ethics-in-software-engineering.md).
- Why a leader has to be both ethical and good at the job: Leadership and Ethics, [Ethical and effective](../../leadership-and-ethics/03-ethics-for-hard-choices/04-ethical-and-effective.md).
- AI councils, human oversight and who is to blame when a tool harms a customer: [Governing AI inside a company](../../leadership-and-ethics/05-power-and-governance/02-governing-ai-in-a-company.md).
- Bias as a choice somebody made, and the EU AI Act's risk levels: [Responsible AI: bias, fairness and the EU AI Act](../../leadership-and-ethics/06-ai-and-leadership/02-responsible-ai-and-the-eu-ai-act.md).
- The African Union's and Ghana's AI strategies: [Leading with technology in Africa](../../leadership-and-ethics/07-further-topics/02-leading-with-technology-in-africa.md).

Explaining a decision to the person it affects is covered in [Helping people understand and correct an intelligent system](03-helping-people-understand-it.md).

## In the course

No session in the seminar taught ethics. We met it in two ways. Jedličková and De Micco were two of the readings set with the ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)), in which a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems.

It also ran as a thread through our group's work on that task. At the launch meeting, we put legal and ethical skills on our list of what Ghana's builders would need, kept them apart from leadership, and added data protection and audit and compliance. Our first write-up turned that into learning outcomes about writing data-protection policies and understanding the ethical and legal side of the systems graduates build. Our research later added outcomes on making automated decisions possible to audit and challenge, and on dealing with the legal, privacy and security risks Ghana's data protection law covers.

## Further reading

- [Ethical approaches in designing autonomous and intelligent systems: a comprehensive survey towards responsible development](https://doi.org/10.1007/s00146-024-02040-9), Anetta Jedličková, *AI & Society* 40 (2025), 2703 to 2716. Open access.
- [Artificial intelligence in healthcare: transforming patient safety with intelligent systems, a systematic review](https://doi.org/10.3389/fmed.2024.1522554), Francesco De Micco and colleagues, *Frontiers in Medicine* 11 (2025). Open access.
- [Recommendation on the Ethics of Artificial Intelligence](https://www.unesco.org/en/artificial-intelligence/recommendation-ethics), UNESCO, 2021. The page lists the values and principles and links the full text.
