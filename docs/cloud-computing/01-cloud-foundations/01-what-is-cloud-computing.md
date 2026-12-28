---
title: "What cloud computing is"
course: cloud-computing
topic: cloud-foundations
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 2.md (14:37 to 26:13, 47:42 to 55:51)
  - School/Cloud Computing/lectures/week01_lecture.pptx (slides 5, 8 and 9)
  - KB/ashesi/notes/Cloud Computing/Study Session 1.md
  - School/Cloud Computing/Complete/prosit 1/week01_lab.docx (Lab 1)
  - NIST SP 800-145 (csrc.nist.gov/pubs/sp/800/145/final)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/adr/0001-cloud-aws-af-south-1.md)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (README section 4, docs/deploy-aws.md line 51)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (infra/variables.tf, infra/modules/observability/variables.tf and main.tf, README line 194, docs/cloud-infrastructure.md section 5)
---

# What cloud computing is

## What you'll learn

What people mean by "the cloud", the five traits that make something a cloud service, and why renting computers by the hour changed how software gets built. By the end you should be able to look at any online service and say whether it really is cloud computing.

## Before you start

Nothing. This is a good place to start. It helps to know that a **server** is just a computer that sits somewhere and answers requests from other computers, such as your phone loading a web page.

## Sunday morning in Kumasi

Picture a church in Kumasi that streams its services online. From Monday to Saturday a few people watch old sermons and read the notices. Two servers handle that easily.

Then Sunday comes. For three hours, thousands of members at home, in other towns and abroad join the live stream at once. Two servers can't cope, and the video stalls.

The church has two choices. It can buy enough servers for those three hours, and let them sit idle for the rest of the week. Or it can find a way to borrow 18 extra servers for three hours a week and give them back.

The second choice is what cloud computing makes possible.

## Before the cloud: buy for your busiest day

For most of computing history, if you needed a computer you bought one.

In the 1960s, computers were huge and very expensive, so many people shared one big machine (a mainframe), each taking turns. By the 1990s, companies ran their own servers in their own rooms. A bank or a shop that wanted to go online had to buy machines, find space for them, keep them cool and powered, and pay staff to fix them.

Two changes made renting possible.

The first was **virtualisation**: software that splits one physical computer into several pretend computers, called virtual machines. Each virtual machine thinks it has a whole computer to itself, with its own operating system, and can't see the others. So one big machine can safely serve many customers.

The second came in 2006, when Amazon started renting storage and virtual machines to anyone with a payment card, charged only for what they used (virtual machines by the hour). You no longer needed a server room. You needed an account.

Since then, providers have taken on more of the work: in the 2010s you could rent a place to run your code without managing a machine, and from 2014 you could pay for a single function each time it ran.

## The definition everyone uses

In 2011 the US National Institute of Standards and Technology (NIST) published a short document, SP 800-145, that pinned down what cloud computing means. Its definition is:

> Cloud computing is a model for enabling ubiquitous, convenient, on-demand network access to a shared pool of configurable computing resources (e.g., networks, servers, storage, applications, and services) that can be rapidly provisioned and released with minimal management effort or service provider interaction.

("Provisioned" means set up and handed to you; "released" means given back.) In plain words, cloud computing is a way of getting computers, storage and software over the internet, from a big shared stock, whenever you want them. You can get them quickly and hand them back quickly, and you hardly ever need to talk to a human at the provider.

NIST then lists five "essential characteristics" that a service must have to count as cloud computing. This lesson calls them traits.

## The five traits

### 1. On-demand self-service

You get what you need yourself, when you need it, without asking a person.

Think of buying airtime. Years ago you bought a scratch card from a seller by the roadside. Now you dial a short code or tap a button in your mobile money app and it's done in seconds. Nobody at the network has to approve it.

