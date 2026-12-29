---
title: "Denial of service: floods, botnets and what you can do"
course: cyber-security-essentials
topic: network-security
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 13.md (23:36 to 24:37 loss of service as the result of interruption; 24:50 to 25:33 a mesh reroutes around a failed link, redundancy and fault tolerance; 25:41 to 26:48 non-malicious and malicious loss of service, the March 2024 cables and Pakistan and YouTube in 2008; 27:48 to 28:49 network capacity, DoS aims at channels and routers as well as web servers, 28:09 the figure said as 30.4 Tbps; 29:08 to 30:16 botnets and excessive demand; 30:25 to 36:07 a training animation on DDoS, botnets and command and control (not reused); 42:55 to 43:32 31.4 Tbps and 35 seconds; 43:14 to 44:06 even 35 seconds costs a business; 45:13 to 48:40 rate limiting, logins or traffic; 48:52 to 49:20 asking the ISP to stop routing traffic, scrubbing services; 50:35 to 52:35 load balancing; 53:13 to 53:37 business continuity as part of incident response; 55:22 to 56:37 doing nothing, one size doesn't fit all, a countermeasure that costs more than the loss; 58:00 to 58:15 defence in depth)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 5.md (59:52 to 60:25 STRIDE's denial of service on a login page, rate limiting)
  - School/Cyber Security Essentials/lectures, L13 deck slides 37 and 38 (checking only; slide 38 cites Cloudflare's 2025 Q4 report)
  - School/Cyber Security Essentials/prosits/Mock Final Exam (traffic-analysis task, named only; its per-source-limit exercise not rebuilt)
  - blog.cloudflare.com/ddos-threat-report-2025-q4 (published 5 Feb 2026; 31.4 Tbps lasting 35 seconds; 47.1 million attacks in 2025; the quarter dominated by the Aisuru-Kimwolf botnet, mostly infected Android TVs; the botnet behind the 31.4 Tbps attack not named)
  - blog.cloudflare.com/ddos-threat-report-2026-h1 (11 Aug 2026; 96.62% of network-layer attacks under 500 Mbps, 90.60% over in under 10 minutes; DNS-based attacks 34.3% of network-layer activity) and ddos-threat-report-2026-q3 (29 Oct 2026; no new record mentioned; 1 Tbps+ attacks down nearly 69% from Q2, "possibly" linked to early-2026 takedowns of four IoT botnets)
  - cisa.gov UDP-based amplification attacks alert TA14-017A (DNS 28 to 54, NTP 556.9, memcached 10,000 to 51,000; ingress filtering, BCP 38)
  - RFC 4987 (SYN flooding and SYN cookies); RFC 2827 / BCP 38 (ingress filtering); caida.org/projects/spoofer (measures networks that allow spoofing)
  - docs.kernel.org ip-sysctl (tcp_synack_retries default 5, last retransmission about 31 seconds, final timeout after 63 seconds; tcp_syncookies default 1)
  - blog.cloudflare.com/unmetered-mitigation (25 Sep 2017; DDoS mitigation unmetered on every plan, Free included)
  - Code run with uv run python3 on 29 Dec 2026 (09:09), on the author's Mac, no network used
---

# Denial of service: floods, botnets and what you can do

## What you'll learn

What denial of service is, the three things a flood can fill, how reflection makes a small attacker big, how botnets take orders, and how to choose a defence.

## Before you start

[How networks look to an attacker](01-networks-and-reconnaissance.md) covers the TCP handshake, [Malware](../02-threats-and-attacks/02-malware.md) explains bots, and [Treating risk](../03-threat-modelling-and-risk/04-treating-risk.md) explains accepting a risk. Cloud Computing's [Load balancers and CDNs](../../cloud-computing/05-networking/02-load-balancers-and-cdns.md) and [The nines](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md) explain those tools and downtime targets.

## Forty-one shops go quiet

Akolbire Nyaaba runs a small web-hosting firm in Nangodi. He looks after the websites of 41 shops in the Upper East, on two servers he rents in a data centre in Accra. Server A, at 203.0.113.5, holds 22 sites. Server B, at 203.0.113.6, holds the other 19. Each has a 1 Gbps line (a thousand million bits a second).

On a Tuesday at 10:40, every site on server A stopped loading. At 10:52 the data centre emailed: 38 Gbps of DNS replies had hit 203.0.113.5, nearly 40 times what his line could carry, so for four hours they were dropping all traffic to that address to protect their other customers. That step is called **blackholing** (or a null route). The server itself was fine. Nobody could reach it.

On Wednesday an email demanded payment in cryptocurrency by Thursday, or "the next one is bigger". On Thursday at 19:05, server B slowed to a crawl. This time the line was nowhere near full. The server was answering requests for one pottery's product pages, about 770 a second from about 3,000 addresses. Each carried a made-up `?ref=` value, so none could be answered from the cache (the copies of finished pages the server keeps so it doesn't rebuild them every time).

