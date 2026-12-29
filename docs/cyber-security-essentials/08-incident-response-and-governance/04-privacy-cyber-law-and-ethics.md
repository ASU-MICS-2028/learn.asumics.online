---
title: "Privacy, cyber law and ethics"
course: cyber-security-essentials
topic: incident-response-and-governance
order: 4
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (guest lecture, checking only; 134:39 privacy against confidentiality; 136:52 to 137:39 the OECD guidelines; 138:35 to 139:38 correction and stated purpose; 141:38 to 143:03 GDPR, Ghana's Data Protection Commission, the data supervisor; 145:50 to 146:40 pseudonymisation, anonymisation, differential privacy; 147:44 to 150:25 computer crime and why it is hard to prosecute; 152:53 to 155:06 Ghana's laws and conventions in order; 155:33 ethics against law; 156:14 four-quadrant model; 160:30 to 161:12 analysing a case; 161:15 professional bodies and their codes, ACM named; the guest's definitions, case, cybercrime structure and case method are not reused)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 1 Friday.md (37:53 to 41:57 confidentiality against privacy)
  - School/Cyber Security Essentials/prosits/labs/Reconnaissance Lab.pdf (Ethical and Safety Guidelines; ethics declaration to be signed by both partners)
  - Constitution of the Republic of Ghana 1992, as amended, Office of the Speaker of Parliament copy, osp.gov.gh/media/Resources/Ghana_Constitution.pdf (article 18(2))
  - Data Protection Act, 2012 (Act 843), dpc.gov.gh/documents/9/Data-Protection-Act-2012-Act-843.pdf (assent 10 May 2012; sections 1, 17, 18(1), 20, 25, 31, 32, 33, 35(1) and (10), 37, 39, 40, 41, 58, 88(1)(a) and (c), 89)
  - Cybersecurity Act, 2020 (Act 1038), csa.gov.gh (assent 29 December 2020; sections 2, 3, 35 to 40, 41, 44, 47(5), 48, 62 to 68, 97 definitions of cybercrime and cybersecurity incident)
  - Electronic Transactions Act, 2008 (Act 772), csa.gov.gh (assent 18 December 2008; section 50; section 130 via Cyber 06-01)
  - WIPO Lex, Convention on Cybercrime (23 November 2001, Budapest, the date it was opened for signature; in force 1 July 2004; Ghana accession 3 December 2018, in force for Ghana 1 April 2019); csa.gov.gh news, Ghana signs the Second Additional Protocol (28 June 2023). The Council of Europe treaty pages refused automated fetches.
  - ACM Code of Ethics and Professional Conduct (adopted 22 June 2018), PDF copy (principles 1.2, 1.6, 2.8, 2.9)
  - scu.edu Markkula Center for Applied Ethics, What is Ethics? (ethics as well-founded standards of right and wrong; being ethical is not the same as following the law)
  - cheatsheetseries.owasp.org Vulnerability Disclosure Cheat Sheet; RFC 9116 (security.txt, April 2022; Contact and Expires required)
  - Cloud Computing 06-04, Cyber 01-01, Cyber 06-01 and SE 07-04 (linked, not repeated)
  - Code run with uv run python3 (Python 3.14.10) on 29 December 2026 on our own Mac (basket_check.py; output in the lesson)
---

# Privacy, cyber law and ethics

## What you'll learn

Where privacy sits in Ghana's law, what a customer can demand of a shop that keeps data on them, and how Ghana's cyber laws fit together. Then how to judge a choice that is legal but wrong, and what to do when a flaw in someone else's system lands in your hands.

## Before you start

[What security protects](../01-security-foundations/01-what-security-protects.md) explains privacy against confidentiality. Cloud Computing's [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) covers Act 843's basics; this lesson builds on it. [Permission first](../06-network-security/01-networks-and-reconnaissance.md#permission-first) gives the law on getting into other people's computers, and [Governance, policies, frameworks and people](03-governance-policies-and-people.md) covers who in an organisation owns these decisions.

This is the law in plain words, not legal advice.

## A card that remembers every basket

Memunatu Mahami runs a supermarket on the main road in Wulugu. In October she started a loyalty card: a customer gives a name and phone number at the till, the card records every item they buy (one point per GH₵ 10), and after each visit a text lists their points and purchases. By December 1,140 customers had one.

Then three things happened in one week.

A malt drinks distributor offered her GH₵ 900 a month for a list of every cardholder who buys a rival's malt, with phone numbers, so its staff could text them offers.

Adisa, a cardholder, asked at the counter what the shop held about her, who had seen it, and why she kept getting texts about nappies.

And Dawda Kassim, a teacher, got his points text on Saturday evening with someone else's name in it, her points, and the last five baskets she had bought. A cashier had typed the wrong card number at the till. What should he do with it, and what does the shop owe her?

## Privacy as a right

Ghana's Constitution protects privacy in article 18(2): "No person shall be subjected to interference with the privacy of his home, property, correspondence or communication except in accordance with law" and as necessary in a free and democratic society for reasons it lists, such as public safety, health and preventing crime.

The article doesn't mention shopping records. The Data Protection Act, 2012 (Act 843) is where the right meets data: section 18(1) says anyone processing personal data must do it without infringing the privacy rights of the **data subject** (the person the data is about), lawfully and reasonably.

## What a basket says

A week of baskets shows who has a baby, who cares for an elderly parent and who drinks. Some of that can reveal health, which Act 843 treats as special personal data (section 37).

The ACM Code of Ethics, from the Association for Computing Machinery, warns about this twice. Principle 1.2 says to analyse the consequences of data aggregation (putting many small records together); principle 1.6 asks professionals to take precautions against re-identifying anonymised data.

Memunatu's first idea was to send the distributor the list with names removed. Seven invented records show why that isn't enough:

```python
import hmac
import hashlib
from collections import Counter

# Invented loyalty records: card number, area, age band, one item bought that week
records = [
    ("WS-0001", "Market side", "30-39", "rice 5kg"),
    ("WS-0002", "Market side", "30-39", "rice 5kg"),
    ("WS-0003", "Market side", "30-39", "rice 5kg"),
    ("WS-0004", "Station road", "20-29", "baby formula"),
    ("WS-0005", "Station road", "40-49", "rice 5kg"),
    ("WS-0006", "Station road", "40-49", "rice 5kg"),
    ("WS-0007", "Clinic road", "60-69", "adult nappies"),
]

# Step 1, pseudonymise: swap each card number for a keyed hash.
# Only the shop holds the key, so only the shop can link a pseudonym back to a card.
key = b"kept-in-the-shop-safe-not-in-the-file"
def pseudonym(card):
    return hmac.new(key, card.encode(), hashlib.sha256).hexdigest()[:10]

shared = [(pseudonym(c), area, age, item) for c, area, age, item in records]
print(shared[3])

# Step 2, count: how many customers share each (area, age band, item)?
groups = Counter((area, age, item) for _, area, age, item in shared)
for combo, k in groups.items():
    print(k, combo, "<- too small" if k < 3 else "<- a group")

# Step 3, what could go out: totals per item, hiding any count under 3
totals = Counter(item for *_, item in shared)
for item, k in totals.items():
    print(item, k if k >= 3 else "fewer than 3")

# ('04581b5639', 'Station road', '20-29', 'baby formula')
# 3 ('Market side', '30-39', 'rice 5kg') <- a group
# 1 ('Station road', '20-29', 'baby formula') <- too small
# 2 ('Station road', '40-49', 'rice 5kg') <- too small
# 1 ('Clinic road', '60-69', 'adult nappies') <- too small
# rice 5kg 5
# baby formula fewer than 3
# adult nappies fewer than 3
```

Save it as `basket_check.py` and run `uv run python3 basket_check.py` (output from our Mac, 29 December 2026). **Pseudonymisation** swaps the identifier for a code only the key holder can link back, so it is still personal data. Step 2 shows the bigger problem: in Wulugu, someone on Station road in their twenties who bought baby formula may be one person everyone knows. **Anonymisation**, where nobody can pick out a person, is hard on detailed rows; totals with small groups hidden (step 3) are far safer.

## What Adisa can ask for

Section 17 of Act 843 lists eight principles, from accountability to "data subject participation"; the [Cloud lesson](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) covers purpose, consent and security. Participation is what Adisa can use at the counter:

- See it. Once she proves who she is, the shop must say what it holds, why, who it may go to and who has had access, within forty days (sections 32 and 35).
- Fix or delete it, if it is inaccurate, excessive, out of date or no longer allowed to be kept (section 33).
- Stop processing likely to cause her unwarranted damage or distress, by notice in writing; the shop must reply within twenty-one days (section 39).
- Require that a decision significantly affecting her isn't based only on automatic processing, with exceptions around contracts (section 41).

The nappy texts fall under section 40: a data controller may not use someone's data for **direct marketing** (advertising aimed at particular people) without their prior written consent, and they can tell it in writing to stop at any time. The Electronic Transactions Act, 2008 (Act 772) adds section 50: no unsolicited electronic messages to a consumer without prior consent, and each commercial message must offer a way to cancel and, if asked, say where the sender got the consumer's details.

If the shop ignores her, she can complain to the **Data Protection Commission** (section 1), which can order it to comply. A shop may appoint a **data protection supervisor**, who meets the Commission's criteria, to monitor its compliance (section 58).

## The distributor's offer

Section 88(1)(a) of Act 843 says a person shall not purchase another person's personal data, so the distributor can't buy the list. Section 89 makes selling or offering to sell it an offence, punishable by a fine of up to 2,500 penalty units, up to five years in prison, or both.

Memunatu offered instead to send the distributor's promotion herself to customers who had ticked a separate "send me offers" box, and to share monthly sales totals of its malt, never a list.

## Cyber law: the Cybersecurity Act and what came before

Act 1038 defines **cybercrime** as the use of cyberspace, information technology or electronic facilities to commit a crime (section 97). One difficulty is borders: the person behind it, the server and the evidence can sit in three different countries, which is why treaties matter.

Ghana's main laws and treaties, with dates from the official texts:

| Year | Law or treaty | What it does |
|---|---|---|
| 2001 | Convention on Cybercrime (Budapest Convention), opened for signature 23 November 2001, in force 1 July 2004 | Common computer crime offences and cooperation on evidence |
| 2008 | Electronic Transactions Act (Act 772), assented 18 December 2008 | Electronic records and signatures, online consumer protection (section 50), offences such as unauthorised access (section 130) |
| 2012 | Data Protection Act (Act 843), assented 10 May 2012 | Personal data rules and the Data Protection Commission |
| 2018 | Ghana accedes to the Budapest Convention, 3 December 2018; in force for Ghana 1 April 2019 | Ghana joins that cooperation |
| 2020 | Cybersecurity Act (Act 1038), assented 29 December 2020 | Sets up the Cyber Security Authority and regulates cybersecurity |

At a high level, Act 1038:

- sets up the Cyber Security Authority (section 2) to regulate cybersecurity, respond to incidents and raise awareness (section 3);
- lets the Minister designate **critical information infrastructure**, systems essential for national security or citizens' economic and social well-being, whose owners take on extra duties (sections 35 to 40);
- sets up national and sector emergency response teams (sections 41 and 44), and requires the person in charge of an institution to report a cybersecurity incident to one within twenty-four hours of detecting it (section 47(5));
- creates online offences against children and on sharing intimate images without consent (sections 62 to 68).

A **cybersecurity incident** is, in the Act, any act or attempt, successful or not, to gain unauthorised access to, disrupt or misuse an information system or its information (section 97). A wrongly addressed text may fit, but the Act doesn't say whether an accidental disclosure counts or define "institution", so whether a small shop must report is a question for the Authority. Licences and the offence of getting into someone else's computer are covered in [Permission first](../06-network-security/01-networks-and-reconnaissance.md#permission-first).

## Legal, ethical, both or neither

The law is the set of rules a court will enforce. Ethics, in the Markkula Center's phrase, rests on "well-founded standards of right and wrong", and the Center adds that being ethical is not the same as following the law. So a choice lands in one of four quadrants, and Memunatu's card gives one of each:

- Legal and ethical: a separate tick box for offers, a stop link in every message, and malt totals for the distributor.
- Legal but unethical: texting offers at 5 a.m. every day to customers who did tick the box, with the stop link in tiny grey text. On our reading that meets sections 40 and 50 on paper, while making stopping as hard as it can be.
- Illegal and unethical: selling the list (section 89).
- Ethical but illegal: a cashier sees on the card screen that an elderly customer on Clinic road now buys a third of the food she used to, and phones the customer's daughter in Tamale out of worry. The aim is kind, but on a plain reading section 88(1)(c) forbids disclosing the information in personal data to another person, and nobody asked the customer. Asking her first keeps the kindness without the breach.

## Reporting a flaw you didn't make

The shop sent its customer's data to Dawda. **Responsible disclosure** (or coordinated disclosure) means telling the owner privately, giving them time to fix it, and only then saying more. What Dawda did:

1. He didn't forward, post or reply to the text.
2. He noted when it came and what it showed, so the shop could trace it.
3. He showed it to Memunatu privately on Monday, then deleted it in front of her.
4. He asked for nothing in return; OWASP's [Vulnerability Disclosure Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html) says never to demand payment before revealing details.
5. He gave her time to fix it. Some policies allow 90 days; a leak of baskets needs days.

If you find a flaw some other way, the ACM Code's principle 2.8 says professionals should not access another's system or data "without a reasonable belief that such an action would be authorized or a compelling belief that it is consistent with the public good", and that "a system being publicly accessible is not sufficient grounds on its own to imply authorization." We found nothing in Acts 772, 843 or 1038 that protects a finder who keeps looking, so stop early.

The owner has duties too. Section 31 of Act 843 required Memunatu to tell the Commission and the customer whose baskets Dawda saw, as soon as reasonably practicable (see the [Cloud lesson](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md)); whether Act 1038's twenty-four-hour report also applies is the question for the Authority above. ACM principle 2.9 says those affected should be told in a timely and clear way. She changed the texts to show points only and had the till read the card number back before saving a sale.

She also published a **security.txt** file (RFC 9116) at `/.well-known/security.txt`, so the next finder knows where to report:

```text
Contact: https://wulugu-saver.example/report-a-problem
Expires: 2027-11-30T23:59:59Z
Policy: https://wulugu-saver.example/disclosure-policy
```

`Contact` and `Expires` are the two fields the RFC requires.

## In the course

Privacy, law and ethics came in a guest lecture in the last class, Lecture 16. The guest set privacy against confidentiality (134:39) and named the Organisation for Economic Co-operation and Development (OECD) privacy guidelines that many national laws draw on (136:52 to 137:39). They covered stating the purpose and letting people correct their data (138:35 to 139:38), the EU's General Data Protection Regulation (GDPR), Ghana's Data Protection Commission and the data supervisor (141:38 to 143:03), and pseudonymisation, anonymisation and differential privacy, which adds random noise to results so no one person's data shows through (145:50 to 146:40). Then came computer crime (147:44 to 150:25), Ghana's laws in order (152:53 to 155:06), ethics against law (155:33), the four-quadrant model applied to a case of finding exposed personal data (156:14), steps for analysing a case (160:30 to 161:12) and professional codes, with the ACM named (161:15). The guest's case and wording aren't reused here. The week 1 Friday lecture had already split confidentiality from privacy (37:53 to 41:57).

The Reconnaissance Lab put the ethics into practice. Pairs could scan only their own laptop, or a partner's with explicit consent, one address at a time, with no exploit or flood scans and no capturing other people's passwords or messages. Both partners had to sign an ethics declaration.

## Revision

**Key points**

- Article 18(2) of the Constitution protects privacy; Act 843 section 18 carries it into data processing.
- Removing names isn't anonymisation; share totals with small groups hidden.
- Data subjects can see, correct and stop uses of their data and refuse direct marketing. Buying or selling it is an offence.
- Act 1038 set up the Cyber Security Authority, response teams and incident reporting. Ghana acceded to the Budapest Convention on 3 December 2018.
- Law and ethics differ. If someone's data reaches you: don't spread it, note what happened, report privately, give time to fix.

**Definitions**

- **Data subject**: the person personal data is about.
- **Pseudonymisation**: replacing identifiers with codes only the key holder can link back; the data stays personal data.
- **Anonymisation**: changing data so no one can pick out a person any more.
- **Direct marketing**: advertising sent to particular people; under Act 843 it needs prior written consent.
- **Cybersecurity incident**: under Act 1038, any act or attempt to gain unauthorised access to, disrupt or misuse an information system or its information.
- **Responsible disclosure**: reporting a flaw privately to the owner and giving them time to fix it before saying more.

**Practice questions**

1. A butcher's shop in Mankarigu runs an app for ordering meat ahead. A customer asks what it holds on her and asks it to delete her order history from three years ago. What must the shop do, and by when?

    ??? note "Answer"
        Check who she is, then tell her what it holds, why and who it may go to, within forty days (section 35). Under section 33 it must delete history it has no authority to keep, or show credible evidence for keeping it. Section 33 sets no deadline, so act promptly.

2. The butcher's app shows staff each customer's pickup times. A customer writes to say a former partner works there and is using the times to follow her, and asks the shop to stop showing them. What does Act 843 give her, and what must the shop do?

    ??? note "Answer"
        Section 39 lets her require, in writing, that it stop processing likely to cause her unwarranted damage or distress. Within twenty-one days it must tell her in writing that it has complied or will, or why not, and the Commission can order it to comply.

3. The butcher's developer finds the app's customer database copied to a file-sharing link that anyone with the link could open for two months. She removes it. The manager says to keep quiet, since nobody seems to have downloaded it. Which quadrant is that, and what does the law ask?

    ??? note "Answer"
        Probably illegal and unethical. If the logs can't rule out a download, there are reasonable grounds to believe the data was accessed, so section 31 requires telling the Commission and the customers as soon as reasonably practicable. Ask the Authority about Act 1038's report too.

## Further reading

- [Data Protection Act, 2012 (Act 843)](https://dpc.gov.gh/regulation/instruments/act-843/), the Commission's page on [your rights](https://dpc.gov.gh/about/your-rights/) and [how to complain](https://dpc.gov.gh/consumer-help/complaints/)
- [Cybersecurity Act, 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) and the [Electronic Transactions Act, 2008 (Act 772)](https://csa.gov.gh/resources/Electronic%20Transactions%20Act.pdf), from the Cyber Security Authority
- [The Constitution of the Republic of Ghana](https://osp.gov.gh/media/Resources/Ghana_Constitution.pdf), Office of the Speaker of Parliament copy (article 18)
- [The Budapest Convention](https://www.coe.int/en/web/cybercrime/the-budapest-convention), Council of Europe
- [ACM Code of Ethics and Professional Conduct](https://www.acm.org/code-of-ethics), especially 1.2, 1.6, 2.8 and 2.9
- [What is Ethics?](https://www.scu.edu/ethics/ethics-resources/ethical-decision-making/what-is-ethics/), Markkula Center for Applied Ethics
- [OWASP Vulnerability Disclosure Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html) and [RFC 9116: security.txt](https://www.rfc-editor.org/rfc/rfc9116)