Cloud works the same way. You open a web page (the provider's console) or type a command, ask for a virtual machine, and it's running a minute later.

If you have to email a sales team and wait for someone to set up your server, the service fails this test.

### 2. Broad network access

You reach the service over the internet using ordinary tools, from many kinds of device.

A farmer with a cheap Android phone, an extension officer with a laptop and a manager with a tablet can all use the same cloud-hosted app through a browser. They don't need special cables, special software or to be in a particular building.

Most Ghanaians get online through phones, so this matters here. A system that only works from one office desktop fails this test, even if the computer behind it is powerful.

### 3. Resource pooling

The provider keeps a huge stock of machines and shares them among many customers. This sharing is called **multi-tenancy** (many tenants in one building).

Think of a hostel. Lots of students live in the same building, each with a locked room. They share the walls, the water and the security guard, which is why it costs far less than each student building a house. The hostel manager decides which room you get; you don't choose the exact one.

In the cloud, your virtual machine might sit on the same physical computer as a bank's machine and a school's machine. The virtualisation software keeps them apart, so none can see the others. You choose the general area, such as "Cape Town" or "Ireland" (providers call these **regions**), but not the exact building or machine. NIST calls this a sense of location independence.

### 4. Rapid elasticity

You can grow quickly when demand rises, and shrink quickly when it falls. Often this happens on its own, by rules you set.

Back to the church. With elasticity, its stream runs on 2 servers all week, grows to 20 as people join on Sunday morning, and drops back to 2 when the service ends.

NIST says the capacity on offer can "often appear to be unlimited", although providers do set limits on each account.

A church that owns 20 servers can handle Sunday too, but it can't shrink, so it pays for all 20 all week.

### 5. Measured service

The provider meters what you use and bills you for it afterwards, like a monthly ECG electricity bill: the meter counts what you used, and the bill follows.

This cuts both ways. If you use nothing, you pay almost nothing. But if you forget to switch something off, the meter keeps running. That's why the first thing a careful person does with a new cloud account is set up a billing alert: an email that fires when spending passes a limit you choose.

### All five together

```mermaid
flowchart TD
    Q["Is this service cloud computing?"] --> A{"Can I set it up myself,<br/>any time, without asking a person?"}
    A -->|no| N["Not cloud<br/>(maybe ordinary hosting)"]
    A -->|yes| B{"Can I reach it over the internet<br/>from ordinary devices?"}
    B -->|no| N
    B -->|yes| C{"Does it come from a<br/>shared stock run by the provider?"}
    C -->|no| N
    C -->|yes| D{"Can it grow and<br/>shrink quickly?"}
    D -->|no| N
    D -->|yes| E{"Is it metered, so I pay<br/>for what I use?"}
    E -->|no| N
    E -->|yes| Y["Cloud computing"]
```

## Is it really cloud? Three examples

Lots of things get called "cloud" because it sounds modern. Run them through the five traits.

A hospital puts a server in a back room and lets doctors log in from home over the internet. It has broad network access. But nobody can add capacity without buying another machine, doctors can't take a share of it for themselves, and nothing is metered. That's remote access to an owned server, not cloud computing.

A web host rents you a fixed server for a year, set up by their staff after you email them. You reach it over the internet, and the host shares its building among customers. But you can't set it up yourself, you can't grow it for three days and shrink it again, and you pay the same whether you use it or not.

A virtual machine rented from AWS (Amazon Web Services) passes all five.

## Buying versus renting, in numbers

Owning servers is a **capital expense** (CapEx): a large payment up front for something you keep. Renting from the cloud is an **operating expense** (OpEx): smaller payments as you go, which stop when you stop using it.

Here's the church again, counting **server-hours** (one server running for one hour). The numbers are made up to keep the sums easy.

```python
HOURS_IN_YEAR = 365 * 24

normal_servers = 2      # enough for the rest of the week
peak_servers = 20       # enough for the Sunday stream
peak_hours = 52 * 3     # three hours every Sunday, 52 Sundays a year

# Own: buy for the busiest hour, and those 20 machines sit there all year
own = peak_servers * HOURS_IN_YEAR

# Rent: keep 2 all year, add 18 more only for the Sunday service
rent = normal_servers * HOURS_IN_YEAR + (peak_servers - normal_servers) * peak_hours

print(f"Own:  {own:,} server-hours")
print(f"Rent: {rent:,} server-hours")
print(f"Renting uses {rent / own:.1%} of the capacity you'd own")

# Own:  175,200 server-hours
# Rent: 20,328 server-hours
# Renting uses 11.6% of the capacity you'd own
```

Owning means paying for 20 servers every hour of the year. Renting means paying for 2 most of the time and 18 extra servers for three hours a week. The rented servers cost more per hour than owned ones, so the real saving is smaller than this, but a rented server-hour would have to cost over 8 times as much as an owned one before owning came out cheaper.

Try changing `peak_hours` to cover every evening as well and see how the gap closes. Renting pays off most when demand is spiky. A system that runs flat out all year at the same load gains much less.

The next lesson, [service and deployment models](02-service-and-deployment-models.md), covers the shapes the cloud is rented in (IaaS, PaaS and SaaS) and who runs it (public, private and hybrid clouds).

## What the cloud doesn't fix

The cloud solves the "buy for the busiest day" problem, but not every problem.

You still need a good internet connection to reach it. Users on weak 2G or 3G signal will feel every slow trip to a faraway region, which is why many apps for rural users are built to keep working offline.

## In the course

We learnt this in the first week. The lecture and slides walked through the history from mainframes to renting by the hour, the NIST definition and the five traits, and the move from paying up front to paying as you go. In Lab 1 we set up accounts on AWS, Microsoft's Azure and Google Cloud, turned on multi-factor sign-in (a code from your phone as well as the password) for the main AWS account and made a separate everyday AWS user, and set USD 5 billing alerts on AWS and Google Cloud.

The first prosit asked each team to design a platform that connects smallholder farmers with the people who advise them, for farmers on patchy mobile networks. Here is one thing each group did that connects to this lesson.

- When choosing a provider, Group 1 ruled out Google Cloud because setting up billing from Ghana asked for a USD 30 prepayment. [Group 1's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's work on the farmer platform isn't public. On their later smart-city system they chose not to add a NAT gateway (a paid AWS part that lets machines in a private network reach the internet), because it costs about USD 32 a month and nothing in their private network needed the internet. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3's Terraform sets a USD 100 monthly AWS budget for their farmer app. It sends a warning when forecast spend passes USD 50, and a critical alert once actual spend passes USD 100. It also leaves free-tier credits out of the count, so credits can't hide real spend. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- Before the cloud, you bought servers for your busiest day and paid for them all year.
- Virtualisation let one physical machine safely serve many customers. In 2006 Amazon began renting out storage and virtual machines, billed for what each customer used.
- NIST SP 800-145 defines cloud computing and lists five traits: on-demand self-service, broad network access, resource pooling, rapid elasticity and measured service.
- A service needs all five to count as cloud. Reaching a server over the internet isn't enough on its own, and neither is a fixed rented server set up by email.
- Renting turns a big up-front cost into a pay-as-you-go cost. It saves most when demand is spiky.
- The meter runs whether you remember or not, so set a billing alert first.

**Definitions**

- **Cloud computing**: getting computing power, storage and software over the internet from a provider's shared stock, on demand, paying for what you use.
- **Virtualisation**: software that splits one physical computer into several isolated virtual machines.
- **On-demand self-service**: setting resources up yourself, with nobody at the provider involved.
- **Broad network access**: reachable over the internet from ordinary devices.
- **Resource pooling (multi-tenancy)**: one stock of machines shared among many customers.
- **Rapid elasticity**: capacity that grows and shrinks with demand.
- **Measured service**: use is metered and billed.
- **Capital expense (CapEx)**: a large payment up front for something you own.
- **Operating expense (OpEx)**: ongoing payments for what you use, which stop when you stop.

**Practice questions**

1. A ministry buys ten servers, puts them in its own building and lets staff use them from anywhere through a website. A salesperson calls it "the ministry cloud". Which of the five traits does it have, and which does it miss?

    ??? note "Answer"
        It has broad network access, because staff reach it over the internet. It misses rapid elasticity (it can't grow past ten servers without buying more, or shrink to save money), measured service (nothing is metered) and resource pooling in NIST's sense (no shared stock among many customers). Whether it has on-demand self-service depends on whether staff can set up their own machines without asking IT. As described, it's simply servers the ministry owns, with remote access. But if the ministry ran software that let each department start its own virtual machines from the shared ten servers, with use metered per department, NIST would call it a private cloud (see [service and deployment models](02-service-and-deployment-models.md)).

2. A ticketing site for football matches is busy for about two days before each big game and quiet the rest of the time. Its owner wants to buy enough servers for the busiest match. Using the idea in the code above, explain why renting from the cloud is likely to be cheaper, and when it wouldn't be.

    ??? note "Answer"
        If the owner buys for the busiest match, those servers sit idle for most of the year, but they're paid for anyway. With the cloud, the site can run a few servers normally and add more only for the two busy days, so it pays for far fewer server-hours. Renting stops being cheaper if the site is busy almost all the time at a steady level, because then owned servers are in use most hours and the lower hourly cost of owning wins.

3. Your team gets a new cloud account for a class project. Before building anything, what should you set up, and which of the five traits is it protecting you from?

    ??? note "Answer"
        A billing alert (and a budget limit) so you get a warning as soon as spending passes a small amount. It protects you from measured service working against you: the provider bills every hour a machine runs, so a server you forget to switch off keeps costing money until you notice.

## Further reading

- [NIST SP 800-145: The NIST Definition of Cloud Computing](https://csrc.nist.gov/pubs/sp/800/145/final), the original document, free to download
- [What is cloud computing?](https://aws.amazon.com/what-is-cloud-computing/), AWS's own short introduction
- [What is cloud computing?](https://cloud.google.com/learn/what-is-cloud-computing), Google Cloud's version, with examples
- [Describe cloud computing](https://learn.microsoft.com/en-us/training/modules/describe-cloud-compute/), a free Microsoft Learn module on the same ideas, with short quizzes
