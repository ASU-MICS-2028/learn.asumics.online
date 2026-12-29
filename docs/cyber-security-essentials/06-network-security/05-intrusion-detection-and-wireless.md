---
title: "Intrusion detection, honeypots and wireless security: a short map"
course: cyber-security-essentials
topic: network-security
order: 5
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 14.md (07:54 to 08:46 three major concepts, firewalls, intrusion detection and prevention, VPNs, "mostly at conceptual level"; 23:16 a wireless security video starts, transcript back on firewalls by 23:46; 52:40 to 53:08 intrusion prevention only as part of UTM and NGFW; 53:26 IDPS "our next topic")
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 12.md (19:11 to 19:23 wireless is more exposed, traffic can be captured)
  - School/Cyber Security Essentials/lectures, L14 Practical Network Security deck (slides 30 to 53, intrusion, IDPS, kill chain slide 34, network and host based, detection methods, active and passive response, honeypots, honeynets and padded cells, scanners and sniffers); L11 Public Key Infrastructure deck slides 25 to 26 and L12 Public Key Infrastructure deck slides 26 to 27 (WEP, WPA2, WPA3, Bluetooth). Used to see what was planned, wording not reused
  - School/Cyber Security Essentials syllabus (week 12, Lab 7 security monitoring and incident analysis); ~/Projects/School/lessons/cyber-taught.md line 31 (Labs 4, 5 and 7 did not run); ProSit 3 Trigger 2 brief (firewall-log problem, owned by sibling 06-04, one clause only) and Trigger 3 brief (gateway and app logs lined up with a rejected login), described by problem only, no times
  - NIST SP 800-94 (February 2007; Rev. 1 draft of 2012 retired), section 2.2 (IDS vs IPS, IPS response groups, false positives and negatives, tuning), 2.3.1 to 2.3.3 (signature, anomaly, stateful protocol analysis), the four IDPS classes, 8.3.4 (honeypots, no authorised users, all activity suspicious, supplement not replacement, need qualified handlers and analysts, legality not clearly established), NBA examines traffic flows for unusual patterns, wireless IDPS finding rogue APs
  - Hutchins, Cloppert and Amin, Lockheed Martin white paper on intrusion kill chains (courses of action matrix, detect, deny, disrupt, degrade, deceive, destroy)
  - attack.mitre.org T1557 (Detection Strategy section, ATT&CK content v20.2) and T1557.004 Evil Twin (mitigations M1031, M1017)
  - Wi-Fi Alliance security page (WPA3-Personal stronger protection against password guessing; PMF protects management action frames against eavesdropping and forging; WPA3 networks must require PMF) and 25 June 2018 WPA3 launch release (SAE; WPA2 devices interoperate through a transitional mode)
  - Vanhoef and Ronen, Dragonblood, Analyzing the Dragonfly Handshake of WPA3 and EAP-pwd, IEEE S&P 2020, papers.mathyvanhoef.com/dragonblood.pdf (Dragonfly prevents offline dictionary attacks; transition mode uses the same password for WPA2 and WPA3, section 4.1.1 downgrade to a WPA2 dictionary attack)
  - RFC 7664, Dragonfly Key Exchange (resistant to offline dictionary attack)
---

# Intrusion detection, honeypots and wireless security: a short map

## What it is

A firewall decides what may pass. It doesn't tell you when something it let through starts behaving badly. Spotting that is the job of intrusion detection. Wireless sits on this page too, because the air is one more way in.

### IDS and IPS

An intrusion detection system (IDS) watches traffic or activity and raises an alert when something looks like an attack. An intrusion prevention system (IPS) does the same and can also try to stop it. NIST's guide, SP 800-94, calls the pair IDPS and sorts the ways of stopping into three groups: stop the attack itself, change the security setup around it (say, tell a firewall to block the attacker), or change the attack's content so it does no harm.

### Signature and anomaly detection

Signature detection compares what it sees with patterns of known attacks, such as a string a known exploit (a ready-made piece of attack code) always sends. It is precise for known attacks and mostly misses new or slightly changed ones.

Anomaly detection first learns what normal looks like, then flags big departures from it. Say a shop's till computer normally talks only to the payment provider, and one night it opens connections to 300 addresses. The catch: an attacker who starts slowly can get learned as normal. NIST lists a third method, stateful protocol analysis, which checks that a conversation follows its protocol's rules.

### Network and host based

