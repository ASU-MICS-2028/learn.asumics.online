---
title: "Service and deployment models: IaaS, PaaS, SaaS and public, private, hybrid"
course: cloud-computing
topic: cloud-foundations
order: 2
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 2.md (59:59 to 95:09)
  - School/Cloud Computing/lectures/week01_lecture.pptx (slides 10 to 15)
  - School/Cloud Computing/lectures/week02_lecture.pptx (slide 23)
  - School/Cloud Computing/Complete/prosit 1/week02_lab_Students.docx
  - School/Cloud Computing/final exam/index.html (cloud basics)
  - NIST SP 800-145, The NIST Definition of Cloud Computing
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/adr/0034-mobile-money-with-paystack.md)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (README, amplify.yml, infra/modules/frontend/main.tf)
---

# Service and deployment models: IaaS, PaaS, SaaS and public, private, hybrid

## What you'll learn

The three ways cloud computing is sold (IaaS, PaaS and SaaS), what you still have to look after in each, and how to mix them in one system. Then the four ways a cloud can be set up (public, private, hybrid and community), and why a bank or a hospital might not pick the cheapest one.

## Before you start

Read [What cloud computing is](01-what-is-cloud-computing.md) first. It explains the NIST definition and the five traits every cloud service shares, like paying only for what you use. This lesson takes that for granted and looks at the different shapes a cloud service can take.

## Three weeks to build a farmer app

Say your team has three weeks to get an app online for smallholder farmers. Farmers register on their phones, check market prices and pay for seeds and fertiliser with mobile money.

One way to do it: rent a virtual server, install Linux on it, install a database, write the app, and then write your own payment system that connects to each mobile network separately.

By week three you're still patching Linux and waiting for every network to approve your payment code, and the app farmers see is half done.

The cloud sells computing in several shapes, from a bare machine to finished software. So which parts should you build, and which should you rent ready-made?

## Who looks after what

Any running app sits on a stack of layers: physical servers, then virtualisation (software that splits one physical server into several virtual ones), then the operating system (OS) such as Linux, then the runtime your code needs (Node.js, Python and so on), then your code and your data. Someone has to install, patch and fix every layer. The service models are different answers to "who?".

| Layer | Your own server room | IaaS | PaaS | SaaS |
|---|---|---|---|---|
| Data | you | you | you | you (what you put in) |
| Application code | you | you | you | provider |
| Runtime | you | you | provider | provider |
| Operating system | you | you | provider | provider |
| Virtualisation | you | provider | provider | provider |
| Servers, storage, network | you | provider | provider | provider |

Move one column to the right and the provider takes over another layer or two. You can tune less, but you also have less to fix when something breaks, and your app reaches users sooner.

Your data never leaves the "you" column, even with SaaS.

### A kitchen way to think about it

You're feeding 200 guests at a family event.

- Own server room: you buy the pots, the gas cylinders and the canopy, and cook at home.
- IaaS: you hire a kitchen with stoves and gas already connected. You bring the ingredients, the recipe and the cooks, and you clean up.
- PaaS: you give a caterer your family's jollof recipe and the rice. They cook it in their kitchen, with their staff, and scale up if more guests turn up.
- SaaS: you buy ready plates from a chop bar. You choose from their menu and pay per plate. If you wanted less pepper, too bad.

## IaaS: rent the machine

**Infrastructure as a service (IaaS)** gives you virtual machines, storage and networks. You ask for a machine with, say, 2 CPUs and 4 GB of memory, choose an OS image, and a few minutes later you can log in to it. Amazon EC2, Azure Virtual Machines and Google Compute Engine are the best-known examples.

From the moment it boots, the OS is yours. Picture a serious security flaw in Linux announced tomorrow morning. The provider fixes its own physical servers. Your virtual machine stays open until you log in, install the update, restart it and check your app came back up. If you run ten machines, you do it ten times. A later lesson on security calls this split the shared responsibility model.

In return you can install and tune anything, and a plain Linux machine is fairly easy to move to another provider.

In our second week's lab, each team built one Ubuntu virtual machine by hand and logged in to it over SSH (a secure way to type commands on a remote computer from your own).

## PaaS: hand over your code

**Platform as a service (PaaS)** looks after the OS and the runtime for you. You send it your code, often straight from GitHub, and it gets the code running and starts extra copies when more people use the app. There's no server for you to log in to.

