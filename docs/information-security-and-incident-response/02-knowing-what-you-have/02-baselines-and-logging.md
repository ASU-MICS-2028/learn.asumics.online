---
title: "Baselines and logging: knowing what normal looks like on your own machine"
course: information-security-and-incident-response
topic: knowing-what-you-have
order: 2
video: {type: mixed, youtube: null}
sources:
  - ProSit 03 brief, p3 (rules of engagement, own machines only, no malware or exploits, every test ends with a check against the baseline), p5 (P7 capture a known-good state of each machine and hash the saved files; P8 find out what each machine logs before testing, then write down what each test should leave behind), p7 (recovery proved by re-running the baseline and comparing). Wording, item order and the command table not used
  - ProSit 06 lab guide, P1 (a hashed golden baseline of a device; tooling described in general terms only, scripts not read for reuse)
  - cisecurity.org/controls/secure-configuration-of-enterprise-assets-and-software (Control 4 title and overview, establish and maintain the secure configuration of enterprise assets); cisecurity.org/controls/audit-log-management (Control 8 overview, collect, alert, review and retain audit logs); cisecurity.org/controls/v8-1 (v8.1 is the current version, an iterative update to v8). Safeguard texts not shown on these pages, so none are cited
  - NIST SP 800-92 (September 2006), nvlpubs PDF, section 2.1.2 (OS logs hold system events and audit records, typically failed events and the most significant successful ones; administrators choose what is audited), section 5.1.1 (be conservative with initial settings; excessive logging can lose data and slow systems), section 5.2.1 (review portions daily to learn the baseline of typical entries); SP 800-92 Rev. 1 initial public draft page loads
  - freedesktop.org journald.conf man page (Storage= options; default persistent in the default namespace, set at compile time; persistent logs under /var/log/journal)
  - debian.org bookworm release notes, chapter 5 (rsyslog no longer installed by default from bookworm; journal stored in binary under /var/log/journal; the journal may not be set to persistent storage)
  - macOS auditd man page on the test Mac (audit subsystem deprecated since macOS 11.0, disabled since macOS 14.0, will be removed in a future version)
  - Runs on 30 December 2026 on a Mac (snap.sh twice, shasum, one comment line added to and removed from the shell start-up file, diff, /usr/bin/log show over 10 minutes, a refused sudo -n; change-and-undo steps rechecked with a throwaway HOME) and in an ubuntu 24.04 Docker container (snap.sh Linux branch, bash steps, diff, no ss, no auth.log, no auditctl); journalctl, auth.log on a full install and auditd watch rules not run
  - Cyber 07-04, 08-02 and Cloud 09-02 (linked, not repeated)
  - Setting invented (a pest-control company in Twifo-Praso; Assin-Fosu in the practice questions)
---


# Baselines and logging: knowing what normal looks like on your own machine

## What you'll learn

How to snapshot your own machine, hash the snapshot (take a short fingerprint that changes if one byte changes) and compare a later one against it. Then what your operating system logs by default, what it misses, and what to switch on.

## Before you start

Cyber Security Essentials' [Logs, evidence, backups and getting back to normal](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md) covers what to log, how long to keep it and why you hash evidence. You'll need a terminal on a Mac or a Linux machine you own.

## The laptop that came back

Ekuban Pest Control in Twifo-Praso fumigates cocoa sheds and treats school buildings for termites. Paapa Ekuban owns it. Aba Baffoe runs the office from one laptop: bookings, customers' phone numbers, and the register of which chemicals went to which job.

In November the keyboard died. A repair shop in town kept the laptop for three days, and the technician asked for the login password to "test everything". Aba gave it to him.

When it came back she asked Paapa whether the shop had changed anything else: a new account, a program that starts by itself, something listening for connections? Paapa looked, and everything looked normal. But he had no record of what normal had been before it went in.

## Two meanings of "baseline"

A **secure configuration baseline** is how a machine should be set up. CIS Control 4, from the Center for Internet Security's list of 18 controls, asks you to "establish and maintain the secure configuration of enterprise assets", and Cyber's [OS hardening](../../cyber-security-essentials/07-software-and-web-security/04-os-hardening-supply-chain-and-databases.md) lesson points to the free CIS Benchmarks for the settings.

