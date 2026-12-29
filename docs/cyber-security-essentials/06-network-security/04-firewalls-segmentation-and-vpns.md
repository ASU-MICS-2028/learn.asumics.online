---
title: "Firewalls, segmentation and VPNs"
course: cyber-security-essentials
topic: network-security
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 14.md (10:52 to 13:09 a firewall's access control list is rule-based access control; 13:33 to 13:41 host firewall class activity; 20:38 to 21:34 host and network firewalls, from a video; 29:42 to 34:14 static, dynamic and stateful packet filtering; 44:13 to 46:36 proxy and application firewall, DMZ; 46:45 to 51:06 WAF and network firewall, from a video; 51:18 to 51:58 MAC-layer firewall; 52:10 to 53:26 hybrid, UTM and NGFW, 53:08 to 53:19 NGFW said to leave out VPN and antivirus; 54:21 to 56:47 content filters; 58:16 to 86:24 VPNs, with IPsec, OpenVPN and WireGuard named at 62:17; 92:23 to 92:58 the slide 29 VPN activity. 86:29 to 91:22 not used)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 4.md (58:28 to 58:52 a flat network is a problem; segment so a compromise doesn't spread)
  - School/Cyber Security Essentials/lectures, L14 Practical Network Security deck (slides 4 to 29; used to see what was taught, wording and examples not reused)
  - School/Cyber Security Essentials/lectures, ProSit 3 trigger 2 brief (the problem and the tasks only)
  - NIST SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall Policy, September 2009 (glossary idea of a firewall; some firewalls match rules in order until one matches; deny by default for inbound and outbound)
  - NIST SP 800-207, Zero Trust Architecture, August 2020 (abstract, "no implicit trust"; 2.1 tenets 2, 3, 4 and 6, and the note that most definitions still use perimeters such as micro-segmentation; section 3, policy decision and enforcement points)
  - wireguard.com and wireguard.com/protocol (UDP, public keys like SSH, cryptokey routing and AllowedIPs, ListenPort 51820 in the example; "the server does not even respond at all to an unauthorized client")
  - Modbus Organization, MODBUS/TCP Security, MB-TCP-Security-v36_2021-07-30 (section 6.1, mbap and mbaps compared to http and https; TLS adds endpoint authentication; ports 502 and 802), modbus.org/file/secure/modbussecurityprotocol.pdf
  - docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html (allow rules only, rules aggregated) and nacl-rules.html (lowest number first, first match applied)
  - csa.gov.gh/resources/Electronic Transactions Act.pdf (Act 772, 2008)
  - csa.gov.gh/resources/cybersecurity_Act_2020(Act_1038).pdf
  - rules.py run with uv run python3 on 29 December 2026 (output in the lesson)
---

# Firewalls, segmentation and VPNs

## What you'll learn

What each kind of firewall can and can't see, why rule order matters, how to split a flat network into zones with VLANs and a DMZ, what a VPN protects and what it doesn't, and what NIST means by zero trust.

## Before you start

Cloud Computing's [VPCs, subnets and CIDR](../../cloud-computing/05-networking/01-vpcs-subnets-and-cidr.md) teaches private ranges, ports and security groups; this lesson goes on to the other kinds of firewall. Ports and packets are in [lesson 01](01-networks-and-reconnaissance.md), floods in [lesson 03](03-denial-of-service.md), and the other access control models in [Access control models](../04-identity-and-access/04-access-control-models.md).

## The press that stopped mid-bale

Atibila Akurugu manages a cotton ginnery outside Zuarungu. The gin stands pull the seed out of the cotton and a hydraulic press packs the lint into bales. Atibila also looks after the computers, because nobody else does.

One Monday in December the press stopped halfway through a bale. Its touch panel showed a communication error, and the line backed up for two hours. The fault wasn't in the press. On Friday a clerk had plugged a USB stick with music on it into an office PC, and since then that PC had been trying to connect to every address on the network. One of them was the press controller, an old unit that couldn't keep up.