AWS Elastic Beanstalk, Azure App Service and Google App Engine are PaaS. Website hosts like AWS Amplify Hosting, which take your app's files and put them online, work in a similar way, and so do managed databases like Amazon RDS, which give you a database to fill with tables while AWS installs, patches and backs up the database software. AWS doesn't label them PaaS, but they fit the same pattern: you hand over code or data, and AWS runs the servers underneath.

The platform decides which runtime versions you can use: if it only offers Node.js 20 and your library needs Node.js 18, something has to change. Each hour of computing can also cost more than on a bare virtual machine, since you're paying for the provider's upkeep too.

## SaaS: use the finished thing

**Software as a service (SaaS)** is finished software that you sign up for and use. Gmail, Microsoft 365 and Zoom are SaaS. You configure it (users, settings, branding) and put your data in. Everything underneath, including the code, belongs to the provider.

For people building systems, SaaS often comes as an API (a set of addresses your code can send requests to and get answers back from) rather than a website. A mobile money payment provider is a good example. You send it a request saying "charge this number GH₵ 50", and it does the rest. The provider has already won every network's approval and built its fraud checks; your own version would eat the whole project.

You can't change how a SaaS product works inside. Your data fits its shape, its security team stands in for yours, and it sets the price. If it's breached, your data goes with everyone else's.

## Mixing models in one system

A real system rarely uses one model for everything. Go back to the farmer app and choose for each part:

```mermaid
flowchart TB
    subgraph SaaS["SaaS: use a finished service"]
        P["Mobile money payments<br/>(a payment provider's API)"]
        S["SMS sign-in codes<br/>(an SMS provider's API)"]
    end
    subgraph PaaS["PaaS, or services that work like it"]
        W["The web app farmers open<br/>(a website hosting service)"]
        D["The database<br/>(a managed database)"]
    end
    subgraph IaaS["IaaS: run it yourself"]
        A["The API with your business rules<br/>(on virtual machines you manage)"]
    end
    W --> A
    A --> D
    A --> P
    A --> S
```

The API holds the rules that make your app different, like how a farmer's record syncs after a day offline. You want full control there, so IaaS makes sense. The database is important but ordinary, so let the provider patch and back it up. Payments and SMS are solved problems, so buy them.

### Getting stuck: vendor lock-in

**Vendor lock-in** is when leaving a provider would take so much work or money that, in practice, you stay.

It comes in degrees. Say Group 3 wanted to move their farmer web app off AWS Amplify. The app itself is easy: their build command produces a folder of ordinary files, and almost any host can serve files. The rest takes more work. The build steps live in `amplify.yml`, a file only Amplify reads. A rule that sends every page address to the app's main page is written in Amplify's own format. Their custom web address and its security certificate were set up through AWS too. Each piece is easy to redo, but someone has to find it first.

Lock-in gets serious when a service has nothing like it elsewhere, so moving means rewriting your app. That can be a fair price for weeks saved, as long as your team chose it and noted why.

## Where the cloud lives: deployment models

The service models say what you rent. The deployment models say who shares the hardware it runs on. NIST names four.

### Public cloud

A **public cloud** is open to anyone who signs up and pays. AWS, Azure and Google Cloud are public clouds, and customers share the same pool of hardware (the resource pooling trait from [the first lesson](01-what-is-cloud-computing.md)).

You need no hardware of your own, so most start-ups and student projects live here.

### Private cloud

A **private cloud** is used by one organisation only. It works like a cloud inside, but nobody outside shares the hardware. It might sit in the organisation's own data centre, or a provider might run it for them on separate hardware.

Banks and hospitals often choose private clouds for their most sensitive data. They usually do it for control and to satisfy the law; public clouds are generally well secured. A private cloud is also not always cheaper. You pay for all the hardware whether you use it or not, which is the thing the cloud was meant to save you from.

### Hybrid cloud

A **hybrid cloud** joins two or more of the other kinds (usually public and private) so data and apps can move between them.

A bank might keep its record of every account balance on a private cloud in its own data centre and run its marketing website on a public cloud. When the private cloud runs short, say at month end, it can send the extra work to the public cloud. NIST calls that "cloud bursting". Many providers, AWS included, also use "hybrid" more loosely for a public cloud joined to ordinary on-premises servers.

### Community cloud

A **community cloud** is shared by a group of organisations with the same needs, such as the same security rules or the same laws to follow. A group of hospitals might share one built for health records and split the cost.

### Hybrid is not multi-cloud

Hybrid joins different kinds of cloud, like public and private. **Multi-cloud** means using more than one public provider, say AWS for most things and Google Cloud for one service. It lowers lock-in, but your team has to learn and run two sets of tools. Most people now call two public providers multi-cloud, not hybrid.