What happened each time, and what could Akolbire have done?

## DoS and DDoS

A **denial-of-service (DoS) attack** stops the right people using a service, usually by sending more than something can handle. A **distributed denial-of-service (DDoS) attack** sends it from many machines. One attacking address takes one firewall rule to block; three thousand, each sending a little, look like three thousand customers.

Not every outage is an attack: a shop shared on a big WhatsApp group can get a real crowd. On Tuesday the giveaway was answers to DNS questions server A had never asked.

## Three things a flood can fill

A flood wins by filling any one of three places a shopper's request passes.

```mermaid
flowchart LR
    U[Shoppers] --> L["The line<br/>(1 Gbps)"]
    L --> T["Connection queue<br/>(half-open slots)"]
    T --> W["Web app and database<br/>(pages per second)"]
    V[Volumetric flood] -.fills.-> L
    P[SYN flood] -.fills.-> T
    H[HTTP flood] -.fills.-> W
```

A **volumetric attack** fills the line, like Tuesday's. Nothing on the server helps, because packets are dropped before they arrive, shoppers' with the rest.

A **protocol attack** uses up a table or limit in the network software, such as the SYN flood below.

An **application-layer attack** sends normal-looking requests that are costly to answer. The usual one is an **HTTP flood**, a flood of web page requests, like Thursday's. Each product page needed a database lookup, and server B manages about 150 a second. At 770 a second, most requests waited, then gave up.

## The SYN flood

A TCP connection opens with a handshake: SYN, SYN-ACK, ACK. Until the ACK arrives, the server keeps a note of the half-open connection in a queue.

A SYN flood sends SYNs with forged source addresses, so no ACK ever comes back. Linux resends each SYN-ACK five times by default and gives up on the connection after about 63 seconds. If the queue holds 1,024 slots, about

$$
\frac{1{,}024 \text{ slots}}{63 \text{ seconds each}} \approx 16 \text{ fake SYNs a second}
$$

keep it full, and real shoppers find no room while the line stays almost empty.

The fix is the **SYN cookie** (RFC 4987): when the queue is full, the server keeps no note and hides a small keyed value in its SYN-ACK instead, checking it when the ACK arrives. Linux turns this on by default.

## Reflection and amplification

Tuesday's attacker very likely didn't have 38 Gbps. **Reflection** means sending questions to servers that answer anyone, such as open DNS resolvers, with the source address forged as the victim's, so the answers go to the victim. **Amplification** means choosing questions whose answers are much bigger.

```mermaid
flowchart LR
    B[Botnet] -- "small DNS questions,<br/>'from' 203.0.113.5" --> R1[Open resolver]
    B -- same --> R2[Open resolver]
    B -- same --> R3[Open resolver]
    R1 -- "big answers" --> A["Server A<br/>203.0.113.5"]
    R2 -- "big answers" --> A
    R3 -- "big answers" --> A
```

The US Cybersecurity and Infrastructure Security Agency (CISA) puts the DNS answer at 28 to 54 times the question, NTP (the time service) at 556.9 times, and memcached (a cache never meant to face the internet) at 10,000 to 51,000. So 38 Gbps of DNS answers needed only

$$
\frac{38 \text{ Gbps}}{54} \approx 0.7 \text{ Gbps} \quad\text{to}\quad \frac{38 \text{ Gbps}}{28} \approx 1.4 \text{ Gbps}
$$

