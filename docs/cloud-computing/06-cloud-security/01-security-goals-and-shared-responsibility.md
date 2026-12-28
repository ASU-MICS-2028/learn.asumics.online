---
title: "Security goals and who is responsible for what"
course: cloud-computing
topic: cloud-security
order: 1
video: {type: presenter, youtube: null}
sources:
  - School/Cloud Computing/lectures/week06_lecture.pptx (slides 4 to 6)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 13.md (03:52 to 37:05)
  - School/Cloud Computing/Student_Pack/01_Seminar_Notes.docx (shared responsibility and threat analysis)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/phase-1-overview.md section 9, top risks table)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (docs/ethics.md section 1, risk summary)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-2 (docs/decisions.md D-033)
  - aws.amazon.com/compliance/shared-responsibility-model/
  - learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility
  - docs.aws.amazon.com/lambda/latest/dg/runtimes-update.html (shared responsibility for Lambda runtimes)
  - owasp.org/www-project-top-ten/
  - threatmodelingmanifesto.org (the four questions)
---

# Security goals and who is responsible for what

## What you'll learn

The four goals behind "secure", how to think through what could go wrong, and who does what when your app runs on someone else's cloud.

## Before you start

You should know the service models (IaaS, PaaS, SaaS) from [Service and deployment models](../01-cloud-foundations/02-service-and-deployment-models.md). It helps to have read [The nines, availability maths and disaster recovery](../02-scale-and-failure/02-availability-and-disaster-recovery.md).

## "Amazon handles security now"

Mr Essuman runs four student hostels in Cape Coast. Students book a bed on his website, pay a deposit by mobile money and upload a photo of their student ID; his managers mark payments from a dashboard. Last year a small team moved it all from an office PC to AWS: the API on a virtual machine, bookings in a managed database, ID photos in a storage bucket.

At the handover Mr Essuman was relaxed. "Amazon is the biggest cloud company in the world. Security is their job now."

Two months later a student searches her own name online and finds it in a file called `backup.sql` on his website. One of the team had dumped the whole database into the website's public folder to move it across, and forgot to delete it. Anyone could download every student's name, phone number and payments. The same week, the team notices the virtual machine's Linux hasn't been updated since the day it was built.

Amazon's buildings were never broken into. So whose fault was this, and how would the team have known what to protect in the first place?

## Four security goals

"Is the app secure?" means little until you say secure *in what way*, so it's split into goals. The classic three are the **CIA triad**: confidentiality, integrity and availability. Many add a fourth, accountability.

**Confidentiality** means only the right people and programs can read the data. The downloadable backup is a confidentiality failure. Access control ([Identity and least privilege](./02-identity-and-least-privilege.md)) and encryption ([Encryption and secrets](./03-encryption-and-secrets.md)) protect it.

**Integrity** means data can't be changed without anyone noticing. Someone marks a student's deposit as paid when it wasn't: nothing leaked, but you can no longer trust the books.

**Availability** means the right people can use the system when they need it. The week 6 slides made the point that it's a security question as well as a reliability one, because attackers go after it on purpose. A **denial-of-service attack** floods a service with requests so real users can't get through.

**Accountability** means every action can be traced to whoever did it. When that fake payment turns up, Mr Essuman wants to see that the account `manager.esi` marked it paid at 14:02, not just a row that changed. That needs a personal account for each manager (no shared "hostel" login) and a log of what each account did.

| Goal | The question it answers | A failure | Typical controls |
|---|---|---|---|
| Confidentiality | Who can read this? | A downloadable database backup | Access control, encryption |
| Integrity | Has this been changed? | A deposit marked paid that wasn't | Checksums (a file's fingerprint), edit records |
| Availability | Can people use it right now? | Bookings down on the day results come out | Spare servers, restorable backups, traffic limits |
| Accountability | Who did that? | A change nobody can explain | Personal accounts, activity logs |

Before adding any control, name the goal it serves. One you can't tie to a goal is probably just paperwork.

The goals can pull against each other: encrypt the ID photos with a key only one person holds, and nobody can open them once she leaves.

## Thinking like an attacker

The goals tell you what "broken" means, but not where to look first. For that you do **threat modelling**: working through, on purpose, how your system could be attacked or fail. The Threat Modeling Manifesto boils it down to four questions:

1. What are we working on?
2. What can go wrong?
3. What are we going to do about it?
4. Did we do a good enough job?

### What are we working on?

Draw the system and list the **assets**, the things worth protecting: the bookings and payments, the ID photos, the managers' accounts, and the site being up at all. Then mark the **trust boundaries**, the lines where data passes from a part you trust less to a part you trust more. Every request that crosses one should be checked.