## How we learnt this

We covered this in the first week's lecture. Part of it was a short class discussion: which model should a bank use for a new product with a tight deadline, and what changes with more time? The lecturer said the point all semester was explaining the trade-off, not picking the "right" model.

## In the course

The first prosit asked us to build a platform for smallholder farmers: registration that works with weak or no mobile signal, market prices and mobile money payments. Every group had to choose and justify its cloud set-up.

- Group 1 needed farmers to pay with mobile money. Instead of connecting to MTN MoMo, Telecel and AirtelTigo one at a time (three integrations, three approvals and three test setups, in their words), they used Paystack, one provider with one API for all three networks, running in test mode. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's work on the first prosit isn't public.
- Group 3 mixed models much like the diagram above. Their API runs in Docker (a tool that packs an app with everything it needs to run) on EC2 `t3.micro` virtual machines, which is IaaS. Their web app is hosted on AWS Amplify and their data is in a PostgreSQL 16 database on Amazon RDS, two services that work like PaaS. Sign-in codes go out by SMS through Nalo Solutions, with Arkesel as a fallback. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- IaaS, PaaS and SaaS differ in who looks after each layer. Further along, you control less and maintain less.
- In IaaS you patch the OS inside your virtual machine. The provider looks after the hardware and virtualisation.
- In PaaS you bring code and data; the provider runs the OS and runtime and scales your app.
- In SaaS you configure and use finished software, and live with how it's built, protected and priced.
- Real systems mix models, one choice per part. Buy what's already solved, like payments, and control what makes your system different.
- Lock-in comes in degrees. Accept it as a team decision, with the reason written down.
- Pick a deployment model by who may share the hardware. Hybrid is not the same as multi-cloud.

**Definitions**

- **IaaS (infrastructure as a service)**: renting virtual machines, storage and networks; you manage everything from the OS up.
- **PaaS (platform as a service)**: a platform that runs your code for you; you manage the code and data.
- **SaaS (software as a service)**: finished software or an API you sign up for; you only configure it and supply data.
- **Vendor lock-in**: when leaving a provider would take so much work or money that, in practice, you stay.
- **Public cloud**: cloud hardware open to anyone who pays, shared between customers.
- **Private cloud**: cloud hardware used by one organisation only.
- **Hybrid cloud**: two or more kinds of cloud joined so data and apps can move between them.
- **Community cloud**: a cloud shared by organisations with the same security or legal needs.
- **Multi-cloud**: using more than one public cloud provider.

**Practice questions**

1. A friend runs a web app on an Amazon EC2 virtual machine. A security flaw is announced in the Linux version it runs. She says, "AWS will patch it, that's what I pay them for." Is she right?

    ??? note "Answer"
        No. EC2 is IaaS. AWS looks after the physical servers and the virtualisation layer, but the OS inside her virtual machine is hers to patch. If she wants someone else to handle OS updates, she could move the app to a PaaS such as Azure App Service, where the provider patches the OS and runtime.

2. A school in Tamale wants an app that texts parents when fees are due and lets them see what they still owe. A teacher who codes will build it in the evenings. For each part, suggest a service model and say why: the app parents open, the database of pupils and payments, and the text messages.

    ??? note "Answer"
        One sensible answer: the app on PaaS, because a part-time developer can't keep patching servers. A managed database so backups and patching are done for them, after checking where the provider stores the data, since pupils' details are personal data. The texts through an SMS provider's API (SaaS), because connecting to each mobile network directly would take far longer than the app itself. Other answers are fine if the reasons hold up.

3. A hospital group runs patient records on a private cloud in its own building, and its appointment booking website on a public cloud. The website reads doctors' schedules from the private cloud. Which deployment model is this? Would the answer change if it used AWS for the website and Google Cloud for its email, with nothing in-house?

    ??? note "Answer"
        The first set-up is a hybrid cloud: a private cloud joined to a public one, with data moving between them. The second is multi-cloud: it uses two public providers and has no private part.

## Further reading

- [The NIST Definition of Cloud Computing (SP 800-145)](https://csrc.nist.gov/pubs/sp/800/145/final), the short official definition of the three service models and four deployment models
- [Types of cloud computing](https://aws.amazon.com/types-of-cloud-computing/), AWS's free overview of IaaS, PaaS and SaaS
- [PaaS vs IaaS vs SaaS: What's the difference?](https://cloud.google.com/learn/paas-vs-iaas-vs-saas), Google Cloud's comparison with examples
- [Shared responsibility in the cloud](https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility), Microsoft's chart of who looks after what in each service model
