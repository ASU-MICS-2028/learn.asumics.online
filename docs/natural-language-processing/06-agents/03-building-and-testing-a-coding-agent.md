---
title: Building and testing a coding agent
course: natural-language-processing
topic: agents
order: 3
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 8.md ("Agent Loop, Tools, and Frameworks" and "Expected Project Output" sections; transcript on the loop as a while loop that breaks when the endpoint tests pass, and on follow-up messages mid-build)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 10.md (13:04 to 22:37, evals for choosing models; running the code and sending errors back to the model)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 13.md (Prosit 2 presentations; feedback on what "request passed" measures and on grounding single vs multi-agent choices in literature)
  - School/Natural Language Processing/Prosit 2 brief (problem and Section A list, paraphrased only)
  - Chen et al. 2021, Evaluating Large Language Models Trained on Code, arxiv.org/abs/2107.03374 (abstract; sections 2.1 and 2.2)
  - Jimenez et al. 2023, SWE-bench, arxiv.org/abs/2310.06770 (abstract; sections 2.1 to 2.3)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-2 (docs/section-b.md lines 13 and 84; benchmark/README.md; learnings/W4-evaluation-and-knowledge-base.md row 7)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-2 (evaluation/requests.json r19 and r20; evidence/evaluation/outputs_eval_run1.txt; report/section-b.md 4.1 and 4.2)
  - github.com/ASU-MICS-2028/nlp-group-3-prosit-2 (eval/README.md, first result for the golden clinic, and the spec_access_agreement row)
---

# Building and testing a coding agent

## What you'll learn

How a coding agent builds software in a loop of writing, running, testing and fixing, why tests are the thing it should trust, and how to measure whether the agent is any good without fooling yourself.

## Before you start

Read [From chatbots to agents](01-from-chatbots-to-agents.md) for what an agent and its loop are, and [Tools, MCP and keeping agents safe](02-tools-mcp-and-safety.md) for the tools an agent calls and the sandbox it runs in. The idea of a locked-away test set comes from Machine Learning Essentials: [Data leakage](../../machine-learning-essentials/02-preparing-data/02-data-leakage.md) explains why you score it once.

## The demo that went well

Owusua buys shea butter from women's groups around Nkoranza and sells it on in bulk. She types into an app builder: "I need to record each group, the shea butter I weigh from them, the price per kilo that day, and what I still owe them after any advance." A minute later she has a link to a working backend (the part of an app that stores the data and answers requests, out of the user's sight). She adds a group, weighs 50 kg at GH₵ 12 a kilo, takes off a GH₵ 100 advance, and the app says she owes GH₵ 500. Correct. Everyone in the room claps.

A week later things go wrong. Two groups with the same name share one record. Someone types a weight of minus 20 kg and the app takes it. The server restarts and the week's weighings are gone.

The demo wasn't fake. Everything she tried worked. So how do you know whether what an agent built is right, and how do you know whether the agent itself is any good? That's what this lesson answers.

## The job: from a plain request to a running backend

Our second prosit set this problem. Build an app builder for people who can't code: they describe a backend in everyday words, and an agent turns it into a working **API** (a set of web addresses, called endpoints, that other programs call to save and fetch data) with a real database, running at a link. A language model can write the code. It can't tell, just by writing it, whether the code works.

## The build, run, test, fix loop

The class met this in a lecture-style session on how the front end, back end and agent of such a product fit together. The agent's work was a loop: plan the endpoints and tables, write the code, save the files, start the database and server, run the tests, fix what failed, go round again. Think of a `while` loop that stops when the endpoint tests pass. The loop must also keep listening, because the user may send a new message halfway through ("oh, prices change every morning").

```mermaid
flowchart LR
    R["Request in<br/>plain words"] --> P["Plan endpoints<br/>and tables"]
    P --> W["Write code<br/>and files"]
    W --> S["Start database<br/>and server"]
    S --> T{"Run the<br/>tests"}
    T -->|"some fail"| F["Read the errors,<br/>fix the code"]
    F --> W
    T -->|"all pass"| D["Publish the link"]
    U["New message<br/>from the user"] -.-> P
```

[From chatbots to agents](01-from-chatbots-to-agents.md) covers why running the code and sending errors back (this failed, try again) lifts what an agent can do. That only works if the check means something.

## Tests as the agent's ground truth

When a model says "Done, everything works", that's just more text it predicted. A test calls the running API and compares what comes back with what should come back, so the answer comes from outside the model. A coding agent should treat test results as its **ground truth**: the thing it trusts over its own opinion. But a test is only as good as whoever wrote it. Tests usually come from one of three places:

1. The agent writes them itself, after or alongside the code.
2. A separate tester (another agent or a person) writes them from a written plan, without looking at the code.
3. People write them in advance, from the request alone, and the agent never sees them.

The first is the weakest. If the agent misread "what I still owe", it writes code that computes the wrong thing and a test that expects the wrong thing. Both agree and everything passes. The second is only as good as the plan: a wrong plan gives code and tests that are wrong together. Only the third checks the agent against what the user asked for.

## Visible tests and hidden tests

