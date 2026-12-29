---
title: "How networks look to an attacker: packets, ports and scanning"
course: cyber-security-essentials
topic: network-security
order: 1
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 12.md (30:37 to 31:06 IP header fields; 42:23 to 45:09 IPv4, IPv6 and NAT; 58:16 to 59:15 ports open or closed; 65:40 well-known ports; 70:27 to 74:56 TCP/IP model and protocols; 75:10 to 76:11 TCP and UDP; 82:41 to 84:38 Nmap, Zenmap, Wireshark and reconnaissance; 123:15 scanning a whole range without permission is not ethical; 109:50 to 123:15 lab addresses and ports kept out)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 13.md (37:05 to 41:57 CVE, patches, vulnerability and port scanners, Wireshark as a packet sniffer; spoken patch-time figure at 40:06 to 40:19, unsourced and different from the slide; second recording in the same file, 38:46 and 40:21, handshake mentioned in passing)
  - School/Cyber Security Essentials/lectures, L13 Computer Networks and Network Security deck (slides 10, 11, 15, 17, 39 to 42; used to see what was taught, wording and examples not reused)
  - School/Cyber Security Essentials/prosits/labs/Reconnaissance Lab.pdf (ethics rules; Part A ping scan, then port and service scan; Part B own-traffic capture)
  - RFC 9293 (TCP, section 3.5 three-way handshake and reset), RFC 768 (UDP), RFC 6335 (port ranges)
  - nmap.org/book/man-port-scanning-basics.html (six port states); nmap.org/book/legal-issues.html (permission to scan scanme.nmap.org, no more than a dozen scans a day); nmap.org/book/man.html (example scan of scanme)
  - cve.org (programme mission to identify, define and catalogue publicly disclosed vulnerabilities, one record per flaw); mitre.org CVE 25-year release (sponsored by CISA)
  - nvd.nist.gov CVE-2024-6387 via the NVD API (published 1 July 2024, CVSS 3.1 8.1 High); openssh.com/txt/release-9.8 (race condition in sshd, 8.5p1 to 9.7p1 affected); ubuntu.com/security/CVE-2024-6387 (fixed in 1:8.9p1-3ubuntu0.10 for 22.04)
  - cisa.gov BOD 26-04 (issued 10 June 2026, supersedes BOD 22-01, three-day timeline); cisa.gov BOD 26-04 implementation guidance page; CISA KEV JSON feed (1,870 entries, released 28 December 2026)
  - csa.gov.gh Cybersecurity Act 2020 (Act 1038), sections 40 and 49, the Second Schedule (administrative penalty) and the First Schedule (cybersecurity services)
  - csa.gov.gh Electronic Transactions Act 2008 (Act 772), section 130 (unauthorised access to computer programme or electronic record) and section 118 (protected computers)
  - Runs on 29 December 2026 on our own Mac (portcheck.py, nmap 7.993 against 127.0.0.1, curl against a local http.server, tshark on the loopback interface, nmap against scanme.nmap.org; outputs in the lesson)
---

# How networks look to an attacker: packets, ports and scanning

## What you'll learn

What packets, ports, TCP and UDP are, and what someone learns about a network by watching and scanning it. You'll scan your own machine, watch a connection start in Wireshark, and trace a version number to a known flaw and its patch.

## Before you start

Cloud Computing's [VPCs, subnets and CIDR](../../cloud-computing/05-networking/01-vpcs-subnets-and-cidr.md) explains IP addresses, private ranges and security groups. [Attack surface and defence in depth](../01-security-foundations/03-attack-surface-and-defence-in-depth.md) lists the programs listening on your own laptop; here we look from the outside.

## The printer that worked all weekend

Atampoka Bugri runs the community library in Tongo: a front-desk PC for lending records, a small catalogue server for the "find a book" website, a donated laser printer, and free Wi-Fi. The Wi-Fi stays on after closing so students can do homework on the bench outside.

One Monday in October she opened up and found the printer tray empty. On the floor were 63 pages, each printed with one line of nonsense and a smiley. Nobody had been inside since Saturday afternoon.

