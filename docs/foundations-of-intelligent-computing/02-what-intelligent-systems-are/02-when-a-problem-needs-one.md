---
title: "When a problem needs an intelligent system, and when it doesn't"
course: foundations-of-intelligent-computing
topic: what-intelligent-systems-are
order: 2
video: {type: presenter, youtube: null}
sources:
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Details about the PROSIT for the Foundations Seminar.md (Hulten 2018 ch. 2, Knowing when to use intelligent systems, book pp. 15 to 23; the update-count test, the four kinds of problem, the four conditions, the three costs, the summary's advice to break a problem into pieces; summarised in my own words, nothing quoted; his examples (bank balance, web pages, faces, stocks, spam, shopping list, surgical robots, operating system, weather) not used; brief p1 Q2 checked for the question only, wording not used)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/PROSIT Capacity Building Group Recording (Transcribed).md (L163 to L197, the group's first pass at ProSit question 2 as hypotheses; described in general terms only, no classmates' examples, opinions or words)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Group Work for Foundations Seminar.md (Research Findings p2 to p3, our group's research, the four kinds from Hulten and the viability idea; light-bulb question not used, C1)"
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Post Seminar Feedback Forms.md (reflection form p1, outcome 2 only, identify the kinds of problems for which intelligent systems may be useful)"
  - "~/Projects/School/lessons/foundations-outline.md row 02 02, rulings 9 and 10; foundations-taught.md B row on problem kinds, C1, C2"
  - "Zinkevich, M., Rules of Machine Learning, best practices for ML engineering, Google for Developers, developers.google.com/machine-learning/guides/rules-of-ml (read 29 Dec 2026; Rule 1 launch without ML, ML needs data, a heuristic gets you 50% of the way, skip ML until you have data; Rule 2 design and implement metrics first; Rule 3 choose ML over a complex heuristic, a learned model is easier to update; Rule 4 first model simple; overview line about doing ML like the great engineer you are; page last updated 25 Aug 2025)"
  - "Google PAIR, People + AI Guidebook, chapter User needs and defining success, pair.withgoogle.com/chapter/user-needs (read 29 Dec 2026; lists of when AI is probably better and probably not better; their examples not used; CC BY-NC-SA 4.0)"
  - "Sankore car-rental firm, Frimpomaa Asubonteng, Mr Gyamera, every figure in the story and the Acherensua and astroturf questions are invented"
---

# When a problem needs an intelligent system, and when it doesn't

## What you'll learn

How to tell whether a problem is the kind an intelligent system is good at, what else has to be true before one is worth building, and why the first version often should run on simple rules.

## Before you start

[What an intelligent system is: more than a model](01-what-an-intelligent-system-is.md) explains that an intelligent system is the whole loop around a model, not the model alone. This lesson asks when that loop is worth the trouble. If machine learning is new to you, [What machine learning is](../../machine-learning-essentials/01-foundations/01-what-is-machine-learning.md) covers the basics.

## Fourteen cars and a sales pitch

Frimpomaa Asubonteng rents out cars in Sankore. She has fourteen: nine saloons, four pickups and one fifteen-seater bus. She takes about 60 bookings a month. The whole business runs on a big exercise book, a WhatsApp number and Mr Gyamera, who manages the office and checks every car out and back in.

In October a software seller from Kumasi offered her an "AI-powered fleet platform" for GH₵ 2,500 a month, in four parts:

- AI pricing that sets each day's rate from demand.
- An AI chatbot that answers customers on WhatsApp.
- AI damage checks: photograph a returned car and the system spots new scratches.
- AI breakdown prediction: it tells you which car is about to fail.

She took a one-month free trial of the pricing part, which had been trained on bookings from rental firms in bigger cities. It suggested cutting her rates for the week before Christmas, when every car she owns is booked weeks ahead. Mr Gyamera ignored it and kept the usual December price.

Does any job in her business need an intelligent system? And if not today, how would she know when?

## The easy way first

The second chapter of Geoff Hulten's book Building Intelligent Systems (2018), one of the seminar's set readings, gives a quick test: if you expect to fix the logic only a handful of times before it is right, write rules, and save an intelligent system for logic you will be changing thousands of times.

In Frimpomaa's office, stopping two people booking the same car on the same day is one rule: before writing a booking in, check that car's line for those dates. Mr Gyamera does it with a finger on the exercise book and never needs to change it.

## Four kinds of problem that keep changing

