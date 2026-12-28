---
title: "Testing: checking you built it right, and built the right thing"
course: software-engineering-essentials
topic: testing-data-and-ethics
order: 1
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 1.md (40:41 to 41:37 testing as verification and validation, formal methods, QA; 42:05 to 43:10 developer, QA officer, alpha and beta testers; 44:50 no software is bug-free; the lecturer's own beta example not used)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 13.md (87:16 to 87:32 unit and integration tests, but also end-to-end)
  - School/Software Engineering Essentials/Final Project/SEE Fall 2026 Final Project Description.pdf (Software Quality Engineering Evidence, test plan with unit, integration, system and acceptance; automated tests an optional bonus; checking only)
  - School/lessons/se-outline.md (row 07-01, ruling 1) and se-taught.md (L1 and L13 rows, testing and CI rows, C1, C2, D9)
  - github.com/ASU-MICS-2028/se-company-a-capstone README.md lines 71 and 72
  - github.com/ASU-MICS-2028/se-company-b-capstone, branch dev, .github/workflows/ (ci-backend.yml, ci-mobile.yml, ci-mechanic.yml, ci-web.yml, deploy-staging.yml, deploy-prod.yml)
  - SWEBOK Guide version 4, Software Testing chapter (four test levels by target; boundary-value analysis; alpha and beta testing)
  - martinfowler.com/articles/practical-test-pyramid.html (Ham Vocke; the test pyramid, after Mike Cohn)
---

# Testing: checking you built it right, and built the right thing

## What you'll learn

Verification and validation, taken further than the first lesson. The four levels of testing (unit, integration, system and acceptance), the test pyramid, and a small Python unit test that catches a real bug. Then alpha and beta testing, test plans, and which tests to run at each point in continuous integration.

## Before you start

Read [How software gets built](../01-software-engineering-basics/01-how-software-gets-built.md), which places testing in the life cycle, and [Requirements](../01-software-engineering-basics/02-requirements.md), because tests are written against requirements. You can follow the Python if you've seen a function and an `if` before.

## Two failures in one week

Pokuaa Sarpong makes cement blocks in Ejisu. Her price board says: GH₵ 10 a block, 10% off for 1,000 blocks or more, GH₵ 400 for the truck to deliver anywhere in Ejisu.

She paid a developer to build a small web app for orders. A builder types the number of blocks, picks delivery or pickup, pays a deposit by mobile money and gets an SMS. The developer tried orders of 50 and 200 blocks, and both came out right.

The first big order was exactly 1,000 blocks. The app charged GH₵ 10,000, not the GH₵ 9,000 on the board, and the builder phoned Pokuaa, cross. The same week a man putting up a two-bedroom house gave up on the app. He knew the sizes of his rooms, but the app asked for blocks, and he had no idea how many to order (he phoned too).

Were these the same kind of problem, and what testing would have caught each one?

## Verification and validation, a step further

The [first lesson](../01-software-engineering-basics/01-how-software-gets-built.md) split testing into two questions: verification ("did we build it right?") and validation ("did we build the right thing?"). Here's what each looks like in practice.

The 1,000-block bug is a verification failure. The requirement was written down (1,000 blocks or more get the discount) and the code didn't match it. You can catch that without any customer, by checking the code against the requirement.

The room-sizes problem is a validation failure. The code did exactly what the requirements said; the requirements were wrong about how her customers think. No check against the requirements could find that, because they were the mistake. Only real users, or someone watching them, can show it. [The Double Diamond and testing with users](../02-user-experience-design/04-double-diamond-and-testing-with-users.md) covers usability testing, one way to do that; acceptance and beta testing, below, are others.

Verification has more tools than running the program. A colleague can read the code against the requirement (a **review**), and a **linter** (a tool that flags suspicious code) can check it without running it. Running the code and comparing what it does with what it should do is testing, which is most of this lesson. In its strictest sense, verification means **formal methods**: proving mathematically that code always meets a precise specification (the first lecture's definition). Formal proof is rare in everyday software and mostly kept for systems where one failure costs lives, such as railway signalling.

Testing can show that a bug is there; it can't show that none are left (the computer scientist Edsger Dijkstra made this point in 1969). As the first lecture warned, no software is free of bugs, so the aim is to find the costly ones early.

## The four levels of testing

The SWEBOK Guide (version 4, the IEEE Computer Society's free summary of what software engineers should know) sorts tests by their target into four levels: unit, integration, system and acceptance.

| Level | What it checks | In Pokuaa's app | Usually done by |
|---|---|---|---|
| Unit | One small piece, such as a function, on its own | `order_total(1000, deliver=False)` gives 9000 | The developer, in milliseconds |
| Integration | Pieces working together, or with an outside service | The form saves the order and asks the mobile money test service for the right deposit | Developers, on a test copy |
| System | The whole app against its requirements | On a phone, a builder orders 1,500 blocks with delivery, pays, and gets the right SMS | Developers or a tester, on a copy set up like the real one |
| Acceptance | Whether the people it's for will accept it | Pokuaa and a few builders try real orders | The customer and users |

An integration test checks the joins. Each piece can pass its own unit tests and still fail when connected, for example if the form sends the number of blocks as text ("1000") and the pricing code expects a number. For outside services such as mobile money you use the provider's **sandbox**, a test version that moves no real money.

A system test that follows one complete user flow, from the first screen to the SMS, is often called an **end-to-end test**. Acceptance tests check the written requirements, but the people running them often notice what the requirements missed.

## A unit test in Python

Here's the pricing rule as the developer wrote it, with four unit tests. It uses Python's built-in `unittest` module, so there's nothing to install. Save it as `test_order.py` and run `uv run python3 test_order.py`.

```python
import unittest

PRICE_PER_BLOCK = 10  # cedis
BIG_ORDER = 1000      # blocks: an order this size or bigger gets 10% off
DELIVERY = 400        # cedis, one truck, anywhere in Ejisu


def order_total(blocks, deliver):
    if blocks < 1:
        raise ValueError("an order needs at least one block")
    total = blocks * PRICE_PER_BLOCK
    if blocks > BIG_ORDER:
        total = total - total // 10
    if deliver:
        total = total + DELIVERY
    return total


class OrderTotalTests(unittest.TestCase):
    def test_small_order_pickup(self):
        self.assertEqual(order_total(200, deliver=False), 2000)

    def test_delivery_is_added_once(self):
        self.assertEqual(order_total(200, deliver=True), 2400)

    def test_exactly_1000_blocks_gets_discount(self):
        self.assertEqual(order_total(1000, deliver=False), 9000)

    def test_zero_blocks_is_refused(self):
        with self.assertRaises(ValueError):
            order_total(0, deliver=False)


if __name__ == "__main__":
    unittest.main()
```

Each method starting `test_` is one test, and `unittest` prints a dot for each pass and an F for each failure. These are the main lines it prints (the traceback between them shows the file's full path, which differs on each machine):

```text
.F..
FAIL: test_exactly_1000_blocks_gets_discount (__main__.OrderTotalTests.test_exactly_1000_blocks_gets_discount)
AssertionError: 10000 != 9000
Ran 4 tests in 0.000s
FAILED (failures=1)
```

That's the builder's bug, caught in under a millisecond. The board says "1,000 blocks or more", so the line should be `if blocks >= BIG_ORDER:`. Fix it and run again:

```text
....
----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

The developer's tries used 50 and 200 blocks, far from the rule's edge. Bugs gather at edges, so good unit tests pick values right on them (999, 1,000 and 1,001 here) and values that should be refused (0 blocks). SWEBOK calls this **boundary-value analysis**.

Once a test has caught a real bug, keep it. It's now a **regression test**: if anyone breaks the rule again, it fails at once. pytest, a popular testing tool, runs `unittest` tests too: `uv run --with pytest python3 -m pytest test_order.py`.

## The test pyramid

How many tests of each kind? The usual guide is the **test pyramid**, an idea from Mike Cohn: many unit tests, fewer integration tests, and a few end-to-end tests at the top.

```mermaid
flowchart TB
    E["A few end-to-end tests<br/>whole order on a phone: slow"]
    I["Some integration tests<br/>form + database + mobile money sandbox"]
    U["Many unit tests<br/>order_total and the other rules: milliseconds each"]
    E --- I --- U
```

The reasons are speed and blame. Pokuaa's unit tests ran in under a millisecond, and the failure named the exact rule. An end-to-end order on a phone takes far longer, needs every service up, and when it fails you still have to find which part broke. End-to-end tests are also more often **flaky**: they pass or fail on the same code because of timing or a slow network.

The top is small, but it isn't empty: only an end-to-end test sees the wiring the way a user does (Lecture 13 made the same point).

The opposite shape, mostly end-to-end tests, often clicked through by hand, is called the ice-cream cone. Each round takes hours, so it happens rarely and bugs live longer.

## Alpha and beta testing

In the first lecture, the developer tests, then a QA officer (**quality assurance**, the role that checks software before release) tests again, and then there can be alpha and beta testing.

SWEBOK describes **alpha testing** as a small group inside the organisation trying the software, and **beta testing** as a larger group of outside users. For Pokuaa, alpha is her two staff using a test copy for a week, entering last month's orders from her notebook and checking each total against what she actually charged. Beta might be fifteen builders using the live app for real orders over a month, with a WhatsApp number for complaints.

A beta is where the room-sizes problem shows up: a customer with a real plan in his hand shows you what the requirements got wrong. The fix (a box that turns wall lengths into a suggested number of blocks) then gets its own unit tests.

## Writing a test plan

A **test plan** says what will be tested, how, by whom, when, and what counts as passing. Standards such as ISO/IEC/IEEE 29119-3 list what can go in one (see [Quality plans and standards](02-quality-plans-and-standards.md)), but a small team needs a page or two: the scope (what's left out, too), the test data and copies of the app used, when testing is done (say, no open bug can charge a customer the wrong amount), and one row per level:

| Level | Covers | Who | Where | When | Passes when |
|---|---|---|---|---|---|
| Unit | Pricing, discount edge, delivery fee, bad input | Developer | Laptop and CI | Every push | All pass |
| Integration | Form to database; deposit to mobile money sandbox; SMS text | Developer | Test copy | Every push to the main branch | All pass |
| System | Three end-to-end orders on a phone (pickup, delivery, 1,000+ blocks) | Developer | Staging copy | Before each release | Right total and SMS each time |
| Acceptance | Ten past orders re-entered; fifteen builders in beta | Pokuaa and the builders | Live app | Before full release | Pokuaa signs off |

Each row should point back to requirements. A requirement with no test anywhere in the plan is a gap you can see before anyone writes code.

## Continuous integration: what to test and when

**Continuous integration (CI)** means a server builds the app and runs the tests on every push; Cloud Computing's [DevOps and CI/CD lesson](../../cloud-computing/08-devops-and-automation/01-devops-and-ci-cd.md) covers how it works. The question here is which tests go where, and the pyramid answers it: fast tests early and often, slow ones later.

| When | What runs |
|---|---|
| Every push and pull request | Linter, unit tests, quick integration tests: minutes at most |
| After deploying to staging | A smoke test (see the Cloud lesson), then the end-to-end tests |
| Before full release | Acceptance tests, then the beta |

When a bug gets through, first write a test that fails because of it, as with the 1,000-block test, then fix the code.

## In the course

There was no testing lecture in Software Engineering Essentials, and a CI/CD session announced in Lecture 12 never ran. We had four minutes of the first lecture (40:41 to 44:50) and the remark about end-to-end tests in Lecture 13 (87:16). The final project made it practical: each company's documents had to include a test plan covering unit, integration, system and acceptance testing, with automated tests as an optional bonus.

- [Company A](https://github.com/ASU-MICS-2028/se-company-a-capstone) built Twɛn, a virtual queue for outpatient departments that keeps working offline. Their main experiment was a system test under failure. Their README (line 71) describes it: Playwright (a tool that drives a real web browser) works the real staff board, Toxiproxy (a tool that sits on the network link and breaks it on purpose) breaks the link four ways (cut, lost replies, flapping, measured MTN delay), and an oracle (the part of a test that knows the right answer) compares every tap with the database, over three rounds from 11 to 15 Dec 2026. Line 72 gives the result: "All three rounds: 0 of 37,399 taps lost or applied twice (95% upper bound 8.01 × 10⁻⁵ per tap), and all 141 expected clashes shown to staff". Zero failures can't prove the true rate is zero, so the upper bound gives the highest rate the data can't rule out at 95% confidence: about 1 in 12,500 taps.
- [Company B](https://github.com/ASU-MICS-2028/se-company-b-capstone) built Nkenten AutoCare: service reminders and checked mechanics for drivers in Accra. On their default branch, `dev`, each of their four codebases (backend, driver app, mechanic app, web admin) has its own CI workflow. It runs on pushes and pull requests to `dev`, `staging` and `main` that touch that code: the linter first, then the tests (the backend's pytest covers unit, API and acceptance tests). The slower check comes after deploying: a smoke test on staging, and again on production, which deploys only from an approved version tag.

## Revision

**Key points**

- Verification checks the software against its requirements, by reviews and linters as well as tests. Validation checks the requirements against real needs, and needs real people.
- Unit tests check one piece alone, integration tests the joins, system tests the whole app, and acceptance tests whether the people it's for will take it. The test pyramid: many unit tests, fewer integration tests, a few end-to-end tests (a few, not none).
- Test on the edges of each rule, and keep every test that caught a real bug.
- Alpha testing is a small group in house; beta testing is a larger group of outside users. A test plan says what's tested at each level, by whom, where, when, and what counts as passing.

**Definitions**

- **Verification**: checking the software does what its requirements say ("did we build it right?").
- **Validation**: checking the software meets the real needs of the people it's for ("did we build the right thing?").
- **Unit test**: a test of one small piece of code, such as a function, on its own.
- **Integration test**: a test that pieces, or a piece and an outside service, work together.
- **System test**: a test of the whole system against its requirements.
- **End-to-end test**: a test that follows one complete user flow through the whole system.
- **Acceptance test**: a test, usually by the customer or users, of whether they'll accept the software.
- **Test pyramid**: the guide to write many unit tests, fewer integration tests and a few end-to-end tests.
- **Regression test**: a test kept so that a fixed bug can't quietly come back.
- **Alpha testing**: a small group inside the organisation trying the software before outside users see it.
- **Beta testing**: a larger group of outside users trying the software in real use and reporting problems.
- **Test plan**: a document saying what will be tested, how, by whom, when, and what counts as passing.
- **Continuous integration (CI)**: merging changes often and building and testing every one automatically.

**Practice questions**

1. For each problem in Pokuaa's app, say whether it's a verification or a validation problem, and the lowest test level that could catch it: (a) the pricing code adds the delivery fee twice; (b) the SMS is in English, but most of her customers would rather read Twi; (c) the mobile money test service reports the deposit in pesewas, and the app reads it as cedis, so every deposit looks 100 times too big.

    ??? note "Answer"
        (a) Verification, caught by a unit test: the requirement says one flat fee, and the rule is one function. (b) Validation: the app did what the requirements said, and they missed what the customers need. Acceptance testing or a beta would find it; talking to customers before writing the requirements would have prevented it. (c) Verification, caught by an integration test with the sandbox: the app's own code and the payment service each work, and the break is in how one reads the other's numbers.

2. A team has 3 unit tests and a 40-step checklist a tester clicks through by hand before each release, which takes most of a day. They release monthly, and bugs keep reaching customers. Using the test pyramid, what would you change first?

    ??? note "Answer"
        They have the ice-cream cone. Start at the bottom: unit tests for the rules most likely to hurt (money first), with values on each edge, run in CI on every push. Then automate the few most important checklist flows as end-to-end tests that run after deploying to staging, and keep by hand only what needs a person's judgement. Bugs then show up within minutes of the change that caused them.

3. Pokuaa adds a rule: delivery is free for orders of 3,000 blocks or more. Which values of `blocks` would you test, and what totals do you expect with `deliver=True`?

    ??? note "Answer"
        Right on the edge and either side: 2,999, 3,000 and 3,001. With 10% off from 1,000 blocks and GH₵ 10 a block, 2,999 blocks come to 29,990 less 2,999, which is 26,991, plus 400 delivery: 27,391. 3,000 blocks come to 30,000 less 3,000, so 27,000, with free delivery. 3,001 blocks come to 30,010 less 3,001, so 27,009, also free. Keep the old tests too, so you know the new rule didn't break them.

## Further reading

- [SWEBOK Guide](https://www.computer.org/education/bodies-of-knowledge/software-engineering), the IEEE Computer Society's free guide; its Software Testing chapter covers test levels, techniques and test documents
- [The practical test pyramid](https://martinfowler.com/articles/practical-test-pyramid.html), by Ham Vocke, on Martin Fowler's site, with worked examples at each level
- [Just say no to more end-to-end tests](https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html), from the Google Testing Blog, on what slow tests at the top cost
- Python's [unittest documentation](https://docs.python.org/3/library/unittest.html) and [getting started with pytest](https://docs.pytest.org/en/stable/getting-started.html)