The printer kept no record of who sent the job. What does the library's network look like to someone on the bench with a laptop, and how could Atampoka see it that way first?

## Packets, addresses and layers

Data crossing a network is chopped into **packets**. Each has a **header** (where it's from, where it's going, some bookkeeping) and a **payload** (a slice of the data). The internet works in four layers, each doing one job and adding its own header:

| Layer | Job | Example at the library |
|---|---|---|
| Application | What the programs say to each other | A print job, a web page from the catalogue |
| Transport | Which program on the machine, and whether delivery is checked | TCP or UDP, with a port number |
| Internet | Which machine, across any number of networks | IP addresses |
| Link | The hop across one cable or one Wi-Fi network | Wi-Fi frames between a laptop and the router |

The library's router hands out private addresses from `10.20.0.0/24`: the front-desk PC is `10.20.0.10`, the catalogue server `10.20.0.20`, the printer `10.20.0.30`, and visitors' phones get `10.20.0.100` upwards.

### Ports pick the program

An IP address gets a packet to a machine. A **port**, a number from 0 to 65535, says which program there gets it. A program waiting for connections **listens** on its port and is called a **service**. RFC 6335 calls 0 to 1023 system (well-known) ports; 49152 to 65535 are dynamic ports, which your device picks for its own end of a connection.

The library's printer, like many office printers, listens on port 9100 for "raw" printing: whatever bytes arrive there get printed, with no login and no questions. It also listens on 631 (IPP, the usual printing protocol) and 80 (its settings page).

### TCP and UDP

TCP (Transmission Control Protocol, RFC 9293) sets up a connection, numbers every byte, resends what's lost and delivers in order. Web pages, print jobs and remote logins use it. UDP (User Datagram Protocol, RFC 768) just sends each packet, with no connection and no resending. DNS lookups (turning names into addresses) usually use it, and so does QUIC, which browsers use for many sites.

### The three-way handshake

A TCP connection starts with three packets, named after flags (single on/off bits) in the TCP header:

```mermaid
sequenceDiagram
    participant L as Laptop on the bench
    participant P as Printer, port 9100
    L->>P: SYN (I'd like to connect)
    P->>L: SYN-ACK (yes, and here's my starting number)
    L->>P: ACK (got it)
    Note over L,P: connection open: data can flow
    L->>P: 63 pages of nonsense
```

If nothing listens on the port, the machine answers the SYN with an **RST** (reset): nobody here. If a firewall is in the way, often nothing comes back. Port scanning is built on those three outcomes.

## Reconnaissance: watching and probing

**Reconnaissance** (recon) is the information-gathering an attacker does before acting. **Passive** reconnaissance gathers what's already out there without touching the target. The library's Facebook page has a photo of the donated printer with its model name readable, which tells anyone which manual to look up. Nothing of that kind leaves a trace on the library's machines.

**Active** reconnaissance sends something and reads the reply: a ping ("are you there?") to each address, or a SYN to each port. It tells you far more, but the target can see it and log it. The person on the bench probably found port 9100 open this way and sent it text.

## A tiny port scanner in Python

This script starts a pretend catalogue service on your loopback address, `127.0.0.1` (your machine talking to itself, which nobody else can reach), then tries three ports the way the simplest scanner does: by trying to complete the handshake.

```python
import errno
import socket
import threading

HOST = "127.0.0.1"  # loopback: your own machine talking to itself

# A pretend catalogue service that greets every visitor with a banner
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, 2525))
server.listen()

def greet():
    while True:
        conn, _ = server.accept()
        conn.sendall(b"TongoCat catalogue 2.3 ready\r\n")
        conn.close()

threading.Thread(target=greet, daemon=True).start()

# Try three ports, the way a connect scan does
for port in (2524, 2525, 2526):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2)
    result = s.connect_ex((HOST, port))  # 0 means the handshake finished
    if result == 0:
        banner = s.recv(100).decode().strip()
        print(f"{port}: open, banner: {banner}")
    else:
        print(f"{port}: closed ({errno.errorcode[result]})")
    s.close()

# 2524: closed (ECONNREFUSED)
# 2525: open, banner: TongoCat catalogue 2.3 ready
# 2526: closed (ECONNREFUSED)
```

