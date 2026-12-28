---
title: "Multi-cloud, AI-run clouds and quantum: a short map"
course: cloud-computing
topic: further-topics
order: 1
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - School/Cloud Computing/Cloud Computing Course Description Fall 2026.pdf (Week 14 advanced topics; AI-driven cloud management in the course description and objective 7)
  - School/Cloud Computing/prosit 3/week14_lab_Students.docx (Lab 14 Part A, Option 2 multi-cloud resilience test, one of three options)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 9.md (162:36 to 172:11, student review of the RLDR multi-cloud recovery paper)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 13.md (12:23 to 13:37 harvest-now-decrypt-later; 45:59 Terraform works across providers)
  - School/Cloud Computing/Papers/RLDR_Reinforcement_Learning-Based_Fast_Data_Recovery_in_Cloud-of-Clouds_Storage_Systems.pdf (section I.A seven EC2 VMs; section VI up to 79 percent and four times on real-world traces; code at github.com/swallowfs/RLDR)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (decisions/54-not-built.md, Lab 14 switch from multi-cloud test to what-if replay on 24 Nov)
  - docs.aws.amazon.com/autoscaling/ec2/userguide/predictive-scaling-policy-overview.html (up to 14 days, forecast only mode)
  - docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Anomaly_Detection.html (machine learning, up to two weeks of data)
  - docs.aws.amazon.com/braket/latest/developerguide/braket-devices.html
  - ibm.com/quantum/pricing (Open Plan, up to 10 minutes a month)
  - nist.gov post-quantum standards news, 13 August 2024 (FIPS 203, 204, 205; start switching now)
---

# Multi-cloud, AI-run clouds and quantum: a short map

## What it is

Three ideas sit at the edge of this course. Each gets a short paragraph or two here, so you know what the words mean when you meet them.

[Multi-cloud](../01-cloud-foundations/02-service-and-deployment-models.md) means running one system on more than one public provider, say AWS and Google Cloud. People do it so one provider's outage doesn't take everything down, or because a law or a customer wants data kept somewhere only one provider reaches. The simplest form is a fallback: your app runs on one cloud, and a plain "we're having trouble" page waits on another, ready to switch to.

Most teams shouldn't start there. Every provider names things differently, bills differently and secures things differently, so two clouds means learning everything twice. You also lose the managed services that make one cloud easy, because a queue or database from one provider won't run on the other. Two zones inside one provider cover a failed data centre, and a second region covers a whole region going down (see [availability and disaster recovery](../02-scale-and-failure/02-availability-and-disaster-recovery.md)). Both are far less work than a second provider. Tools like Terraform help a bit because the same tool talks to many providers, but you still write separate code for each one.

Clouds that use AI to run themselves (you'll also see "AIOps") sounds grand, but today it mostly means two quiet jobs. The first is scaling ahead of time. Normal auto scaling waits for the CPU to climb, then adds servers, so it is always a little late. AWS's predictive scaling forecasts from up to 14 days of past load, spots daily or weekly patterns (a school portal that gets busy every weekday morning), and adds servers before the rush comes. When you first switch it on it only makes forecasts, so you can check them before letting it act. The second job is spotting odd behaviour. Instead of you guessing a fixed alarm line, CloudWatch anomaly detection uses machine learning on up to two weeks of a metric to learn what "normal" looks like for each hour and day, and raises the alarm when a reading falls outside that band. Neither replaces a person. Someone still sets the limits, reads the alarm and decides what to do.

Quantum computing as a cloud service lets you rent time on a quantum computer the way you rent a server. Amazon Braket gives access to machines from several makers (IonQ, Rigetti, IQM, QuEra and AQT are listed) plus simulators that run on ordinary computers. IBM's free Open Plan gives up to 10 minutes a month on its real quantum machines. Today these are tools for learning and research. They are small and make errors, and no business runs its web app on one.

The reason a cloud engineer should care now is security. A large enough quantum computer could break some of the encryption that protects data on the internet today. So an attacker can copy encrypted traffic now and keep it until that machine exists. This is **harvest now, decrypt later**, from the [encryption lesson](../06-cloud-security/03-encryption-and-secrets.md). Data that must stay secret for ten or twenty years (health records, say) could already be being copied for later. In August 2024 the US standards body NIST published its first three post-quantum standards (FIPS 203, 204 and 205): one for setting up shared keys and two for digital signatures. NIST says to start switching now, because the change takes time.

## In the course

All three came up only as asides. The course description lists AI-driven cloud management among the course's aims, and the Week 14 plan names multi-cloud and quantum as advanced topics. But by Week 14 the class was doing labs, not lectures, and none of the three got a session of its own.

- Lab 14 offered a multi-cloud resilience test as one of three options teams could pick: put a static fallback page for one project on a second provider, stop the main service, and time how long it takes a person to point traffic at the fallback. Group 3 first chose it for their smart-city system, then switched on 24 November to a what-if replay of recorded readings, because neither their AWS side nor their Google Cloud side was running yet ([cc-group-3-prosit-3](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)).
- In a paper review session, a classmate presented Shen, Wu, Wang, Zou, Cui and Ni, "RLDR: Reinforcement Learning-Based Fast Data Recovery in Cloud-of-Clouds Storage Systems", IEEE Transactions on Cloud Computing, vol. 13, no. 2, 2025, DOI 10.1109/TCC.2025.3546528 (the authors' [code is on GitHub](https://github.com/swallowfs/RLDR)). Data is split into encrypted, encoded pieces stored with different providers, and the method picks fast routes between them to rebuild a lost piece. The authors had first measured how uneven the links are between seven Amazon machines on different continents. On a seven-node test system fed with real-world traces, it cut recovery time by up to 79% and raised throughput up to four times compared with the best earlier methods. The paper calls its method reinforcement learning, which makes it one of the few places the course touched a cloud that tunes itself. The reviewer wasn't sure the label fitted (Lecture 9, 162:36 to 172:11).
- In the security and Terraform seminar, harvest-now-decrypt-later was the one mention of quantum (Lecture 13, 12:23), and in the same seminar Terraform's support for many providers came up (Lecture 13, 45:59).

## Further reading

- [Hybrid and multicloud architecture patterns](https://docs.cloud.google.com/architecture/hybrid-multicloud-patterns), Google Cloud's free guide to when multi-cloud makes sense and the common ways to set it up.
- [How predictive scaling works](https://docs.aws.amazon.com/autoscaling/ec2/userguide/predictive-scaling-policy-overview.html) and [CloudWatch anomaly detection](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Anomaly_Detection.html), AWS's own docs on the two features above.
- [NIST releases first 3 finalized post-quantum encryption standards](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards), a short plain news piece on why the new standards exist and what to do about them.
