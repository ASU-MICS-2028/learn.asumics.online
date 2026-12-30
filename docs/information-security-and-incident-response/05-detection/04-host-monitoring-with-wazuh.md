---
title: "Watching hosts with Wazuh: agents, file integrity and your own rules"
course: information-security-and-incident-response
topic: detection
order: 4
video: {type: mixed, youtube: null}
sources:
  - "ProSit 06 brief, item 1 (the cost of a commercial scanner against a free agent-based tool), read for the task only; its quote, numbers, devices and story not reused"
  - "ProSit 06 lab guide, Part 2 (students put a Wazuh agent on their own laptops, watched a folder for changes, sent records of device changes to Wazuh with their own rule levels and one rule joining two events, then wrote a one-page cost memo); course rules, decoders, rule IDs, levels, file names, snippets and scripts not reused or copied"
  - "infosec-outline.md row 05-04, cross-course map (Cloud 09-02, Cyber 06-01), rulings 1, 3 and 7; infosec-taught.md C1, C2, D7"
  - "documentation.wazuh.com/4.14, Docker single-node deployment page (read 30 Dec 2026; 4.14.12; 4 cores, 8 GB RAM, 50 GB disk; Linux or Windows host; vm.max_map_count 262144; git clone -b v4.14.12; generate-indexer-certs.yml; docker compose up -d; admin and SecretPassword are public, change them; ports 1514, 1515, 514, 55000, 9200, 443; linked page on changing the default password of Wazuh users)"
  - "documentation.wazuh.com/current, Docker page and Wazuh 5.0.0 release notes (read 30 Dec 2026; 5.0.0 released 15 December 2026; 4.x decoders and rules replaced, custom 4.x rules not loaded and must be rewritten; manager moved from /var/ossec to /var/wazuh-manager; 4.14 agents work with 5.x managers with limited capabilities)"
  - "documentation.wazuh.com/4.14, uninstalling the agent page (macOS, launchctl bootout, remove /Library/Ossec, the LaunchDaemons plist and /Library/StartupItems/WAZUH, delete the wazuh user and group with dscl)"
  - "documentation.wazuh.com/4.14, macOS agent package page (arm64 4.14.12 pkg, WAZUH_MANAGER in /tmp/wazuh_envs, installer, launchctl bootstrap; Big Sur and later; root needed)"
  - "documentation.wazuh.com/4.14, FIM basic settings (directories with realtime and report_changes; default scan every 12 hours, 43200 seconds; realtime on Windows and Linux only; ossec.conf at /var/ossec/etc and /Library/Ossec/etc)"
  - "documentation.wazuh.com/4.14, localfile reference (log_format json for single-line JSON files), JSON decoder page (default JSON decoder, each field extracted for rules), custom rules page (local_rules.xml, IDs 100000 to 120000), rules classification (levels 0 to 16, 0 Ignored, 16 Maximum severity), wazuh-logtest reference (sandbox inside analysisd, -v and -U options), vulnerability detection page (agent software inventory correlated with a vulnerability feed)"
  - "github.com/wazuh/wazuh LICENSE at tag v4.14.12 (GPL version 2) and on the default branch (engine under AGPL version 3 or later, shared libraries dual-licensed, the rest GPL version 2), and the wazuh-indexer and wazuh-dashboard repos (Apache-2.0), read 30 Dec 2026 with gh; wazuh-docker releases (v5.0.0 15 Dec 2026, v4.14.12 21 Dec 2026)"
  - "Own tests, 30 Dec 2026 (rerun after review with the new rule and log line), Docker Desktop on an Apple silicon Mac, the wazuh/wazuh-manager 4.14.12 image run alone (no indexer or dashboard), the manager watching a test folder on itself, reading a JSON log and testing the lesson's own rule with wazuh-logtest; outputs pasted, trimmed only where marked; the three-container stack and a real agent enrolment were not run"
  - "Site pages linked, Cloud 09-02, Cyber 06-01, sibling 02-01, 02-02, 01-03 and 05-03; setting, people, rule, log line and practice cases invented"
