---
title: "The Double Diamond, user research and checking a design with users"
course: software-engineering-essentials
topic: user-experience-design
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 2.md (43:53 to 49:59; 97:16 to 101:42)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 4.md ([0:44 to 1:29])
  - School/Software Engineering Essentials/Quiz 1 rubric (Q2, Q4, Q5; checked for topics only, nothing reused)
  - School/lessons/se-outline.md (row 02-04) and se-taught.md (A1, B, C2)
  - github.com/ASU-MICS-2028/se-company-a-capstone docs/ux/evaluation/results.md (main)
  - github.com/ASU-MICS-2028/se-company-b-capstone docs/requirements/ux-and-requirements.md (NFR-03) and README.md (dev)
  - designcouncil.org.uk/resources/the-double-diamond/
  - nngroup.com articles on testing with five users (Nielsen 2000), thinking aloud (Nielsen 2012), not listening to users (Nielsen 2001) and the SUS (Laubheimer 2018)
  - Brooke (1996), the original SUS chapter, cited only
---

# The Double Diamond, user research and checking a design with users

## What you'll learn

How the Double Diamond makes you study the problem before you build. What interviews, surveys and watching people can and can't tell you. How to test a rough prototype with a handful of people, score it with the System Usability Scale, and act on what you find.

## Before you start

Read [what UX design is](01-what-ux-design-is.md) first: this lesson fills in the research and testing steps of its design loop. [Personas and scenarios](03-personas-and-scenarios.md) covers turning research into people your team can picture.

## A portal with nothing new on it

Here's an invented example. Parents at a junior high school in Akim Swedru find out their child owes fees, or is failing two subjects, only at the end of term, when it's too late to help. The head teacher asks a small software team to fix it.

The team decides in the first meeting that parents can't see the information, so they build a results portal: log in, see your child's marks and fees. Three weeks later the school sends the link to 180 parents. In the first month 52 log in, and most see no marks for the term and fees marked "paid" that weren't.

Mrs Afua Adomako sells cloth at the Swedru market. She shares a smartphone with her son, who takes it to his apprenticeship during the day, so she checks in the evening. One evening the portal showed no arrears. A week later her daughter was sent home for owing GH₵ 300.

The portal showed what the school's records said, and the records were weeks old. The team had guessed the problem was how parents get the information. Nobody had checked whether the information existed in time.

## The Double Diamond

The Double Diamond is a picture of the design process from the Design Council, a UK design charity. It has four phases in two diamonds, and each diamond opens out (you gather lots of facts or ideas) and then narrows (you choose).

```mermaid
flowchart LR
    A[A hunch] --> B[Discover: learn about the problem]
    B --> C[Define: one clear problem]
    C --> D[Develop: many answers]
    D --> E[Deliver: test, keep what works]
    E -. new learning .-> B
```

The first diamond is about the problem. The second is about the answer.

- Discover. You find out what the problem really is instead of guessing, by spending time with the people who have it.
- Define. You use what you found to describe the problem again, often in a new way.
- Develop. You come up with different answers, ideally with the people who will use them.
- Deliver. You test answers at a small scale, drop the ones that don't work and improve the ones that do.

Designers call the opening-out part "divergent" and the narrowing part "convergent", though the Design Council's page doesn't use those words. It also says what you learn later can send you back to the start, which is the dotted arrow.

### The school's problem, done again

In Discover, the team talks to parents at a parent-teacher (PTA) meeting and spends a morning with the bursar. Fee payments go into a receipt book and reach her spreadsheet about three weeks later. Teachers record marks only when they fill in the end-of-term report.

In Define, they conclude that the information is late at the source. A faster screen showing three-week-old figures would still be wrong.

In Develop, they sketch several answers: the bursar logs each payment on a phone the day it's made, teachers enter one mid-term test mark, class teachers get a weekly list of pupils who owe fees, and the portal shows the date each figure was last updated.

In Deliver, they build rough versions of the two cheapest, the bursar's same-day record and the "last updated" date, and test them with the bursar and with parents.

## Finding things out: research methods

Three methods do most of the work on small projects, and each one misses something.

### Interviews

You sit with one person and ask open questions: "Tell me about the last time you found out about a fee problem." Interviews tell you why people do things and what they worry about.

But people report what they remember and what sounds sensible. Jakob Nielsen of the Nielsen Norman Group puts it bluntly: don't believe what people say they do. Ask about a real recent event rather than "would you use an app that...", because people are poor at predicting their own behaviour.

### Surveys

A survey asks many people the same few questions. It's good for counting: how many parents have smartphones, how often they check school news.

You only learn the answers to questions you thought to ask, and you can't follow up. The people who answer are also not everyone: a survey sent to the class WhatsApp group misses every parent who isn't in it.

### Watching people

Observation means watching people do the real task where they normally do it, like sitting with the bursar for a morning of fee payments.

You see what people do, which often differs from what they said. The bursar might say she texts every parent who owes fees, then you watch her stop at six when her phone credit runs out. Watching takes time, though, and people act a little differently when watched.

## Prototypes: cheap things to test

A prototype is a rough version of a design, made so you can test it before building the real thing. Fidelity means how close it is to the finished product.

