---
title: "OS hardening, software supply chains and database security: a short map"
course: cyber-security-essentials
topic: software-and-web-security
order: 4
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - School/Cyber Security Essentials syllabus (Module 5 topics; week 9 OS security, permissions, privilege and hardening with Lab 4, SEED system-security exercise; week 10 database security, secure application design and software-supply-chain considerations with Lab 5)
  - ~/Projects/School/lessons/cyber-taught.md (section B, OS hardening and database, secure design and supply chain rows both NOT TAUGHT, Lab 4 (SEED) did not run; Labs 4, 5 and 7 never ran)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (35:48 to 36:05 software and web security module not taught; 67:41 no assignment, no lab on the topic; 68:13 to 68:31 see the slides and presentation notes)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 8.md (L8a 09:48 to 11:34 subject, object, access rights, Unix owner, group and others)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 3 part 1.md (18:11 to 19:15 reduce unnecessary services, patch management, limit user privileges)
  - School/Cyber Security Essentials/lectures, L01 Security Landscape slide 5 (supply chain attacks, SolarWinds named) and Software Security (Distilled) slide 17 (SolarWinds timeline). Checked only, wording and example not reused
  - Andres Freund, oss-security, 29 March 2024 (ssh logins slow and CPU-heavy, valgrind errors, Debian sid; build-to-host.m4 only in release tarballs; test files committed upstream; committer either directly involved or system compromised, latter less likely; 5.6.0 and 5.6.1)
  - NVD CVE-2024-3094 (published 29 March 2024; malicious code in upstream tarballs from 5.6.0) and CISA alert of 29 March 2024 (5.6.0 and 5.6.1; downgrade to e.g. 5.4.6 Stable)
  - CISA SBOM page ("a nested inventory, a list of ingredients that make up software components"); CIS Benchmarks page (consensus-based configuration recommendations, 25+ vendor product families); learn.cisecurity.org/benchmarks (free of charge in PDF for non-commercial use, registration form); slsa.dev (Supply-chain Levels for Software Artifacts, OpenSSF); NIST SP 800-218 SSDF v1.1, February 2022
  - OWASP Database Security Cheat Sheet (one account per application, no superuser, separate read-only account for reporting, harden with a baseline such as CIS Benchmarks, remove defaults, backups protected and ideally encrypted)
---

# OS hardening, software supply chains and database security: a short map

## What it is

The other lessons in this topic cover flaws in code you write. This page maps three risks around that code: the operating system it runs on, the code you borrow, and the database holding its records.

### OS hardening

Hardening means taking away everything on a machine that an attacker could use and you don't need. [Attack surface and defence in depth](../01-security-foundations/03-attack-surface-and-defence-in-depth.md) covers the core moves: patch, switch off unused services, and give each program only the rights it needs. [Access control models: DAC, MAC, RBAC and ABAC](../04-identity-and-access/04-access-control-models.md) covers the permission models behind that last one.

Two things to add. A fresh install often comes with default accounts and passwords, which attackers try first, so change or remove them. And you don't have to work out every setting alone. The CIS Benchmarks are configuration guides from the Center for Internet Security, agreed by security experts working together, for more than 25 families of products, from operating systems to databases.

### Software supply chains

A dependency is a package your code pulls in, and each one pulls in more. Your software supply chain is all of that, plus the tools that build and ship it. An attacker who gets into any link reaches everyone downstream.

Some defences:

- Keep a list of what you depend on. A software bill of materials (SBOM) is that list in a standard format. CISA calls it "a list of ingredients that make up software components". When a flaw is announced, the list shows at once whether you're affected.
- Pin versions and check them. A lock file records each package's exact version and hash (a fingerprint of the file), so a quiet swap gets noticed.
- Check downloads against the maker's hash or signature. [Malware](../02-threats-and-attacks/02-malware.md) shows how updates get tampered with and how a hash check catches a changed file, and [Hashes, MACs and digital signatures](../05-cryptography/04-hashes-macs-and-signatures.md) explains signatures.
- Watch for typosquatting: a fake package with a name one letter off a popular one, waiting for someone to mistype an install command.

The best-known recent case is the xz utils backdoor (CVE-2024-3094). xz is a small compression tool found in many Linux distributions. On 29 March 2024, Andres Freund, a developer, posted to a public security mailing list that logins over ssh (the remote login tool) on Debian's development version had become slow and heavy on the processor, with odd memory-checker errors. He traced it to malicious code in xz versions 5.6.0 and 5.6.1. Part of it hid in test files committed to the project's code. Another part, a build script that switched it on, was only in the release downloads, not in the public code repository. Freund thought the person who committed the code was most likely in on it rather than hacked. So the bad code came from someone the project trusted, and checking who published a release wouldn't have caught it. What exposed it was the slow logins, and then a release download that didn't match the public code. Few distributions had shipped those versions yet, and those that had mostly put them in pre-release builds. CISA told users to go back to an older version such as 5.4.6.

NIST SP 800-218, the Secure Software Development Framework (SSDF), lists practices for building software with fewer flaws, including protecting code from tampering. SLSA (Supply-chain Levels for Software Artifacts, said "salsa"), from the Open Source Security Foundation, is a checklist of controls against tampering with packages and their builds.

### Database security

The records are usually what an attacker wants. The first four points below come from the OWASP Database Security Cheat Sheet:

- Never connect as a superuser (an account that can do anything), such as `root` or `sa`. [SQL injection](02-sql-injection.md) shows why the application's account should reach only its own tables. A reporting tool gets a separate read-only account.
- Keep the database off the open network, reachable only from the servers that need it.
- Harden the database server like any other, removing default accounts and sample databases.
- Back it up regularly, protect the backups, and ideally encrypt them.
- Keep an audit log of who changed what. Store it where the application's own account can't edit it. Test a restore from backup now and then too.

Encryption at rest, which protects the stored files if someone copies the disk or a backup, is taught in Cloud Computing's [Encryption at rest and in transit, keys and secrets](../../cloud-computing/06-cloud-security/03-encryption-and-secrets.md).

## In the course

None of this was taught. The syllabus put OS security, permissions, privilege and hardening in week 9, with Lab 4, a hands-on system-security lab. Database security and supply chains were in week 10. Lab 4 never ran, and there was no session on databases or supply chains. The lecturer's remarks in Lecture 16 were about the software and web security module as a whole: he hadn't taught it (35:48 to 36:05), there was no assignment or lab (67:41), and we should use the slides and their notes (68:13 to 68:31).

A few pieces came up on the way. Lecture 3 listed switching off unneeded services, patching and limiting user rights as ways to shrink the attack surface (18:11 to 19:15). Lecture 8 introduced subjects, objects and rights, with Unix's owner, group and others (09:48 to 11:34). For supply chains, the opening Security Landscape deck named supply-chain attacks as a growing threat, and slide 17 of the Software Security (Distilled) self-study deck walked through the SolarWinds case, where attackers broke into a network-monitoring vendor and hid malware in its updates.

## Further reading

- [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks), hardening guides for operating systems, databases and cloud services, free as PDFs for non-commercial use after a short sign-up form.
- [NIST SP 800-218, Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final), free. The "Protect the Software" group covers guarding code from tampering and keeping a record of what goes into each release.
- [OWASP Database Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html), short and practical, with engine-specific steps.
