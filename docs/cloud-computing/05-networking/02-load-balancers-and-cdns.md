---
title: "Load balancers and CDNs"
course: cloud-computing
topic: networking
order: 2
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/lectures/week05_lecture.pptx (slides 9 to 12)
  - School/Cloud Computing/prosit 2/week05_lab_Students.docx (Lab 5, Part B and the CDN homework extension)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 9.md (01:44 to 39:18, paper review)
  - School/Cloud Computing/Papers/Cloud_Load_Balancers_Need_to_Stay_Off_the_Data_Path.pdf (abstract; section II on traffic, DSR and the 80% figure)
  - docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html (defaults 30 s, 5 healthy, 2 unhealthy)
  - cloudflare.com/network (Accra listed)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (frontend/.nginx/nginx.conf, deploy/terraform/cloudfront.tf)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (backend/main.py no_store middleware, docs/AWS_DEPLOYMENT.md step 1.5)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (docs/learnings.md L-002)
---

# Load balancers and CDNs

## What you'll learn

How a load balancer shares requests between servers and notices when one dies, what a CDN is and why it helps users far from your servers, and how a few caching headers decide whether people get your latest app or a stale one.

## Before you start

Read [scalability, elasticity and fault tolerance](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md) first. It explains why you'd run several copies of a server, and why those servers should keep nothing about users between requests. [VPCs, subnets and CIDR](./01-vpcs-subnets-and-cidr.md) shows where a load balancer sits in a cloud network.

## Market prices at 6am

A small team runs an app that shows farmers the day's maize, yam and cassava prices in the big markets. The server is rented in Europe. A radio station mentions the app on its morning show, and at 6am thousands of farmers open it at once.

Two things go wrong. The one server can't answer everyone, so requests time out. And a farmer near Bolgatanga on a weak mobile signal waits a long time for every file, because each one has to travel from Europe and back.

One is too much work for one machine; the other is distance. Which tool fixes which?

## One front door, many servers

A **load balancer** is a service that receives every request for your app and passes each one to one of several servers behind it. Users only ever see the load balancer's address, so you can add, remove or replace servers without telling anyone.

```mermaid
flowchart LR
    P1[Farmer's phone] --> LB[Load balancer]
    P2[Farmer's phone] --> LB
    P3[Farmer's phone] --> LB
    LB --> S1[Server 1]
    LB --> S2[Server 2]
    LB -. health check fails .-> S3[Server 3, stopped]
```

The servers it can send to form a **target group**. If you attach the target group to an auto scaling group, each new server it starts joins the target group, and the load balancer starts using it.

### How it picks a server

The simplest rule is **round robin**: take turns. It works when every request takes about the same time.

Here's where it breaks. Say farmers can also upload a crop photo, which takes 3 seconds of server time, while a price check takes half a second:

```python
# Two servers. A request arrives every second: a photo upload (3 seconds
# of work), then a price check (half a second), then an upload, and so on.
requests = [3 if i % 2 == 0 else 0.5 for i in range(20)]

def run(pick):
    queues = [[], []]                 # finish times of each server's requests
    waits = []
    for t, work in enumerate(requests):
        # requests already finished have left the server
        queues = [[f for f in q if f > t] for q in queues]
        s = pick(t, queues)
        start = max([t] + queues[s])  # wait for that server's queue
        waits.append(start - t)
        queues[s].append(start + work)
    return waits

round_robin = lambda t, queues: t % 2
fewest_open = lambda t, queues: min((len(q), i) for i, q in enumerate(queues))[1]

for name, pick in [("round robin", round_robin), ("fewest open", fewest_open)]:
    waits = run(pick)
    print(f"{name:<12} longest wait: {max(waits):>4} s   average wait: {sum(waits) / len(waits):.2f} s")

# round robin  longest wait:    9 s   average wait: 2.25 s
# fewest open  longest wait:    0 s   average wait: 0.00 s
```

With round robin, every upload lands on server 0. It gets 3 seconds of work every 2 seconds, so its queue keeps growing while server 1 sits mostly idle. Sending each request to the server with the fewest requests still open (called **least connections**) looks at how busy each server is right now, and nobody waits.

This is the worst case, rigged to line up with two servers. Real traffic is messier, but round robin ignores how busy each server is, so long requests can still pile up on one by chance.

### Health checks

A load balancer keeps calling a page such as `/health` on each server. If it answers with status 200 (HTTP for "OK"), the server is healthy. After a set number of failures in a row, the load balancer stops sending it requests; after a set number of passes, it goes back in.

The numbers matter. On an AWS Application Load Balancer, the defaults are a check every 30 seconds, 2 failures in a row to mark a server unhealthy, and 5 passes in a row to bring it back. So a dead server can keep getting requests for about a minute, and a recovered one waits two and a half minutes for traffic. Teams often shorten the interval.

What `/health` tests is a choice: "I'm running" misses a server that can't reach its database, but testing the database marks *every* server unhealthy during a short blip. The [Kubernetes lesson](../03-containers-and-microservices/02-kubernetes-basics.md) has the same trade-off with liveness and readiness probes.