---

# Watching hosts with Wazuh: agents, file integrity and your own rules

## What you'll learn

What a host agent and a manager do, and how to run Wazuh on your own machine to watch a folder, read a log line you wrote and test a rule of your own. Then what "free" costs.

## Before you start

[Baselines and logging](../02-knowing-what-you-have/02-baselines-and-logging.md) records normal by hand. Cloud Computing's [Monitoring, golden signals, SLOs and error budgets](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md) covers logs and alerting. You need Docker. The full setup needs 8 GB of memory and 50 GB of disk; the manager alone needs about 3 GB of disk.

## A hundred and twenty bags short

Banyagu Charcoal buys charcoal from burners around Buipe and sells it by the lorry load. The depot office is a shipping container with one laptop, which holds the loading list: a CSV file where Abibata Achanwa, the clerk, records each lorry, its buyer and its bags.

One Monday the yard was 120 bags short. Mahamadu Kipo, the depot manager, found a new line in the loading list: one lorry, 120 bags, for a buyer nobody knew. Abibata says she didn't write it. Three people share the laptop's password. The file says "modified Saturday, 10:52", and the depot was closed on Saturday.

Who changed it, and would anything on that laptop have told Mahamadu sooner?

## An agent on the host, a manager in the middle

A **host agent** is a small program that runs all the time on one computer (the host), watching files, reading logs and checking settings, and sends what it sees to another machine. That last part matters: whoever edited the loading list could also delete a log kept on the same laptop.

The other machine runs the **manager**, which decodes each event into named fields, checks them against rules and raises an alert when one matches. A system that gathers every machine's logs in one place, with rules on top, is a **SIEM** (security information and event management). Wazuh is a free, open-source one. Besides the manager it has an **indexer**, which stores alerts for searching, and a **dashboard**, a web page for reading them.

```mermaid
flowchart LR
  A["Agent on the laptop<br/>(files, logs, settings)"] -->|"events"| M["Manager<br/>(decoders and rules)"]
  M -->|"alerts"| I["Indexer<br/>(stores and searches)"]
  I --> D["Dashboard<br/>(web page)"]
```

## Lab rules

Use only your own machine and containers on it, via `localhost`. Never enrol a computer that isn't yours. No malware, and keep your antivirus on. Ghana's [Cybersecurity Act 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) and the Electronic Transactions Act cover unauthorised access; Cyber Security Essentials' [Networks and reconnaissance](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md#permission-first) gives the sections.

## Step 1: start the manager

Wazuh 5.0 (15 December 2026) needs custom rules from version 4 rewritten, says its release notes, so this lab uses 4.14.12 (21 December 2026). Wazuh's [4.14 Docker page](https://documentation.wazuh.com/4.14/deployment-options/docker/wazuh-container.html) asks for 4 CPU cores, 8 GB of memory and 50 GB of disk, on a Linux or Windows host. On Linux:

```bash
sudo sysctl -w vm.max_map_count=262144    # a limit the indexer needs
git clone https://github.com/wazuh/wazuh-docker.git -b v4.14.12
cd wazuh-docker/single-node/
docker compose -f generate-indexer-certs.yml run --rm generator
docker compose up -d
```

Open `https://localhost`, accept the certificate warning and sign in as `admin` with the page's public password, `SecretPassword`. Change it at once, following Wazuh's [Changing the default password of Wazuh users](https://documentation.wazuh.com/4.14/deployment-options/docker/changing-default-password.html). The compose file opens ports 1514, 1515, 514, 55000, 9200 and 443 to your whole network: run it only on a network you trust, and change the passwords first.

These steps weren't run for this lesson (the Mac used gives Docker only 8 GB, and macOS isn't a listed host). What was run, on that Mac with Docker Desktop, is the manager alone:

```bash
docker run -d --name wazuh-lab wazuh/wazuh-manager:4.14.12
docker exec wazuh-lab /var/ossec/bin/agent_control -l
```

```text
Wazuh agent_control. List of available agents:
   ID: 000, Name: 0e68b169bcdb (server), IP: 127.0.0.1, Active/Local
```

Agent `000` is the manager watching itself. It can do steps 3 to 5, reading alerts from a file.

## Step 2: enrol your own machine

With the full stack up, install the agent on your own computer. For an Apple silicon Mac, Wazuh's [macOS page](https://documentation.wazuh.com/4.14/installation-guide/wazuh-agent/wazuh-agent-package-macos.html) gives:

```bash
curl -O https://packages.wazuh.com/4.x/macos/wazuh-agent-4.14.12-1.arm64.pkg
echo "WAZUH_MANAGER='127.0.0.1'" > /tmp/wazuh_envs && sudo installer -pkg wazuh-agent-4.14.12-1.arm64.pkg -target /
sudo launchctl bootstrap system /Library/LaunchDaemons/com.wazuh.agent.plist
```

(The page's example address is 10.0.0.2.) Your machine should then appear in `agent_control -l` as `001`. This step wasn't run, so there's no output.

## Step 3: watch a test folder

**File integrity monitoring** (FIM) records a hash of each watched file and alerts when one appears, changes or disappears.

Add this inside `<ossec_config>` in `ossec.conf` (`/Library/Ossec/etc/` on a Mac, `/var/ossec/etc/` on Linux and in the container), then restart. In the container, `docker exec -it wazuh-lab bash` gives a shell, and `/var/ossec/bin/wazuh-control restart` restarts:

```xml
<syscheck>
  <directories realtime="yes" report_changes="yes">/root/wazuh-lab/watched</directories>
</syscheck>
```

Wazuh's FIM page says `realtime` enables continuous monitoring on Windows and Linux endpoints only, and that scans otherwise run every 12 hours (43,200 seconds) by default; set a shorter `<frequency>` in seconds on a Mac. `report_changes` shows the changed lines, for text files only. A minute after the restart, in the container:

```bash
echo "charcoal 300 bags" > /root/wazuh-lab/watched/stock.txt
echo "charcoal 180 bags" > /root/wazuh-lab/watched/stock.txt
rm /root/wazuh-lab/watched/stock.txt
```

Three alerts landed in `/var/ossec/logs/alerts/alerts.json`, one JSON line each. The middle one, cut down (it also carries the file's hashes before and after):

```json
{
  "rule": {"level": 7, "description": "Integrity checksum changed.", "id": "550"},
  "syscheck": {
    "path": "/root/wazuh-lab/watched/stock.txt",
    "event": "modified",
    "diff": "1c1\n< charcoal 300 bags\n---\n> charcoal 180 bags\n"
  }
}
```

The others were Wazuh's rules 554 ("File added to the system.") and 553 ("File deleted."). With the loading list's folder watched, Mahamadu would have had an alert at 10:52 on Saturday showing the new line, kept on a machine the editor couldn't reach. FIM says when and what, not who; Wazuh's `whodata` setting can add the user on Linux and Windows, which helps little with one shared password.

## Step 4: feed it a log line you wrote

Many programs log one JSON object per line (see [Monitoring, golden signals, SLOs and error budgets](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md)). Wazuh reads such a file with a `localfile` block in `ossec.conf`:

```xml
<localfile>
  <location>/root/wazuh-lab/yard.log</location>
  <log_format>json</log_format>
</localfile>
```

Pretend the depot laptop runs `yardbook`, which logs each exported sheet. Save this line as `line-usb.json`:

```json
{"tool":"yardbook","event":"export","sheet":"buyers.csv","user":"abibata","media":"usb"}
```

Save a second, `line-ok.json`, with `"media":"office-share"` instead. Wazuh's built-in JSON decoder turns each key into a field a rule can check.

## Step 5: write one rule and test it

Custom rules go in `/var/ossec/etc/rules/local_rules.xml` on the manager, with IDs from 100000 to 120000 so they don't clash with Wazuh's own. A rule's **level** runs from 0 to 16; the classification page calls 0 "Ignored" and 16 "Maximum severity". Take the level from your own [severity scale](../01-managing-security/03-plans-playbooks-and-severity.md).

A first try, for the buyers list leaving on a USB stick:

```xml
<group name="depot_office,">
  <rule id="100340" level="9">
    <decoded_as>json</decoded_as>
    <field name="tool">^yardbook$</field>
    <field name="media">^usb$</field>
    <description>yardbook: $(sheet) exported to USB by $(user)</description>
  </rule>
</group>
```

Each `<field>` is a pattern; `^` and `$` pin it to the whole value. `$(sheet)` inserts a field's value. Copy the file in (`docker cp local_rules.xml wazuh-lab:/var/ossec/etc/rules/`), restart the manager, and test. `wazuh-logtest` runs a line through the decoders and rules without raising a live alert:

```bash
docker exec -i wazuh-lab /var/ossec/bin/wazuh-logtest < line-usb.json
```

```text
**Phase 2: Completed decoding.
	name: 'json'
	dstuser: 'abibata'
	event: 'export'
	media: 'usb'
	sheet: 'buyers.csv'
	tool: 'yardbook'

**Phase 3: Completed filtering (rules).
	id: '100340'
	level: '9'
	description: 'yardbook: buyers.csv exported to USB by '
**Alert to be generated.
```

(Phase 1 and three lines of Phase 3 trimmed.)

The rule fired, but the name is missing. Phase 2 shows why: the decoder renamed `user` to `dstuser`, one of Wazuh's standard fields. Change `$(user)` to `$(dstuser)`, copy, restart and test again, and the description ends "by abibata". `line-ok.json` stops after Phase 2: no rule, no alert.

`-U` turns a test into a pass or fail (exit code 0 means rule, level and decoder all matched), and `-q` hides the report, so you can rerun both after every change:

```bash
docker exec -i wazuh-lab /var/ossec/bin/wazuh-logtest -q -U 100340:9:json < line-usb.json; echo $?
docker exec -i wazuh-lab /var/ossec/bin/wazuh-logtest -q -U 100340:9:json < line-ok.json; echo $?
```

```text
0
1
```

(Blank lines trimmed.) Appending `line-usb.json` to `yard.log` then put rule 100340 at level 9 in the alert file.

## Clean up

Run `docker rm -f wazuh-lab`, or `docker compose down -v` in `single-node`. For an enrolled Mac, Wazuh's [uninstalling the agent](https://documentation.wazuh.com/4.14/installation-guide/uninstalling-wazuh/agent.html) page gives these steps, as root:

```bash
launchctl bootout system /Library/LaunchDaemons/com.wazuh.agent.plist
/bin/rm -r /Library/Ossec
/bin/rm -f /Library/LaunchDaemons/com.wazuh.agent.plist
/bin/rm -rf /Library/StartupItems/WAZUH
/usr/bin/dscl . -delete "/Users/wazuh"
/usr/bin/dscl . -delete "/Groups/wazuh"
```

## What "free" costs

The manager and agent in 4.14 are under the GNU GPL version 2; the indexer and dashboard are under the Apache 2.0 licence. They cost nothing to download, run or change.

The hours are often the biggest cost: installing agents, writing rules, reading alerts daily, updating, and now planning the move to 5.0. Then the server, on all day, which Banyagu's one laptop can't be. Then the licence terms: under GPL version 2, if you pass copies on you must offer the source. On Wazuh's main GitHub branch the new engine is under the GNU AGPL version 3 or later, which also asks for source when people use a changed version over a network.

A paid **vulnerability scanner** usually checks machines over the network for software with known weaknesses ([Asset inventories and vulnerability registers](../02-knowing-what-you-have/01-assets-and-vulnerabilities.md)), on a yearly licence priced per scanner or per machine, depending on the product. It sees what a machine shows the network; an agent sees inside, and Wazuh's vulnerability detection compares each agent's installed software with a vulnerability feed. A network printer or an IP camera can't run an agent, so a scanner is the only one of the two that sees it at all.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students, as the security team of a small fictional Ghanaian lender going digital, were asked to put a Wazuh agent on their own laptops, watch a folder for changes and feed records of device changes into Wazuh with their own rule levels and one rule joining two events. They then compared it with a paid network scanner in a one-page memo on cost.

## Revision

**Key points**

- An agent sends a host's events off the host; the manager decodes them and applies rules.
- FIM says when a watched file changed and, for text, which lines. It doesn't say who. Watch a few chosen folders.
- Check decoded field names in logtest's Phase 2, and test each rule with a line that must alert and one that mustn't.

**Definitions**

- **Host agent**: a program on one computer that watches its files, logs and settings and sends events to a manager.
- **Manager**: the central service that collects agents' events, decodes them and checks them against rules.
- **SIEM**: security information and event management, a system that gathers many machines' logs in one place and alerts on rules.
- **File integrity monitoring (FIM)**: recording watched files' hashes and alerting when a file is added, changed or deleted.
- **Rule level**: Wazuh's 0 to 16 number for how much an alert matters, 0 meaning ignore.
- **wazuh-logtest**: Wazuh's tool for running a sample log line through its decoders and rules without raising live alerts.

**Practice questions**

1. A blacksmith's workshop in Kpasa, which makes hoes and cutlasses to order, puts a Wazuh agent on its one office laptop. The owner wants FIM on the whole home folder; the office clerk wants only the order book and the customer list. Which folders would you watch?

    ??? note "Answer"
        For the whole folder: a short list can miss the file an intruder touches. Against: apps change home folders all day, so alerts become noise nobody reads ([Why detectors drown analysts](03-why-detectors-drown-analysts.md)). Start with the files whose change would hurt, and add folders one at a time while someone still reads every alert.

2. The workshop's owner wants every rule at level 13 "so nothing is missed". The office clerk wants most at level 1. Argue both sides.

    ??? note "Answer"
        All at 13, nothing stands out; all at 1, the alert that matters hides. Take levels from the workshop's severity scale: the customer list copied to a USB stick on a Sunday high, a new file in a downloads folder low or 0. Keep a `wazuh-logtest -U` check per rule so a later edit can't quietly change a level.

3. A vendor offers the workshop a yearly vulnerability-scanner licence. A customer who works in IT says Wazuh is free, so use that. What would you ask first?

    ??? note "Answer"
        What each would see: the scanner from the network, Wazuh from inside. Who would run it: Wazuh needs a server and weekly hours, and scanner reports need someone to act on them. If nobody has those hours, the free tool may turn out the dearer choice.

## Further reading

- Wazuh documentation for 4.14: [Docker deployment](https://documentation.wazuh.com/4.14/deployment-options/docker/wazuh-container.html), [file integrity monitoring](https://documentation.wazuh.com/4.14/user-manual/capabilities/file-integrity/index.html), [custom rules](https://documentation.wazuh.com/4.14/user-manual/ruleset/rules/custom.html), [rule levels](https://documentation.wazuh.com/4.14/user-manual/ruleset/rules/rules-classification.html) and [wazuh-logtest](https://documentation.wazuh.com/4.14/user-manual/reference/tools/wazuh-logtest.html)
- Wazuh, [5.0.0 release notes](https://documentation.wazuh.com/current/release-notes/release-5-0-0.html) (15 December 2026)
- NIST, [SP 800-92, Guide to Computer Security Log Management](https://csrc.nist.gov/pubs/sp/800/92/final) (2006)