Hulten names four kinds of problem where that endless updating happens. Frimpomaa's jobs touch each of them (the examples are this lesson's own).

Damage checks are the hard one. An intrinsically hard problem is one nobody has fully solved yet. Many of these are things people do easily but can't write rules for. Mr Gyamera tells a new scratch from an old one on a dusty car in about ten minutes, with a checklist and the photos he took at checkout. He checks two or three returns a day.

Pricing could be two of the kinds. A big problem has too many cases to cover with rules in one go: 4,000 cars across every region would be; fourteen cars in one town aren't. It would be time-changing if the right price kept moving in ways nobody could see coming. Her demand moves, but mostly on dates she knows: December, Easter, weekends. Hulten says slow or predictable change may not need an intelligent system; sudden, frequent change may.

A national booking site would be open-ended. Its work never reaches a finished state, because new owners join every week. Frimpomaa's own fleet changes about once a year.

## Four things that also have to be true

A hard problem isn't enough. Hulten adds four conditions for an intelligent system to work.

The first is whether a system that is sometimes wrong is still useful. Every intelligent system makes mistakes, so what it gets right must be worth much more than what its mistakes cost. A pricing tool that undercharges in Christmas week, as the trial would have, can wipe out a month's gain in one week.

The second is whether using the system produces the data to improve it. Frimpomaa has about 720 bookings a year in an exercise book, and no record at all of the people who asked, heard the price and went elsewhere. That is exactly what a pricing model would need to learn from.

The third is whether the system's actions change the result you care about, and quickly enough to see. Her goal is more bookings at a good price from the same cars. Price affects that, but so do road closures and wedding season, and with only 60 bookings a month it would take a long time to tell whether the tool helped.

The fourth is whether it pays. Hulten counts the logic, the software around it and the orchestration (the ongoing work of running it); for Frimpomaa they arrive as one bill. Her cars bring in about GH₵ 40,000 a month. If smart pricing lifted that by 5%, she would gain GH₵ 2,000 and pay GH₵ 2,500 for the platform.

## Rules first, then measure, then learn

Martin Zinkevich's free Rules of Machine Learning guide from Google starts with three rules that fit her case.

Rule 1 says don't be afraid to launch without machine learning. Machine learning needs data, and a model trained on data from a different problem will usually do worse than simple rules. That was the trial: a model built on city bookings, used in Sankore. The guide says that if machine learning would give you a 100% improvement, a simple rule of thumb (a heuristic) gets you about half of it. For Frimpomaa, a heuristic looks like this: the normal rate on weekdays, 15% more at weekends, 25% more from mid-December to New Year, and a discount for bookings of a week or longer.

Rule 2 says decide what to measure, and start recording it, before you build anything clever. For her, that means a simple spreadsheet: every enquiry, the car and dates asked for, the price quoted, and whether the person booked. In two years that is the data a pricing model would need.

Rule 3 says that once a simple rule has grown into a tangle, switch to machine learning. Forty special cases that only Mr Gyamera understands, where every change risks breaking another, would be that tangle. If she also has the data and a clear goal by then, a learned model is easier to update.

## Sorting the four jobs

Put the two tests together:

| Job | Kind of problem | Conditions met? | What to do now |
|---|---|---|---|
| Daily pricing | Changes, but predictably; not big | Too little data; mistakes are costly; hard to measure | One page of price rules; record every enquiry |
| Customer questions on WhatsApp | Answers rarely change | No need to test: the answers don't change | A saved message with rates, documents and hours; Mr Gyamera answers the rest |
| Damage checks on return | Intrinsically hard | Volume too small to pay | Checklist and photos at checkout and return |
| Breakdown prediction | Hard, but with 14 cars, few failures | Almost no data: a few breakdowns a year | Service by mileage; the mechanic's notes in the book |

Google PAIR's People + AI Guidebook lists cases where AI is probably not the better choice. Two fit here: providing static or limited information (her rates and hours) and minimising costly errors (a wrong Christmas price).

## Using one is different from building one

Frimpomaa already uses an intelligent system: the next-word suggestions on her phone keyboard come from a model trained on a huge amount of text and kept up to date by someone else's team. She didn't build it and doesn't need to. For a small business, using someone else's system is often the right answer, so "does this problem need an intelligent system?" and "should we build one?" are separate questions.

## When her answer would change

Hulten's summary advises breaking a problem into pieces and looking for one with a clear goal, quick feedback and a lever the system can pull. Her answer today is no, but that can shift.