of questions, spread across a botnet.

It works because some networks let out packets with forged sources. BCP 38 (a "Best Current Practice" document, RFC 2827, from 2000) asks every network to drop them. CAIDA's [Spoofer project](https://www.caida.org/projects/spoofer/) measures which networks still don't.

## Botnets and command and control

A **botnet** is a set of infected machines an attacker controls remotely, often home routers, cameras and TV boxes with default passwords. Orders come from **command and control** (C2): servers that tell every bot what to hit and for how long. Many botnets are rented out as "stresser" services, so someone with no skills at all can order an attack like Tuesday's. Taking down the C2 can silence the bots, at least until the operators rebuild. Cloudflare's report for the third quarter of 2026 says attacks over 1 Tbps (terabits, or million million bits, per second) fell by nearly 69% from the quarter before, possibly because law enforcement took apart four of the largest botnets of connected devices in early 2026.

Cloudflare's report for the fourth quarter of 2025, published in February 2026, gives the largest attack on record as 31.4 Tbps, lasting about 35 seconds, in a quarter dominated by the Aisuru-Kimwolf botnet of mostly infected Android TVs. Its 2026 reports, the latest in October, mention no bigger one. Most attacks are tiny by comparison. In the first half of 2026, Cloudflare says, 96.62% of network-layer attacks (floods of raw packets, rather than web requests) were under 500 Mbps and 90.60% ended within 10 minutes. Most wouldn't fill even half Akolbire's line; the ones that hurt him are the bigger few, or floods aimed at the app like Thursday's.

## What Akolbire can do

### Rate limiting

A **rate limit** caps how fast one source may send. On Thursday night Akolbire turned on a per-address limit. This sketch tests one, a **token bucket**: each address earns 5 tokens a second, saves up to 20 and spends one per request. Run it with `uv run python3 rate_limit.py`.

```python
# A token bucket on made-up traffic. Nothing here touches a network.
from collections import defaultdict

RATE = 5     # each address earns 5 requests a second...
BURST = 20   # ...and can save up to 20 for a burst

tokens = defaultdict(lambda: BURST)
last_seen = {}

def allow(addr, t):
    if addr in last_seen:
        tokens[addr] = min(BURST, tokens[addr] + (t - last_seen[addr]) * RATE)
    last_seen[addr] = t
    if tokens[addr] >= 1:
        tokens[addr] -= 1
        return True
    return False

# One minute of traffic: (time in seconds, group, address)
events = []
for i in range(12000):                      # one address, 200 requests a second
    events.append((i / 200, "one noisy address", "noisy"))
for j in range(3000):                       # 3,000 bots, one request every 4 s each
    for k in range(15):
        events.append(((j % 400) / 100 + 4 * k, "3,000 bots", f"bot{j}"))
for s in range(20):                         # 20 shoppers, each on their own address
    for k in range(30):
        events.append((s / 10 + 2 * k, "20 shoppers, own addresses", f"home{s}"))
events.sort()

sent, allowed = defaultdict(int), defaultdict(int)
for t, group, addr in events:
    sent[group] += 1
    allowed[group] += allow(addr, t)

for group in sent:
    blocked = 100 * (sent[group] - allowed[group]) / sent[group]
    print(f"{group:28} sent {sent[group]:6,}  let through {allowed[group]:6,}  blocked {blocked:3.0f}%")

# 20 shoppers, own addresses   sent    600  let through    600  blocked   0%
# 3,000 bots                   sent 45,000  let through 45,000  blocked   0%
# one noisy address            sent 12,000  let through    319  blocked  97%
```

The limit stopped 97% of the noisy address and none of the botnet, since each bot sends once every four seconds. It can also catch real shoppers, because mobile networks often put many phones behind one public address (carrier-grade NAT). And no rate limit helps once the line is full.

### Scrubbing and CDNs

A **scrubbing service** routes your traffic through its own huge centres during an attack, filters the attack out and passes clean traffic on. It is usually paid.

A **content delivery network (CDN)** is a set of servers around the world that stand in front of your site, cache its pages and answer visitors nearby. It can absorb a flood far bigger than one line. Cloudflare has said since 2017 that its DDoS mitigation is unmetered on every plan, Free included.

