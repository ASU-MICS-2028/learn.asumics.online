---
title: "Inside a carrier-neutral data centre: power, cooling, uptime and the meet-me room"
course: foundations-of-intelligent-computing
topic: talks-and-visits
order: 1
video: {type: animation, youtube: null}
sources:
  - "KB agenda note (Foundations of Intelligent Computing Systems.md), Thursday 3 Sep, field trips to Google Research and to PAIX Data Centre; times not used"
  - "KB personal notes on the visits (Personal notes.md), the data-centre paragraph, three ideas only (busbars, iSPF, the meet-me room); the customer named there, the speakers and the other sessions not used; the busbar claims (prevents congestion, lighter, cooler) not used as stated, taught D7; the meet-me room taught in its corrected form, one building's room, taught D8"
  - "KB concept notes Meet-Me Room (MMR).md and Incremental Shortest Path First (ISPF).md, checked against the public sources below; wording not used"
  - "KB Group Work for Foundations Seminar.md, Seminar One p2 (adequate network infrastructure and stable power supply in our group's first list); Research Findings p12 (a groupmate's notes list Ghana data centres under question 7), ideas only, no names or wording"
  - "KB Post Seminar Feedback Forms.md, not used (ruling 9)"
  - "~/Projects/School/lessons/foundations-outline.md row 05 01, ruling 7, cross-course links; foundations-taught.md B row on the data centre, C1, C2, D7, D8"
  - "PAIX Data Centres public site, paix.io home page (cloud-and-carrier-neutral data centres in Africa) and paix.io/ghana (PAIX Accra, Ghana's main connectivity hub, international, regional and local networks present, access to submarine cables), read 29 Dec 2026; nothing else about the host used"
  - "Uptime Institute, Tier Classification System, uptimeinstitute.com/tiers, read with WebFetch 29 Dec 2026 (Tier I UPS, IT space, dedicated cooling, engine generator, shut down for maintenance; Tier II redundant capacity components for power and cooling; Tier III concurrently maintainable with redundant distribution paths; Tier IV fault tolerant, several independent and physically isolated systems, continuous cooling; the page gives no uptime percentages); curl to the same URL was redirected away, so the link was checked with WebFetch only"
  - "National Renewable Energy Laboratory for the US Department of Energy, Best Practices Guide for Energy-Efficient Data Center Design, revised July 2024, energy.gov/sites/default/files/2024-07/best-practice-guide-data-center-design.pdf (p7 table 3-1, ASHRAE 2021 recommended inlet 18 to 27 C; p8 inlet above the recommended range speeds up server fans; p9 to p10 hot aisle and cold aisle, front-to-back airflow, blanking empty slots; p24 UPS and n+1 redundancy; p29 PUE as total facility energy over IT energy, an average data centre about 1.6, some below 1.1)"
  - "Wikipedia, Busbar (a metallic strip or bar of copper, brass or aluminium for high-current distribution; flat or hollow shapes shed heat through a high surface-to-cross-section ratio; busways with protective covers let new circuits branch off along their length), read 29 Dec 2026"
  - "Legrand, Choosing the right power distribution, busway vs traditional cabling in data centers, legrand.com/datacenter (vendor page; overhead mounting, layout changes without rewiring, underfloor cabling can obstruct airflow, busway costs more up front), read 29 Dec 2026; on recheck the page returned 403 to automated requests, not worked around, so it is unchecked since and kept as a seller's view"
  - "Wikipedia, Meet-me room and Carrier-neutral data center (each tenant orders a patch to the room and the operator joins them, fibre or copper, one connection can be broken out to several organisations; an IXP may sit in the room; tenants can change provider without moving servers), read 29 Dec 2026"
  - "Ghana Internet Exchange Association, gixa.org.gh (http only; home page, keeps Ghanaian internet traffic in Ghana, run by GIXA, an independent non-profit set up by the Ghana Internet Service Providers Association and others, 24 connected networks; /location, points of presence include PAIX Data Centres (Rack Africa) in Accra; /how-to-connect, order a cross-connect from your router to the IX router; news item of 23 April 2025, networks that exchanged traffic at the GIX were less affected by a recent disruption, Meta, Google and Akamai content networks connected), read with curl 29 Dec 2026; the site's placeholder map coordinates and its Where to connect page, copied from another exchange, not used"
  - "Internet Society, Policy Brief, Internet Exchange Points and Local Interconnection Ecosystems, 13 October 2026, internetsociety.org/resources/policybriefs/2026/ixps-and-local-interconnection-ecosystems (IXPs keep local traffic local, an alternative to sending local traffic abroad and back, lower latency and cost, transit defined, peering defined), read 29 Dec 2026"
  - "Moy J., RFC 2328, OSPF Version 2, April 1998, rfc-editor.org/rfc/rfc2328 (section 1.1, link-state, identical database in every router, each builds a shortest-path tree with itself as root; Dijkstra algorithm, section 16.1)"
  - "Cisco, Change of Default OSPF and IS-IS SPF and Flooding Timers and iSPF Removal, document 211432, cisco.com/c/en/us/support/docs/ip/ip-routing/211432-Change-of-Default-OSPF-and-IS-IS-SPF-and.html (iSPF recalculates only a sub-tree, developed around 2000, removed for OSPF and IS-IS in IOS 16.5.1 because faster router CPUs made it not worth the complexity), read 29 Dec 2026"
  - "Site pages linked: Cloud 02-01, 02-02, 05-02, 06-04, 09-03; Cyber 06-01; SE 06-02; Foundations 01-01, 04-02, 05-02"
  - "Afua Sarfowaa, her Sefwi Bekwai online auction, the road crew's cable cut, every number in the story and the Kwabeng question are invented"
