---
title: "Reading network logs with Zeek"
course: information-security-and-incident-response
topic: detection
order: 1
video: {type: mixed, youtube: null}
sources:
  - ProSit 04 Lab 3 data README (connection records in the shape of Zeek's conn.log; two small real Zeek logs offered as optional reading, with a prompt to compare which columns the lab's tables kept and dropped; conn_state and history among the columns; checking only, not quoted, code and logs not used)
  - Zeek 9.0.2 script base/protocols/conn/main.zeek, read inside the zeek/zeek 9.0.2 Docker image (Conn Info record, thirteen conn_state values, the conn_state function incl. UDP SF and S0 and OTH as the fallback, history letters, upper case for originator, the caret for a flipped direction, s h f r recorded again only for a new sequence number); same text as docs.zeek.org scripts/base/protocols/conn/main.zeek.html
  - Zeek 9.0.2 script base/protocols/dns/main.zeek (DNS Info fields rtt, query, qtype_name, rcode_name, answers, TTLs)
  - docs.zeek.org/en/current/logs/conn.html (who talks to whom, when, for how long, with what protocol; uid ties related logs; ShADadFf decoded), logs/dns.html (same uid as the conn.log entry), log-formats.html (default TSV, header lines, JSON with LogAscii::use_json=T), install.html (official images zeek/zeek on Docker Hub)
  - RFC 5737, TEST-NET-1 kept for documentation
  - csa.gov.gh Electronic Transactions Act 2008 (Act 772), section 130 (unauthorised access), and Cybersecurity Act 2020 (Act 1038), as linked in Cyber 06-01
  - Runs on 30 December 2026 on a Mac with Docker Desktop (a local python3 http.server on port 8000 reached via host.docker.internal; alpine 3.21 with tcpdump capturing its own traffic; zeek/zeek 9.0.2 without -C, with -C, and with -C and JSON logs; pandas 3.1.2 on Python 3.14.10; outputs in the lesson)
  - Cyber 06-01, 06-05, 08-02 and 08-04, and the sibling lessons 02-02 and 05-02 (linked, not repeated)
---

# Reading network logs with Zeek

## What you'll learn

What Zeek is and what its two busiest logs, `conn.log` and `dns.log`, hold, including the `conn_state` and `history` fields that say how each connection went. You'll run Zeek on a capture of your own traffic and read the logs with pandas.

## Before you start

[How networks look to an attacker](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md) in Cyber Security Essentials explains packets, ports, TCP, UDP and the three-way handshake (SYN, SYN-ACK, ACK). You'll need Docker and Python with pandas.

## The bundle that ran out in four days

Klenam Nutsugah runs Nutsugah Rewinding Works in Dabala. Burnt-out motors from water pumps and corn mills leave with new copper windings. Seyram, the shop's apprentice, also does the invoices on the shop laptop.

The shop's 15 GB monthly MiFi bundle usually lasts the month. In December it ran out on the fourth day, and the MiFi's page said only that the laptop had used nearly all of it.

"Somebody is using our laptop," Klenam said. Seyram wasn't so sure. What had the laptop been talking to?

## What Zeek is

**Zeek** is a free, open-source network monitor. It reads packets, live from a network card or from a saved **pcap** (packet capture) file, and writes what it saw as plain-text logs: one for connections, one for DNS lookups, one for web requests, and so on.

## How a Zeek log is laid out

Zeek's log formats page says its default format is TSV (tab-separated values), with a few metadata lines at the top that start with `#`. Here is the top of a default `conn.log` from the test run, without the `#open` date line:

```text
#separator \x09
#set_separator	,
#empty_field	(empty)
#unset_field	-
#path	conn
#fields	ts	uid	id.orig_h	id.orig_p	id.resp_h	id.resp_p	proto	service	duration	orig_bytes	resp_bytes	conn_state	local_orig	local_resp	missed_bytes	history	orig_pkts	orig_ip_bytes	resp_pkts	resp_ip_bytes	tunnel_parents	ip_proto
#types	time	string	addr	port	addr	port	enum	string	interval	count	count	string	bool	bool	count	string	count	count	count	count	set[string]	count
```