So Akolbire points all 41 sites at a CDN, sets the cache to ignore made-up query strings like Thursday's, and turns on a challenge page (a check a browser passes and a simple bot doesn't) when traffic jumps. Behind the CDN, every request reaches his servers from the CDN's own addresses, so the per-address limit has to be set at the CDN (see [Who is really calling](../../software-engineering-essentials/05-software-architecture/05-cdns-load-balancers-and-caches.md#who-is-really-calling)). Two more details matter. The attacker knows 203.0.113.5 and .6, so the servers need new addresses kept out of DNS. And their firewalls must accept web traffic only from the CDN's published ranges, or the attacker goes round it; [Firewalls, segmentation and VPNs](04-firewalls-segmentation-and-vpns.md) covers those rules.

### Load balancing

A **load balancer**, which shares requests between servers, sits behind the line, so it can't help once the line is full, and 770 requests a second is more than twice what both servers manage together.

### Riding it out, with a plan

Accepting some downtime is fair once the sums show protection costs more than the attacks do. It comes with a **business continuity plan**: how the business keeps working while the service is down. For Akolbire that is a status page hosted elsewhere listing each shop's phone number, a message ready for all 41 owners, and a target for how fast each site must be back (the RTO in [The nines](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md)). He didn't pay the demand; paying promises nothing and funds the next attack.

| Option | Tuesday (38 Gbps reflection) | Thursday (HTTP flood, 3,000 bots) | Cost |
|---|---|---|---|
| Per-address rate limit | no help, the line is full | barely, and can catch mobile shoppers | free |
| Blackholing | ends the flood and the sites | not needed | the address |
| Scrubbing service | yes | partly | paid |
| CDN in front, servers hidden | yes | yes, with caching and challenges | free to paid |
| Load balancing | no | not at 770 a second | another server |
| Accept, with a continuity plan | sites down, shops still reachable | same | time to write it |

No one row covers both nights, so Akolbire layers them: defence in depth, from [Attack surface and defence in depth](../01-security-foundations/03-attack-surface-and-defence-in-depth.md).

## Trying it safely