Save it as `portcheck.py` and run `uv run python3 portcheck.py` (output from our Mac, 29 December 2026). `ECONNREFUSED` is the operating system reporting the RST (Windows prints `WSAECONNREFUSED`). Port 2525 also announced its name and version unasked. That's a **banner**, and reading it is **banner grabbing**.

## Nmap on your own machine

**Nmap** is the free scanner the Recon Lab used (Zenmap is its point-and-click version). In one terminal, start a tiny web server on your loopback address:

```bash
uv run python3 -m http.server 8000 --bind 127.0.0.1
```

In another, scan three ports. `-sT` is a connect scan, the full handshake as in `portcheck.py`; `-sV` asks which service and version each open port runs:

```bash
nmap -sT -sV 127.0.0.1 -p 7999,8000,8001
```

Our run on 29 December 2026 printed:

```text
PORT     STATE  SERVICE     VERSION
7999/tcp closed irdmi2
8000/tcp open   http        SimpleHTTPServer 0.6 (Python 3.14.10)
8001/tcp closed vcom-tunnel
```

The names on closed ports are Nmap's guesses. The version on 8000 came from the server's own `Server` header, which `curl -sI http://127.0.0.1:8000/` showed us as `Server: SimpleHTTP/0.6 Python/3.14.10`. Run with sudo or as administrator, Nmap defaults to a SYN scan (`-sS`), which sends RST instead of finishing the handshake.

### Open, closed and filtered

Nmap's documentation lists six port states. You'll mostly meet three:

| State | What happened | What it tells you |
|---|---|---|
| open | The handshake completed (or SYN-ACK came back) | A program is listening and accepting connections |
| closed | An RST came back | The machine is there and reachable; nothing listens on that port |
| filtered | No answer, or an "unreachable" error | Something on the path dropped the probe, so Nmap can't tell |

Filtered doesn't mean closed, and it doesn't say where the filter is.

### Scanning scanme.nmap.org

Nmap's makers let anyone scan `scanme.nmap.org` with Nmap (no exploits or floods, at most a dozen scans a day). Their manual shows it with ports 22 and 80 open. When we ran `nmap -Pn -sT -p 22,80 scanme.nmap.org` on 29 December 2026 (`-Pn` means "skip the ping, assume it's up"), we got:

```text
PORT   STATE    SERVICE
22/tcp filtered ssh
80/tcp filtered http
```

Other sites' port 80 worked from our network, so something dropped these probes; we couldn't tell where.

## Watching your own traffic with Wireshark

**Wireshark** captures packets on your own network interface and shows every header. It listens and sends nothing, so it's passive. Start it, pick the loopback interface (`lo0` on a Mac, `lo` on Linux, the Npcap loopback adapter on Windows) and type this filter:

```text
tcp.port == 8000 || tcp.port == 8001
```

With the web server still running, load `http://127.0.0.1:8000/`, then `http://127.0.0.1:8001/`, a closed port. We used `curl` for both and captured with tshark, Wireshark's command-line version, on 29 December 2026. Five lines from the Info column, with window, length and option fields trimmed:

```text
55385 → 8000 [SYN] Seq=0
8000 → 55385 [SYN, ACK] Seq=0 Ack=1
55385 → 8000 [ACK] Seq=1 Ack=1
55386 → 8001 [SYN] Seq=0
8001 → 55386 [RST, ACK] Seq=1 Ack=1
```

The first three are the handshake; the last two are a closed port turning the attempt away. Our side picked ports 55385 and 55386 from the dynamic band.

On your Wi-Fi interface you'll see your own browsing as packets. Encryption hides what's inside, but each header still says where it's going ([Certificates, PKI and TLS](../05-cryptography/05-certificates-pki-and-tls.md)). A print job sent to port 9100 isn't encrypted at all. Capture only your own traffic; if other people's packets turn up, leave them alone.

