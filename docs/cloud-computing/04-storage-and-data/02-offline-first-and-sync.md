---
title: "Offline-first apps: PWAs, sync and conflicts"
course: cloud-computing
topic: storage-and-data
order: 2
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 5.md (20:27 to 21:13 work offline, sync later; 89:38 to 90:23 preview of PWA tech and offline sync)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 6.md (44:24 offline-first sync with conflict resolution; 77:20 to 78:53 PWAs for unreliable 2G and 3G, caching)
  - School/Cloud Computing/lectures/week04_lecture.pptx (slides 10 to 18, PWA, service worker, caching strategies, manifest, IndexedDB, Cache API vs IndexedDB, background sync, conflict resolution)
  - School/Cloud Computing/Complete/prosit 1/week04_lab_Students.docx (Part D, extension challenge, lab report)
  - School/Cloud Computing/final exam/index.html (storage and offline-first; offline sync)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/phase-1-overview.md "Two people change the same farmer"; docs/adr/0005-offline-first-sync.md)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (docs/NETWORK_2G_TEST.md)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (docs/architecture-decisions.md ADR-012)
  - developer.mozilla.org Service Worker API, IndexedDB, Background Synchronization API, Storage quotas and eviction criteria
  - web.dev/articles/offline-cookbook
---

# Offline-first apps: PWAs, sync and conflicts

## What you'll learn

How a web app keeps saving work with no signal, where that work waits, how it reaches the server, and what to do when two people changed the same record offline.

## Before you start

Read [The CAP theorem, replication and consistency](../02-scale-and-failure/03-cap-theorem-and-replication.md) first, because an offline phone is a replica cut off from the others.

## Weighing day in Bongo

It's child welfare day at a health post near Bongo, in the Upper East. Adjoa, a community health nurse, is weighing babies under a tree with thirty mothers waiting. Her clinic app runs in the tablet's browser.

She types in the first baby's weight and taps Save. The wheel spins. The signal bar is empty. After half a minute the app says "Network error" and the form is blank again.

Adjoa writes the weights in a notebook and types them in again that evening. Two hours of work, done twice.

So how do you build an app that keeps working with no signal, and what happens when it finally reaches the server and finds someone else has changed the same record?

## Online-first and offline-first

Adjoa's app is **online-first**: every Save goes straight to the server, and the app only believes it worked when the server says so. No signal, no save.

An **offline-first** app saves on the phone first, every time, and tells the user "saved". Sending is a separate job for whenever there's signal. The server is still where everyone agrees on what's true; the phone just holds its changes until then.

Adjoa needs Save to work under the tree, then the app to open at all with no signal. Then comes the evening, when her changes meet everyone else's.

## Saving with no signal

The weight Adjoa types in needs a home on the tablet until it can be sent. Browsers have one built in: **IndexedDB**, a small database inside the browser. It stores structured records, finds them by a field, and supports transactions: a group of changes either all happen or none do. Many teams use a library on top of it, such as Dexie. (`localStorage` looks simpler, but it only holds text, has little room and makes the page wait on every read and write.)

When Adjoa taps Save, the app does two things in one IndexedDB transaction: it saves the weight record, and it adds an entry to a **sync queue** (often called an **outbox**), a list of changes waiting to be sent. Because it's one transaction, a record can never be saved without being queued. The screen says "Stored on this tablet, not sent yet".

When the signal comes back, the app sends the queue, oldest first. An entry only leaves the queue once the server confirms it has the record. If sending fails, the entry stays and the app retries, leaving a longer gap each time to save battery.

```mermaid
flowchart LR
    S["Adjoa taps Save"] --> T["One transaction on the tablet"]
    T --> R[("IndexedDB:<br/>weight record")]
    T --> Q[("IndexedDB:<br/>sync queue")]
    Q -->|"signal back"| A["Send oldest first"]
    A -->|"server confirms"| D["Remove from queue"]
    A -->|"no answer"| W["Wait longer, try again"]
    W --> A
```

Apps usually try to sync when the phone reconnects, when the app opens and when the user taps a button. **Background Sync** goes further: the browser wakes the app once there's a connection, even if it's closed. Only Chromium-based browsers (Chrome, Edge and most Android browsers) support it, so the other triggers must still work.

### Sending twice must do no harm

If the server saves a weight but its "got it" is lost, the tablet sends again, and the baby has two weigh-ins at the same minute.