The ginnery runs on one router from the internet provider, and everything sits on the same network: four office PCs, the accounts PC, the scale PC and the lint-grading station, the controllers for the gin stands and the press, and visitors' phones. That's a **flat network**: an infected PC can reach everything on it.

Talata Adongo, the accountant, also wants to work from home on Thursdays, using the accounting software that runs on the accounts PC and opens in a browser. How does Atibila keep one bad PC away from the machines and still let Talata in from home?

## What a firewall decides

A **firewall** is a device or program that controls which traffic may pass between networks, or into one computer, that need different levels of protection. It works from a list of rules. Each rule names a source, a destination, a protocol, a port (the numbered door a program listens on) and an action. That's **rule-based access control**: no roles or owners, just rules applied to every packet.

A **network firewall** sits where networks meet; a **host firewall** is built into one computer's operating system. You want both, since the host firewall still guards Talata's laptop at home.

## Four kinds of firewall

A **packet filter** reads only the headers: addresses, protocol and ports. A simple one is **stateless**: it judges each packet alone, so it can't tell a real reply to Atibila's web request from a stranger's packet made to look like one.

A **stateful firewall** keeps a list of the connections it has already let through. A packet that belongs to one of them passes; a packet that belongs to none has to face the rules. Security groups work this way.

An **application proxy** reads the request itself (a web page, an email) and makes its own connection onwards only if the request is acceptable. A **web application firewall (WAF)** is built for websites and often runs as a proxy: it blocks HTTP requests that look like attacks, such as one asking for a file outside the site's own folder (`/../../etc/passwd`). A packet filter sees only "port 443".

A **next-generation firewall (NGFW)** is a stateful firewall that also recognises the application (WhatsApp, YouTube, a file share) whatever port it uses, can tie connections to user names, and blocks known attack patterns (intrusion prevention). Boxes labelled **unified threat management (UTM)** fold in more checks, such as malware scanning. The line between the labels isn't fixed, so check what a given box does.

## Rule order and default deny

Many firewalls check rules from the top and stop at the first match. NIST's firewall guide (SP 800-41) describes this, and AWS network ACLs work this way: lowest rule number first, first match wins. AWS security groups are the odd one out: they hold only allow rules, all added together, so order doesn't matter there.

So a broad rule near the top swallows every narrower rule below it. Here is a first-match firewall in Python, using the `ipaddress` module from Cloud 05-01. Atibila's first try keeps the flat network's habit, "inside can talk to inside", with a deny for guests underneath:

```python
from ipaddress import ip_address, ip_network

ANY = None  # any port

def decide(rules, src, dst, port):
    for n, (action, s, d, p, note) in enumerate(rules, 1):
        if ip_address(src) in ip_network(s) and ip_address(dst) in ip_network(d) and p in (ANY, port):
            return f"{action} (rule {n}: {note})"
    return "deny (default)"

first_try = [
    ("allow", "10.60.0.0/16", "10.60.0.0/16", ANY, "inside to inside"),
    ("deny", "10.60.4.0/24", "10.60.1.0/24", ANY, "guests to office"),
]
zoned = [
    ("allow", "10.60.6.2/32", "10.60.1.5/32", 443, "Talata to accounts app"),
    ("allow", "0.0.0.0/0", "10.60.5.10/32", 443, "anyone to bale page"),
    ("allow", "10.60.4.0/24", "10.60.4.1/32", 53, "guests to DNS"),
    ("deny", "10.60.4.0/24", "10.0.0.0/8", ANY, "guests to inside"),
    ("allow", "10.60.4.0/24", "0.0.0.0/0", 443, "guests to web"),
]
tests = [
    ("infected PC to press", "10.60.1.14", "10.60.2.11", 502),
    ("guest phone to accounts PC", "10.60.4.23", "10.60.1.5", 445),
    ("guest phone to DNS", "10.60.4.23", "10.60.4.1", 53),
    ("guest phone to a website", "10.60.4.23", "192.0.2.44", 443),
    ("Talata to accounts app", "10.60.6.2", "10.60.1.5", 443),
    ("internet to bale page", "203.0.113.9", "10.60.5.10", 443),
]
for name, rules in (("first try", first_try), ("zoned", zoned)):
    print(f"-- {name}")
    for label, src, dst, port in tests:
        print(f"{label:27} {decide(rules, src, dst, port)}")

# -- first try
# infected PC to press        allow (rule 1: inside to inside)
# guest phone to accounts PC  allow (rule 1: inside to inside)
# guest phone to DNS          allow (rule 1: inside to inside)
# guest phone to a website    deny (default)
# Talata to accounts app      allow (rule 1: inside to inside)
# internet to bale page       deny (default)
# -- zoned
# infected PC to press        deny (default)
# guest phone to accounts PC  deny (rule 4: guests to inside)
# guest phone to DNS          allow (rule 3: guests to DNS)
# guest phone to a website    allow (rule 5: guests to web)
# Talata to accounts app      allow (rule 1: Talata to accounts app)
# internet to bale page       allow (rule 2: anyone to bale page)
```