Never flood anything to see what happens; the sketch above is safe because it sends nothing. The reconnaissance lab's rule holds for every test: only touch machines you own or have written permission to test. Ghana's Cybersecurity Act 2020 (Act 1038), from the [Cyber Security Authority](https://csa.gov.gh/), and the Electronic Transactions Act 2008 (Act 772) apply to attacks on computer systems, and paying a stresser service to hit someone's site is one.

## In the course

Lecture 13 taught this. It placed loss of service as the result of interruption (23:36 to 24:37) and set a non-malicious case, the March 2024 cable cuts, against a malicious one, Pakistan's 2008 bad route for YouTube (25:41 to 26:48; see [Cloudflare on the cable cuts](https://blog.cloudflare.com/undersea-cable-failures-cause-internet-disruptions-across-africa-march-14-2024/) and the [RIPE NCC case study](https://www.ripe.net/about-us/news/youtube-hijacking-a-ripe-ncc-ris-case-study/)). It covered floods on lines and routers as well as web servers (27:48 to 28:49), botnets (29:08 to 30:16) and, in a short animation, command and control (30:25 to 36:07).

The record was first said as 30.4 Tbps (28:09); the slide and later discussion give Cloudflare's 31.4 Tbps and 35 seconds (42:55 to 43:32), with the point that even 35 seconds can cost a business (43:14 to 44:06).

The class then discussed rate limiting of logins or traffic (45:13 to 48:40); asking the ISP (internet service provider) to stop routing traffic, and scrubbing services (48:52 to 49:20); load balancing (50:35 to 52:35); and business continuity as part of incident response (53:13 to 53:37). A student offered doing nothing, since excess packets get dropped (55:22), though when the flood is bigger than the line those include customers'. The lecturer said no single measure fits every case and that a countermeasure costing more than the loss may be skipped (56:04 to 56:37), then closed on defence in depth (58:00 to 58:15). SYN floods, reflection and CDNs weren't covered; they come from public sources.

Earlier, Lecture 5's STRIDE exercise named overloading a login page as a denial-of-service threat, with rate limiting as the fix (59:52 to 60:25). The mock final, a practice paper, included an offline traffic-analysis task on a fictional public portal.

## Revision

**Key points**

- DDoS comes from many machines, so blocking one address doesn't work.
- Volumetric floods fill the line, SYN floods fill the connection queue, and application-layer floods fill the server's work. Each needs a different defence.
- Reflection and amplification turn a small stream of forged questions into a big flood; BCP 38 filtering stops the forging.
- Botnets take orders from command-and-control servers. Cloudflare's record is 31.4 Tbps for about 35 seconds, but most attacks are small and short.

**Definitions**

- **Denial-of-service (DoS) attack**: an attack that stops legitimate users reaching a service, usually by overloading it.
- **Distributed denial-of-service (DDoS) attack**: a DoS attack from many machines at once.
- **SYN flood**: filling a server's queue of half-open TCP connections with SYNs from forged addresses.
- **SYN cookie**: a keyed value in the SYN-ACK that lets a server finish a handshake without keeping a note.
- **Botnet**: infected machines controlled remotely by an attacker.
- **Token bucket**: a rate limit where each source earns tokens at a fixed rate, saves a set number and spends one per request.
- **Blackholing**: telling routers to drop all traffic to an address.
- **Content delivery network (CDN)**: servers spread around the world that stand in front of a site, cache it and answer visitors nearby.
- **Business continuity plan**: how a business keeps working while a service it relies on is down.

**Practice questions**

1. A crafts shop in Pelungu sells baskets from one server with a 1 Gbps line. Name the kind of flood: (a) 12 Gbps of NTP replies arrive; (b) the line is nearly idle, but new visitors can't connect and the half-open queue is full; (c) 2,000 addresses each request the price-list page once every five seconds and the database is flat out.

    ??? note "Answer"
        (a) Volumetric, by reflection and amplification through NTP servers. (b) A SYN flood, a protocol attack; SYN cookies fix it. (c) Application-layer, an HTTP flood. Per-address limits won't catch it; caching and a CDN with challenges help more.

2. Bots can send 200 Mbps of spoofed NTP requests between them. Using CISA's factor of 556.9, about how big is the flood at the victim, and who could have stopped it beforehand?

    ??? note "Answer"
        200 × 556.9 = 111,380 Mbps, about 111 Gbps. The owners of the open NTP servers could stop answering that kind of request, and the bots' networks could drop forged source addresses (BCP 38).

3. A Pelungu leatherworker who sells bags online loses about GHS 300 for each day his site is down and expects about two days of attacks a year. Scrubbing would cost GHS 4,000 a year; a CDN offers DDoS protection free. Use the cost-benefit formula from [Treating risk](../03-threat-modelling-and-risk/04-treating-risk.md) to decide on scrubbing.

    ??? note "Answer"
        ALE (the expected loss a year) before = 300 × 2 = GHS 600. With ACS the safeguard's yearly cost, CBA = ALE before − ALE after − ACS = 600 − ALE after − 4,000, which is below zero even if scrubbing cut his losses to nothing, so skip it. Use the free CDN, with the server reachable only through it, and a short continuity plan.

## Further reading

- Cloudflare, [DDoS threat report for 2025 Q4](https://blog.cloudflare.com/ddos-threat-report-2025-q4/) (the record) and [2026 H1](https://blog.cloudflare.com/ddos-threat-report-2026-h1/) (how small and short most attacks are)
- CISA, [Understanding denial-of-service attacks](https://www.cisa.gov/news-events/news/understanding-denial-service-attacks) and [UDP-based amplification attacks](https://www.cisa.gov/news-events/alerts/2014/01/17/udp-based-amplification-attacks)
- [RFC 4987: TCP SYN flooding attacks and common mitigations](https://www.rfc-editor.org/rfc/rfc4987) and [RFC 2827 (BCP 38): network ingress filtering](https://www.rfc-editor.org/rfc/rfc2827)
- OWASP, [Denial of Service Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Denial_of_Service_Cheat_Sheet.html)
