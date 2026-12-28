---
title: "CDNs, load balancers, proxies and caches"
course: software-engineering-essentials
topic: software-architecture
order: 5
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 10.md (summary line 23; group exercise L1200 to L1203; feedback L1254 to L1261, for how it was taught only)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 11.md (14:24 to 14:37)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 13.md (71:46 to 74:10, 76:50)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 14.md part b (00:00 to 08:06, 13:15 to 14:49, 15:09 to 16:54)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 16.md (02:13 to 03:56)
  - AWS ElastiCache user guide, "Caching strategies" (lazy loading, write-through, TTL)
  - Microsoft Azure Architecture Center, "Cache-Aside pattern" (staleness after writes, local caches per instance, write-behind in passing)
  - martinfowler.com/bliki/TwoHardThings.html (Phil Karlton's line)
  - AWS Elastic Load Balancing docs, "Sticky sessions for your Application Load Balancer"
  - MDN, X-Forwarded-For (with one reverse proxy, use the rightmost address)
  - github.com/ASU-MICS-2028/se-company-a-capstone (backend/README.md lines 158 to 164)
  - github.com/ASU-MICS-2028/se-company-b-capstone (docs/architecture/README.md lines 16 and 83)
---

# CDNs, load balancers, proxies and caches

## What you'll learn

Where a CDN, a load balancer, a reverse proxy and a cache sit in a design, and the questions each one makes you answer: how stale a copy may be, when to throw it away, whether a user must stick to one server, and who the server thinks is calling.

## Before you start

Read the Cloud Computing lesson on [load balancers and CDNs](../../cloud-computing/05-networking/02-load-balancers-and-cdns.md) first: it explains how these parts work (picking a server, health checks, edge locations, `Cache-Control` headers), and this lesson doesn't repeat it. [Scalability, elasticity and fault tolerance](../../cloud-computing/02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) explains stateless servers. The Proxy pattern in [structural patterns](../04-design-patterns/02-structural-patterns.md) and `lru_cache` in [choosing data structures](../04-design-patterns/04-choosing-data-structures.md) are the in-code versions of what follows.

## Morning prices at a Sampa sawmill

Akwasi Fofie keeps the website for a sawmill in Sampa that sells timber from three yards. Carpenters check the day's prices on their phones before they set off: what a wawa board or a bundle of odum planks costs today. A clerk at each yard types in any change.

Last year the site fell over every morning, when a few hundred carpenters checked at once and every page view went to the database. So Akwasi added a cache that keeps each price in memory for 60 seconds before asking the database again. The site stayed up.

Then the complaints started. Mid-morning a clerk raised the wawa board from GH₵ 45 to GH₵ 52, and carpenters kept seeing 45 for most of a minute. One turned up with money for the old price and argued with the clerk at the gate. The cache made the site fast and made it wrong.

Where should each of these parts go, and how do you keep a cache honest?

## Where each part sits

A busy site puts layers between the phone and the database. Each answers what it can and passes the rest inward.

```mermaid
flowchart LR
    P[Carpenter's phone] --> C[CDN edge]
    C -- "photos, scripts" --> P
    C -- "pages and prices" --> R[Reverse proxy or load balancer]
    R --> A1[App server 1]
    R --> A2[App server 2]
    A1 --> K[(Shared cache)]
    A2 --> K
    A1 --> D[(Database)]
    A2 --> D
```

The **CDN** keeps files that are the same for everyone near the phone (see the [Cloud lesson](../../cloud-computing/05-networking/02-load-balancers-and-cdns.md)). The **reverse proxy** and **load balancer** are the front door that forwards each request to a server behind it (same lesson). Behind the app servers, the **cache** is a fast store (often in memory, such as Redis or Memcached) that keeps answers already fetched, so most reads never reach the database.

We start with the cache, where Akwasi went wrong.

## Cache-aside: read the copy, fetch on a miss

Akwasi built **cache-aside** (AWS calls it **lazy loading**). The code checks the cache first. A fresh copy there is a **cache hit**. Otherwise it's a **cache miss**: the code reads the database, keeps a copy in the cache and returns it. The 60 seconds is a **TTL** (time to live): how long a copy may be used before it counts as expired.

The trouble is the write. When the new price went in, the database changed, but the cache still held 45 with up to 60 seconds left on it, and nothing told the cache. Here are three ways to handle the write, side by side on one simulated morning: one request a second for three minutes, with the clerk changing the price at second 62.

```python
# Akwasi's price board: a cache in front of the database.
TTL = 60  # seconds a cached price may be used


def morning(on_change):
    database = {"wawa board": 45}  # cedis per board
    cache = {}  # item -> (price, time it was stored)
    db_reads = 0
    stale = 0

    def read(item, now):
        nonlocal db_reads
        if item in cache:
            price, stored = cache[item]
            if now - stored < TTL:
                return price  # hit
        db_reads += 1  # miss: ask the database, keep a copy
        price = database[item]
        cache[item] = (price, now)
        return price

    for now in range(180):  # one carpenter's request every second for 3 minutes
        if now == 62:  # a clerk raises the price
            database["wawa board"] = 52
            on_change(cache, "wawa board", 52, now)
        if read("wawa board", now) != database["wawa board"]:
            stale += 1
    return db_reads, stale


def ttl_only(cache, item, price, now):
    pass  # the cache is left alone and expires by itself


def delete_on_write(cache, item, price, now):
    cache.pop(item, None)  # the next read misses and fetches 52


def write_through(cache, item, price, now):
    cache[item] = (price, now)  # put the new price in the cache as well


for name, on_change in [("TTL only", ttl_only), ("delete on write", delete_on_write),
                        ("write-through", write_through)]:
    db_reads, stale = morning(on_change)
    print(f"{name:<16} database reads: {db_reads}   stale answers: {stale}")

# TTL only         database reads: 3   stale answers: 58
# delete on write  database reads: 4   stale answers: 0
# write-through    database reads: 3   stale answers: 0
```

Without a cache, 180 requests would be 180 database reads; all three versions need three or four. With the TTL alone, the copy fetched at second 60 lives until second 120, so 58 requests in a row get 45 after the change: Akwasi's bug. Deleting the cached copy when the price changes is called **invalidation**; it costs one extra database read and fixes it. **Write-through** goes further: the code that saves the price to the database puts it in the cache too, in the same operation, so nobody even pays for a miss. The cost moves to the write, which now has two places to update and must decide what happens if the second fails.

**Write-behind** (or write-back) writes to the cache now and to the database later, often in batches: fast writes, but anything not yet saved is lost if the cache dies.

## Why invalidation is hard

Phil Karlton's well-known line, quoted on Martin Fowler's site, says the two hard things in computer science are cache invalidation and naming things. Each cached copy is stored under a **key**, the name you look it up by (here, `"wawa board"`), and deleting a key looks simple. Three standard problems make it hard, and the first is timing:

```mermaid
sequenceDiagram
    participant F as Carpenter's read
    participant K as Cache
    participant D as Database
    participant V as Clerk's write
    F->>K: price? (miss)
    F->>D: read price
    D-->>F: 45
    V->>D: save 52
    V->>K: delete price
    F->>K: store 45
    Note over K: 45 sits in the cache until its TTL runs out
```

The carpenter's read fetched 45 and stalled. In that gap the clerk saved 52 and deleted the cached copy, then the slow read finished and put 45 back. It needs bad luck, but a busy site gets unlucky often enough. So keep a TTL even when you invalidate on write: a bad copy can't outlive it.

The second is that copies live in more than one place. Say Akwasi grows to two app servers, each with its own cache in memory, like Python's `lru_cache`. The new price is saved through server 1, which clears its copy. Server 2 never hears of it, and the load balancer sends half the carpenters there, so two carpenters in the same workshop see different prices. Microsoft's cache-aside guide warns of this: a cache inside each server is private, so copies drift apart. A **shared cache**, one store every server reads, has a single copy to clear.

The third is a **cache stampede**: a popular key expires and every request in the next instant misses, all hitting the database together. One fix lets only the first miss fetch while the others wait or use the old copy a moment longer. Another adds a few random seconds to each TTL so keys don't all expire at once.

## Choosing a TTL

A TTL is a business decision written as a number. For each kind of data, ask how stale a copy can be before someone is hurt, and how often the data changes.

| Data on Akwasi's site | How it changes | A reasonable choice |
|---|---|---|
| Timber photos, scripts, styles | at a new release | CDN, a long TTL and a new file name for each version (see the Cloud lesson) |
| Opening hours and yard directions | a few times a year | shared cache, TTL of an hour, delete when edited |
| Today's prices | any time a clerk changes one | shared cache, write-through, short TTL as the safety net |
| A clerk's login | per person | not in a shared page cache at all |

The last column isn't fixed. A sawmill that takes payment on the site might not cache prices at all, and one with twenty customers doesn't need a cache yet.

## Sticky sessions

When a clerk logs in, the app must remember that this phone belongs to the clerk at the second yard. If that memory lives inside server 1, every request from that phone must go back to server 1.

With **sticky sessions** (session affinity), the load balancer sets a cookie on the first reply and uses it to send every later request from that browser to the same server. It's tempting because the session can stay in memory. The costs come later:

- When server 1 dies or is replaced, every user stuck to it loses their session.
- Load stops being even: if the busiest users landed on server 1, they stay there however quiet server 2 is.
- Taking a server out for an update means waiting for its users to leave, or logging them out.

Keeping sessions outside the servers, as the [Cloud lesson](../../cloud-computing/02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) shows, removes all three, so sticky sessions are best treated as a stopgap.

## Who is really calling

Akwasi lets carpenters sign up for a text when a price changes, and limits each IP address (the number that identifies a machine on the internet) to five sign-ups an hour. Then he puts nginx in front of his app. Every sign-up now arrives from nginx, so to the app the whole of Sampa is one person, locked out after five.

The usual fix: the proxy adds an `X-Forwarded-For` header holding the caller's address, and the app reads it. But a header is just text that anyone can send, so if the app trusts it from any caller, someone can send a made-up address with every sign-up and never hit the limit. So the app should believe the header only when the request came from a proxy it knows, and then only the last address in it, the one the proxy added. For everyone else it reads the normal address.

## In the course

These parts came up in system design discussions, not a lecture of their own. In Lecture 11 the lecturer promised a diagram of when to put a CDN, a proxy server and a load balancer in a design, saying you have to know why (14:24 to 14:37). In Lecture 13, reviewing a ride-hailing architecture diagram, he described threshold-based and round-robin load balancing (71:46 to 74:10) and pointed out that the diagram had no CDN (76:50). In Lecture 14's second part, on a messaging app's design, he asked why media goes through a CDN (00:00 to 05:07), said a CDN is not secure by itself (07:36 to 08:06), and described the load balancer as keeping a register of its backend servers and how loaded each is (13:15 to 14:49). A student said the design's user connection cache remembers which server each user is on, and he agreed (15:09 to 16:54): the nearest the course came to sticky sessions. In Lecture 16 (02:13 to 03:56) he traced a streaming site's requests through a load balancer to an API gateway, and Redis and Memcached came up for caching. Earlier, in Lecture 10's design exercise, one group proposed cache-aside for menu reads with "proper cache invalidation strategies", and the feedback praised them for thinking about reads and writes. TTLs, write-through and sticky sessions weren't taught by name; those parts draw on AWS's and Microsoft's public guides. The read-then-delete race and stampedes are standard caching problems found in most writing on caches.

In the final project, both companies put a proxy in front of their API and wrote down how it works.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. Its two web routes have no login, so some limits count requests per client address (`backend/README.md`, lines 158 to 164). The README explains that behind a tunnel or a proxy "every request comes from the proxy", so the server must read the real address from `X-Forwarded-For`. By default it trusts that header only from a proxy on the same machine; for one elsewhere you name its address, and you never use `*` on a server the internet can reach directly, "or anyone can send a false address and dodge the limits".
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare, which sends drivers in Accra service reminders and helps them find checked mechanics. Their architecture page (`docs/architecture/README.md`, lines 16 and 83) puts two proxies in a row: Traefik [ends the HTTPS connection](../../cloud-computing/05-networking/02-load-balancers-and-cdns.md) and forwards traffic to nginx, which serves the admin console's files itself and passes API requests on to the FastAPI service. Staging runs this way; production is planned.

## Revision

**Key points**

- Cache-aside reads the cache first and fills it on a miss. A TTL alone serves stale data until it expires, so delete on write or write through, and keep a TTL as a safety net.
- Invalidation goes wrong through timing, through private copies on each server, and through stampedes.
- Choose a TTL per kind of data, by how much a stale copy hurts and how often it changes.
- Sticky sessions lose users when a server dies, spread load unevenly and make updates awkward; stateless servers are the better default.
- Behind a proxy, read `X-Forwarded-For` only from proxies you trust, and only the address your proxy added.

**Definitions**

- **Cache-aside (lazy loading)**: the app checks the cache, and on a miss reads the database and stores a copy in the cache.
- **TTL (time to live)**: how long a cached copy may be used before it counts as expired.
- **Cache invalidation**: removing or replacing a cached copy because the data behind it has changed.
- **Write-through**: every write updates the database and the cache in the same operation.
- **Write-behind (write-back)**: writes go to the cache first and reach the database later, often in batches.
- **Cache stampede**: many requests missing at once when a popular key expires, all going to the database together.
- **Sticky sessions (session affinity)**: a load balancer setting that keeps sending one user's requests to the same server.
- **X-Forwarded-For**: a header a proxy adds to say which address the request originally came from.

**Practice questions**

1. The district assembly's website posts a weekly market-day notice. It is edited on Friday evening, and a few hundred traders read it on market morning. The developer wants write-through caching with a 5-second TTL. What would you suggest instead, and why?

    ??? note "Answer"
        A 5-second TTL sends readers back to the database every few seconds for data that changes weekly. Use cache-aside with a long TTL (a day, say) and delete the cached copy when the notice is edited. Write-through isn't wrong, just more than this needs.

2. A ticket-booking site runs on two servers behind a load balancer with sticky sessions, because each server keeps logins in memory. At noon the team needs to take server 1 out for an update, and half the users are stuck to it. What happens, and what would you change?

    ??? note "Answer"
        The load balancer keeps sending those users to server 1, so the team must either wait for their sessions to end (which can take hours) or pull the server and log them all out mid-booking. Move sessions out of the servers into a shared store or a signed token, then switch stickiness off. Any server can then be taken out at any time.

3. A shop's app limits each address to five password attempts a minute. After the team puts a reverse proxy in front of it, every customer is locked out within seconds. A teammate's fix is to read the address from `X-Forwarded-For` on every request. What was wrong before, what's wrong with the fix, and what should they do?

    ??? note "Answer"
        Every request came from the proxy, so all customers counted as one address. The fix trusts a header any caller can write, so an attacker sends a new made-up address with each guess. Read `X-Forwarded-For` only from the known proxy's address, take the last entry (the one the proxy added), and make sure the app can't be reached except through the proxy.

## Further reading

- [Caching strategies](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Strategies.html), AWS's guide to lazy loading, write-through and TTLs, with their trade-offs
- [Cache-Aside pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside), Microsoft's write-up, including staleness after writes and private caches per server
- [Two hard things](https://martinfowler.com/bliki/TwoHardThings.html), Martin Fowler's page on Phil Karlton's line and its variations
- [Sticky sessions for your Application Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/sticky-sessions.html), how one load balancer does it, with cookies
- [X-Forwarded-For](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For), MDN's page on the header, which address to trust, and its security risks