The `#fields` line lists the column names, and the `#types` line under it says what kind of value each holds (a time, an address, a count). A dash is a field Zeek had nothing to put in; `(empty)` is an empty list. Zeek can also write each record as a line of JSON, which is what the lab reads.

Every connection gets a **uid**, a short random ID. Zeek's documentation says a `dns.log` line carries the same uid as its `conn.log` line, so you can follow one conversation across logs.

## conn.log: one line per connection

The **originator** started the connection; the **responder** answered. `id.orig_h` and `id.orig_p` are the originator's address and port, `id.resp_h` and `id.resp_p` the responder's. `ts` is the time of the first packet (seconds since 1 January 1970) and `service` is the protocol Zeek confirmed inside, such as `http`, `ssl` or `dns`. `orig_bytes` and `resp_bytes` count the payload each side sent.

### conn_state

Zeek's connection script defines thirteen states. These are the common ones, in Zeek's meaning, in plain words:

| Code | What happened |
|---|---|
| `SF` | Set up and shut down normally |
| `S0` | An attempt, and no reply at all |
| `REJ` | The attempt was turned away (for TCP, a reset came back) |
| `S1` | Opened, still open when the log was written |
| `RSTO`, `RSTR` | Opened, then reset by the originator (`RSTO`) or responder (`RSTR`) |
| `OTH` | No opening seen, only traffic from the middle (also Zeek's code when nothing else fits) |

UDP has no handshake, so Zeek marks a UDP connection `SF` when both sides sent something and `S0` when only the originator did.

### history

`history` is Zeek's record, letter by letter, of what each side sent: upper case for the originator, lower case for the responder. The common letters are `S` a SYN, `H` a SYN-ACK, `A` a pure ACK, `D` data, `F` a FIN (closing), `R` a reset, `C` a bad checksum. A `^` means Zeek's guess flipped which side it calls the originator.

So `ShADadFf`, the example Zeek's own page decodes, is a whole conversation: SYN, SYN-ACK, ACK, data both ways, a FIN from each side. `Sr` is a SYN answered by a reset. A lone `S` is a SYN nobody answered (Zeek writes a resent SYN with the same sequence number only once).

## dns.log: what was looked up

**DNS** (the Domain Name System) turns names like `example.com` into addresses. Each `dns.log` line has the `query` (the name), `qtype_name` (`A` for an IPv4 address, `AAAA` for IPv6), `rcode_name` (`NOERROR`, or `NXDOMAIN` for "no such name"), the `answers` with their `TTLs` (how long they may be cached), and `rtt` (how long the answer took). `conn.log` says where a machine went by address; `dns.log` usually says by what name.

## Lab: your own traffic through Zeek

### The rules

Capture only your own traffic, on a machine you own. This lab captures inside a throwaway Docker container on your computer, so it sees only that container's packets, and they stay on your machine: a small web server you run yourself, `192.0.2.10` (an address RFC 5737 keeps for documentation, so nobody answers) and a closed port on your Docker host. Never capture on a network you don't own without the owner's written permission. As [Cyber 06-01](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md#permission-first) explains, Ghana's [Electronic Transactions Act 2008 (Act 772)](https://csa.gov.gh/resources/Electronic%20Transactions%20Act.pdf) makes unauthorised access to programs or records on someone else's computer an offence (section 130), and the [Cybersecurity Act 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) adds offences of its own.

### Step 1: capture

Make a folder, `zeek-lab`. In one terminal, start a tiny web server on your own computer (stop it later with Ctrl+C):

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Save this in `zeek-lab` as `capture.sh`:

```bash
apk add --quiet tcpdump curl bind-tools
sleep 5
tcpdump -U -i eth0 -w /work/workshop.pcap &
sleep 2
dig +short host.docker.internal
curl -s -o /dev/null -w "%{http_code}\n" http://host.docker.internal:8000/
curl -s -m 5 http://192.0.2.10:8000/ || echo "192.0.2.10: no answer"
curl -s -m 5 http://172.17.0.1:9/ || echo "172.17.0.1 port 9: refused"
sleep 2
kill -INT %1
wait
```

It installs tcpdump (a capture tool), waits so the download's last packets stay out of the capture, then captures a lookup and a web request to your server, an address where nobody answers, and a closed port on the Docker host (`172.17.0.1`, the host's side of Docker's default network). `host.docker.internal` is the name Docker Desktop (Mac and Windows) gives your computer; on Linux, add `--add-host=host.docker.internal:host-gateway` to the command below. From inside the folder (on Windows PowerShell, write `${PWD}`):

```bash
docker run --rm -v "$PWD":/work alpine:3.21 sh /work/capture.sh
```

The test run ended `25 packets captured`, and the server logged one `GET /`.

### Step 2: run Zeek (the wrong way first)

The Zeek project publishes Docker images as `zeek/zeek`. `-r` reads a saved capture:

```bash
mkdir logs
docker run --rm -v "$PWD":/work -w /work/logs zeek/zeek:9.0.2 zeek -r /work/workshop.pcap
```

The test run warned (time stamp trimmed):

```text
warning in /usr/local/zeek/share/zeek/base/misc/find-checksum-offloading.zeek, line 54: Your trace file likely has invalid TCP and UDP checksums, most likely from NIC checksum offloading.
```

A **checksum** is a small number in each packet that lets the receiver spot damage. Many computers leave it for the network card to fill in on the way out, so a capture taken on the sending machine sees it not yet filled in, and it looks wrong. Zeek drops packets with bad checksums by default, so all but one `conn.log` row was `OTH` (histories like `C` and `Cc`) and there was no `dns.log`. Empty `logs`, add `-C` (ignore checksums), and ask for JSON logs:

```bash
docker run --rm -v "$PWD":/work -w /work/logs zeek/zeek:9.0.2 zeek -C -r /work/workshop.pcap LogAscii::use_json=T
```

This time Zeek wrote `conn.log`, `dns.log`, `http.log`, `files.log` and `packet_filter.log`, one JSON record per line.

### Step 3: read the logs with pandas

Save this as `read_logs.py` in `zeek-lab` and run it there (the test run used `uv run --with pandas python3 read_logs.py`):

```python
import pandas as pd

conn = pd.read_json("logs/conn.log", lines=True).sort_values("ts")
dns = pd.read_json("logs/dns.log", lines=True).sort_values("ts")
print(conn.shape, dns.shape)

print(conn[["proto", "service", "id.resp_p", "conn_state", "history"]].to_string(index=False))
print(dns[["query", "qtype_name", "rcode_name"]].to_string(index=False))

# Put a name on each address, using the answers DNS gave back
names = {}
for query, answers in zip(dns["query"], dns["answers"]):
    if isinstance(answers, list):
        for ip in answers:
            names[ip] = query
conn["name"] = conn["id.resp_h"].map(names)

tcp = conn[conn["proto"] == "tcp"]
print(tcp[["name", "id.resp_p", "conn_state", "orig_bytes", "resp_bytes"]].to_string(index=False))
```

Output from the test run (pandas 3.1.2, Python 3.14.10):

```text
(5, 21) (3, 26)
proto service  id.resp_p conn_state  history
  udp     dns         53         SF       Dd
  udp     dns         53         SF       Dd
  tcp    http       8000         SF ShADadfF
  tcp     NaN       8000         S0        S
  tcp     NaN          9        REJ       Sr
               query qtype_name rcode_name
host.docker.internal          A    NOERROR
host.docker.internal          A    NOERROR
host.docker.internal       AAAA    NOERROR
                name  id.resp_p conn_state  orig_bytes  resp_bytes
host.docker.internal       8000         SF          89         221
                 NaN       8000         S0           0           0
                 NaN          9        REJ           0           0
```

Yours will differ. Match each row to a line of `capture.sh`. (JSON leaves out empty fields, hence 21 columns, not 22.)

### What came back

The web request is `SF` with `ShADadfF`: handshake, data both ways, then your server's FIN (`f`) before the container's (`F`), since the server closed first. The DNS answer let the script name it.

The two UDP rows are lookups, each `Dd`: question and answer. They also show the DNS server Docker gives the container, which knows the name `host.docker.internal`. There are three lookups in two connections because curl sent its `A` and `AAAA` questions over one. The `AAAA` answer was `NOERROR` but empty: Docker's DNS gave the container no IPv6 address for that name.

`192.0.2.10` gave `S0` and a lone `S`: the container knocked and nobody came. The host's port 9 gave `REJ` and `Sr`, a reset straight back, like Cyber 06-01's closed port.

## Back in Dabala

With Klenam's say-so, Seyram captured an hour of the laptop's traffic with Wireshark and ran the pcap through Zeek. Sorted by `resp_bytes`, a few long `SF` connections to port 443 dwarfed everything else, and `dns.log` tied their addresses to Microsoft's update service. Windows was pulling a large update over the MiFi.

Seyram set the MiFi as a metered connection in Windows, so most big updates wait to be allowed, and kept the hour's logs as the shop's first picture of normal ([Baselines and logging](../02-knowing-what-you-have/02-baselines-and-logging.md)). [Finding a beacon](02-finding-a-beacon.md) looks for a machine that calls out on a timer, and Cyber's [Logs, evidence, backups](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md) covers keeping logs.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

In the beacon-detection lab (around week 8), students were given connection records shaped like Zeek's `conn.log`, `conn_state` and `history` included. The data's README offered two small real Zeek logs, one of connections and one of DNS, as optional reading, and asked students to compare which columns the lab's tables kept and dropped, and why.

## Revision

**Key points**

- Zeek turns packets into plain-text logs: `conn.log` has one line per connection and `dns.log` one per lookup, linked by the uid.
- `conn_state` sums up how a connection went (`SF`, `S0`, `REJ`, `OTH` and more); `history` spells out its packets, upper case from the originator.
- On a capture taken on the sending machine, use `-C`, or Zeek may drop packets with wrong checksums.
- Capture only your own traffic, or with the network owner's written permission.

**Definitions**

- **Zeek**: a free network monitor that writes logs of what it sees.
- **Originator and responder**: the side that started a connection and the side that answered.
- **conn_state**: Zeek's short code for how a connection went.
- **history**: Zeek's string of letters for the packets in a connection.
- **uid**: Zeek's ID for one connection, shared across its logs.

**Practice questions**

1. At a kenkey maker's office in Sege, `conn.log` shows the office PC making 60 connections in one minute to 60 office-network addresses, all port 445 (Windows file sharing), almost all `S0`. Is this an incident?

    ??? note "Answer"
        For: one machine trying one port on many addresses, mostly unanswered, looks like scanning, and some worms spread over port 445. Against: Windows network discovery, or a backup tool hunting for a missing shared drive, can make similar bursts. Check it today: which program opened the connections, whether it repeats, and whether any address answered (`SF` rows).

2. A colleague says any connection marked `SF` with history `ShADadFf` is safe, because it "worked normally". Do you agree?

    ??? note "Answer"
        Partly. `SF` says the connection opened and closed cleanly, not what was sent: stolen files leave over clean connections too. But clean rows to known names with ordinary byte counts are what most normal traffic looks like. Judge by the name, the bytes and whether this machine usually does it.

3. The kenkey maker's owner wants Zeek on the office Wi-Fi, which her workers also use on their own phones, "to see everything". What would you advise?

    ??? note "Answer"
        For: such logs would answer question 1 in minutes, and Zeek can't read encrypted traffic. Against: the names workers' phones look up, and when, say a lot about their lives, they never agreed, and the logs become personal data to protect ([Privacy, cyber law and ethics](../../cyber-security-essentials/08-incident-response-and-governance/04-privacy-cyber-law-and-ethics.md)). A middle way: workers' phones on an unlogged guest network, Zeek on the office machines only, staff told in writing, logs kept briefly.

## Further reading

- Zeek documentation: [conn.log](https://docs.zeek.org/en/current/logs/conn.html), [dns.log](https://docs.zeek.org/en/current/logs/dns.html) and [log formats](https://docs.zeek.org/en/current/log-formats.html), which also covers JSON output and the `zeek-cut` tool
- [Zeek's connection script reference](https://docs.zeek.org/en/current/scripts/base/protocols/conn/main.zeek.html), with every `conn_state` and `history` letter
- [Installing Zeek](https://docs.zeek.org/en/current/install.html), including the Docker images
- [Wireshark sample captures](https://wiki.wireshark.org/SampleCaptures), public pcaps to try Zeek on
