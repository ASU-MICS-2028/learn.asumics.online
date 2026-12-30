---
title: "Testing your plan with small simulated incidents"
course: information-security-and-incident-response
topic: testing-the-plan
order: 1
video: {type: mixed, youtube: null}
sources:
  - ProSit 03 brief, p3 (rules of engagement for every test, checked to see what was set; this lesson's rules are built from NIST SP 800-84 instead) and pp6 to 7 (part 2, one team member makes small authorised changes unannounced, the rest find and respond with their playbook, time to detect and contain, hashed evidence, baseline comparison, post-incident review per test, revised playbook, a signed test log); the change table and its example changes not reused
  - csrc.nist.gov/pubs/sp/800/84/final and the PDF (Guide to Test, Training, and Exercise Programs for IT Plans and Capabilities, September 2006; section 6 tests use quantifiable metrics or expected outcomes, component tests, as close to the operational environment as possible but sometimes on systems that mimic the real ones when not confident; 6.1 senior leadership agreed to the test; 6.2.1 scope; 6.2.2 expected results objective and measurable; 6.2.5 people who know the details should not be participants; 6.3 procedures for early termination; 6.4 test director and any member of the test team may stop the test at once, hotwash; 6.5 after action report)
  - attack.mitre.org, read 30 December 2026, T1136.001 Create Account, Local Account (version 1.5, Persistence; DET0447 Linux analytic on useradd, adduser and passwd or shadow edits); T1053.003 Scheduled Task/Job, Cron (version 1.3, Execution, Persistence, Privilege Escalation); T1098.004 Account Manipulation, SSH Authorized Keys (version 1.4, Persistence, Privilege Escalation, keys usually in the user's home .ssh/authorized_keys); T1546.004 Event Triggered Execution, Unix Shell Configuration Modification (version 2.2, Privilege Escalation, Persistence, .bashrc and /etc/profile)
  - Lab run on 30 December 2026 in a fresh ubuntu 24.04 Docker container on a Mac, with the commands as printed (snapshot.sh, useradd, a cron.d file copying /etc/hostname, ssh-keygen and authorized_keys, sha256sum, cmp, diff, grep on auth.log and syslog, userdel; outputs pasted; the key was generated a second time in the same run because the first file hash held nine digits in a row, which trips the site's phone-number check)
  - Cyber 02-01 (ATT&CK), 06-01 (permission and Ghana's law); this course's 01-03, 02-02 (lab rules and Step 2 linked, not repeated) and 03-02 (hotwash)
---

# Testing your plan with small simulated incidents

## What you'll learn

How to test an incident response plan with small, harmless, agreed changes to a machine you own, timing how long they take to find and undo. You'll write rules of engagement, map tests to MITRE ATT&CK, run three in a container and write a short review.

## Before you start

[Incident response plans, playbooks and severity scales](../01-managing-security/03-plans-playbooks-and-severity.md) covers playbooks; [Baselines and logging](../02-knowing-what-you-have/02-baselines-and-logging.md) covers baselines in full. ATT&CK is explained in Cyber Security Essentials' [Who attacks and why](../../cyber-security-essentials/02-threats-and-attacks/01-who-attacks-and-why.md). For the lab you need [Docker](https://docs.docker.com/get-started/get-docker/) on your own computer.

## Would anyone notice?

Dwom Pa Music School in Breman-Asikuma teaches keyboard and guitar to about 70 students. A small Ubuntu computer at reception holds the timetable and the fees record. Kuukua Arhin owns the school and teaches keyboard; Kodwo Eduafo teaches guitar and looks after the computer.

Their playbook for "someone has got into the reception computer" says Kodwo reads the logs, then compares the machine with its baseline (a saved, known-good record of its accounts, scheduled jobs and sign-in keys), and removes anything that shouldn't be there.

Kuukua asked: if someone changed that computer tonight, would Kodwo notice, how fast, and would he get everything back?

## What a test is

NIST's guide to tests, training and exercises, SP 800-84 (September 2006), says a test checks whether a system or part of one works as the plan says, against measurable results or expected outcomes decided beforehand. Kuukua's question needs what the guide calls a component test: one machine, one playbook.

The guide prefers testing the real system, but because tests can disrupt work it allows a copy, especially when you aren't confident the test will go smoothly. Kodwo built a copy of the reception computer in a container on his laptop. Exercises and drills are the next lesson, [Running a drill](02-tabletop-and-functional-drills.md).

## The first try taught nothing

On the first Saturday Kuukua said, "I'm going to add a user called guest1." Kodwo opened the account list and found it in two minutes.

That only proves Kodwo can read a list. Intruders don't announce themselves, so the person making the changes has to keep both the change and its timing from the person looking for it. SP 800-84 says people who know a test's details shouldn't be participants in it.

## Rules of engagement

**Rules of engagement** are the written agreement on what a test may touch and do, signed before it starts. Kuukua and Kodwo built theirs on the steps SP 800-84 gives for planning a test:

- Kuukua owns the school, so she signs (the guide wants senior leaders to agree). Kodwo agrees to the window: Saturday, 09:00 to 12:00.
- The only target is the container `drill` on Kodwo's laptop. The reception computer is never touched.
- Expected results, written first: Kodwo finds each change from the logs or the baseline, and the container matches its baseline by 12:00.
- Before the window opens, Kuukua writes each change, its exact command and how to undo it in a sealed note on paper.
- Either can say "stop", and Kuukua opens the note. The guide says any member of the test team should be able to stop a test at once if safety or security is at risk.
- The test is over only when the container matches its baseline again.

Every change also has to follow this course's [lab rules](../02-knowing-what-you-have/02-baselines-and-logging.md#lab-rules): your own machine or a container on it, nothing harmful, and nothing that touches someone else's systems, which in Ghana can break the [Cybersecurity Act (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) and Act 772 (see Cyber's [Permission first](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md#permission-first)).

## Mapping each test to ATT&CK

**MITRE ATT&CK** catalogues what attackers have been seen doing: tactics (goals) and techniques (methods). A technique ID next to each test ties it to real attacker behaviour, and the technique's page says where to look for it.

Kuukua chose three changes:

| Kuukua's change | ATT&CK technique | Tactic | Where it should show |
|---|---|---|---|
| Add a local user, `backup2` | T1136.001 Create Account: Local Account | Persistence | Account list; ATT&CK says watch `useradd` and the password files |
| A cron job copying `/etc/hostname` to a hidden file every five minutes | T1053.003 Scheduled Task/Job: Cron | Execution, Persistence, Privilege Escalation | Cron folders; the system log each time it runs |
| Add a key to root's `authorized_keys` file | T1098.004 Account Manipulation: SSH Authorized Keys | Persistence, Privilege Escalation | The hash of that file |

An `authorized_keys` file lists the keys allowed to sign in to an account over SSH (a way to log in remotely) without a password. The container runs no SSH server, so the key in this lab opens nothing.

## The lab

### Set up the container

```bash
docker run -d --name drill --hostname reception-test ubuntu:24.04 sleep infinity
docker exec -it drill bash
# now inside the container:
apt-get update && apt-get install -y cron rsyslog openssh-client
rsyslogd; cron    # a bare container doesn't start these by itself
```

Ignore `rsyslogd`'s complaint about the kernel log; containers can't read it.

### Take a baseline and keep its hashes elsewhere

Copy this script into the container as `/root/snapshot.sh`. It records just what these three tests could change.

```bash
#!/bin/bash
# snapshot.sh: save what this machine looks like right now, then hash it.
# Usage (as root): bash snapshot.sh <folder>
out=${1:?give a folder name}
mkdir -p "$out"
cut -d: -f1,3,7 /etc/passwd | sort        > "$out/accounts.txt"   # name, user ID, shell
getent group sudo                         > "$out/admins.txt"     # who may act as root
ls /etc/cron.d /var/spool/cron/crontabs   > "$out/cron-files.txt" 2>&1
cat /etc/cron.d/* /var/spool/cron/crontabs/* 2>/dev/null > "$out/cron-lines.txt"
for f in /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; do
  [ -f "$f" ] && sha256sum "$f"                                     # keys that let someone sign in
done                                      > "$out/ssh-keys.txt"
(cd "$out" && sha256sum *.txt > SHA256SUMS)
echo "saved $(ls "$out" | wc -l) files to $out"
```

```bash
cd /root && bash snapshot.sh baseline
# saved 6 files to baseline
```

Then, on your own computer, copy the hash list out of the container, for the reason in [Step 2 of the baselines lesson](../02-knowing-what-you-have/02-baselines-and-logging.md#step-2-hash-it-and-keep-a-copy): `docker cp drill:/root/baseline/SHA256SUMS ./kept-SHA256SUMS`.

### Making the changes

Whoever plays Kuukua runs these, notes each time in the sealed note, and says nothing:

```bash
useradd -m -s /bin/bash backup2
echo "*/5 * * * * root cp /etc/hostname /var/tmp/.hn" > /etc/cron.d/pkg-refresh
ssh-keygen -q -t ed25519 -N "" -C drill -f /root/drillkey
mkdir -p /root/.ssh && cat /root/drillkey.pub >> /root/.ssh/authorized_keys
```

`pkg-refresh` looks routine, and the dot in `.hn` hides it from a plain `ls`. An attacker would bring their own key.

### The finder's turn

The finder notes the start time and, on their own computer, copies the kept hash list back in:

```bash
docker cp ./kept-SHA256SUMS drill:/root/
```

Then, inside the container, they check the baseline can be trusted:

```bash
cd /root
cmp baseline/SHA256SUMS kept-SHA256SUMS && echo "baseline hashes match the copy kept elsewhere"
(cd baseline && sha256sum -c --quiet SHA256SUMS) && echo "baseline files unchanged"
# baseline hashes match the copy kept elsewhere
# baseline files unchanged
```

Following the playbook, the logs come first. On a full install `journalctl` shows these too; in this container rsyslog writes plain files:

```bash
grep -h useradd /var/log/auth.log
grep -h "CMD" /var/log/syslog
# 2026-12-30T14:04:45.304025+00:00 reception-test useradd[2681]: new group: name=backup2, GID=1001
# 2026-12-30T14:04:45.304055+00:00 reception-test useradd[2681]: new user: name=backup2, UID=1001, GID=1001, home=/home/backup2, shell=/bin/bash, from=none
# 2026-12-30T14:05:01.811006+00:00 reception-test CRON[2737]: (root) CMD (cp /etc/hostname /var/tmp/.hn)
```

The logs caught the user and the job, with times, but say nothing about the key. Then a fresh snapshot, compared with the baseline (`>` marks a new line):

```bash
bash snapshot.sh now
diff -x SHA256SUMS baseline now
# saved 6 files to now
# diff -x SHA256SUMS baseline/accounts.txt now/accounts.txt
# 1a2
# > backup2:1001:/bin/bash
# diff -x SHA256SUMS baseline/cron-files.txt now/cron-files.txt
# 2a3
# > pkg-refresh
# diff -x SHA256SUMS baseline/cron-lines.txt now/cron-lines.txt
# 2a3
# > */5 * * * * root cp /etc/hostname /var/tmp/.hn
# diff -x SHA256SUMS baseline/ssh-keys.txt now/ssh-keys.txt
# 0a1
# > 79b44dbeb4e1b0886de938f38c5d806c60673f1cbf5f6dad67c8bb50d244d604  /root/.ssh/authorized_keys
```

### Undo it, and prove it

```bash
userdel -r backup2
rm /etc/cron.d/pkg-refresh /var/tmp/.hn
rm -r /root/.ssh /root/drillkey /root/drillkey.pub
bash snapshot.sh after
diff -x SHA256SUMS baseline after && echo "no differences from the baseline"
# userdel: backup2 mail spool (/var/mail/backup2) not found
# saved 6 files to after
# no differences from the baseline
```

Root had no `.ssh` folder before, so removing it is safe here; elsewhere, remove only the added line. `docker rm -f drill` then deletes the container.

## Timing it

**Time to detect** runs from a change to the moment the finder spots it. **Time to recover** runs from the change to the clean comparison. Kodwo's Saturday, against Kuukua's sealed note:

| Change | Made | Found | Time to detect | Found in |
|---|---|---|---|---|
| `backup2` user | 09:12 | 09:27 | 15 min | auth log |
| cron job | 09:14 | 09:29 | 15 min | system log |
| key in root's `authorized_keys` | 09:15 | 09:52 | 37 min | baseline compare |

The clean comparison came at 10:08, so the slowest recovery took 56 minutes. Kodwo began with the logs at 09:25, as the playbook said, and only reached the baseline compare, which shows all three, at 09:52.

## The short review

After the debrief straight after the test (see [Running a drill](02-tabletop-and-functional-drills.md)), one page will do. Kodwo's said:

> Found all three. The key took longest because the logs never mention it. Playbook steps are the wrong way round: compare with the baseline first, then use the logs to find out when. The snapshot misses shell start-up files like `.bashrc` and systemd timers; adding both, and Kuukua tests one next time, on a day I don't know.

Kodwo rewrote the playbook that afternoon, and keeps a list of the ATT&CK techniques tested so far.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital. After building baselines and playbooks, one team member was to make small, authorised changes to the team's own virtual machines, mapped to ATT&CK, without saying what or when, while the others used their playbook to find and undo them. The brief asked for times to detect and contain, hashed evidence, proof of a return to baseline and a one-page review per test, under set rules of engagement, with each test signed off in a test log beforehand.

## Revision

**Key points**

- A test checks the plan against outcomes decided beforehand, on the real system or, when you aren't confident, a copy (SP 800-84).
- The person making the changes keeps the what and when secret, in a sealed note, and stops when asked.
- Rules of engagement say who agreed, the scope, the expected results, how to stop early and when it ends.
- Map each test to an ATT&CK technique, so you know what evidence should catch it.
- Time each change and turn the review into the next playbook version. Logs alone missed the key.

**Definitions**

- **Rules of engagement**: the signed agreement on what a test may touch and do, and how it stops.
- **Time to detect**: from the change to the moment someone spots it.
- **Time to recover**: from the change to proof the machine matches its baseline again.

**Practice questions**

1. A locksmith and key-cutting shop in Mankessim keeps its job records on one Linux server. The owner's IT helper wants to run this lesson's tests on the live server on a Friday, because "a copy isn't real". Should he?

    ??? note "Answer"
        For: SP 800-84 prefers the real system, and a copy can miss what makes it different. Against: tests disrupt work, this is a first test, and Friday is busy. A fair answer: a copy first, then the live server at a quiet time, signed off and with a stop word.

2. At the same shop, the person making the changes adds a line to root's `.bashrc` that copies `/etc/hostname` somewhere each time root opens a shell. Which ATT&CK technique is this, and would this lesson's snapshot catch it?

    ??? note "Answer"
        T1546.004, Event Triggered Execution: Unix Shell Configuration Modification. The snapshot wouldn't catch it (no new account, cron file or key), and editing a file leaves no line in the default logs. That gap is the useful result: hash the shell start-up files in the baseline, as Kodwo planned.

3. A finder in Mankessim found all three changes in four minutes, because the user was named `drilltest` and the cron file `test-job`. The owner calls it a pass. Do you agree?

    ??? note "Answer"
        Partly. The compare works and clean-up was proved. But the names gave it away; an intruder picks names that blend in, so the time is too good to trust. The sealed note keeps clean-up safe with ordinary names, so use them next time.

## Further reading

- NIST, [SP 800-84: Guide to Test, Training, and Exercise Programs for IT Plans and Capabilities](https://csrc.nist.gov/pubs/sp/800/84/final) (September 2006), section 6 on tests
- MITRE ATT&CK: [T1136.001 Local Account](https://attack.mitre.org/techniques/T1136/001/), [T1053.003 Cron](https://attack.mitre.org/techniques/T1053/003/), [T1098.004 SSH Authorized Keys](https://attack.mitre.org/techniques/T1098/004/) and [T1546.004 Unix Shell Configuration Modification](https://attack.mitre.org/techniques/T1546/004/), each with detection notes