A **known-good snapshot** is how a machine actually is on a day you trust it, written down so you can compare later. That's what Paapa was missing, and what this lab builds.

## Lab rules

Use only a machine you own, or a virtual machine or container on it. No malware, no exploit code, and leave your antivirus on. Everything here only reads, apart from one comment line. Poking at machines you don't own can be an offence in Ghana: Cyber's [How networks look to an attacker](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md#permission-first) explains where the [Cybersecurity Act, 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) and the Electronic Transactions Act (Act 772) draw the line.

## Step 1: take the snapshot

First make sure your shell's start-up file exists, because the script hashes it and a fresh Mac has none: `touch ~/.zshrc` on a Mac, `touch ~/.bashrc` on Linux. Then save this as `snap.sh`, which picks the commands for macOS or Linux and writes one text file:

```sh
#!/bin/sh
# snap.sh: write what this machine looks like now to the file named in $1. Read-only.
out="$1"
rc="$HOME/.bashrc"; [ -f "$HOME/.zshrc" ] && rc="$HOME/.zshrc"
{
if [ "$(uname)" = Darwin ]; then
  echo "== accounts (uid 0 and 500+)"
  dscl . -list /Users UniqueID | awk '$2 == 0 || $2 >= 500'
  echo "== admin group"
  dscl . -read /Groups/admin GroupMembership
  echo "== services (launchd labels)"
  launchctl list | awk 'NR > 1 {print $3}' | sort
  echo "== listening TCP ports (this user's programs)"
  lsof -nP -iTCP -sTCP:LISTEN | awk 'NR > 1 {print $1, $9}' | sort -u
  echo "== scheduled jobs"
  crontab -l 2>/dev/null
  ls /Library/LaunchDaemons /Library/LaunchAgents "$HOME/Library/LaunchAgents" 2>/dev/null
  echo "== config hashes"
  shasum -a 256 /etc/hosts /etc/ssh/sshd_config "$rc" 2>/dev/null
else
  echo "== accounts (uid 0 and 1000+)"
  getent passwd | awk -F: '$3 == 0 || $3 >= 1000 {print $1, $3, $7}'
  echo "== sudo group"
  getent group sudo wheel
  echo "== services (enabled at boot)"
  systemctl list-unit-files --type=service --state=enabled --no-legend 2>/dev/null | awk '{print $1}'
  echo "== listening TCP ports"
  ss -Htln | awk '{print $4}' | sort -u
  echo "== scheduled jobs"
  crontab -l 2>/dev/null
  ls /etc/cron.d /etc/cron.daily 2>/dev/null
  systemctl list-unit-files --type=timer --no-legend 2>/dev/null | awk '{print $1}'
  echo "== config hashes"
  sha256sum /etc/hosts /etc/ssh/sshd_config /etc/passwd "$rc" 2>/dev/null
fi
} > "$out"
```

Run `sh snap.sh before.txt`. Some choices in it:

- Accounts below 500 on a Mac (1000 on most Linux systems) belong to the system, so the script keeps root and real people.
- `launchctl list` prints a process number beside each service; the script keeps only the name, since the numbers change at every restart.
- A **listening port** is a network door a program holds open ([Cyber 06-01](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md) explains ports). Without `sudo`, `lsof` sees only your own programs, so that section is partial on a Mac.
- On a Mac, the `LaunchDaemons` and `LaunchAgents` folders hold programs set to start by themselves.
- On Linux, systemd is the program that starts services at boot and runs timers.
- The hashes cover the hosts file (which can quietly redirect a web address), the settings for SSH (the remote login service), and your shell's start-up file, which runs whenever you open a terminal.

On a Mac on 30 December 2026, `before.txt` had 582 service names, 23 lines of listening ports, 29 of scheduled jobs, 2 accounts and 3 file hashes.

## Step 2: hash it and keep a copy

```sh
shasum -a 256 before.txt > before.txt.sha256    # Linux: sha256sum
```

Copy both files off the machine. Cyber 08-02 explains [why the hash proves a copy hasn't changed](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md#hash-the-copy-work-on-another-copy).

## Step 3: make one harmless change

Back up your shell's start-up file and add a comment to it. A comment does nothing:

```sh
cp -p ~/.zshrc ~/zshrc.bak                     # Linux: cp -p ~/.bashrc ~/bashrc.bak
echo '# baseline test, delete me' >> ~/.zshrc  # Linux: >> ~/.bashrc
```

MITRE ATT&CK, the public catalogue of attacker techniques, lists adding commands to these files as a way to stay on a machine (T1546.004).

## Step 4: compare

```sh
sh snap.sh after.txt
diff before.txt after.txt
```

About a minute later, that Mac printed this (six similar lines cut, hashes shortened to 8 characters, username replaced with `you`):

```text
314,315d313
< com.apple.mdworker.shared.01000000-...
< com.apple.mdworker.shared.02000000-...
...
646c638
< 4cf8e07c...  /Users/you/.zshrc
---
> df873135...  /Users/you/.zshrc
```

The eight `mdworker` lines are noise: helpers for Spotlight, the Mac's search indexer, which macOS starts and stops by itself; even seconds apart, two snapshots can differ. Filter known noise from both sides:

```sh
diff <(grep -v mdworker before.txt) <(grep -v mdworker after.txt)
```

In an Ubuntu 24.04 container (`docker run ubuntu:24.04`), with the comment added to `.bashrc`, the diff was one changed hash, `34fbc467...` to `d6a8987f...`. A container has no systemd, so services and timers were empty, and the plain image lacks `ss` (from the iproute2 package), so ports were empty too. A full install shows more, with its own noise.

## Step 5: undo it and prove it

```sh
mv ~/zshrc.bak ~/.zshrc                        # Linux: mv ~/bashrc.bak ~/.bashrc
sh snap.sh restored.txt
diff <(grep -v mdworker before.txt) <(grep -v mdworker restored.txt)
shasum -a 256 -c before.txt.sha256    # Linux: sha256sum -c
```

That run printed nothing for the `diff` and `before.txt: OK` for the hash check: the machine matches the snapshot, and the snapshot wasn't touched.

## What the logs saw

A Mac keeps one system log, the unified log, read with `/usr/bin/log show` (type the full path, because zsh has its own `log` command). To count mentions of the file in the ten minutes around the change:

```sh
/usr/bin/log show --last 10m --style compact | grep -c zshrc
```

Those ten minutes held 710,061 log lines. The count was 0.

Next, `sudo -n true` asks for admin rights without waiting for a password, so it fails (unless you used sudo in the last few minutes). The log had it (date, username and folder cut):

```text
13:37:51.799 Df sudo[99424:5307f60] you : a password is required ; PWD=... ; USER=root ; COMMAND=/usr/bin/true
```

NIST's log management guide, SP 800-92, says operating system logs hold **system events**, such as a service starting (typically the failures and the most significant successes), and **audit records**, such as sign-ins, file accesses, account changes and use of admin rights. It says administrators can usually choose which are recorded. On the Mac tested, the file edit wasn't among them.

On Linux, recording file edits needs the audit daemon, `auditd` (a daemon is a program that runs in the background), with a rule that watches the file. It often isn't installed: check with `command -v auditctl` (the container had nothing). On a Mac the old audit system is switched off: the `auditd` manual page says it was deprecated in macOS 11, disabled in macOS 14, and is due to be removed.

For sign-ins and sudo on Linux, look in the systemd journal: `journalctl _COMM=sudo --since "1 hour ago"` (not run here, as the container had no journal). On most current distributions the journal is kept on disk (check that `/var/log/journal` exists). Debian stopped installing `rsyslog` by default with version 12, so there's no `/var/log/auth.log` unless rsyslog is installed.

## Deciding what to switch on

Aba's laptop might have kept the technician's sudo use, if the log went back that far, but not a start-up file edit.

CIS Control 8 asks you to "collect, alert, review, and retain audit logs of events that could help detect, understand, or recover from an attack." SP 800-92 advises conservative first settings: one setting can produce an enormous number of entries, and excessive logging can lose log data or slow the system. So, for a small office:

1. Write down which of your likely changes leave a log trace and which don't.
2. Cover the silent ones with snapshots, or a tool that watches chosen files. [Watching hosts with Wazuh](../05-detection/04-host-monitoring-with-wazuh.md) sets one up.
3. Read part of the log regularly. SP 800-92 suggests daily: most entries turn out to be a few common types, and you learn what typical looks like. Turning logs into alerts is Cloud's [Monitoring, golden signals, SLOs and error budgets](../../cloud-computing/09-running-at-scale/02-monitoring-and-slos.md#alerting-on-symptoms).

## Back at Ekuban Pest Control

Next time the laptop leaves, Aba runs `snap.sh` that morning, keeps the snapshot and hash on a USB stick in the office drawer, and runs it again when it returns. A new account or start-up item gives her something concrete to ask the shop about, and a reason to open [the incident playbook](../01-managing-security/03-plans-playbooks-and-severity.md).

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students were asked to record and hash how each of their test machines looked before any testing, check what the machines logged for each test category, and afterwards prove each one was back to that state. [Testing your plan with small simulated incidents](../03-testing-the-plan/01-testing-with-simulated-incidents.md) picks up from there.

## Revision

**Key points**

- A secure configuration baseline says how a machine should be set up (CIS Control 4); a known-good snapshot records how it actually is.
- Snapshot accounts, services, listening ports, scheduled jobs and hashes of key files. Hash the snapshot and keep a copy off the machine.
- Learn which lines change by themselves and filter only those.
- Prove recovery with a fresh snapshot: an empty diff and a matching hash.
- On the Mac tested, the default log caught a failed sudo at once and the file edit not at all. Check what yours records and cover the gaps with snapshots or file watching. SP 800-92 advises starting conservatively when you switch more logging on.

**Definitions**

- **Known-good snapshot**: a saved record of a machine's state on a day you trust it, kept for later comparison.
- **Secure configuration baseline**: the agreed settings a machine should have.
- **Listening port**: a network port a program keeps open, waiting for connections.
- **Audit record**: a log entry about a security-relevant action, such as a sign-in, use of admin rights or an account change.

**Practice questions**

1. A sign-writer's workshop in Assin-Fosu keeps orders and invoices on one Linux PC. The owner's son finds a new file in `/etc/cron.daily` that wasn't in last week's snapshot. The PC installed updates on Tuesday. Is it an incident?

    ??? note "Answer"
        For "normal": updates often add cron files, and the timing fits. Against: a daily job is a common hiding place. A fair middle: check which package owns the file (`dpkg -S` on Debian or Ubuntu) and whether it was in Tuesday's update. If so, record it and take a fresh snapshot; if nothing owns it, open the playbook.

2. The owner hears that file edits don't show in default logs and asks his son to make auditd watch every file under `/home`. Argue both sides.

    ??? note "Answer"
        For: edits to start-up files would leave a trace. Against: every saved invoice would be logged too, and SP 800-92 warns that heavy logging can lose entries and slow the PC. Better: watch a few files where a change matters (shell start-up files, cron folders, SSH settings) and keep the weekly snapshot for the rest.

3. Every week after updates, the cron and timer lines in the son's diff change, so he adds `grep -v cron` to his noise filter. Is that sensible?

    ??? note "Answer"
        For: a short diff gets read. Against: scheduled jobs are a common hiding place, and the filter hides every new one. Better: keep cron lines in and check new ones against the updated packages (as in question 1). Filter only lines that change by themselves.

## Further reading

- NIST, [SP 800-92, Guide to Computer Security Log Management](https://csrc.nist.gov/pubs/sp/800/92/final) (2006), sections 2.1.2 on operating system logs and 5.2.1 on learning what typical entries look like; a [Rev. 1 draft](https://csrc.nist.gov/pubs/sp/800/92/r1/ipd) is under way
- Center for Internet Security, [Control 4: Secure Configuration](https://www.cisecurity.org/controls/secure-configuration-of-enterprise-assets-and-software) and [Control 8: Audit Log Management](https://www.cisecurity.org/controls/audit-log-management)
- MITRE ATT&CK, [Unix Shell Configuration Modification (T1546.004)](https://attack.mitre.org/techniques/T1546/004/)