```mermaid
flowchart LR
    subgraph Internet["Internet: trust nobody"]
        S[Student's phone]
        M[Manager's laptop]
    end
    subgraph App["Our app: checks every request"]
        API[Website and API]
    end
    subgraph Data["Data: only the API may touch it"]
        DB[(Bookings database)]
        B[ID photos bucket]
    end
    S -- "books, pays, uploads ID" --> API
    M -- "logs in, marks payments" --> API
    API --> DB
    API --> B
    S -. "the shortcut: backup.sql in the public folder" .-> DB
```

The dotted line is the mistake from the opening. A database copy where the web server hands out files skips the API and every check it makes. Once it's drawn, it looks wrong.

### What can go wrong?

Walk each arrow and ask how someone could abuse it:

- The website: a file or setting left open by mistake, like the backup.
- The booking form: a student types something the app passes straight into a database query, and it runs as a command.
- The managers' logins: a password reused from another site, with no second step such as a code sent to a phone.
- The mobile money callback: the address the payment company calls to say "paid". If the app never checks the call really came from the payment company, anyone can fake one.
- The people: a manager texted for her password "by the IT team".

The first two are on the OWASP Top 10, a free list of the most serious web app risks, and the week 6 slides called settings left wrong by far the most common real cause of cloud breaches.

### What are we going to do about it?

You can't fix everything at once, so you rank. A **risk register** is a table of what could go wrong, how likely it is, how bad it would be, and who will deal with it. A simple version scores likelihood and impact from 1 to 5 and multiplies them:

```python
# A tiny risk register: score = likelihood x impact, each from 1 to 5
risks = [
    # (what could go wrong, goal it hurts, who must act, likelihood, impact)
    ("Database backup left in the website's public folder", "confidentiality", "us", 4, 5),
    ("Manager's password guessed, no second factor", "confidentiality, integrity", "us", 3, 4),
    ("Linux on the API server never updated", "confidentiality, integrity, availability", "us", 3, 4),
    ("Payment marked paid and nobody knows who did it", "integrity, accountability", "us", 2, 3),
    ("Flood at the data centre, no copy anywhere else", "availability", "both", 1, 5),
]

scored = sorted(risks, key=lambda r: r[3] * r[4], reverse=True)
for what, goal, owner, likely, impact in scored:
    print(f"{likely * impact:>2}  {owner:5}  {what} ({goal})")

ours = sum(1 for r in risks if r[2] in ("us", "both"))
print(f"{ours} of {len(risks)} risks need work from us")

# 20  us     Database backup left in the website's public folder (confidentiality)
# 12  us     Manager's password guessed, no second factor (confidentiality, integrity)
# 12  us     Linux on the API server never updated (confidentiality, integrity, availability)
#  6  us     Payment marked paid and nobody knows who did it (integrity, accountability)
#  5  both   Flood at the data centre, no copy anywhere else (availability)
# 5 of 5 risks need work from us
```

The scores are guesses. Their job is to set the order: the backup goes this afternoon, the flood plan can wait. And look at the "who must act" column: Mr Essuman thought most of this list was Amazon's. Even the bottom row is only half Amazon's. Keeping the building dry is theirs, but keeping a copy of the data in a second zone or somewhere else is his.

### Did we do a good enough job?

Check each fix works (try to download the backup), and redo the model when the system changes. No system is ever fully safe, so also plan how you'd recover: backups you've actually restored, for one.

## The shared responsibility model

So who should have caught the backup? Every big provider answers with the **shared responsibility model**: the provider secures some layers, you secure the rest, and where the line falls depends on the service you use. AWS puts it as two phrases:

- Security *of* the cloud is the provider's job: buildings, guards, physical servers, the network gear and links they run, and the **hypervisor** (the software that splits one physical server into many virtual machines).
- Security *in* the cloud is yours: what you build and store there, and how you set it up.

### How the line moves

Each service model hands over a different amount. Here's who looks after each layer:

| Layer | Own server room | IaaS (virtual machine) | PaaS (managed platform) | Serverless (functions) | SaaS (finished software) |
|---|---|---|---|---|---|
| Buildings and hardware | You | Provider | Provider | Provider | Provider |
| Hypervisor and host network | You | Provider | Provider | Provider | Provider |
| Operating system patches | You | You | Provider | Provider | Provider |
| Runtime (Python, Node.js) | You | You | Provider | Provider (by default) | Provider |
| Your code and its libraries | You | You | You | You | Provider |
| Network and firewall settings | You | You | Shared | Shared | Provider |
| Who can sign in, with what rights | You | You | You | You | You |
| Your data, and who can see it | You | You | You | You | You |

Left to right, the provider's share grows, but the last two rows never move. Even on SaaS such as Microsoft 365, if every manager gets an admin account, or a document is shared with "anyone with the link", that's on you.

On **IaaS** (AWS EC2, Azure Virtual Machines) the provider stops at the hypervisor. The operating system inside is yours to patch, which was the hostel team's second problem. When the Spectre and Meltdown processor flaws were made public in 2018, providers updated their hosts and customers were told to update the operating system inside their virtual machines too.

