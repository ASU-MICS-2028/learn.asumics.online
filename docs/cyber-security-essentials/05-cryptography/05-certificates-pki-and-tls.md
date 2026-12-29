---
title: "Certificates, PKI and TLS"
course: cyber-security-essentials
topic: cryptography
order: 5
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 11.md (20:18 to 25:38 key substitution by a man in the middle; 27:14 to 27:41 certificate as a signed binding; 34:42 to 35:39 X.509 v3 fields; 41:00 to 43:06 CA and root, chain of trust; 43:19 to 45:45 roots ship with the OS and browser, read-only look at the trust store; 47:30 root self-signed; 47:45 to 49:33 verification fails on a broken chain, HSTS removes the bypass; 49:33 to 49:45 shrinking lifetimes; 53:42 to 54:21 RA and certificate signing request; 56:53 to 57:23 revocation; 60:36 to 69:05 PKI enables but doesn't itself provide the security goals; 70:05 to 70:55 intermediate and leaf; 79:02 to 79:47 self-signed certificate for local HTTPS testing, set as an assignment; 87:04 "if it is expired, you should be revoking it"; 87:24 to 87:50 SSL obsolete, TLS 1.3 current; 88:00 to 90:55 TLS 1.3 key shares, CertificateVerify, derived keys; 92:46 to 95:45 TLS 1.2 RSA key transport and why 1.3 is safer if the server key leaks)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 12.md (02:24 to 03:03 remaining protocol slides left to self-study)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 1.md (13:11 to 13:18 and 30:00 to 30:30, the TLS claim and the lecturer's point that TLS checks the partner's certificate)
  - School/Cyber Security Essentials/lectures, L11 Public Key Infrastructure deck (slide 9 OCSP and ACME named; slides 15 and 16 DNS or HTTP challenge; used to see what was taught, wording not reused)
  - cabforum.org TLS Baseline Requirements 2.3.2 (section 1.2.2 dates; 6.3.2 maximum validity 200 days from 2026-03-15, 100 days from 2027-03-15, 47 days from 2029-03-15; 4.2.1 domain validation reuse 200, 100, 10 days; SAN required for every name; CA problem reporting); Ballot SC-081v3 (voting closed 2025-04-11); Ballot SC-063 (2023, OCSP optional)
  - letsencrypt.org/2025/12/02/from-90-to-45 (default 64 days from 10 February 2027 and 45 days from 16 February 2028)
  - letsencrypt.org/2026/01/15/6day-and-ip-general-availability (six-day certificates, 160 hours, opt-in)
  - letsencrypt.org/2024/12/05/ending-ocsp (OCSP URLs dropped 7 May 2025, responders off 6 August 2025, privacy reason)
  - RFC 8446 (sections 1.2, 2, 4.4.3, 4.4.4, 7.1), RFC 5280 (4.1; section 5, a complete CRL lists unexpired revoked certificates), RFC 9525 (clients match DNS names in the SAN, not the CN), RFC 8555 (ACME, 8.3 http-01, 8.4 dns-01), RFC 6962 (Certificate Transparency)
  - openssl s_client run against letsencrypt.org on 29 December 2026 (output in the lesson); a toy root, intermediate and leaf checked with the cryptography library's x509 verifier (five cases, results in the lesson)
---

# Certificates, PKI and TLS

## What you'll learn

What a certificate promises, how your browser trusts a site it has never seen, how a free certificate authority checks you own a domain, why certificates now expire within months, what TLS 1.3 does in its first round trip, and what TLS doesn't cover.

## Before you start

Cloud Computing's [Encryption at rest and in transit](../../cloud-computing/06-cloud-security/03-encryption-and-secrets.md) introduces TLS, the handshake and certificates; this lesson goes further. It uses key agreement from [Public-key encryption, Diffie-Hellman and hybrid schemes](03-public-key-and-hybrid-encryption.md) and signatures from [Hashes, MACs and digital signatures](04-hashes-macs-and-signatures.md).

## The Sunday the honey orders stopped

Nuobe Sangber keeps bees in the bush outside Kaleo and sells the honey in jars. Customers order on `order.sangber.example`, typing their name, phone number and delivery address.

Early on Sunday 13 December 2026 the orders stopped. Customers opening the site saw a full red page: "Your connection is not private", with an error ending `CERT_DATE_INVALID`. A web designer he found online had set the site up in November 2025 with a certificate valid for 398 days, and nobody had written the renewal date down.

Nuobe's first idea was a WhatsApp status: "Our site is safe. If you see a warning, tap Advanced, then Proceed." That's the wrong fix, and by the end of the lesson you'll see why. But what was the padlock promising in the first place, and who decided his site deserved it?

## What a certificate binds

A public key on its own doesn't say whose it is, so someone running a fake hotspot called "Kaleo Market Free Wi-Fi" could hand a customer's phone their own key instead ([lesson 03](03-public-key-and-hybrid-encryption.md) shows how that swap works).

A **certificate** fixes that by binding a name to a public key, with a signature from someone your device already trusts. The body that signs is a **certificate authority (CA)**. The whole arrangement of CAs, rules, software and checks is a **public key infrastructure (PKI)**.

Web certificates use a format called **X.509** (version 3), defined in RFC 5280. A certificate has a signed part and the CA's signature over it:

| Field | What it says on Nuobe's certificate |
|---|---|
| Version, serial number | v3, a unique number the CA picked |
| Issuer | the CA that signed it |
| Validity | not before, not after (the date that bit him) |
| Subject | who it's for |
| Subject public key | the server's public key and its algorithm |
| Extensions | Subject Alternative Name (SAN): the domain names it covers, here `order.sangber.example`; key usage: what the key may do, such as sign; whether it may sign other certificates |
| Signature algorithm and value | the CA's signature over everything above |

The SAN list is the part that counts: the Baseline Requirements (the CA rulebook, below) say every name must be in it, and RFC 9525 tells software to check the address against those names. The private key isn't there at all; it never leaves the server.

So what has the CA vouched for? For Nuobe's certificate, only that whoever asked for it could control `order.sangber.example` at the time. That's **domain validation (DV)**, the kind most sites have. It says nothing about whether Sangber Honey is real or honest.

## The chain of trust

Your phone doesn't know Nuobe's CA. It knows over a hundred **root** certificates that came with the operating system or browser, kept in a **trust store**. Apple, Google, Microsoft and Mozilla each run a root programme that decides which CAs get in, and can throw one out.

Roots are kept offline, so a root signs an **intermediate** certificate, and the intermediate signs the everyday **leaf** certificates for websites. A root signs itself; it's trusted only because it's in the store.

```mermaid
flowchart LR
  R["Root CA<br/>(in your trust store,<br/>signs itself)"] -->|signs| I["Intermediate CA"]
  I -->|signs| L["Leaf: order.sangber.example"]
```

When a customer opens the site, the server hands over its leaf plus the intermediate. The phone works upwards: does the intermediate's key check the leaf's signature, does a root in the store check the intermediate's? Then it asks whether the address is in the SAN list, whether today falls between the dates, and whether each certificate is allowed the job it's doing (only CA certificates may sign others).

We built a toy root, intermediate and leaf for `order.sangber.example` on our own machine and gave five visits to the `cryptography` library's certificate checker:

1. A normal visit was trusted, with the path leaf, then intermediate, then root.
2. The same leaf offered for `staff.sangber.example`, a name it doesn't list, was rejected.
3. The leaf sent without its intermediate was rejected. A common real mistake.
4. The leaf checked on day 48 of a 47-day life was rejected. That's Nuobe's Sunday.
5. A leaf signed by an attacker's own "root", with the same name as the real root, was rejected, because that root isn't in the store.

Case 5 is the hotspot attacker, and it's why "tap Proceed" is the wrong fix: to a customer the warnings for cases 4 and 5 look much the same, so clicking past one means clicking past both. Sites that send an **HSTS** header (a promise to the browser that this site always uses valid HTTPS) don't even get a "Proceed" button.

## How a CA checks you control a domain

Many sites now get certificates through **ACME** (Automatic Certificate Management Environment, RFC 8555), the protocol behind Let's Encrypt, a free CA run by a non-profit.

1. Nuobe's server makes a key pair. The private key never leaves it.
2. An ACME client on the server (Certbot, or one built into the Caddy web server) asks the CA for a certificate for `order.sangber.example`.
3. The CA sets a challenge. For **http-01** it says: put this token at `http://order.sangber.example/.well-known/acme-challenge/<token>`. For **dns-01** it says: add this value as a TXT record (a free-text entry in the domain's DNS settings) at `_acme-challenge.order.sangber.example`.
4. The CA fetches the file or looks up the record over the internet. Only someone who controls the server or the domain's DNS could have put it there.
5. The client sends a **certificate signing request (CSR)**: the public key and the names, signed with the private key to prove it holds that key. The CA signs the certificate and returns it.

Nuobe's real fix: an ACME client that renews on a schedule, plus a check that warns him if the live certificate has less than two weeks left.

## Lifetimes: why your certificate keeps shrinking

The CA/Browser Forum, a group of CAs and browser makers, writes the Baseline Requirements that CAs must follow to stay in trust stores. Its Ballot SC-081v3 set this schedule for the longest a public TLS certificate may last:

| Issued from | Longest validity | Domain check can be reused for |
|---|---|---|
| before 15 March 2026 | 398 days | 398 days |
| 15 March 2026 | 200 days | 200 days |
| 15 March 2027 | 100 days | 100 days |
| 15 March 2029 | 47 days | 10 days |

Nuobe's 398-day certificate was legal in November 2025 and can't be issued now.

Let's Encrypt already goes shorter. Its default certificates last 90 days, falling to 64 days on 10 February 2027 and 45 days on 16 February 2028. Since January 2026 anyone can opt in to six-day (160-hour) certificates.

Short lifetimes push owners to automate renewal, and they limit how long a stolen key stays useful.

## Revocation, and why it's fading

If a private key leaks, the owner asks the CA to **revoke** the certificate: mark it untrusted before it expires. There are two ways to publish that:

- A **certificate revocation list (CRL)**: a signed list of revoked serial numbers.
- **OCSP** (Online Certificate Status Protocol): the browser asks the CA live, "is this serial still good?"

Neither worked well. A browser that couldn't reach the CA mostly carried on (a "soft fail"), and an attacker in the middle can block it. OCSP also tells the CA which sites you visit. CA/Browser Forum Ballot SC-063 (2023) made OCSP optional for public CAs. Let's Encrypt stopped putting OCSP addresses in certificates on 7 May 2025 and switched its OCSP service off on 6 August 2025, citing privacy. Browsers now push their own lists to users instead: Chrome's CRLSets (a short list of important revocations) and Firefox's CRLite (a compressed list of all of them).

## Certificate Transparency

What if a CA is tricked, or careless, and issues a certificate for `order.sangber.example` to someone else? **Certificate Transparency** (RFC 6962) makes every public certificate visible. Usually, before issuing, the CA submits it to public append-only logs, and each log returns a signed promise to include it. Chrome, Safari and Firefox reject a public certificate that doesn't carry these promises.

Nuobe can search [crt.sh](https://crt.sh/) for every certificate issued for his domain, or have a monitoring service email him about new ones. The flip side: names in certificates are public. A certificate for `staff.sangber.example` tells the world that page exists.

## The TLS 1.3 handshake

TLS (Transport Layer Security) is the protocol under HTTPS; SSL is its long-dead ancestor, and TLS 1.0 and 1.1 are deprecated. In TLS 1.3 (RFC 8446) each side's opening message is its "hello": the phone's **ClientHello** lists the versions and **cipher suites** it supports (a cipher suite is a named set of algorithms both sides will use, such as `TLS_AES_128_GCM_SHA256`), and the server's **ServerHello** picks one. The whole handshake takes one round trip:

```mermaid
sequenceDiagram
    participant P as Customer's phone
    participant S as order.sangber.example
    P->>S: ClientHello: versions, cipher suites, key share, site name
    S->>P: ServerHello: chosen suite, its key share
    Note over P,S: both compute the same secret and derive handshake keys
    S->>P: EncryptedExtensions (encrypted from here on)
    S->>P: Certificate: leaf and intermediate
    S->>P: CertificateVerify: signature over the handshake so far
    S->>P: Finished: MAC over the handshake so far
    P->>S: Finished
    P->>S: honey order (application data)
```

The **key shares** are fresh Diffie-Hellman public values, made for this connection only and thrown away after ([lesson 03](03-public-key-and-hybrid-encryption.md)). From them both sides compute the same secret without sending it. Diffie-Hellman alone can't tell who's on the other end, so the server signs a hash of every handshake message so far with the private key that matches its certificate. That's **CertificateVerify** (RFC 8446 section 4.4.3). The hotspot attacker could swap key shares, but couldn't make that signature.

**Finished** is a MAC (a keyed checksum, see [lesson 04](04-hashes-macs-and-signatures.md)) over the whole handshake, so any message changed on the way breaks it. Both sides then derive separate traffic keys for each direction (section 7.1). Every record after that is sealed with an AEAD cipher, one that encrypts and checks for tampering in one step, such as AES-GCM ([lesson 02](02-symmetric-encryption-and-modes.md)).

Older TLS 1.2 sites often used RSA key transport: the browser picked the session key and encrypted it to the server's certificate key. Anyone who recorded the traffic and later stole that key could decrypt all of it. TLS 1.3 removed that option, so every full handshake has **forward secrecy**: a key stolen next year can't open this year's recordings.

This reads a public site's certificate (reading is fine; don't point tools at sites to probe them):

```bash
openssl s_client -connect letsencrypt.org:443 -servername letsencrypt.org </dev/null 2>/dev/null \
  | openssl x509 -noout -issuer -dates
```

When we ran it on 29 December 2026 it printed (yours will show newer dates):

```text
issuer=C=US, O=Let's Encrypt, CN=YE1
notBefore=Dec  7 18:53:16 2026 GMT
notAfter=Mar  7 18:53:15 2027 GMT
```

That's a 90-day certificate, the current Let's Encrypt default. Add `-showcerts` to see the whole chain the server sends.

## What TLS doesn't protect

With automatic renewal running, the warning has gone. Here is what TLS still doesn't cover:

- Data before it leaves and after it lands. Orders sit in a database and arrive on Nuobe's phone in a nightly email. TLS protected the trip from the customer's phone to the server, nothing else.
- Who you meant to reach. TLS proves you reached the name in the address bar, not that it's the right name ([phishing](../02-threats-and-attacks/03-phishing-and-social-engineering.md)).
- Who's talking to whom. Someone on the market Wi-Fi can't read the delivery address, but can usually see that a phone connected to `order.sangber.example`, when, and roughly how much data moved. The site name travels in the ClientHello in plain text unless both sides support the newer Encrypted Client Hello extension.
- The hop after TLS ends, such as the plain HTTP between a load balancer and the servers behind it ([Cloud 05-02](../../cloud-computing/05-networking/02-load-balancers-and-cdns.md)).

## In the course

Lecture 11 covered PKI: the swapped public key (20:18 to 25:38), the certificate as a signed binding (27:14 to 27:41), the X.509 v3 fields (34:42 to 35:39), the chain up to a root (41:00 to 43:06), which signs itself (47:30), a read-only look at our own trust stores (43:19 to 45:45), HSTS (47:45 to 49:33), the certificate signing request (53:42 to 54:21) and intermediate and leaf certificates (70:05 to 70:55). The lecturer set a self-signed certificate for local HTTPS testing as an assignment (79:02 to 79:47). The TLS part compared 1.3's key shares and CertificateVerify (88:00 to 90:55) with 1.2's RSA key transport (92:46 to 95:45). Lecture 12 left the remaining protocol slides for us to read (02:24 to 03:03). ACME and OCSP were on the slides only, and Certificate Transparency wasn't covered.

Two corrections. The class said lifetimes are shrinking (49:33 to 49:45); the real schedule is the table above. And an expired certificate doesn't need revoking (87:04): it's already invalid, and RFC 5280 section 5 has CRLs list only unexpired ones.

In ProSit 2's file-exchange pilot we had to take apart the claim that TLS on the partner link made the exchange secure. One group said TLS covers only the trip (13:11 to 13:18, first presentations session); the lecturer added that it does check the partner's certificate (30:00 to 30:30).

## Revision

**Key points**

- A certificate binds names to a public key, signed by a CA. A DV certificate shows only that the requester controlled the domain.
- A phone trusts a site when it can link the leaf, through an intermediate, to a root it already holds, and the name, dates and permitted uses all check out.
- ACME lets a CA check domain control automatically with an HTTP file or DNS record, and lets servers renew by themselves.
- Public certificate lifetimes are falling in steps to 47 days by 2029, so renewal has to be automatic.
- Revocation through CRLs and OCSP often fails open; short lifetimes limit a stolen key's use instead.
- Certificate Transparency logs every public certificate, so domain owners can spot ones they didn't ask for.
- TLS 1.3 agrees fresh keys with Diffie-Hellman, proves the server with CertificateVerify, and gives forward secrecy. It protects the trip only.

**Definitions**

- **Certificate**: a signed statement binding one or more names to a public key.
- **Certificate authority (CA)**: a body trusted to sign certificates.
- **Trust store**: the root certificates your device or browser trusts.
- **Leaf, intermediate, root**: the website's certificate, the CA certificate that signs it, and the self-signed certificate at the top.
- **ACME**: the protocol for proving domain control and getting certificates automatically.
- **Revocation**: marking a certificate untrusted before it expires.
- **Certificate Transparency**: public logs of every issued public certificate.
- **Forward secrecy**: stealing a long-term key later doesn't decrypt past sessions.

**Practice questions**

1. A bookshop in Lambussie sells school and story books on `books.lambussie.example`. Customers on some phones get a certificate error, but the owner's laptop shows the site fine. The certificate is in date and names the right domain. What's the likely cause, and how would you check?

    ??? note "Answer"
        The server is probably sending only the leaf, not the intermediate. The laptop may have saved the intermediate on an earlier visit, so it can still build the chain; phones without it can't. Run `openssl s_client -connect books.lambussie.example:443 -servername books.lambussie.example -showcerts` and count the certificates sent, then set the server to send the full chain file its ACME client produced.

2. The shop assistant says: "If our key is ever stolen, revocation will protect us, so there's no rush to renew." What would you tell them?

    ??? note "Answer"
        Revocation often fails open: a browser that can't get a fresh answer usually carries on, and OCSP is being switched off. The real protection is a short certificate renewed automatically with ACME, plus a new key pair at each renewal, so a stolen key stops working soon whether anyone checks a revocation list or not.

3. The owner watches Certificate Transparency logs and finds a new certificate for `books.lambussie.example` itself, issued by a CA the shop has never used. What should they do?

    ??? note "Answer"
        Treat it as a mis-issued certificate. Report it to that CA through its published problem-report address and ask for it to be revoked. Then find out how the CA's domain check passed: check who could change the shop's DNS records or put files on its web server (the registrar account, the hosting account, the designer), change those passwords and turn on MFA.

## Further reading

- [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446), section 2 has the handshake diagram and 4.4.3 CertificateVerify
- [The Illustrated TLS 1.3 Connection](https://tls13.xargs.org/), every byte of a real handshake explained
- [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280), the X.509 certificate and CRL format, and [RFC 8555](https://www.rfc-editor.org/rfc/rfc8555), ACME
- [Let's Encrypt: how it works](https://letsencrypt.org/how-it-works/) and its post [Decreasing certificate lifetimes to 45 days](https://letsencrypt.org/2025/12/02/from-90-to-45/)
- [CA/Browser Forum TLS Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/), section 1.2.2 lists the lifetime dates
- [Certificate Transparency](https://certificate.transparency.dev/), how the logs work, and [crt.sh](https://crt.sh/) to search them