## From a version number to a patch

Back in Tongo, Atampoka got written permission from the library committee, which owns the network. She joined the public Wi-Fi with her own laptop, as a visitor would, and scanned the three staff machines one at a time:

| Machine | What answered |
|---|---|
| Printer, `10.20.0.30` | 80, 631 and 9100 open |
| Catalogue server, `10.20.0.20` | 80 open (the catalogue website); 22 open, banner `SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6` |
| Front-desk PC, `10.20.0.10` | every port filtered; Windows Firewall was dropping probes from the Wi-Fi |

Port 9100 explains the 63 pages. Port 22 is SSH, the encrypted remote login used to update the catalogue, and its banner names a version.

The **CVE** programme (Common Vulnerabilities and Exposures), paid for by CISA, the United States' cyber security agency, sets out to identify, define and catalogue publicly disclosed flaws, giving each one a record with its own ID. NIST's **NVD** (National Vulnerability Database) adds affected versions and a **CVSS** severity score from 0 to 10, and vulnerability scanners match banners against it for you.

CVE-2024-6387 (published 1 July 2024, scored 8.1, High) is a **race condition** in OpenSSH's server: two parts of the program run at once and, with the wrong timing, step on each other. An attacker who never logs in may be able to trigger it. OpenSSH's release notes say versions 8.5p1 to 9.7p1 were affected, so 8.9p1 is inside the range.

Read the whole banner. Ubuntu fixes flaws without changing OpenSSH's version number: its page for this CVE gives the fixed 22.04 package as `1:8.9p1-3ubuntu0.10`. Her banner says `3ubuntu0.6`, an older build, so the server was unpatched (banners can mislead, so confirm on the machine). After `sudo apt update && sudo apt upgrade`, the banner should end `3ubuntu0.10` or later.

How fast should you patch? CISA keeps the **Known Exploited Vulnerabilities (KEV)** catalogue, flaws it has evidence attackers are using; its feed listed 1,870 on 28 December 2026. Its Binding Operational Directive 26-04 (10 June 2026), which binds only US federal civilian agencies, gives as little as three days for the riskiest cases, such as a KEV flaw on an internet-facing system that can be exploited automatically and gives total control. A library isn't bound by it, but a KEV flaw in something you run is this week's job. CVE-2024-6387 wasn't in the feed, but High still means soon.

Atampoka turned off raw printing on port 9100, patched the catalogue server, allowed SSH only from the front-desk PC, and moved visitors onto a separate guest network ([Firewalls, segmentation and VPNs](04-firewalls-segmentation-and-vpns.md)).

## Permission first

The Recon Lab's rule, and this lesson's: scan only machines you own, or ones whose owner has given you written permission. For practice, that means your own laptop, `127.0.0.1` and `scanme.nmap.org` within its limits. Never scan a range, a school or workplace network, a router or a public address without permission. Atampoka asked the committee and kept the reply.