Anything an agent can see, it can fit to. That's why the judging tests stay hidden.

Say the agent is given two visible tests for Owusua's "amount owed" sum, and it keeps rewriting until they pass. One way to pass is to do the sum. Another is to remember the two answers. Here are both, scored on the two visible tests and on three hidden ones:

```python
def owed_honest(kg, price_per_kg, advance):
    return round(kg * price_per_kg - advance, 2)

def owed_overfit(kg, price_per_kg, advance):
    # copies the answers from the visible tests instead of doing the sum
    known = {(50, 12.0, 100): 500.0, (20, 12.5, 0): 250.0}
    return known.get((kg, price_per_kg, advance), 0.0)

visible = [((50, 12.0, 100), 500.0), ((20, 12.5, 0), 250.0)]
hidden = [((35, 11.0, 50), 335.0), ((0, 12.0, 0), 0.0), ((80, 12.5, 200), 800.0)]

def score(fn, tests):
    passed = sum(fn(*args) == want for args, want in tests)
    return f"{passed}/{len(tests)}"

for fn in (owed_honest, owed_overfit):
    print(fn.__name__, "visible", score(fn, visible), "hidden", score(fn, hidden))
# owed_honest visible 2/2 hidden 3/3
# owed_overfit visible 2/2 hidden 1/3
```

The visible tests can't tell them apart. The hidden tests can. The cheat passes the zero-weight case only by luck, because its fallback happens to be 0.

Real agents rarely write anything this blunt, but they do softer versions: a special case for one input, a check switched off, a test edited so it stops failing. This is **overfitting to the tests**, the same problem as a model that memorises its training data, with the same fix: score on tests that played no part in building. Public benchmarks for coding models work this way.

- **HumanEval** (Chen et al. 2021) has 164 programming problems, each a short Python function described in a docstring (a plain-English note at the top of a function saying what it should do), with an average of 7.7 unit tests (small checks that call the function and compare its answer) per problem. The authors wrote every problem by hand, because their model was trained on a large share of GitHub, which already holds many puzzle solutions. Their 12-billion-parameter Codex model solved 28.8% of the problems with one try each.
- **SWE-bench** (Jimenez et al. 2023) has 2,294 tasks taken from real GitHub issues and the pull requests that fixed them, across 12 popular Python projects. The model gets the issue text and the whole codebase, not the tests, and must produce a change to the code. The change counts only if it applies and the tests from the real fix then pass. Each task has at least one test that failed before the real fix and passed after it, and a median of 51 more tests check that nothing that used to work broke. In the paper's original results, the best model (Claude 2, with [BM25](../05-retrieval-and-rag/02-bm25-and-dense-retrieval.md) search to pick the files) resolved 1.96% of the issues.

## Measuring success: pass rate, cost and time

With hidden tests, you can measure. Three numbers matter.

### Pass rate

The share of hidden tests passed, or the share of requests where every test passed. Say which: 90% of tests passed can still mean most builds had a bug. Agents are random, so build each request several times. HumanEval's paper reports **pass@k**: the chance that at least one of k tries passes all the tests. It also gives a fair (unbiased) way to estimate it from n tries, of which c passed:

$$
\text{pass@}k = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}
$$

The fraction on the right is the chance that k tries picked at random from your n are all failures.

```python
from math import comb

def pass_at_k(n, c, k):
    """Chance that at least one of k tries passes, given c of n tries passed."""
    if n - c < k:
        return 1.0
    return 1 - comb(n - c, k) / comb(n, k)

n, c = 10, 3      # 10 builds of the same request, 3 passed every hidden test
for k in (1, 3, 5):
    print(f"pass@{k} = {pass_at_k(n, c, k):.2f}")
# pass@1 = 0.30
# pass@3 = 0.71
# pass@5 = 0.92
```

The same agent looks three times better at pass@5 than at pass@1. For an app builder, pass@1 is the honest number: Owusua gets one build, not five to pick from. HumanEval's paper shows the same gap: its abstract reports Codex solving 28.8% of problems with one sample and 70.2% with 100 samples per problem.

### Cost

Every turn of the loop sends text to a model, and you pay per token (a piece of a word). A loop that rereads the whole project each turn costs far more than one that reads only what changed. Report cost per build, and check prices on the day, as they change often.

### Time

How long from request to working link. A builder that's right 93% of the time in 40 minutes may lose to one that's right 88% of the time in two.

These pull against each other. More fix rounds lift the pass rate and add cost and time. A bigger model may pass more and cost several times as much. Lecture 10 suggested how to choose: write down what a good result looks like as a set of test cases (an **eval**) and run each model through it. Score all three numbers on it.

## Why demos mislead

Demos mislead for plain reasons:

- The person showing it picks the request, runs it once, and tries the happy path: a sensible group, a sensible weight. Nobody types minus 20 kg.
- Some problems can't show up in a few minutes. Losing data after a restart needs a restart.
- "Done" on screen means the loop stopped. It doesn't mean the API does what was asked.

When the prosits were presented, the feedback asked what one group's pass count actually checked, since a build that reports success doesn't prove the API does what was asked. A demo shows the thing runs and how it feels to use. It can't tell you how often it works.