---

# Inside a carrier-neutral data centre: power, cooling, uptime and the meet-me room

## What you'll learn

You'll see what a carrier-neutral data centre does that an office back room can't, from power and cooling to the Uptime Institute's tiers, and how its meet-me room keeps Ghanaian traffic from going abroad and back. We follow one small business deciding where its server should live.

## Before you start

It helps to know what a server and an internet address are. [How networks look to an attacker](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md) in Cyber Security Essentials explains packets and addresses. [Beyond talent](../04-building-capacity/02-beyond-talent.md) explains why power and computing matter for any intelligent system in Ghana.

## Friday evening, closing time

Afua Sarfowaa runs an online auction from an office in Sefwi Bekwai, in the Western North Region (the business and its numbers are made up). Every week she lists about 120 lots of used equipment, such as generators, chainsaws, fridges and sewing machines, each with a dozen photos. Bidding closes at 7pm on Friday. The website runs on a desktop computer in her back office, on one provider's fibre line.

Most of the week the site is quiet. Then, in the last 15 minutes on Friday, about 400 bidders in Sefwi Bekwai, Kumasi, Accra and Abidjan each open around 20 lot pages of about 3 MB, so 24,000 MB must leave the office.

Her line uploads at 20 megabits a second, which is 2.5 MB a second. At that speed 24,000 MB takes 9,600 seconds, 2 hours 40 minutes. The auction is over long before the last pages load.

Last Friday was worse. At 3pm a road crew cut the fibre cable outside town. The mains stayed on and the computer kept humming, but nobody could reach the site until the cable was spliced the next morning. Afua had to cancel the week's auction.

A friend tells her to "move it to a data centre". Another says "just use the cloud". What would each one change?

## What "carrier-neutral" means

A carrier is a company that carries data over long distances, such as a mobile network or a fibre company. A carrier-neutral data centre is run by a company that isn't a carrier, so many carriers bring their fibre into the same building and each customer buys connections from whichever it likes. Renting space there for your own servers is called colocation. A customer can change provider without moving its servers.

We visited one such building, PAIX's data centre in Accra. PAIX's site calls it Ghana's main connectivity hub, with international, regional and local networks present and access to the submarine cables to the rest of Africa and Europe.

For Afua, colocation means taking a server to Accra and paying each month for a slot in a rack (a metal frame that holds servers stacked one above another), with its power and connections. One cut cable outside one town would no longer take her off the air, because she can buy connections from more than one carrier there.

## How power reaches the racks

Power from the grid goes through transformers and switchboards, then UPS systems, which carry the load on batteries or flywheels until generators start, and only then out to the racks. If N units (UPS, generators, cooling) carry the full load, an N+1 design has one more, so any single unit can fail or be serviced while the rest carry on.

The last stretch, out to the racks, is where busbars come in. A busbar is a flat strip or bar of metal, usually copper or aluminium, that carries a large current. A busway is a long busbar in a protective cover, hung above the rows. A tap-off box can plug into it at any point, so a new rack gets power where it stands, and racks can be moved or added without rewiring. Power cables can be bundled under a raised floor instead, but there they can block the cold air pushed through the same space. A flat strip also gives off heat well, since it has a lot of surface for its thickness. Legrand, which sells busways, makes this case on its site (a seller's view) and admits they cost more to install.

## Getting the heat out

Every watt a server uses turns into heat. Servers pull cool air in at the front and push hot air out at the back, so rows are turned to face each other: fronts onto a cold aisle, backs onto a hot aisle. Blank panels fill empty slots so hot air can't loop round to the front, and some buildings seal one aisle off.

The US Department of Energy's design guide (revised July 2024) gives the recommended range for air entering servers as 18 to 27 °C, from ASHRAE (the US engineers' society for heating and cooling). Air hotter than that range can make server fans spin faster and use more power. The guide also explains PUE (power usage effectiveness): the building's total energy in a year divided by the IT equipment's energy. At a PUE of 1.6, which the guide calls average, every 1 kWh the servers use costs another 0.6 kWh on cooling, power losses and everything else. [What the cloud costs, and its carbon](../../cloud-computing/09-running-at-scale/03-cost-and-sustainability.md) shows how that energy turns into a bill and a carbon figure.