In Ghana, the [Electronic Transactions Act 2008 (Act 772)](https://csa.gov.gh/resources/Electronic%20Transactions%20Act.pdf) makes it an offence to knowingly, without authority, make a computer get access to a program or record on another computer (section 130), so probing someone else's machines can cross that line. The [Cybersecurity Act 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) adds an offence for unauthorised access to systems the state has designated as critical information infrastructure (section 40). Its section 49 says nobody may provide a cybersecurity service without a licence from the Cyber Security Authority, on pain of an administrative penalty, and the First Schedule counts paid testing that searches a system for weaknesses and breaks through its defences as one, so paid testing may need a licence too.

## In the course

Lecture 12 covered IP headers (30:37 to 31:06), IPv4, IPv6 and NAT (42:23 to 45:09), ports (58:16 to 59:15, 65:40), the TCP/IP model (70:27 to 74:56) and TCP against UDP (75:10 to 76:11). It introduced Nmap, Zenmap and Wireshark as reconnaissance tools (82:41 to 84:38), and the lecturer said scanning a whole range without permission isn't ethical (123:15).

Lecture 13 covered how attackers plan (37:05 to 41:57): CVEs, patches, vulnerability and port scanners, and Wireshark as a sniffer rather than a scanner. The figure said aloud for patch times (about 60 days, 40:06 to 40:19) didn't match the slide, so we used CISA's directive instead. The handshake came up only in passing, in a second recording in the same notes, and banner grabbing wasn't named.

The Recon Lab, done in pairs, allowed only our own laptop or a consenting partner's, one address at a time: Zenmap scans, a few minutes of our own traffic in Wireshark, and a signed ethics declaration. It also reminded us that a scan run from your own laptop against itself does not necessarily match what another machine on the network sees.

## Revision

**Key points**

- IP addresses pick the machine and ports pick the program; TCP opens with SYN, SYN-ACK, ACK, and UDP just sends.
- Passive recon gathers what's already visible; active recon sends probes and can be logged.
- Open means the handshake completes, closed means an RST came back, and filtered means no clear answer.
- Look banners up in the NVD, read the whole version string, check the KEV list, and scan only what you may.

**Definitions**

- **Packet**: a small piece of data with a header saying where it's from and where it's going.
- **Port**: a number that says which program on a machine gets the data.
- **Three-way handshake**: SYN, SYN-ACK, ACK, the three packets that open a TCP connection.
- **Reconnaissance**: gathering information about a target before acting.
- **Banner**: the name and version a service announces when you connect.
- **CVE**: the programme that gives each publicly disclosed flaw a record and an ID.
- **NVD**: NIST's database that describes and scores each CVE.
- **KEV catalogue**: CISA's list of flaws known to be used by attackers.

**Practice questions**

1. A basket shop in Sirigu sells online and has a small office network. With the owner's written permission you scan its server and get: 8080 open, 21 closed, 5900 filtered. What does each result mean for the shop?

    ??? note "Answer"
        8080 open: a program, often a second web server or an admin tool, is accepting connections; find out what it is and whether it should be there. 21 closed: the server is reachable and sent a reset, so no FTP service is running. 5900 (usually VNC, a remote-screen tool) filtered: something dropped the probe, so you don't know whether a remote-screen service runs behind a firewall or not at all; ask the owner rather than guess.

2. The same server's SSH banner reads `SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.10`. The shop's manager reads the NVD entry for CVE-2024-6387, sees "8.5p1 to 9.7p1 affected", and says the server must be rebuilt tonight. What would you check first?

    ??? note "Answer"
        Check Ubuntu's own page for the CVE. Ubuntu fixed it in its 22.04 package `1:8.9p1-3ubuntu0.10` without changing the OpenSSH version number, and that's the build the banner shows, so the fix is probably in. Confirm on the server with the package manager (for example `apt list --installed openssh-server`), since banners can be edited.

3. A customer at the Sirigu shop says he works in IT and offers to scan the transport union's ticket office down the road "to show them how weak it is", for a small fee. What would you tell him?

    ??? note "Answer"
        Not without the ticket office's written permission, saying what he may scan and when. Without it he risks an offence under Act 772 section 130, which covers knowingly getting access to programs or records on someone else's computer without authority. Because he'd be paid, Act 1038 section 49 may also require a Cyber Security Authority licence. For practice he has his own laptop, `127.0.0.1` and `scanme.nmap.org`.

## Further reading

- [Nmap: port scanning basics](https://nmap.org/book/man-port-scanning-basics.html), the six port states in Nmap's own words, and [legal issues](https://nmap.org/book/legal-issues.html), including the scanme permission
- [Wireshark User's Guide](https://www.wireshark.org/docs/wsug_html_chunked/), with display filters in chapter 6
- [RFC 9293: Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293), section 3.5 for the handshake and resets
- [NVD: CVE-2024-6387](https://nvd.nist.gov/vuln/detail/CVE-2024-6387) and [CISA's Known Exploited Vulnerabilities catalogue](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
- [Python's socket module](https://docs.python.org/3/library/socket.html), for building your own small scanner
