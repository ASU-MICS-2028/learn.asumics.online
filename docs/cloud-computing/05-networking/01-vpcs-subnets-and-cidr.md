---
title: "Your own network in the cloud: VPCs, subnets and CIDR"
course: cloud-computing
topic: networking
order: 1
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/lectures/week05_lecture.pptx (slides 4 to 8 and 18)
  - School/Cloud Computing/prosit 2/week05_lab_Students.docx (Lab 5 Parts A and B, deliverable A)
  - School/Cloud Computing/Graduate_Basics_of_Networking_for_Cloud_Computing.docx (sections 4, 5 and 8)
  - School/Cloud Computing/final exam/index.html (networking and data sovereignty; CIDR formula; question 15)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 7.md (44:46, one team's rule that only the load balancer faces the internet)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (deploy/terraform/network.tf)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (deploy/aws/03-security-groups.sh)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (docs/cloud-infrastructure.md, design principle 4 and security section)
  - docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html (five reserved addresses)
  - docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html (/16 to /28)
  - docs.aws.amazon.com/vpc/latest/userguide/default-vpc.html
  - docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html (stateful)
---

# Your own network in the cloud: VPCs, subnets and CIDR

## What you'll learn

How a cloud app gets a private network of its own (a VPC), how to slice it into public and private subnets with CIDR, and how route tables and security groups decide who can reach what.

## Before you start

It helps to know what an availability zone is, from [The nines, availability maths and disaster recovery](../02-scale-and-failure/02-availability-and-disaster-recovery.md).

## A database anyone can knock on

A small team builds a stock app for a chain of pharmacies in Kumasi. Following an old tutorial, they start one cloud server for the API and another running PostgreSQL, in the network their account came with. Both get public addresses. So they can test from their laptops, they also add a firewall rule letting anyone connect to the database's port, 5432.

A week later someone reads the database log: login attempts from four countries, every few minutes, trying `postgres` with common passwords. Nobody outside the team knew the database existed. Programs that sweep the internet found it.

The database only ever talks to the API. So why can the whole internet reach it, and how do you build a network where it can't?

## A VPC is your own network

A **virtual private cloud (VPC)** is a private network that you define inside a cloud provider's data centres. Thousands of customers share the same physical cables and switches, but your VPC is walled off in software: nothing gets in or out unless you add a way for it to.

Azure calls it a virtual network (VNet); the ideas carry across. Every AWS account starts with a **default VPC** in each region, which comes with a public subnet in each availability zone and a way out to the internet already attached. That's where the pharmacy team's database got its public address; their open rule on port 5432 did the rest. For a real app you build your own, and the first thing you choose is its range of addresses.

## Counting addresses with CIDR

Every machine on a network needs an **IP address**, a number that says where to deliver its traffic. An IPv4 address is 32 bits, written as four numbers from 0 to 255, such as `10.50.11.37` (each number is 8 bits).

A network owns a block of addresses, and you write the block in **CIDR notation**: a starting address, a slash, and how many of the 32 bits are fixed for the whole block. The bits that aren't fixed are free to number the machines inside. So `10.50.0.0/16` fixes the first 16 bits (the `10.50` part) and leaves 16 bits free. The count is:

$$
\text{addresses} = 2^{\,32 - \text{prefix}}
$$

| Block | Free bits | Addresses |
|---|---|---|
| /16 | 16 | 65,536 |
| /20 | 12 | 4,096 |
| /24 | 8 | 256 |
| /28 | 4 | 16 |

A bigger number after the slash means a smaller block. AWS lets a VPC be anything from a /16 to a /28.

### Use the private ranges

Some address blocks are set aside for private networks and are never used on the public internet: `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16` (they're listed in a standard called RFC 1918). Pick your VPC's block from these, so it can never clash with a real website's address.

### Cloud subnets lose five addresses

In an office network a /24 gives 254 usable addresses, because the first and last are reserved. AWS keeps five in every subnet: the first four (the network's own address, the router that passes traffic between subnets, the DNS server that turns names into addresses, and one held for later) and the last. So a /24 on AWS gives 251.

## Slicing the VPC into subnets

A **subnet** is a smaller block cut from the VPC's block. On AWS each subnet lives in one availability zone, so to survive a zone going dark you need subnets in at least two.

The week 5 slides gave a simple rule: give the VPC a /16, then cut /24 subnets from it. A /16 holds 65,536 ÷ 256 = 256 of them, so there's plenty of room to add more later.

### The wrong way: plan for today

Say the pharmacy team rebuilds with their own VPC, and reasons: "We have six servers. A /24 gives 256 addresses, that's loads." They split `10.50.0.0/24` into four /26 subnets of 64 addresses each, two public and two private. On AWS that's 59 usable per subnet.

Then the API scales out for month-end stock counts, and every new server and database copy takes an address. They also want a separate tier for the database, and a third zone. There's no room left, and AWS can't make an existing subnet bigger. They could bolt a second block onto the VPC, but the cleaner fix is a new VPC and a move.

### The right way: a /16 with gaps

Python's `ipaddress` module does the counting. Here is a plan for a fresh `10.50.0.0/16`: public, app and database subnets, one of each per zone, with gaps so each group can grow.

```python
import ipaddress

vpc = ipaddress.ip_network("10.50.0.0/16")
print("VPC addresses:", vpc.num_addresses)

slices = list(vpc.subnets(new_prefix=24))
print("/24 slices:", len(slices), "first:", slices[0], "last:", slices[-1])

# Leave gaps so each tier can grow: 0s public, 10s app, 20s data
plan = {
    "public-a": slices[0],  "public-b": slices[1],
    "app-a":    slices[10], "app-b":    slices[11],
    "data-a":   slices[20], "data-b":   slices[21],
}
for name, net in plan.items():
    print(f"{name:8} {str(net):14} {net.num_addresses - 5} usable on AWS")

# Will this VPC clash with the office network we may join later?
office = ipaddress.ip_network("10.50.8.0/22")
print("clashes with office:", vpc.overlaps(office))

# VPC addresses: 65536
# /24 slices: 256 first: 10.50.0.0/24 last: 10.50.255.0/24
# public-a 10.50.0.0/24   251 usable on AWS
# public-b 10.50.1.0/24   251 usable on AWS
# app-a    10.50.10.0/24  251 usable on AWS
# app-b    10.50.11.0/24  251 usable on AWS
# data-a   10.50.20.0/24  251 usable on AWS
# data-b   10.50.21.0/24  251 usable on AWS
# clashes with office: True
```

Six of 256 slices are used, so a third zone later just adds `10.50.2.0/24`, `10.50.12.0/24` and `10.50.22.0/24`.

The last line matters: if you later join the head office network with a VPN (an encrypted tunnel between networks), overlapping addresses have two possible homes. Check other networks' ranges first.

## What makes a subnet public or private

A subnet's name doesn't make it public or private. Its **route table** does: a short list of rules saying where traffic for each range of addresses should go next.

Every route table starts with one rule, the `local` route: traffic for any address inside the VPC's block stays inside the VPC. That's how app servers reach the database.

To reach the internet, a VPC needs an **internet gateway**, the VPC's door to the public internet, attached to it. Then you add a rule to a route table: `0.0.0.0/0` (meaning "every address not matched by a more specific rule") goes to the internet gateway.

| Route table for | Rules | Result |
|---|---|---|
| Public subnets | local; `0.0.0.0/0` to the internet gateway | Reachable from the internet (with a public address and a firewall that allows it) |
| App subnets | local; `0.0.0.0/0` to a NAT device | Can call out, nobody outside can call in |
| Data subnets | local only | Can talk only to machines in the VPC |

A **public subnet** is one whose route table sends `0.0.0.0/0` to the internet gateway. A **private subnet** is one whose route table doesn't.

App servers still need to call out sometimes, to fetch security updates or send an SMS through a provider. For that you put a **NAT** (network address translation) device in a public subnet and point the app subnets' `0.0.0.0/0` rule at it. Private servers can start connections out through it and get replies, but nobody outside can start one in. AWS sells a managed one (a NAT gateway), or you can run NAT software on a small server.

The database needs none of that. It only answers the app servers, so its route table keeps just the `local` route, and even if someone tricks it into calling a strange address, there's no path out.

## Three layers across two zones

Put together, this is the layout the week 5 slides used: the internet reaches only the public subnets, app servers sit in private subnets, and the database sits one layer deeper with no internet route.

```mermaid
flowchart TB
    U[Users on the internet] --> IGW[Internet gateway]
    subgraph VPC["VPC 10.50.0.0/16"]
        subgraph A["Availability zone A"]
            PA["public-a: load balancer, NAT"]
            AA["app-a: API servers"]
            DA["data-a: database"]
        end
        subgraph B["Availability zone B"]
            PB["public-b: load balancer"]
            AB["app-b: API servers"]
            DB["data-b: standby database"]
        end
    end
    IGW --> PA
    IGW --> PB
    PA --> AA
    PB --> AB
    AA --> DA
    AB --> DA
    DA -. copy .-> DB
```

The load balancer in the public subnets (a service that shares incoming requests between servers) is the only thing users talk to. It gets its own lesson next.

## Security groups: a guard on every door

Routes decide where traffic can go. A **security group** decides what each machine accepts: it's a firewall attached to each server or database, with rules for what may come in and go out. A new one you create lets nothing in and everything out, until you add rules (like the pharmacy team's open rule). Each inbound rule names a port (the numbered door a program listens on: 443 for HTTPS, the encrypted web; 5432 for PostgreSQL; 22 for SSH, the encrypted remote login) and a source.

The source doesn't have to be an address. It can be another security group. That lets you chain the layers by who a machine is, rather than by addresses that change as servers come and go:

| Security group | Lets in |
|---|---|
| lb-sg | 443 from anywhere |
| app-sg | 8000 from lb-sg only |
| db-sg | 5432 from app-sg only |

A new API server joins app-sg and reaches the database straight away. A laptop on the internet can't, even if someone later adds a wrong route.

Security groups are **stateful**: if a request is allowed in, its reply is allowed out automatically. AWS also has **network ACLs**, a firewall on a whole subnet, which are stateless: each direction is checked on its own, so you must allow the replies too.

Limit the outbound side too, so a server an attacker takes over can't send your data anywhere it likes.

## Getting a shell on a private server

A shell is a command line on a remote server. With no public address and nothing able to call in, an engineer who must fix an app server at 2am needs another way to get one.

The older way is a **bastion host** (a jump box): a small public server with SSH open, which you log in to first and hop from to the private server. It's one more server to patch, with port 22 open to the internet.

The newer way on AWS is **Session Manager**, part of AWS Systems Manager. A small agent on each server makes an outgoing connection to AWS, and you open a shell through AWS's console or command line. Your AWS permissions decide who may do that, not SSH keys. Port 22 stays closed, there's no bastion, and every session start is recorded in CloudTrail, AWS's log of who did what.

## In the course

There's no recording of the week 5 class, so we learnt this from the slides and Lab 5. The lab asked each team to build a VPC with public and private subnets across two availability zones, move its database into a private subnet, and show (by screenshot or script output) that the database subnet's route table had no direct route to the internet. In the Prosit 1 presentations, one team summed up its rule as: only the load balancer faces the internet.

The first prosit was a platform linking smallholder farmers with extension officers. The second was telehealth for rural health workers.

- Group 1 described their farmer app's network in Terraform (a tool that builds cloud resources from text files). It has three kinds of subnet (public, app and database) in each of two availability zones, all cut from one VPC block by Terraform's `cidrsubnet` function, which picks the nth slice of a block. They number the slices from 0, 10 and 20, leaving the same gaps as the plan above. The database subnets get a route table with no internet route, and a comment in the file says that's on purpose. [Group 1's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's work on the farmer platform isn't public. In their telehealth app they removed the "allow everything out" rule from their security groups: the API servers and their SMS reminder function may send only HTTPS out and reach the database on port 5432, and the database's group has no outbound rules at all. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3 closed port 22 on their farmer app's servers completely. Shells go only through Session Manager, and each session is logged in CloudTrail. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- A VPC is your own walled-off network in the cloud. The default VPC's subnets are all public, so build your own for a real app.
- A block has \( 2^{32 - \text{prefix}} \) addresses: a /16 holds 65,536, or 256 subnets of /24, and AWS keeps 5 in every subnet.
- Choose a private range with room to grow that won't clash with networks you may join.
- The route table, not the name, makes a subnet public or private. Keep the database's to the local route only.
- Security groups are stateful firewalls on each machine; chain them by group and limit outbound traffic too.
- Session Manager gives a shell with port 22 closed; a bastion host is the older way.

**Definitions**

- **Virtual private cloud (VPC)**: your own private network inside a cloud provider.
- **CIDR notation**: an address block written as a starting address and the number of fixed bits, such as `10.50.0.0/16`.
- **Subnet**: a smaller block cut from a VPC; on AWS it lives in one availability zone.
- **Route table**: rules saying where a subnet's traffic goes next.
- **Internet gateway**: the VPC's door to the internet.
- **Public subnet**: a subnet whose route table sends internet traffic to the internet gateway. A **private subnet** has no such route.
- **NAT**: lets private servers call out, but nothing call in.
- **Security group**: a stateful firewall on each server or database.
- **Network ACL**: a stateless firewall on a whole subnet.
- **Bastion host**: a public server you SSH into first to reach private ones.
- **Session Manager**: an AWS service that opens a shell on a server with no SSH port open.

**Practice questions**

1. A team gives its VPC `172.20.0.0/20`. How many addresses is that? How many /24 subnets fit in it, and how many usable addresses would each have on AWS?

    ??? note "Answer"
        \( 2^{32-20} = 2^{12} = 4{,}096 \) addresses. Each /24 has 256, so 4,096 ÷ 256 = 16 subnets. On AWS each loses 5 addresses, leaving 251 usable.

2. A team's subnet is called `private-db`, but its route table has a rule sending `0.0.0.0/0` to the internet gateway, and the database in it has a public address. Is the database in a private subnet? What would you change?

    ??? note "Answer"
        No. Its route table makes it public, whatever the name says. Give it a route table with only the local route, remove the public address, and let port 5432 in only from the app servers' security group.

3. Someone argues: "The database is in a private subnet with no internet route, so its security group can allow port 5432 from `0.0.0.0/0`. Nothing outside can reach it anyway." Why is that a bad idea?

    ??? note "Answer"
        The route table becomes the only protection. Any machine in the VPC can connect, including one an attacker has taken over, and one wrong route and a public address later open it to the internet. Allowing 5432 only from the app servers' security group keeps a second layer.

## Further reading

- [How Amazon VPC works](https://docs.aws.amazon.com/vpc/latest/userguide/how-it-works.html), AWS's free overview of VPCs, subnets, route tables and gateways
- [Subnet CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html), including the five addresses AWS reserves
- [Control traffic with security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html), AWS's guide to security group rules
- [AWS Systems Manager Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html), shells without SSH or a bastion
- [RFC 1918](https://www.rfc-editor.org/rfc/rfc1918), the standard that sets aside the private address ranges
- [The `ipaddress` module](https://docs.python.org/3/library/ipaddress.html), Python's tools for working with addresses and networks
