---
title: "Quality plans and standards (ISO 25010, IEEE): a short map"
course: software-engineering-essentials
topic: testing-data-and-ethics
order: 2
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - School/Software Engineering Essentials course outline (objective 7, quality plans aligned with industry standards such as ISO and IEEE; week 10 reading Colakoglu, Yazici and Mishra 2021)
  - School/Software Engineering Essentials/Ashesi_Quality_Attributes_PBL_Slide_Deck.pptx (slide 10 references, ISO/IEC 25010:2023 and NASA Software Engineering Handbook; checking only)
  - School/Software Engineering Essentials/Final Project/SEE Fall 2026 Final Project Description.pdf (Software Quality Engineering Evidence; checking only)
  - School/lessons/se-outline.md (row 07-02, not taught) and se-taught.md (B, quality plans not taught)
  - https://committee.iso.org/standard/78176.html (ISO/IEC 25010:2023, published 2023-11, nine characteristics, replaces the withdrawn 2011 edition, applies to ICT and software products)
  - https://iso25000.com/index.php/en/iso-25000-standards/iso-25010 (names and definitions of the nine 2023 characteristics; not an ISO site)
  - https://quality.arc42.org/articles/iso-25010-update-2023 (safety added; usability renamed interaction capability; portability renamed flexibility)
  - https://en.wikipedia.org/wiki/ISO/IEC_25010 (eight characteristics in the 2011 edition, which replaced ISO/IEC 9126)
  - https://standards.ieee.org/ieee/730/972/ (IEEE 730-2002, format and content of software quality assurance plans), https://standards.ieee.org/ieee/730/5284/ (730-2014, processes) and https://standards.ieee.org/ieee/730/10854/ (730-2026, active, published 2026-08-21)
  - https://standards.ieee.org/ieee/829/3787/ (IEEE 829-2008 replaced by ISO/IEC/IEEE 29119-1, -2, -3 of 2013 and 29119-4 of 2015)
  - https://en.wikipedia.org/wiki/ISO/IEC_29119 (five parts; criticism after 2014)
  - https://en.wikipedia.org/wiki/Test_plan (IEEE 829 test plan sections)
  - https://swehb.nasa.gov/spaces/7150/pages/16449896/SWE-106+-+Software+Assurance+Plan (what a software assurance plan covers; IEEE 730-2002)
  - "Colakoglu, Yazici and Mishra, 'Software Product Quality Metrics: A Systematic Mapping Study', IEEE Access vol. 9, 2021, doi.org/10.1109/ACCESS.2021.3054730 (open access; abstract only read)"
---

# Quality plans and standards (ISO 25010, IEEE): a short map

## What it is

Gyasiwaa Nketiah and a friend are building an app for a plantain farmers' group in Agogo. Each Monday it texts members the week's buying price and records who sold how many bunches. Before 200 farmers rely on it, the group's chairman wants to know how she'll be sure it's good enough, and who checks. That's what a quality plan writes down. Standards are lists that experts have agreed on, of what such plans and checks can include, and a small team can borrow from them.

### What a quality plan contains

A **software quality plan** (often called a software quality assurance plan) says how a team will make sure the software meets its needs, and how they'll show it. NASA's software engineering handbook, cited on our quality attributes deck, lists what its assurance plans cover. In short:

- who is responsible for quality
- how critical the software is (a wrong price text costs money; a wrong dose could cost a life), which decides how much checking it gets
- the processes the team will follow: reviews, audits (an outsider checking the process was followed), problem reporting and managing risks
- the measures they'll keep, such as issues opened against issues closed
- what gets reviewed, what records are kept, the tools, people and training needed, and a schedule