If she grows to 120 cars across three towns, pricing starts to become big. If her enquiry spreadsheet holds two years of records and her price rules have grown past what anyone can follow, Rule 3 applies. At that point she could run a fair test: half the weeks on her rules, half on a model, and compare income.

## In the course

This was the second of seven questions in the ProSit (Ashesi's name for a problem-based learning exercise; see [How problem-based learning works](../01-learning-through-problems/01-problem-based-learning.md)). In it, a team of consultants briefs two ministers, in 15 minutes, on what Ghana needs to build its own intelligent systems.

At the launch meeting, our group drafted first answers to this question as hypotheses. Our research afterwards, with Hulten's second chapter as the set reading, framed the answer around his four kinds of problem and the idea that a system is worth having when what it gets right clearly outweighs the cost of its mistakes. Spotting the kinds of problem where intelligent systems may help was one of the seminar's four stated learning outcomes. The groups presented their answers at the end of the week.

Google's Rules of Machine Learning and the People + AI Guidebook weren't set in the seminar; they are public sources added here. The Sankore firm is invented.

## Revision

**Key points**

- Solve a problem the easy way if you can. Hulten's test: if you expect to change the logic only a few times before it is right, write rules.
- Intelligent systems suit four kinds of problem: big, open-ended, changing over time in ways you can't predict, or intrinsically hard.
- Four more things must hold: a system that is sometimes wrong is still worth using; using it produces data to improve it; its actions change the outcome you care about, quickly and visibly; and it pays for itself.
- Rules of Machine Learning: launch without machine learning, start measuring before you build anything clever, and switch to a learned model when your rules become a tangle and you have the data.
- Needing an intelligent system is a different question from building one: a small organisation can often use someone else's.

**Definitions**

- **Heuristic**: a simple rule of thumb written by a person, such as "charge 15% more at weekends".
- **Open-ended problem**: one that never reaches a finished state, because new cases keep arriving.
- **Intrinsically hard problem**: one nobody has fully solved yet. Many of these are things people do easily but can't write rules for.
- **Viable**: Hulten's word for an intelligent system whose correct results are worth much more than the cost of its mistakes.

**Practice questions**

1. An ice-block maker in Acherensua has three years of daily sales figures in a spreadsheet. Sales rise in hot weeks and on market days, and fall when it rains. The owner wants an AI tool to predict tomorrow's demand so she doesn't freeze more than she sells. Make the case for and against.

    ??? note "Answer"
        For: demand changes with the weather, which isn't fully predictable, and three years of records is real data. Each day's sales show quickly whether the forecast was right. Against: a simple rule (last week's average, more on market days, less when rain is forecast) may get most of the benefit, and unsold blocks stay frozen for the next day, so overproducing costs only some electricity. Making too few costs more: running out on a hot market day loses sales she can't get back. Write that rule first, record how far off it is each day, and try a model only if its errors are large and costly.

2. An astroturf pitch rents out evening slots to local football teams. Some teams book and don't turn up. A software seller offers an "AI scheduler" to decide which team gets each slot. Does the pitch need one?

    ??? note "Answer"
        Against: a fixed rule (first booked, first served, with a deposit that a team loses if it doesn't turn up) is fair, easy to understand and already deals with most no-shows. For: if no-shows stay common, a record of who booked and who came might later support a prediction of which bookings are likely to fall through. So for now: write the rules down, take deposits, and record every no-show.

3. A delivery firm's pricing has grown from five rules into a spreadsheet with 60 special cases. Only one staff member understands it, and last month a change to one rule broke two others. It has four years of records of prices and whether customers accepted them. Should it switch to a learned model?

    ??? note "Answer"
        This is close to Rule 3's case: a tangle of rules no one can safely change, plus data and a clear goal. Against: someone has to build and maintain it, and customers may dislike prices they can't predict. A middle path: set the goal (accepted deliveries at a fair margin), train a simple first model, test it against the spreadsheet on part of the work, and keep a few fixed rules, such as a minimum price, on top.

## Further reading

- [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml), Martin Zinkevich's free guide from Google. The first part, on what to do before machine learning, fits this lesson.
- [User needs and defining success](https://pair.withgoogle.com/chapter/user-needs/), a chapter of Google PAIR's free People + AI Guidebook, with lists of when AI is probably the better choice and when it is not.
- Geoff Hulten, Building Intelligent Systems: A Guide to Machine Learning Engineering (Apress, 2018), chapter 2, "Knowing when to use intelligent systems". The book isn't free; look for it in a library.