- A low-fidelity prototype is rough, like screens drawn on paper. For the bursar's same-day record, you could draw each screen on a card and swap cards as she "taps" a button.
- A high-fidelity prototype looks and clicks almost like the real product. Tools like Figma let you draw screens and link them so a tester can tap through on a phone, with no code behind them.

Start low. Paper costs nothing to throw away, and people criticise unfinished-looking things more freely. Move to high fidelity once the flow is right.

## Usability testing

A usability test means watching real users try real tasks with your design, to see where they get stuck.

### Give people tasks

Give each person a goal, written as a small story. A good task for the portal prototype:

> "Your daughter is in JHS 2. Find out whether she has any fees left to pay this term."

A bad one is "Click Fees, then This term." That only tests whether people can follow instructions.

Write three to five tasks, try them on a colleague first, and decide before you start what counts as success.

### Thinking aloud

Ask the person to say what they're thinking as they go: "I'm looking for fees... this says 'Account', maybe that's it." This is called think-aloud, and Nielsen calls it the number one usability tool.

Stay quiet while they work. If they ask "What do I press?", ask "What would you try?" Every hint changes what you're measuring. Note where they hesitate and whether they finished alone.

It has limits: talking while you work is unnatural, so some people go quiet and others hold back until they've worked out what to say.

### How many people?

In 2000, Nielsen argued that five users find most of the problems in a design. His formula says the share of problems found by \(n\) users is

$$\text{share found} = 1 - (1 - L)^n$$

where \(L\) is the share one user finds. Across the projects his group studied, \(L\) was typically 31%. Putting in the numbers:

| Users | Share of problems found |
|---|---|
| 1 | 31.0% |
| 2 | 52.4% |
| 3 | 67.1% |
| 5 | 84.4% |
| 10 | 97.6% |

After five, each new person mostly shows you problems you've already seen. So Nielsen advises testing five, fixing what you found and testing five more, rather than testing 15 people once.

The finding comes with conditions that people forget.

- It assumes your users are fairly alike. Parents on basic phones and parents on smartphones are different groups, so test three or four people from each.
- It's for finding problems. For a number you can trust, like a completion rate, Nielsen suggests about 20 users.

## Putting a number on it: the System Usability Scale

The System Usability Scale (SUS) is a ten-question form John Brooke made in the 1980s at Digital Equipment Corporation. It's free and widely used, so you can compare your score with other studies.

After the tasks, each person rates ten statements from 1 (strongly disagree) to 5 (strongly agree). The odd statements are positive and the even ones negative. In short form:

| # | Statement |
|---|---|
| 1 | I'd like to use this often |
| 2 | It was more complex than it needed to be |
| 3 | It was easy to use |
| 4 | I'd need a technical person's help to use it |
| 5 | Its parts fitted together well |
| 6 | It was too inconsistent |
| 7 | Most people would learn it quickly |
| 8 | It was awkward to use |
| 9 | I felt confident using it |
| 10 | I had to learn a lot before I could start |

To score one person:

1. For each odd statement, take the answer minus 1.
2. For each even statement, take 5 minus the answer.
3. Add up the ten results (this gives 0 to 40) and multiply by 2.5.

Say one parent answers 4, 2, 4, 1, 3, 2, 4, 2, 3, 2. The odd ones give \(3 + 3 + 2 + 3 + 2 = 13\). The even ones give \(3 + 4 + 3 + 3 + 3 = 16\). So

$$\text{SUS} = (13 + 16) \times 2.5 = 72.5$$

Here's a small calculator for five parents who tested the portal prototype. It uses only Python's standard library.

```python
from statistics import mean


def sus_score(answers):
    """Turn ten SUS answers (each 1 to 5, in question order) into a score from 0 to 100."""
    if len(answers) != 10 or any(a not in (1, 2, 3, 4, 5) for a in answers):
        raise ValueError("SUS needs exactly ten answers, each from 1 to 5")
    total = 0
    for number, answer in enumerate(answers, start=1):
        if number % 2 == 1:      # odd statements are positive
            total += answer - 1
        else:                    # even statements are negative
            total += 5 - answer
    return total * 2.5


parents = {
    "P1": [4, 2, 4, 1, 3, 2, 4, 2, 3, 2],
    "P2": [5, 1, 5, 2, 4, 1, 5, 1, 4, 2],
    "P3": [3, 3, 3, 2, 3, 2, 3, 3, 2, 3],
    "P4": [4, 2, 5, 1, 4, 2, 4, 1, 4, 1],
    "P5": [2, 4, 3, 3, 3, 3, 3, 4, 2, 4],
}

scores = {p: sus_score(a) for p, a in parents.items()}
for p, s in scores.items():
    print(p, s)
print("mean", mean(scores.values()))

assert sus_score([5, 1] * 5) == 100      # best possible answers
assert sus_score([1, 5] * 5) == 0        # worst possible answers
assert sus_score([3] * 10) == 50         # neutral on everything

# P1 72.5
# P2 90.0
# P3 52.5
# P4 85.0
# P5 37.5
# mean 67.5
```