The fix is an ID made on the tablet when the record is created, usually a UUID (a long random ID that won't clash). The server sees an ID it already has and knows it's a resend. The [CAP lesson](../02-scale-and-failure/03-cap-theorem-and-replication.md#in-the-course) shows how one of our groups made the database itself refuse the second copy.

### How safe is the phone?

The browser owns this storage. When space runs low it can delete a site's data, unless the site called `navigator.storage.persist()` and the browser agreed, which opts it out. Safari also deletes it if you haven't tapped or clicked on the site in the last seven days of using the browser. So send records as soon as you can.

Whatever you keep on the phone (cache or IndexedDB) is only as safe as the phone: keep only what the user needs, clear records once the server has them, and put the app behind a sign-in.

## Opening the app with no signal

Saving offline is no use if the app won't load. A **progressive web app** (PWA) is a website that can be installed on the home screen and opens offline. Besides ordinary web pages it needs a **service worker**, a small script the browser runs between your pages and the network; a **web app manifest**, a short JSON file with the app's name, icon and colours, so the phone can install it; and HTTPS, because browsers only run service workers on secure sites (`localhost` is allowed while you build). Once its files are on the phone, loading the app's own files costs no data.

Once installed, the service worker sees every request the app's pages make. For each one it can go to the network, answer from a saved copy, or both. The saved copies live in the **Cache API**, browser storage that keeps whole web responses.

Here's an illustrative sketch for Adjoa's app, not a complete one.

```javascript
// sw.js: a sketch, not a full app
const SHELL = "clinic-shell-v3";
const DATA = "clinic-data";

self.addEventListener("install", (event) => {
  // Save the app's own files on the phone
  event.waitUntil(
    caches.open(SHELL).then((cache) =>
      cache.addAll(["/", "/app.js", "/style.css", "/icon-192.png"])
    )
  );
});

self.addEventListener("activate", (event) => {
  // Delete old versions, such as clinic-shell-v2
  event.waitUntil(
    caches.keys().then((names) =>
      Promise.all(
        names
          .filter((name) => name !== SHELL && name !== DATA)
          .map((name) => caches.delete(name))
      )
    )
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return; // only reads can be cached
  const url = new URL(event.request.url);

  if (url.pathname.startsWith("/api/stock")) {
    // Network-first: fresh vaccine stock when there's signal, the last copy when there isn't
    event.respondWith(
      fetch(event.request)
        .then((response) => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(DATA).then((cache) => cache.put(event.request, copy));
          }
          return response;
        })
        .catch(() => caches.match(event.request))
    );
  } else {
    // Cache-first: the app's own files
    event.respondWith(
      caches.match(event.request).then((saved) => saved || fetch(event.request))
    );
  }
});
```

The page registers it once with `navigator.serviceWorker.register("/sw.js")`. From then on the app opens under the tree.

### A caching rule for each kind of data

The sketch uses two of the three common rules.

- Cache-first, for the app's own files. The tablet already holds them, so it only asks the network for a file it's missing. A new release gets a new cache name, and the activate step deletes the old one.
- Network-first, for vaccine stock. Adjoa wants today's count when she can get it. With no signal she sees the last count the tablet received, which beats an error.
- Stale-while-revalidate, for the list of health posts (not in the sketch). Show the list the tablet has at once, and quietly fetch a newer one for next time. New posts are rare, so one visit behind is fine.

## When two people change the same record

Most offline writes never clash: each weigh-in is a new record with its own ID, so none overwrites another. Make most changes new records, not edits, and most conflicts never start.

But some records do get edited. Baby Awinpang's record says she lives in Bongo with her mother. On weighing day Adjoa hears the family has moved to Zorko and changes the village on her tablet. The same morning at the district office, her colleague Issah learns Awinpang now lives with her grandmother and changes the guardian on his phone. His signal is down too. Both sync in the evening.

That's a **conflict**: two copies of one record, changed separately from the same starting point. To spot one at all, the server needs to know which version the phone started from, often through a version number on each record. There are three common ways to settle it.

Last write wins keeps whichever change has the later time and throws the other away. Issah saved at 10:40 and Adjoa at 10:15, so Issah's whole record wins, with the old village in it. Adjoa's change is gone and nobody is told. "Later" also depends on clocks, and phone clocks are often wrong.

Field-by-field merge compares each field with the starting copy. If only one side changed a field, keep that change. Adjoa changed the village and Issah the guardian, so the merged record keeps both. If both changed the same field to different values, the computer can't know who's right.

Asking a person shows someone both copies to choose from. It's the safest and the most work, so keep it for serious records and clashes a merge can't settle.

### The rules in code

Both rules on Awinpang's record, then a round where both change the village:

```python
# The record as it was before both phones went offline
base = {"guardian": "mother", "village": "Bongo", "updated": "09:00"}

# Adjoa edits on her tablet at the health post (no signal)
adjoa = dict(base, village="Zorko", updated="10:15")
# Issah edits on his phone at the district office (his signal is down too)
issah = dict(base, guardian="grandmother", updated="10:40")

def last_write_wins(a, b):
    return a if a["updated"] > b["updated"] else b

def field_merge(base, a, b):
    merged, clashes = {}, []
    for field in base:
        if field == "updated":
            continue
        a_changed = a[field] != base[field]
        b_changed = b[field] != base[field]
        if a_changed and b_changed and a[field] != b[field]:
            clashes.append(field)          # both changed it: a person decides
            merged[field] = base[field]
        elif a_changed:
            merged[field] = a[field]
        else:
            merged[field] = b[field]
    return merged, clashes

print("last write wins:", last_write_wins(adjoa, issah))
merged, clashes = field_merge(base, adjoa, issah)
print("field merge:    ", merged, "clashes:", clashes)

# Now both of them change the village
adjoa2 = dict(base, village="Zorko", updated="10:15")
issah2 = dict(base, village="Namoo", updated="10:40")
merged, clashes = field_merge(base, adjoa2, issah2)
print("same field:     ", merged, "clashes:", clashes)

# last write wins: {'guardian': 'grandmother', 'village': 'Bongo', 'updated': '10:40'}
# field merge:     {'guardian': 'grandmother', 'village': 'Zorko'} clashes: []
# same field:      {'guardian': 'mother', 'village': 'Bongo'} clashes: ['village']
```

Merging needs the starting copy itself, so the phone has to keep it until the sync is done.

## In the course

The week 4 lecture introduced apps that work offline and catch up later, the next session set an offline-first sync plan with conflict resolution as the week's goal, and the slides covered the same ground as this lesson. In Lab 4 we built a PWA shell with a manifest and a cache-first service worker, ticked "Offline" in Chrome's developer tools and checked the page still loaded. An optional homework extension asked us to queue offline writes in IndexedDB and replay them with Background Sync, and the lab report asked which conflict rule we chose, even if it was plain last write wins.

Two prosits had people saving records far from signal: farmers' extension officers in the first, rural health volunteers in the second.

- Group 1's farmer app keeps an outbox much like the one described above. For conflicts the newest change to a farmer wins, and if a phone's clock is ahead of the server, the server's time is used. Their docs say plainly what this costs: if two people change the same farmer while both are offline, the older change is lost. A conflict log and field-by-field merging are planned. [Group 1's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2 tested their telehealth PWA on slow networks simulated in Chrome. The first visit downloads the app (173 KB compressed) and took 29.6 seconds on the slowest 2G. Coming back later took 3.9 seconds, because the service worker loads the app from the phone and only 8 KB of data comes over the network. With no signal at all, the app still opened. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3's farmer app drains its queue with Background Sync, so an agent doesn't have to reopen the app when signal returns. The open app and the service worker each take a shared lock (`navigator.locks`) first, so only one sends the queue at a time. On iPhones, where Safari has no Background Sync, the app has to be open to send. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- Offline-first: save on the phone first, always, and send later.
- Records waiting to be sent go in IndexedDB with a sync queue entry, saved in one transaction, sent oldest first and kept until the server confirms. Phone-made IDs make a resend harmless.
- Data on the phone, in the cache or IndexedDB, is only as safe as the phone: keep little, clear it once sent, and require a sign-in.
- A PWA's service worker lets the app open with no signal. Pick a caching rule per kind of data: cache-first for the app's files, network-first for data that changes often, stale-while-revalidate in between.
- Last write wins is simple but throws one change away without telling anyone, and trusts phone clocks. Field-by-field merge keeps changes to different fields. A clash on the same field needs a person.

**Definitions**

- **Offline-first**: an app that saves on the device first and syncs with the server later.
- **IndexedDB**: a database built into the browser for structured records.
- **Sync queue (outbox)**: a list on the device of changes waiting to be sent to the server.
- **Background Sync**: a browser feature that wakes the service worker to send queued work once there's a connection.
- **Progressive web app (PWA)**: a website that can be installed and keeps working offline.
- **Service worker**: a script the browser runs between a web page and the network, able to answer requests from saved copies.
- **Conflict**: two copies of one record changed separately from the same starting point.

**Practice questions**

1. A team's PWA saves offline form submissions in the Cache API, next to the app's files. What's wrong with that, and where should they go?

    ??? note "Answer"
        The Cache API is for copies of web responses. It has no transactions, so a record and its queue entry can't be saved together, and it can't be searched by field. Records waiting to be sent belong in IndexedDB, each saved in the same transaction as its sync queue entry.

2. A market-prices PWA for traders has three kinds of data: the app's own files, a price list updated once a week, and a live flag showing whether a buyer is online right now. Which caching rule fits each?

    ??? note "Answer"
        App files: cache-first, since they only change with a new release. Weekly price list: stale-while-revalidate, because showing last week's list for a moment is fine and the new one arrives in the background. The "online now" flag: network-first, falling back to the saved copy only with a clear "last seen" time.

3. Two nurses both change the same child's village while offline: one at 10:00 to Zorko, one at 10:30 to Namoo. But the first nurse's tablet clock runs an hour fast, so her change is stamped 11:00. What does last write wins do, and what does field-by-field merge do?

    ??? note "Answer"
        Last write wins compares the stamps, 11:00 against 10:30, so Zorko wins even though Namoo was the later change, and nobody is told. Field-by-field merge sees that both changed the same field to different values, so it doesn't pick either: it flags the village for a person to decide.

## Further reading

- [Using IndexedDB](https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API/Using_IndexedDB), MDN's guide to the browser's database
- [Background Synchronization API](https://developer.mozilla.org/en-US/docs/Web/API/Background_Synchronization_API), MDN, with which browsers support it
- [Storage quotas and eviction criteria](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria), MDN on when browsers delete a site's data
- [Using service workers](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers), MDN's step-by-step guide
- [The offline cookbook](https://web.dev/articles/offline-cookbook), Jake Archibald's catalogue of caching rules
- [Local-first software](https://www.inkandswitch.com/local-first/), Ink & Switch on apps that keep data on the device and sync without losing work