On **PaaS** (Azure App Service, a managed database like Amazon RDS) the provider patches the operating system and runtime. You still own your code, its settings and who can reach it.

With **serverless** functions (AWS Lambda, Azure Functions) there's no server for you to patch. AWS patches Lambda's runtimes by itself by default; if you pin a version (Manual mode) or ship your function as a container image, that job is yours. And you always own the code, the libraries it bundles and the permissions it runs with.

### Where teams go wrong

The week 6 slides put it plainly: most cloud security failures come from the customer's own settings, not from the provider being breached. Mr Essuman's assumption is the commonest road there.

### Choosing a service is a security choice

Every layer you hand over is one you can't forget to patch, so a small team with nobody on call at 2am may be safer on a managed platform. But higher up you get fewer knobs. Pick the highest layer that still gives you the controls you need, and write down why.

## In the course

The week 6 slides taught this (there's no recording), and a late security seminar came back to shared responsibility. The three prosits were a platform linking smallholder farmers with extension officers, telehealth for rural health workers, and a smart-city system for Accra.

- Group 1's planning notes for the farmer app have a "top risks" table: six risks, each with how bad it is, what the team will do, and who owns it. "No HTTPS on the servers" is the only one rated Critical; the plan was Caddy (a web server that gets HTTPS certificates for you) and a domain, trying it on the test server first. [Group 1's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's work on the farmer platform isn't public. For their smart-city flood and waste system, in a draft ethics document (still marked for team review) they listed seven risks, each with its main safeguard and a status. Against "AI sends a wrong or harmful alert" they put a person who approves every alert, a second person for city-wide alerts, and an audit log. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 proposed, in a decision record for their telehealth app, serving the web app as plain files from a private S3 bucket (AWS file storage) that only CloudFront, AWS's content delivery network, may read. One reason given was "nothing to patch". They also wrote down what they chose not to buy: a web application firewall (a filter that blocks common attacks on web requests) at about $8 a month, because there's nothing to protect on public static files. [Group 3's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-2)

## Revision

**Key points**

- Say which goal you mean: confidentiality, integrity, availability or accountability. Every control should protect at least one.
- Threat modelling asks: what are we working on, what can go wrong, what will we do about it, did we do a good enough job.
- Mark the trust boundaries; shortcuts across them are where trouble usually is.
- A risk register ranks risks by likelihood and impact and names who acts on each.
- The provider secures the cloud itself; you secure what you put in it.
- From IaaS to SaaS more layers go to the provider, but your users, their rights and your data are always yours.

**Definitions**

- **Confidentiality**: only the right people and programs can read the data.
- **Integrity**: data can't be changed without the change being noticed.
- **Availability**: the right people can use the system when they need it.
- **Accountability**: every action can be traced to whoever did it.
- **Threat modelling**: working through, on purpose, how a system could be attacked or fail.
- **Trust boundary**: a line where data passes between parts you trust differently.
- **Risk register**: a table of risks with their likelihood, impact, response and owner.
- **Shared responsibility model**: the split of security work between provider and customer, which moves with the service model.

**Practice questions**

1. Which goal is hurt in each case? (a) A hospital's shared drive is encrypted by ransomware. (b) A former employee's account, never switched off, is used to download pay slips. (c) A lab result is changed from "positive" to "negative" and there's no record of who did it.

    ??? note "Answer"
        (a) Availability: the files are there but nobody can use them. (b) Confidentiality: someone who shouldn't read the data did. (c) Integrity, because the data changed unnoticed, and accountability, because nobody can tell who changed it.

2. A start-up moves its app from an EC2 virtual machine to Azure App Service and its files to Google Drive. The founder says, "Now everything is managed, so security is the providers' problem." Name two things that are still the start-up's job.

    ??? note "Answer"
        Any two of: their app code and its libraries; the App Service settings, such as who can reach the app; who has accounts and with what rights; how Drive files are shared ("anyone with the link" is their setting, not Google's); and what data they store.

3. A school runs its results app on one virtual machine. The only person who knows Linux is a teacher who visits twice a term. Should it stay on the virtual machine or move to a managed platform? What would you check first?

    ??? note "Answer"
        A managed platform (PaaS) is likely safer, because the provider takes over operating system and runtime patching, which nobody at the school can do reliably. First check the platform still gives the school control over who signs in and with what rights, keeps access logs, and stores the data where it should be.

## Further reading

- [Shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/), AWS's page on security of and in the cloud
- [Shared responsibility in the cloud](https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility), Microsoft's chart for on-premises, IaaS, PaaS and SaaS
- [Lambda runtime updates](https://docs.aws.amazon.com/lambda/latest/dg/runtimes-update.html), how AWS updates Lambda runtimes and the modes that let you take over
- [OWASP Top 10](https://owasp.org/www-project-top-ten/), the most serious web app risks
- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/), the four questions
- [OWASP threat modelling cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html), a free step-by-step guide