## Tiers: how much can break before the servers notice

The Uptime Institute, which sets and checks standards for data centres, describes four tiers on its public page:

| Tier | What it adds | What can still stop the servers |
|---|---|---|
| I | A UPS, a dedicated IT space, dedicated cooling and an engine generator | Maintenance needs a full shutdown; any unexpected failure |
| II | Spare power and cooling units that can be removed without a shutdown | An unexpected failure: power and cooling still reach the servers along one path |
| III | More than one path for power and cooling, so any part can be taken offline for maintenance ("concurrently maintainable") | Unplanned failures can still reach the servers; fault tolerance only comes at Tier IV |
| IV | Several independent systems, physically apart, so one failure doesn't affect IT ("fault tolerant"), plus continuous cooling | Risk rises while a redundant part is down for maintenance |

For measuring uptime, see [Availability and the nines](../../software-engineering-essentials/06-software-quality/02-availability-and-the-nines.md) and [The nines: availability maths and disaster recovery](../../cloud-computing/02-scale-and-failure/02-availability-and-disaster-recovery.md).

A tier covers the building. It won't save Afua if her one server's disk dies, which is why [Scalability, elasticity and fault tolerance](../../cloud-computing/02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) keeps a second server somewhere else.

## The meet-me room and cross-connects

Say Afua's rack and a mobile network's equipment sit in the same building, and she wants the two linked. She orders a patch, a cable from her space to a shared room, and the mobile network does the same. The data centre's staff then join the two at that room. The cable is called a cross-connect, and the shared room is the meet-me room.

An internet exchange point (IXP) can sit in the same room: a shared switch that many networks plug into, so each swaps traffic with all the others over one connection. Exchanging traffic directly like this is peering. The other way, transit, is paying another network to carry your traffic to the rest of the internet.

```mermaid
flowchart LR
    S["Afua's server<br/>in a rented rack"] -- cross-connect --> MMR
    subgraph MMR["Meet-me room"]
        P[Patch panels]
        IX[IXP switch]
    end
    MMR -- cross-connect --> A["Mobile network A"]
    MMR -- cross-connect --> B["Fibre provider B"]
    IX --- C["Mobile network C"]
    IX --- D["Content networks"]
    B --> E["Submarine cable<br/>to Europe"]
```

## Keeping Ghanaian traffic in Ghana

Say a bidder in Kumasi uses mobile network A, and Afua's server uses provider B. If A and B don't exchange traffic anywhere in Ghana, each hands it to whoever sells it transit, which can mean a trip to Europe and back. The Internet Society's 2026 policy brief calls IXPs a cheaper alternative to sending local traffic abroad and back, with less delay.

The Ghana Internet Exchange (GIX) says it keeps Ghanaian internet traffic in Ghana by letting local providers exchange traffic directly. It is run by a non-profit association set up by the Ghana Internet Service Providers Association and others, and lists 24 connected networks. Its points of presence in Accra include PAIX's building, where a network joins by ordering a cross-connect from its router to the exchange's router. In April 2025 GIX wrote that networks exchanging traffic there were less affected by a recent internet disruption.

## How routers find the shortest path

Inside one provider's network, routers must agree on the best path, again whenever a link breaks. A common way is OSPF (Open Shortest Path First), set out in RFC 2328 (1998): every router keeps an identical map of the network's links and works out a tree of shortest paths with itself at the root, using Dijkstra's algorithm. When a link fails, plain OSPF recomputes the whole tree. Incremental SPF (iSPF) is an optimisation used in OSPF and in IS-IS, a similar protocol: it recomputes only the part of the tree the change touches. Cisco has since removed it from IOS (its router software), saying faster router processors made the full calculation quick enough.

## Afua's three choices

| | Back office, improved | Colocation in Accra | A foreign cloud |
|---|---|---|---|
| Power and cooling | A generator and bigger UPS she runs herself | The building's | The provider's |
| Connection | A second line from another provider in Sefwi Bekwai | Any carrier in the building, plus the exchange | Fast, but the server is abroad |
| Who fixes hardware | Afua | Afua, or data-centre staff for a fee | The provider |
| Path to a bidder in Kumasi | Through her own provider | Can stay in Ghana | Abroad and back, unless a copy sits in Ghana |