A network-based IDS reads the traffic flowing past one point, such as the link between an office and the internet, or one segment (a section of the network, like the accounts team's machines). A host-based IDS runs on one computer and watches its logs, programs and important files. One network sensor covers many machines but can't read inside encrypted traffic. A host sensor covers only its own machine, but sees what programs actually do with the data. SP 800-94 adds two more kinds: wireless sensors, and network behaviour analysis, which watches traffic flows for unusual patterns.

### False positives

A false positive is an alert on harmless activity. A false negative is a real attack with no alert. SP 800-94 says you can't get rid of all of either, and pushing one down usually pushes the other up. Adjusting rules for a better balance is called tuning.

### Honeypots

A honeypot is a decoy machine with no real users and no business purpose, so anything that touches it is suspicious by definition. Several decoys set up to look like a small network are called a honeynet. Keep them well apart from real systems, or an attacker can use one as a foothold (a first machine to work from). NIST adds two cautions: honeypots need skilled incident handlers and analysts to run them, and their legality hasn't been clearly settled.

### Kill chain and ATT&CK as detection maps

[Who attacks and why](../02-threats-and-attacks/01-who-attacks-and-why.md) teaches both. Lockheed Martin's kill chain paper lines each attack step up against defender actions, detection first, and argues for catching attackers early. ATT&CK technique pages have a "Detection Strategy" section, so a team can check which techniques its sensors would notice.

### Wireless

An access point is the box that puts a Wi-Fi network on the air. A rogue access point is one plugged into your network without permission, say a cheap router someone brings from home. An evil twin is a fake one that copies a real network's name, so devices join it and send their traffic through the attacker. Wireless IDS sensors can spot both. Users help by treating certificate warnings as a stop sign ([Certificates, PKI and TLS](../05-cryptography/05-certificates-pki-and-tls.md) explains why).

The password scheme matters too. With WPA2-Personal, someone who records a device joining can try passphrase guesses offline, as fast as their computer allows. The Wi-Fi Alliance launched WPA3 in 2018 with "stronger protections for users against password guessing". WPA3-Personal sets up the key with SAE (Simultaneous Authentication of Equals) instead of straight from the passphrase, so by design a recorded join gives an attacker nothing to guess against offline. WPA3 networks must also use protected management frames, which guard against forged control messages, such as "disconnect". Older WPA2 devices can still join through a transition mode, but they share the same password, so one recorded WPA2 join puts the whole network's password back within reach. The very first scheme, WEP, is broken, and WPA and then WPA2 replaced it.

## In the course

This was named, not taught. In Lecture 14 the lecturer listed intrusion detection and prevention with firewalls and VPNs as the topic's three main ideas, to be covered "mostly at conceptual level" (07:54 to 08:46). The session then taught firewalls and VPNs ([Firewalls, segmentation and VPNs](04-firewalls-segmentation-and-vpns.md)), and intrusion prevention came back only as a feature of all-in-one firewall boxes (52:40 to 53:08), with IDPS called "our next topic" at 53:26.

The deck's slides 30 to 53 covered IDPS types, detection methods, responses, the kill chain and honeypots. They were never presented. Its scanner slides overlap with [How networks look to an attacker](01-networks-and-reconnaissance.md).

Wireless had two slides in each of the two PKI decks (WEP, WPA2, WPA3 and Bluetooth), also not presented. Lecture 12 said in passing that wireless is more exposed and its traffic easy to capture (19:11 to 19:23). A wireless security video started in Lecture 14 at 23:16; by 23:46 the transcript is back on firewalls.

The syllabus planned Lab 7 on security monitoring (logs, alerts and packet captures) for week 12. It never ran. The nearest the course came was ProSit 3: its second trigger turned on a firewall log ([Firewalls, segmentation and VPNs](04-firewalls-segmentation-and-vpns.md) covers it), and its third had groups line up gateway and application logs that showed a connection and a rejected login at the same moment, without saying who made it.

## Further reading

- [NIST SP 800-94, Guide to Intrusion Detection and Prevention Systems](https://csrc.nist.gov/pubs/sp/800/94/final), free. Section 2 covers detection methods and false positives. It dates from 2007 (a 2012 revision was never finished), so the products are old but the ideas hold.
- [MITRE ATT&CK: Evil Twin](https://attack.mitre.org/techniques/T1557/004/), how the attack works, with mitigations and a Detection Strategy section.
- [Wi-Fi Alliance: Wi-Fi security](https://www.wi-fi.org/discover-wi-fi/security), on WPA3 and protected management frames.