## Reading the request, or just passing it on

A **layer 7 load balancer** (the layer where HTTP lives) reads each request. So it can send `/api/...` to one target group and everything else to another, or pick by host name: every browser request carries a `Host` header naming the site it wants, which is how one load balancer or server can serve many sites. On AWS this is the **Application Load Balancer (ALB)**.

A **layer 4 load balancer** works one layer down, with TCP and UDP, the rules that carry raw bytes between two machines. It doesn't read requests. It picks a server when a connection opens and passes bytes along, which is fast and suits things that aren't websites, such as streams of sensor readings. On AWS this is the **Network Load Balancer (NLB)**.

### A reverse proxy on one server

A **reverse proxy** is a program on your own server that receives requests and forwards them on. nginx and Caddy are the common ones. nginx can serve the app's files and pass API calls to the backend, so the browser sees one address. It can also share requests across several servers, and Caddy gets HTTPS certificates automatically.

### Handling HTTPS at the front door

**TLS** is the encryption behind HTTPS. Say the price app's servers sit in a private subnet, with only the load balancer facing the internet. Phones talk HTTPS to the load balancer, which holds the certificate (often a free one from AWS Certificate Manager or Let's Encrypt), so you renew one certificate, not one per server. This is **TLS termination**. The hop from the load balancer to the servers is then plain HTTP unless you encrypt it too: maybe fine for market prices, usually not for health records.

## When the load balancer is the bottleneck

In the paper review session, a classmate presented a paper by researchers at Alibaba Cloud and Zhejiang University: Zhang et al., "Cloud Load Balancers Need to Stay Off the Data Path" (IEEE Transactions on Cloud Computing, 2025, DOI 10.1109/TCC.2025.3595172). One of their clusters averaged more than 1.8 terabits a second over 30 days, growing about 2% a month, and all of it passed through load balancers.

Their older design put the load balancer in the middle both ways, request and reply. For downloads, replies are most of the traffic. So they moved to **direct server return**: the server replies straight to the user, and only requests pass through the load balancer. The paper says this let around 80% of the traffic skip it.

In their newest design, the load balancer only helps set up each connection; after that, the two ends talk directly. They report 16% lower latency, nearly three times the throughput, and ten times as many new connections per second on the same load balancer resources, and they have run it in production for five years.

A pilot app will never stretch a managed load balancer this far.

## Bringing files closer: CDNs

Now distance. A trip from northern Ghana to Europe and back is slow however fast the server is, and a web app needs dozens of files.

A **content delivery network (CDN)** is a set of servers spread around the world, called **edge locations**, that keep copies of your files close to users. Your own server is the **origin**. The first request near an edge for a file is a **cache miss**: the edge fetches it from the origin and keeps a copy. Everyone nearby after that gets a **cache hit**, served by the edge.

```mermaid
flowchart LR
    F[Phone in Tamale] --> E[Nearby edge location]
    E -- cache hit --> F
    E -- cache miss: fetch once --> LB[Load balancer at the origin]
    LB --> S[Your servers]
```

The big CDNs have edge locations in Africa even where the provider has no cloud region; Cloudflare, for one, lists Accra among its data centres.

A CDN helps most with **static assets**: files that are the same for every user, such as the app's scripts, fonts and crop photos in a guide. A farmer's own data differs per person, so you set the CDN to pass API requests through uncached, with a rule such as "never cache `/api/*`" or a `no-store` header from the API. Don't rely on defaults: CloudFront can cache a GET response with no `Cache-Control` header. It also spares your servers: 5,000 farmers opening the app cost the origin a handful of cache misses plus the price requests.

## Telling caches what to keep

How long should the edge, and the phone's browser, keep a file? Your server says so in the `Cache-Control` header. Four values do most of the work:

- `max-age=31536000` means "this copy is good for a year" (31,536,000 seconds).
- `immutable` adds "this file will never change, so don't even ask".
- `no-cache` means "keep a copy, but check with me before using it". The name misleads.
- `no-store` means "don't keep a copy anywhere".

The wrong way first. A team caches everything for a day, including `index.html`, the page that loads everything else. They fix a bug in `app.js` and deploy. Phones keep the old `app.js` until their copy expires, some mix new `index.html` with old script, and the app breaks in ways nobody can reproduce.

The fix is to give every build of a file a new name, made from its contents:

```python
import hashlib

def hashed_name(name, content):
    digest = hashlib.sha256(content).hexdigest()[:8]
    stem, ext = name.rsplit(".", 1)
    return f"{stem}.{digest}.{ext}"

print(hashed_name("app.js", b"showPrices('maize')"))
print(hashed_name("app.js", b"showPrices('maize')"))
print(hashed_name("app.js", b"showPrices('maize', 'cassava')"))

# app.90374042.js
# app.90374042.js
# app.e8ee7e1a.js
```