### Reading the score

A SUS score is not a percentage: 67.5 doesn't mean 67.5% usable. Jeff Sauro found an average of 68 across about 500 studies, so this prototype sits just under average. The Nielsen Norman Group puts the top 10% of sites at 80 or above.

Look at the spread too: two parents gave 85 and 90, one gave 37.5, and the mean hides that. SUS tells you how people felt, so pair it with your task notes to learn what went wrong. With five people the mean is only a rough sign; for a number you can defend, the Nielsen Norman Group suggests at least 20 to 30 people.

## Acting on what you find

1. List every problem you saw, with how many people hit it. "3 of 5 parents chose 'Account' when looking for fees" is a finding. "The menu is confusing" is an opinion.
2. Rate how bad each one is. A parent who can't find fees at all matters more than one who took an extra step.
3. Decide for each: fix now, fix later or keep, and write down why. Some "problems" are rules you chose on purpose.
4. Turn each fix into an issue or backlog item, fix the worst and test again with new people. Sometimes a finding sends you back to the first diamond: if parents keep asking whether a figure is up to date, the records may still be late.

## In the course

This topic was taught lightly. The first prosit (an inclusive ordering system for a campus cafeteria, for students with visual impairment or ADHD) asked for Figma prototypes and a quick UX evaluation. In the feedback, a lecturer said they had hoped a team would mention using the Double Diamond to study its users, and asked everyone to read up on it (Lecture 2, 43:53 to 49:59). Teams were also told to back design choices with evidence, such as a short user survey (Lecture 2, 97:16 to 101:42). In a later prosit's feedback, a lecturer named diverging and converging as Double Diamond terms (Lecture 7, 37:22). A later session said the Double Diamond would be examined, and the first quiz asked about research methods, evaluation and the Double Diamond. Think-aloud, the five-user finding and SUS were not taught in a lecture.

In the final project, both companies planned tests with real users:

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) ran user tests with three people on their clinic queue, Twɛn, and scored it with SUS: 80, 97.5 and 75, a mean of 84.2. Their own write-up says that with three people this is a rough sign, not a measure.
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) wrote down the pass mark before testing their car-service app, Nkenten AutoCare: at least 4 of 5 test users register a car and read a reminder without help. Their README says the sessions with drivers were under way, with results to follow.

## Revision

**Key points**

- The Double Diamond: Discover and Define find the problem, Develop and Deliver find an answer.
- Interviews tell you why, surveys how many, watching what people really do.
- Test paper prototypes early, with tasks and think-aloud, and don't help.
- Five similar users find most problems; test each group, and 20 or more for numbers.
- SUS runs 0 to 100, is not a percentage, and averages about 68.

**Definitions**

- **Double Diamond**: the Design Council's four-phase design process (Discover, Define, Develop, Deliver).
- **Prototype**: a rough version of a design made to test it before building the real thing.
- **Fidelity**: how close a prototype is to the finished product, from paper sketches (low) to clickable screens (high).
- **Usability test**: watching real users try real tasks with a design.
- **Think-aloud**: asking a test user to say what they're thinking while they work.
- **System Usability Scale (SUS)**: a ten-statement questionnaire that gives a usability score from 0 to 100.

**Practice questions**

1. A team in Bawjiase is asked to build a website showing fertiliser prices. In Discover they find that most farmers already hear prices on the local radio, and that the prices read out are about a month old because sellers send them in late. What should Define conclude?

    ??? note "Answer"
        Farmers can already reach the prices; the prices are late at the source. A website fed by the same late prices would be just as wrong, so Develop should look at how sellers could send prices sooner.

2. A parent gives these SUS answers: 3, 2, 4, 2, 4, 3, 3, 2, 3, 3. Work out the score and say what it tells you.

    ??? note "Answer"
        Odd statements: \((3-1) + (4-1) + (4-1) + (3-1) + (3-1) = 2 + 3 + 3 + 2 + 2 = 12\). Even statements: \((5-2) + (5-2) + (5-3) + (5-2) + (5-3) = 3 + 3 + 2 + 3 + 2 = 13\). Score \(= (12 + 13) \times 2.5 = 62.5\). That is a little below the average of about 68, but one person's score can't judge a design. Check what they struggled with in the tasks.

3. Your app is used by market traders on basic phones and by bank staff on laptops. Your manager says "Nielsen says five users is enough, so test five traders." What's wrong with that?

    ??? note "Answer"
        The five-user finding assumes similar users. Traders and bank staff are two groups, so test three or four from each.

## Further reading

- [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/), the Design Council's own page
- [Why you only need to test with 5 users](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/), Jakob Nielsen, Nielsen Norman Group
- [Thinking aloud: the #1 usability tool](https://www.nngroup.com/articles/thinking-aloud-the-1-usability-tool/), Jakob Nielsen
- [First rule of usability? Don't listen to users](https://www.nngroup.com/articles/first-rule-of-usability-dont-listen-to-users/), Jakob Nielsen
- [Beyond the NPS: measuring perceived usability with the SUS](https://www.nngroup.com/articles/measuring-perceived-usability/), Page Laubheimer, Nielsen Norman Group
