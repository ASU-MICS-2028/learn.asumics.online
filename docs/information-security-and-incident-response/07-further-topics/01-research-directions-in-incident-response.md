---
title: "Research directions in incident response: a short map"
course: information-security-and-incident-response
topic: further-topics
order: 1
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - Research-areas list for the research-focused ProSits (six areas, used only to choose which areas to cover; wording, order and its 2026 entries not used; one area F item left out)
  - infosec-outline.md ruling 15 (name the areas in our own words, link well-established open papers, no 2026 preprints)
  - Sommer and Paxson, Outside the Closed World, IEEE Symposium on Security and Privacy 2010, author PDF at icir.org (abstract; introduction lists high cost of errors, lack of training data, semantic gap, variability of input data, difficulty of sound evaluation; strength of ML is finding activity similar to something seen before). The ICSI copy refused connections
  - Alahmadi, Axon and Martinovic, 99% False Positives, USENIX Security 2022, USENIX page (survey of 20 SOC practitioners, qualitative study of 21; benign triggers; alarm burnout; five properties, reliable, explainable, analytical, contextual, transferable)
  - Li et al., Reading the Tea Leaves, USENIX Security 2019, USENIX page (metrics for feeds of IP addresses, domains and file hashes, applied to public and commercial feeds, coverage and accuracy measured, significant limitations). The PDF returned 403, not read
  - Reaves et al., Mo(bile) Money, Mo(bile) Problems, USENIX Security 2015, USENIX page (46 Android apps, automated analysis unreliable, about 15% examined by hand; certificate validation, home-made cryptography, information leakage; customers bear most of the liability in terms of service)
  - Siblings 04-03, 05-03, 06-01, 06-02 and Cyber 08-02 (linked, not repeated)
---

# Research directions in incident response: a short map

## What it is

The rest of this course is about doing incident response. This page points at questions nobody has fully answered yet. Most sections name one open problem, a well-known open paper to start from, and the lesson on this site that covers the practical side. All the papers linked here are free to read.

### Why analysts stop trusting alarms

A security operations centre (SOC) is the team that watches alerts all day. Alahmadi, Axon and Martinovic (USENIX Security 2022) found that most of what its analysts call false positives are alarms that fired correctly on activity that was normal for that organisation, and proposed that better alarms be reliable, explainable, analytical, contextual and transferable. How to build tools that know enough about the local network to tell those apart from attacks is still open. [Why detectors drown analysts](../05-detection/03-why-detectors-drown-analysts.md) covers the practical side.

### Why machine learning detectors look better on paper

Sommer and Paxson (IEEE Symposium on Security and Privacy, 2010) asked why machine learning (ML) works well for things like spam filters and product suggestions but is rarely used to find network attacks in real deployments. Their answer: mistakes are expensive, good training data is scarce, a score is hard to turn into "what should I do now", normal traffic varies wildly, and sound testing is hard. They argue ML is best at spotting things similar to what it has seen before, which fits badly with the hope of catching new attacks. How to test a detector so its numbers hold up on someone else's network is still open. [Why detectors drown analysts](../05-detection/03-why-detectors-drown-analysts.md) walks through the testing mistakes that make detectors look better than they are.

### What an AI assistant can be trusted with

A large language model (LLM) is the kind of AI behind chat assistants. Where an analyst must stay in the loop when one helps with an incident, and how to check what it says, are still open; [AI assistants in incident response](../06-devices-and-ai/02-ai-assistants-in-incident-response.md) covers the checking.

### How good threat intelligence feeds really are

A threat intelligence feed is a list of IP addresses, domains and file hashes that someone says are linked to attackers. Li and colleagues (USENIX Security 2019) measured a wide set of public and commercial feeds and found significant limits to using them for what they claim to do. How to tell whether a feed is worth paying for, or worth sharing into, is still open. [Sharing intelligence safely](../04-threat-intelligence/03-sharing-intelligence-safely.md) covers the practical side.

### Mobile money apps and fraud

Reaves and colleagues (USENIX Security 2015) studied mobile money apps for people without bank accounts. Automated scanning of 46 Android apps proved unreliable, so they examined about 15% of them by hand. They found broken checks on security certificates, home-made encryption and other information leaks, enough for an attacker to pose as a user or change transactions. The terms of service put most of the liability on customers. The study is from 2015, and its 46 apps may have changed since. [Mobile devices without MDM](../06-devices-and-ai/01-mobile-devices-without-mdm.md) covers checking phones and apps you're responsible for.

### Who decides what gets written down after an incident

The lessons-learned step in [Cyber 08-02](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md) assumes someone writes down what happened and shares it. Who decides how much gets written, and how a sector can share lessons without exposing the victim, are open questions.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

For the research-focused ProSits, groups had a reading list in six areas close to the ones above. They were asked to pick areas that matched their interests, and each group was to bring two or three papers to class, explain what each found and where it fell short, and propose a direction for security management and incident response. Many of the list's newer entries are 2026 papers that this page doesn't link until someone has checked them.

## Further reading

- [Sommer and Paxson, Outside the Closed World](https://www.icir.org/robin/papers/oakland10-ml.pdf) (2010, PDF on the author's site).
- [Alahmadi, Axon and Martinovic, 99% False Positives](https://www.usenix.org/conference/usenixsecurity22/presentation/alahmadi) (2022).
- [Li et al., Reading the Tea Leaves](https://www.usenix.org/conference/usenixsecurity19/presentation/li) (2019).
- [Reaves et al., Mo(bile) Money, Mo(bile) Problems](https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/reaves) (2015).