The back office is cheapest, but every weak point stays hers. The cloud removes the hardware and copes with the Friday rush, but pages cross the sea and the provider charges for data going out; a CDN keeps copies of the photos nearer bidders ([Load balancers and CDNs](../../cloud-computing/05-networking/02-load-balancers-and-cdns.md)). Bidders' names and phone numbers are personal data, so [Sensitive data and the law](../../cloud-computing/06-cloud-security/04-sensitive-data-and-the-law.md) applies if they go abroad: a written contract with the provider, and the country listed when she registers. Afua picks colocation for the auction site.

## In the course

On the Thursday of the seminar week we visited PAIX's data centre in Accra, the same day as [our research lab visit](02-ideas-from-a-research-visit.md). There is no recording or handout, so this page teaches from public sources and leaves out what was seen and said. Our notes from the day name the ideas we followed up: busbars, incremental SPF and the meet-me room.

The visit fell in the same week as the seminar's ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)), in which a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems. One question asked what Ghana needs besides skilled people. Our group's first list included network infrastructure and stable power, and a groupmate's research notes added data centres in Ghana.

## Revision

**Key points**

- In a carrier-neutral data centre many networks meet in one building, and tenants can change provider without moving their servers.
- Power reaches the racks through UPS systems and generators, often along overhead busways. N+1 means one spare unit beyond the load.
- Uptime Institute's tiers run from a site that shuts down for maintenance (Tier I) to a fault-tolerant one (Tier IV). A tier covers the building, not your server.
- In the meet-me room, networks connect by cross-connects or through an IXP. Peering at an exchange such as GIX keeps traffic between Ghanaian networks in Ghana.

**Definitions**

- **Colocation**: renting space, power and connections for your own servers in someone else's data centre.
- **Busway**: a covered busbar (a flat metal conductor) run above the racks, with tap-off boxes feeding each rack.
- **Meet-me room**: the room in a data centre where the building's networks end their cables and are patched to each other.
- **Cross-connect**: a single cable the data centre runs to link two tenants, or a tenant and an exchange.
- **iSPF (incremental shortest path first)**: an optimisation in OSPF and IS-IS that recalculates only the part of the shortest-path tree a change affects.

**Practice questions**

1. An aluminium window and door maker in Kwabeng has a small website, run on a laptop in the workshop, where about 30 people a day look at designs and send enquiries. A salesman offers a rack slot in a Tier III data centre in Accra. Should the business take it?

    ??? note "Answer"
        For: the site would stop going down with the workshop's power. Against: 30 visits a day is a light load, a rack slot means buying a server and travelling to Accra whenever it fails, and Tier III protects the building, not one server. A cheap hosting plan gets most of the benefit. Colocation pays when downtime costs real money or traffic comes in bursts, as with Afua's auction.

2. A company says its app can't go down because its single server sits in a Tier IV data centre. Is that right?

    ??? note "Answer"
        Partly. Tier IV means the building's power and cooling survive a single failure, so a power cut shouldn't reach the server. But the server has one disk and one copy of the app, and a failed disk, a bad update or a fault on the company's only network link still takes it down. Surviving those needs a second server, ideally in another building, and backups.

3. Two Ghanaian internet providers both have equipment in the same carrier-neutral data centre in Accra, yet traffic between their customers goes through Europe. How can that be, and what would fix it?

    ??? note "Answer"
        Sharing a building doesn't connect them. If nobody has ordered a cross-connect or joined the local exchange, each sends the traffic to its transit provider abroad. The reason may be commercial: a big provider may prefer to sell a smaller rival transit than to peer with it. A cross-connect, or both joining an IXP such as GIX, would keep the traffic local and cut delay and cost, but both must agree, and the bigger one loses some transit income.

## Further reading

- [Tier Classification System](https://uptimeinstitute.com/tiers), Uptime Institute. Its own short descriptions of Tiers I to IV.
- [Best Practices Guide for Energy-Efficient Data Center Design](https://www.energy.gov/sites/default/files/2024-07/best-practice-guide-data-center-design.pdf), US Department of Energy, revised July 2024. Sections 3 and 4 cover temperatures and aisles; section 8 covers PUE.
- [Internet Exchange Points and Local Interconnection Ecosystems](https://www.internetsociety.org/resources/policybriefs/2026/ixps-and-local-interconnection-ecosystems/), Internet Society policy brief, October 2026.
- [RFC 2328: OSPF Version 2](https://www.rfc-editor.org/rfc/rfc2328), J. Moy, 1998. Section 1.1 explains the link-state idea in two pages.