The test plan sits inside it or next to it ([Testing](01-testing-and-quality-assurance.md#writing-a-test-plan) shows a small one).

For Gyasiwaa, a page might be enough. Her friend reviews every change before it goes live. Each Monday's price text goes to her own phone first. A farmer who gets a wrong price calls one number, and the fix and the reason are written in a shared log.

### ISO/IEC 25010: a list of what "quality" can mean

[Quality attributes](../06-software-quality/01-quality-attributes-and-scenarios.md) used six attributes. ISO/IEC 25010 is the international standard that names a longer, agreed set. Its 2023 edition describes nine characteristics, each split into smaller subcharacteristics. ISO's page gives only a summary (the full text is paid for), so the names below come from the free ISO 25000 portal, which isn't run by ISO:

| Characteristic | In plain words |
|---|---|
| Functional suitability | Does it do the jobs it's meant to, correctly and completely? |
| Performance efficiency | Is it quick enough, without wasting memory and storage? |
| Compatibility | Can it share a phone or server with other software, and swap information with other systems? |
| Interaction capability | Can the people it's for learn it and use it, including people with different abilities and languages? |
| Reliability | Does it work without faults, stay available, survive faults and recover afterwards? |
| Security | Does it keep data from the wrong people, resist attack, and record who did what? |
| Maintainability | How easy is it to understand, test and change? |
| Flexibility | Can it move to other environments, and scale up or down? |
| Safety | Does it avoid putting life, health, property or the environment in danger? |

Some of our course's attributes sit one level down: availability comes under reliability, and modifiability under maintainability. The 2011 edition had eight characteristics, with no safety, and called interaction capability "usability" and flexibility "portability".

As a checklist for requirements, it works well. Gyasiwaa can probably skip safety, but interaction capability matters if some farmers have phones that only get texts, and compatibility matters because the price texts go out through an SMS company's system.

### The IEEE standards you'll meet

IEEE (a professional body for engineers) publishes quality and testing standards, some jointly with ISO:

- IEEE 730 is IEEE's software quality assurance standard. Its 2002 edition set out what goes in a quality assurance plan; the 2014 and 2026 editions describe the quality assurance processes instead. NASA's standard, quoted in its handbook, still asks the plans of the companies building its software to follow the 2002 edition.
- IEEE 829, the old test documentation standard, listed a test plan's sections, from "features not to be tested" to "suspension criteria and resumption requirements" (when to pause testing, say if the build won't start, and when to carry on). Its 2008 edition has been replaced by the ISO/IEC/IEEE 29119 series.
- ISO/IEC/IEEE 29119 has five parts: concepts and definitions, test processes, test documentation (part 3, with templates for test plans and reports), test techniques, and keyword-driven testing. Parts 1 to 3 came out in 2013 and part 4 in 2015. In 2014, the year after the first parts came out, some testers and testing groups called for it to be withdrawn. One of their complaints was that it put too much weight on documents.

### Measuring quality: Colakoglu et al. 2021

The course reading here was Colakoglu, Yazici and Mishra, "Software Product Quality Metrics: A Systematic Mapping Study" (IEEE Access, 2021). A mapping study sorts the published research on a topic. Its abstract says it covered 70 articles and conference papers from 2009 to 2019, looking at trends, measurement tools, open problems and how well the papers fit international quality models. The paper is free to read; this page uses only its abstract.

## In the course

This wasn't taught. The course outline's seventh objective asks students to develop, carry out and evaluate quality plans in line with industry standards such as ISO and IEEE, and the outline set the Colakoglu et al. paper as reading in a software quality week. The only other mention was the references slide of the quality attributes deck, which cites ISO/IEC 25010:2023. No lecture covered them, and as far as the course notes show, no quiz did either.

The final project came closest, asking each company for a test plan covering unit, integration, system and acceptance testing, which [Testing](01-testing-and-quality-assurance.md) covers. It didn't ask for a quality plan to a standard.

## Further reading

- [ISO/IEC 25010 on the ISO 25000 portal](https://iso25000.com/index.php/en/iso-25000-standards/iso-25010), all nine characteristics and their subcharacteristics.
- [The 2023 update to ISO 25010](https://quality.arc42.org/articles/iso-25010-update-2023) from arc42, on what changed from 2011.
- [Software assurance plan (SWE-106)](https://swehb.nasa.gov/spaces/7150/pages/16449896/SWE-106+-+Software+Assurance+Plan), NASA's full list of what a plan covers.
- [Colakoglu, Yazici and Mishra (2021)](https://doi.org/10.1109/ACCESS.2021.3054730), the open-access course reading.