## One agent or a team, memory, and the human in the loop

The prosit's written theory questions also covered these, and the groups argued their choices in the presentations. There was no lecture on them, so here's the short version.

### One agent or a team

One agent can hold every tool and plan, code and test. Or several agents can each take a narrow role (requirements, plan, code, tests) with a coordinator passing work between them. A team gives you a separate tester that never sees the code. It also adds handovers, where details get lost, and often more model calls. The presentation feedback asked for this choice to be backed by published work.

### Memory

A model forgets everything between calls. What an agent "remembers" is whatever the code around it keeps and sends back: the conversation, a shared file describing the project, the last test results, and the project's files on disk.

### Human in the loop

A person helps by answering the agent's questions before it builds (does "group" mean the whole group or each woman in it?), approving a plain-language plan before any code is written, and sending changes during the build. Each catches a misunderstanding before it becomes code that passes its own tests.

## In the course

In our second prosit each group built an app builder that turns a plain description into a tested, running API. Each tested its agent differently.

- Group 1 wrote its benchmark before the agent existed: 15 requests in a non-developer's words, with 192 hidden tests the agent never sees. To check the tests themselves, each task had a hand-written correct backend that must pass every test, and five deliberately broken copies that must each fail at least one. All 75 broken copies were caught. [Group 1's Prosit 2 repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-2)
- Group 2 wrote 20 made-up requests before any run, including two it should refuse: a website with a photo gallery, and collecting people's phone numbers and emails from Facebook profiles. In their first full run on the live site, 17 of 20 passed, and two of the three misses were those refusals: the agent wrote 11 files for one and 10 for the other when it should have built nothing.
- Group 3 compared what their agents planned with a hand-written reference. In their first recorded result for the clinic example, every one of the 88 tests passed, but only 70% of the matched endpoints had the right access level: listing appointments was open to any user where the reference allowed only an admin. Their tester agent writes tests from the generated plan, so a wrong access rule passes every test. [Group 3's Prosit 2 repo](https://github.com/ASU-MICS-2028/nlp-group-3-prosit-2)

## Revision

**Key points**

- A coding agent works in a loop: plan, write code, run it, test, fix, repeat, and stop when the tests pass. It should also take in new messages from the user mid-build.
- Running the code and sending errors back is what makes the loop work; a model's own "done" is not evidence.
- Tests are the agent's ground truth, but tests written by the agent, or from its own plan, share its misunderstandings.
- Judge an agent on hidden tests written from the request, which it never sees. Anything it can see, it can overfit to.
- Report pass rate, cost and time together. For an app builder, pass@1 is the number a user feels.
- Demos show a chosen request, once, on the happy path. They can't tell you how often the agent works.

**Definitions**

- **API**: a set of endpoints (web addresses) that other programs call to save and fetch data.
- **Ground truth**: the signal you trust over the agent's own opinion; for a coding agent, the result of running tests.
- **Hidden tests**: tests written from the request and kept away from the agent, used only to judge it.
- **Overfitting to the tests**: code that passes the tests it can see without doing the job, so it fails tests it can't see.
- **pass@k**: the chance that at least one of k tries passes every test.
- **Eval**: a fixed set of test cases with a clear idea of a good result, used to compare models or designs.

**Practice questions**

1. An agent builds a backend, writes 30 tests for it, and reports "30 of 30 passed". Why isn't that enough to say the backend is correct, and what would you add?

    ??? note "Answer"
        The agent wrote both the code and the tests from its own reading of the request. If it misread something, the code and the tests are wrong in the same way and still agree. Add tests written by someone else from the request alone, which the agent never sees, and check them on a fresh build.

2. Your agent built the same request 20 times and 8 builds passed every hidden test. What are pass@1 and pass@20, and which would you tell a user?

    ??? note "Answer"
        pass@1 is 8/20 = 0.40. pass@20 is 1, since at least one of the 20 passed. Tell the user 0.40: they get one build and can't tell good from bad by looking. (With the code above, `pass_at_k(20, 8, 1)` gives 0.4.)

3. During development you show the agent the hidden tests' failures after each run, so it can learn from them. Its hidden pass rate climbs from 62% to 91%. What's wrong with reporting 91%?

    ??? note "Answer"
        The hidden tests stopped being hidden. The agent (or you, tuning it) has fitted to them, so 91% may come from matching those exact tests rather than building correct backends. Keep a second set that has never been used for any fixing, and report the score on that. It's the same reason you score a locked-away test set only once.

## Further reading

- [SWE-bench: Can language models resolve real-world GitHub issues?](https://arxiv.org/abs/2310.06770), Jimenez et al. 2023, and the [SWE-bench site](https://www.swebench.com/) with current results
- [Evaluating large language models trained on code](https://arxiv.org/abs/2107.03374), Chen et al. 2021, the HumanEval paper, with the pass@k estimator; the problems are on [GitHub](https://github.com/openai/human-eval)
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), Anthropic's free guide to agent loops, single agents and teams of agents, and when each fits