We ran it with `uv run python3 rules.py` on 29 December 2026; the comments are its output. The documentation ranges `192.0.2.0/24` and `203.0.113.0/24` stand in for the internet. Port 502 is Modbus, which the press controller speaks; 445 is Windows file sharing; 53 is DNS, which turns names into addresses.

In the first try the guests' deny never fires, because rule 1 already let them in, and the infected PC reaches the press. The zoned list puts narrow allows first, keeps the guests' deny above their web rule, and ends on **default deny**: anything no rule allows is blocked. SP 800-41 calls this "deny by default" and recommends it for inbound and outbound traffic.

Test rules only on networks you own or have written permission to test; probing other people's systems can break Ghana's [Electronic Transactions Act 2008 (Act 772)](https://csa.gov.gh/resources/Electronic%20Transactions%20Act.pdf) and [Cybersecurity Act 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf).

## Zones instead of one flat network

**Segmentation** splits the network into **zones** by what the devices do and how far you trust them, with a firewall deciding what crosses between zones.

Atibila doesn't need new cables. A **VLAN** (virtual LAN) is a separate network carved out of the same switches. Each switch port, or each Wi-Fi name, belongs to one VLAN. When **frames** (the packets a switch passes along) travel between switches, each carries a small tag (IEEE 802.1Q) naming its VLAN. Devices in different VLANs can't talk directly; their traffic has to go through the firewall.

| Zone (VLAN) | Range | What's in it | May start connections to |
|---|---|---|---|
| Office | 10.60.1.0/24 | four PCs, the accounts PC | the internet; the DMZ |
| Controllers | 10.60.2.0/24 | gin stand and press controllers, their touch panels | nothing |
| Scale and grading | 10.60.3.0/24 | the scale PC, the lint-grading station | the accounts PC, to send weights and grades |
| Guest Wi-Fi | 10.60.4.0/24 | visitors' phones | DNS, then the web |
| DMZ | 10.60.5.0/24 | the bale page server | nothing |
| VPN | 10.60.6.0/24 | Talata's laptop when connected | the accounting software only |

```mermaid
flowchart LR
  NET[Internet] --> FW{Firewall}
  FW --- OFF["Office<br/>10.60.1.0/24"]
  FW --- CTL["Controllers<br/>10.60.2.0/24"]
  FW --- GRD["Scale and grading<br/>10.60.3.0/24"]
  FW --- GST["Guest Wi-Fi<br/>10.60.4.0/24"]
  FW --- DMZ["DMZ: bale page<br/>10.60.5.0/24"]
  FW --- VPN["VPN: Talata<br/>10.60.6.0/24"]
```

The controllers get the strictest zone, because they run the machines and plain Modbus/TCP has no login: the Modbus Organization's MODBUS/TCP Security specification compares it with its TLS version as HTTP with HTTPS, with authentication among what TLS adds. Anything that reaches port 502 can talk to the press, so only a maintenance laptop kept in the gin house plugs into that VLAN.

With these zones, the music stick could still have infected the office PC, but its connection attempts would have stopped at the firewall.

## A DMZ for the bale page

Buyers want to check which of their bales have been pressed, weighed and graded, so Atibila plans a small web server they log in to. It has to answer the whole internet, so it will be attacked most. A **DMZ** (demilitarised zone) is a zone for such machines: reachable from outside, cut off from the inside. Each evening an office PC pushes the day's bale list out to the DMZ server. The server never pulls from the office, so there's no rule from the DMZ inwards, and an attacker who breaks into the bale page can't open any connection inwards.

## What a VPN protects

A **VPN** (virtual private network) is an encrypted tunnel across a network you don't trust, usually the internet. Anyone on the path between Talata's laptop and the ginnery can't read her packets, and can't change one without the far end noticing and dropping it.

A **site-to-site** VPN joins two whole networks through a gateway at each end, for example the ginnery's network and the cloud servers where it keeps its backups. A **remote access** VPN joins one device from wherever it is. That's Talata.

Two protocols do most of this. **IPsec** is the long-standing standard: IKE (Internet Key Exchange) agrees the keys, and ESP (Encapsulating Security Payload) encrypts and checks each packet. **WireGuard** is newer and much smaller. It runs over UDP, and each side has a key pair and lists the other's public key, much as SSH (the encrypted remote-login tool) does. Its protocol page says the server "does not even respond at all" to a client it can't authenticate, so a scan of the ginnery's address gets no answer from it.

Atibila sets it up on the ginnery's firewall, not on the accounts PC:

1. WireGuard listens on the firewall on UDP port 51820 (the port in WireGuard's own example). Remote staff need no other opening.
2. Talata's laptop makes its own key pair; only the public key goes to Atibila.
3. The firewall ties her key to one tunnel address, `10.60.6.2` (WireGuard's AllowedIPs), and her laptop sends only traffic for the accounts PC through the tunnel.
4. The firewall lets `10.60.6.2` reach the accounting software on port 443 and nothing else: rule 1 in the zoned list.
5. The laptop's disk is encrypted, because the key file is now worth stealing. If it goes missing, Atibila deletes its public key from the firewall.

## What a VPN doesn't protect

The tunnel guards packets on the way and does nothing about either end:

- Malware on Talata's laptop rides the tunnel with her, which is why her VPN address reaches one port on one machine.
- A key proves the device, not good intentions; a stolen laptop with no disk encryption is a working key.
- Traffic leaves the tunnel at the far end, so the accounting software still uses HTTPS ([lesson 05-05](../05-cryptography/05-certificates-pki-and-tls.md)).

## Zero trust

Atibila's zones still trust by place. **Zero trust** drops that. NIST's guide SP 800-207 (August 2020) describes it as granting "no implicit trust" to devices or user accounts only because of where they sit on the network or who owns them. Its tenets ask that a request from inside meets the same bar as one from outside, that access is granted per session to one resource with the least privilege needed, and that each decision weighs the user's identity and the device's state and can be checked again during the session, with **MFA** (multi-factor authentication: a second proof, such as a code from a phone app) for some or all resources.

A **policy decision point** decides and a **policy enforcement point** opens or closes the connection. A zero-trust version of Talata's access would check her identity with MFA and her laptop's state (updated, disk encrypted) each time she opens the accounting software, from home or from her desk.

The guide notes that most definitions still use small perimeters, such as micro-segmentation (zones as small as one machine), so Atibila's zones are a reasonable first step towards it.

## In the course

Lecture 14 covered firewalls and VPNs, partly through short videos. It framed a firewall's rule list as rule-based access control (10:52 to 13:09), then covered host and network firewalls (20:38 to 21:34), packet filtering (29:42 to 34:14), proxies and the DMZ (44:13 to 46:36), WAFs (46:45 to 51:06), MAC-layer firewalls, which filter by hardware address (51:18 to 51:58), UTM and NGFW (52:10 to 53:26) and content filters (54:21 to 56:47). The VPN part (58:16 to 86:24) named IPsec, OpenVPN and WireGuard (62:17). We were set two activities: block something with our own computer's firewall (13:33 to 13:41), and find out which mode and protocol a VPN uses (92:23 to 92:58). Lecture 4 raised segmentation as a fix for flat networks (58:28 to 58:52). VLANs and zero trust weren't taught; they come from public sources.

One caution: the class said an NGFW leaves out the VPN and antivirus (53:08 to 53:19). Products don't always keep to that line, so treat both labels as loose.

In ProSit 3's second stage, a firewall summary showed a vendor's remote-access gateway connecting to a reporting server after the approved support window had closed. We had to form hypotheses about it and say which records would show whether an authenticated session or any activity on the server had happened.

## Revision

**Key points**

- Packet filters read headers, stateful firewalls track connections, proxies and WAFs read the request, and NGFWs add applications and users.
- On a first-match firewall, put narrow rules first, watch for rules a broader one has made dead, and end with default deny.
- Segmentation puts a firewall between zones so one infected PC can't reach everything; VLANs build the zones on shared switches.
- A DMZ holds machines the internet must reach, with no path inwards. A VPN guards packets on the way; give each remote user only what they need.
- Zero trust (NIST SP 800-207) gives no trust for network location; each session is checked on identity, device and policy.

**Definitions**

- **Web application firewall (WAF)**: a filter, often a proxy, that reads web requests and blocks ones that look like attacks.
- **Next-generation firewall (NGFW)**: a stateful firewall that also identifies applications and users and blocks known attack patterns.
- **DMZ**: a zone for internet-facing machines, kept apart from the internal network.
- **VPN**: an encrypted, tamper-checked tunnel across an untrusted network, site-to-site or remote access.
- **Zero trust**: an approach that grants no trust because of network location and checks every session.

**Practice questions**

1. A hardware store in Kongo has this rule list, checked top to bottom: (1) allow 10.30.0.0/16 to anywhere, any port; (2) deny 10.30.9.0/24 (customer Wi-Fi) to 10.30.1.0/24 (the staff PCs and tills); (3) deny everything. What can a customer's phone reach, and what rule list would you use instead?

    ??? note "Answer"
        Everything, tills included: rule 1 matches every address in 10.30.0.0/16 first, so rule 2 never fires. A better list:

        1. Deny 10.30.9.0/24 to 10.0.0.0/8.
        2. Allow 10.30.9.0/24 to anywhere on port 443, and on port 53 for DNS.
        3. Allow the staff range, 10.30.1.0/24, to anywhere.
        4. Deny everything.

2. A business owner says: "Our staff connect through the VPN, so whatever they do on the network is safe." What does the VPN protect, and what doesn't it?

    ??? note "Answer"
        It stops traffic being read or changed on the way. It doesn't check that the device is clean, that the person is who the key says, or what they do once in. Limit each VPN user to the systems they need, use MFA where possible, and remove keys for lost devices.

3. The Kongo hardware store wants a page where builders can check stock. Where should the web server go, and which way should data flow between it and the stock system?

    ??? note "Answer"
        In a DMZ, open to the internet on port 443 only. The stock system pushes a copy of the list out to it, and no rule lets the web server start connections inwards.

## Further reading

- [NIST SP 800-41 Rev. 1: Guidelines on Firewalls and Firewall Policy](https://csrc.nist.gov/pubs/sp/800/41/r1/final), firewall types, rule order and deny by default
- [NIST SP 800-207: Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final), section 2.1 lists the tenets
- [WireGuard](https://www.wireguard.com/) and [its protocol page](https://www.wireguard.com/protocol/), including cryptokey routing
- [OWASP Network Segmentation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Network_Segmentation_Cheat_Sheet.html), zones, DMZs and rules between them