Change one line and the name changes; build tools such as Vite do this for you. Hashed files can be cached for a year with `immutable`, because a changed file is a new file. The few files whose names never change (`index.html`, and an offline app's service worker script) get `no-cache`, so phones always check for a newer one, and the new `index.html` points at the new names.

This matters even more for [offline-first apps](../04-storage-and-data/02-offline-first-and-sync.md): if the CDN caches the service worker script too long, users get stuck on an old version. You can also tell a CDN to **invalidate** a file (every edge drops its copy). The catch is remembering to do it on every release, and charges once you pass a free monthly allowance, so name files so you rarely need to.

## In the course

There's no recording of the week 5 networking lecture, so we learnt this from the slides, Lab 5 and a later paper review session. In Lab 5, each team put two copies of a service behind a load balancer checking `/health`, sent ten requests, then stopped one copy and checked that all ten still succeeded. An optional homework extension asked teams to put a CDN in front of their static files and measure load time on Chrome's "Slow 3G" setting, before and after.

The first prosit was a platform for smallholder farmers, the second telehealth for rural clinics.

- Group 1, on the farmer platform, split caching as above. Their nginx sends `Cache-Control: public, max-age=31536000, immutable` for the hashed files under `/assets/` and `no-cache` for `index.html` and `sw.js`. CloudFront follows those headers and never caches `/api/`. [Group 1's repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2, on telehealth, did the opposite for patient data. Their API sets `Cache-Control: no-store` on its responses by default, so patient data is never kept by CloudFront, a proxy or the browser's cache. [Group 2's repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2) (their farmer platform work isn't public)
- Group 3, on the farmer platform, met the `Host` header the hard way. To test it, a team member opened the CloudFront address directly and got HTTP 404, while the app's own domain, pointing at that same address, returned 200. That distribution was one AWS Amplify manages, and it only answered for the domain names on its list, checked against the `Host` header; the bare CloudFront name wasn't one. [Group 3's repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- A load balancer gives users one address and shares requests between servers, so servers can change without anyone noticing.
- Round robin suits requests of similar length. When they vary, send each request to the least busy server.
- Health checks take dead servers out of rotation. Their interval and thresholds decide how long users hit a dead server.
- Layer 7 load balancers (ALB) read HTTP; layer 4 ones (NLB) pass connections on unread.
- A CDN keeps copies of static files near users, cutting load time and load on your servers.
- Hashed file names cached for a year; `no-cache` for `index.html` and the service worker; `no-store` for private data.

**Definitions**

- **Load balancer**: a service that receives requests for an app and passes each one to one of several servers behind it.
- **Target group**: the set of servers a load balancer can send a given kind of request to.
- **Health check**: a regular test request the load balancer sends each server to decide whether it should get traffic.
- **Least connections**: a rule that sends each new request to the server with the fewest requests still in progress.
- **Reverse proxy**: a program, such as nginx or Caddy, that receives requests and forwards them on.
- **TLS termination**: decrypting HTTPS at the load balancer and forwarding plain HTTP to the servers behind it.
- **Content delivery network (CDN)**: servers spread around the world (edge locations) that keep copies of your files near users, fetching from your own server (the origin) when they lack one.
- **Static asset**: a file that's the same for every user, such as a script or icon.

**Practice questions**

1. A clinic booking app runs on three servers behind a load balancer that uses round robin. Booking a slot takes about 0.2 seconds, but generating a monthly PDF report takes 20 seconds. Staff say a simple booking sometimes hangs for up to 20 seconds, then goes through. What's likely happening, and what would you change?

    ??? note "Answer"
        Round robin sends bookings to servers busy with a 20-second report, so some queue behind it. Switch to least connections so bookings go to a free server. A background worker for reports would help more.

2. A team deploys a new version of their web app. Some users see the new version, others see the old one for hours, and a few see a broken page. Their server sends `Cache-Control: max-age=86400` on every file, and the files keep the same names between versions. Explain what's going on and how to fix it.

    ??? note "Answer"
        Each cache (CDN edges and browsers) keeps each file for a day (86,400 seconds), expiring at different times, so some users get a mix of old and new files. Give built files hashed names and cache them for a year with `immutable`, and send `no-cache` on `index.html` and the service worker so browsers always fetch the page that points at the new names.

3. A health records app is served through a CDN. A developer suggests caching the `/patients/123` API response at the edge for 60 seconds to make it faster. Why is that a bad idea, and what header should the API send?

    ??? note "Answer"
        The edge is shared: a cached record could be handed to another user asking for the same address, and copies would sit on machines outside your control. The API should send `Cache-Control: no-store`. Speed up the static files instead.

## Further reading

- [Health checks for target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html), the AWS page with every health check setting and its default
- [HTTP load balancing with nginx](https://nginx.org/en/docs/http/load_balancing.html), round robin, least connections and health in a few lines of config
- [Load balancing in the data centre](https://sre.google/sre-book/load-balancing-datacenter/), a chapter of Google's free SRE book on picking servers well
- [HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching), MDN's guide to how browsers and CDNs decide what to keep
- [Cloudflare's network](https://www.cloudflare.com/network/), a map of its data centres, including Accra
