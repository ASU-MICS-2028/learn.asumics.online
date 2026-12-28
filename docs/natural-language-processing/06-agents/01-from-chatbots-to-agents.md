---
title: "From chatbots to agents: the model, the program around it and the loop"
course: natural-language-processing
topic: agents
order: 1
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 9.md (00:27 to 09:03 only; 09:24 onward not used)
  - KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 10.md (00:35 to 13:04)
  - KB/ashesi/notes/Natural Language Processing/Discussions/ProSit 2 Quiz Preparation.md (107:01 to 110:55, evidence only that agents and ReAct were examined)
  - School/Natural Language Processing/Grad NLP Prosit 2.docx.pdf (Section A topic list, checked through nlp-taught.md A2)
  - School/lessons/nlp-outline.md (row 06-01, ruling 9) and nlp-taught.md (A1 rows for L9, L10 and L13; B; C2)
  - github.com/ASU-MICS-2028/nlp-group-1-prosit-2 (README.md "Results at a glance"; docs/section-b.md lines 63 and 72; docs/decisions/0005-three-agents.md; docs/decisions/0044-one-agent-not-a-split.md)
  - github.com/ASU-MICS-2028/nlp-group-2-prosit-2 (PLAN.md line 48; report/section-b.md lines 31 and 33), cited without a link
  - github.com/ASU-MICS-2028/nlp-group-3-prosit-2 (README.md, Architecture, Components table and build flow step 3)
  - arxiv.org/abs/2210.03629 (Yao et al. 2022, ReAct)
  - anthropic.com/engineering/building-effective-agents (workflows against agents)
---

# From chatbots to agents: the model, the program around it and the loop

## What you'll learn

What turns a chatbot into an agent, what the program wrapped around the model does, how the observe, think and act loop works, one agent against a team, what goes wrong, and when not to build an agent at all.

## Before you start

You should know what a language model does when it writes text ([what a language model does](../02-n-gram-language-models/01-predicting-the-next-word.md) and [decoding](../03-transformers-and-llms/04-decoding.md)). It helps to have read [retrieval-augmented generation](../05-retrieval-and-rag/03-retrieval-augmented-generation.md) and [prompting and chain of thought](../05-retrieval-and-rag/04-prompting-and-chain-of-thought.md), since an agent builds on both. For the network itself, see [transformers and attention](../../machine-learning-essentials/07-beyond-cnns/02-transformers-and-attention.md) in Machine Learning Essentials.

## A chatbot that can't see the shelf

Auntie Gifty runs a provision shop in Bechem. Her supplier's van comes on Friday, four days away, and she has to phone in the order by tonight. She types into a chatbot: "Which of my items will run out before Friday?"

The reply is polite and useless. Fast-moving goods often run low, it says, so check your stock records and keep a week's supply. One version even says she probably has "around 20 tins of sardines left", a number it made up. It can't see her shelf or her sales book. All it can do is write likely next words.

Her nephew writes a small program around the same model. Now the program looks up the stock of each item, then how many sell each day, does the sum, and replies: "Order Milo now."

What did the program add, and when is it worth adding?

## From answering to doing

A chatbot takes text in and gives text out. What it "knows" sits in its weights, fixed when training ended. Ask about something that isn't in there, like Auntie Gifty's stock, and it writes something that sounds right anyway.

Retrieval was the first fix: search some documents, paste the best ones into the prompt, and let the model answer from them (see [the RAG lesson](../05-retrieval-and-rag/03-retrieval-augmented-generation.md)). But it's still one round. The program decides what to fetch, and the model answers once.

An **agent** keeps going until a job is done. After each result comes back, the model picks the next move: look something up, run some code, write a file. The steps aren't fixed in advance; they depend on what earlier steps found.

In our class, Lecture 9 opened with this history: chatbots that made things up, then retrieval, then coding agents that could build and test a whole project over 15 to 30 minutes. Lecture 10 took the agent apart into a model and the program around it. Both ideas were in the second prosit's theory questions (Section A), and we revised them for the quiz that followed.

## The model and the agent program

The model on its own predicts what text comes next. It can write `stock(milo)`, but it can't look in a stock book. It can write Python, but it can't run it. Every action an agent takes is text the model wrote, which another program carries out.

That other program is the **agent program**: ordinary code, written by people, wrapped around the model. It does four jobs.

| Part | What it does | In Auntie Gifty's program |
|---|---|---|
| Prompt | Tells the model its goal, its rules and how to ask for a tool | "You help a shop owner. To check stock, write `ACT stock(item)`." |
| Tools | Functions the agent program runs when the model asks | `stock(item)` and `daily_sales(item)` |
| Memory | What gets carried from one step to the next | The growing transcript of every action and result |
| Stopping rules | When to end the run | The model writes `DONE`, or 10 steps pass |

Think of the model as a clever friend on the phone who can't touch anything in your shop, and the agent program as the shop assistant holding the phone. The friend says "check the Milo"; the assistant counts the tins and reads the number back.

Lecture 10 argued that much of the value in applied AI now comes from building good agent programs, not training new models, and that an agent program for accounting needs different tools from one for coding.

## The loop: observe, think, act

The agent program runs a loop. Each time round:

1. Observe: give the model everything so far (the task and the results of earlier actions).
2. Think: the model writes its reasoning and picks one action.
3. Act: the agent program runs that action and adds the result to the transcript.

```mermaid
flowchart LR
    T["Task from the user"] --> O["Observe:<br/>send the transcript to the model"]
    O --> K["Think:<br/>model writes its reasoning<br/>and one action"]
    K --> D{"Did it say DONE?"}
    D -->|yes| A["Answer the user"]
    D -->|no| S{"Step limit<br/>reached?"}
    S -->|yes| X["Stop and report"]
    S -->|no| R["Act:<br/>agent program runs the tool,<br/>adds the result"]
    R --> O
```

Yao and colleagues named this pattern **ReAct** (reasoning plus acting) in 2022. Before them, chain-of-thought prompting had the model reason in words without checking anything, and action planning had it act without explaining itself. ReAct mixes the two: a thought, then an action, then the observation, then the next thought.

On question answering and fact checking, a simple Wikipedia search tool cut down the made-up facts that chain of thought alone produced. On question answering, though, it didn't always score higher than chain of thought on its own. On two interactive tasks (moving through a text world, shopping on a mock website), ReAct beat methods that learnt from thousands of worked examples or from trial and error by 34 and 10 percentage points in success rate, with only one or two worked examples in the prompt.

A ReAct-style step in Auntie Gifty's program might read:

```text
Thought: I know Milo's stock is 14 but not how fast it sells.
Action: daily_sales(milo)
Observation: 5
Thought: 14 packs at 5 a day lasts under 3 days. Delivery is in 4. Milo runs out.
```

The thoughts help the model keep track of a long task, and let a person read back why it acted.

## A toy agent you can run

Here's the whole thing in standard Python. The "model" is a fake: a scripted function that reads the transcript and writes the next line, the way a language model would, so you can see the loop without paying for a real one. Swap `fake_model` for a call to a real model and the rest stays the same.

```python
import re

# The shop's records (the agent program can read these; the model can't)
STOCK = {"milo": 14, "sardines": 40, "gari": 9}   # packs on the shelf
SALES = {"milo": 5, "sardines": 4, "gari": 1}     # packs sold per day

TOOLS = {
    "stock": lambda item: STOCK[item],
    "daily_sales": lambda item: SALES[item],
}

def fake_model(transcript):
    """Stands in for a language model: reads the transcript, writes one line."""
    items = re.search(r"Items: (.+)", transcript).group(1).split(", ")
    days = int(re.search(r"in (\d+) days", transcript).group(1))
    seen = dict(re.findall(r"ACT (\w+\(\w+\))\nSEE (\d+)", transcript))
    for item in items:
        for tool in ("stock", "daily_sales"):
            if f"{tool}({item})" not in seen:
                return f"ACT {tool}({item})"
    short = [i for i in items
             if int(seen[f"stock({i})"]) < days * int(seen[f"daily_sales({i})"])]
    return "DONE Order now: " + ", ".join(short)

def run_agent(model, task, max_steps=10):
    """The agent program: ask the model, do what it says, write down what happened."""
    transcript = "TASK " + task
    for step in range(1, max_steps + 1):
        reply = model(transcript)
        transcript += "\n" + reply
        if reply.startswith("DONE"):
            return transcript, step
        call = re.fullmatch(r"ACT (\w+)\((\w+)\)", reply)
        try:
            result = TOOLS[call.group(1)](call.group(2))
        except (AttributeError, KeyError):
            result = "error: no such tool or item"
        transcript += f"\nSEE {result}"
    return transcript + "\nSTOPPED: step limit", max_steps

task = "Which items run out before the delivery in 4 days? Items: milo, sardines, gari"
transcript, steps = run_agent(fake_model, task)
print(transcript)
print("steps:", steps)

# TASK Which items run out before the delivery in 4 days? Items: milo, sardines, gari
# ACT stock(milo)
# SEE 14
# ACT daily_sales(milo)
# SEE 5
# ACT stock(sardines)
# SEE 40
# ACT daily_sales(sardines)
# SEE 4
# ACT stock(gari)
# SEE 9
# ACT daily_sales(gari)
# SEE 1
# DONE Order now: milo
# steps: 7
```

Look at who does what. `fake_model` only ever returns a string and never touches `STOCK`. The agent program runs the tool and writes `SEE 14` into the transcript. The transcript is the agent's memory: each time round, the model reads all of it again. If the model asks for a tool that doesn't exist, the agent program writes an error into the transcript instead of crashing, so the model can try something else.

## What goes wrong

An agent lets a model that makes mistakes choose the next step. The agent program is where you catch the failures.

### Loops

A model can get stuck asking for the same thing again and again. Add this to the end of the file:

```python
def stuck_model(transcript):
    return "ACT stock(milo)"   # asks the same thing forever

transcript, steps = run_agent(stuck_model, task, max_steps=5)
print(transcript.splitlines()[-1], "after", steps, "steps")
print("tool calls:", transcript.count("\nSEE "))

# STOPPED: step limit after 5 steps
# tool calls: 5
```

Without `max_steps`, that loop never ends, and with a real model each turn costs money. Real agent programs add more rules, such as stopping when the same call repeats three times or a money limit is reached.

### Drift

Long tasks wander: small errors pile up, and the model loses track of the goal as the transcript grows. If each step has a 90% chance of being right, a 10-step task gets every step right only \(0.9^{10} \approx 0.349\) of the time, about one run in three. That's why agent programs check work along the way (run the tests, compare against the task) instead of trusting only the final answer.

### Cost

The model rereads the whole transcript every turn. Say the task and prompt start at 400 tokens and each step adds 150. By step 20 the transcript is 3,250 tokens long, but the model has read

$$
\sum_{n=1}^{20} \big(400 + 150(n-1)\big) = 36{,}500
$$

tokens in total, about eleven times the final transcript. Fewer steps, shorter tool results and summarising old parts of the transcript keep this down.

### Acting wrongly

A chatbot's mistake is a wrong sentence. An agent's mistake is a wrong action: a deleted file, an order placed twice. The agent program decides which tools exist and what each may touch; [tools, MCP and keeping agents safe](02-tools-mcp-and-safety.md) covers this.

## One agent or a team

Some systems split the work across several agents with separate roles, and a plain program passes work between them. [Building and testing a coding agent](03-building-and-testing-a-coding-agent.md) weighs that against one agent, along with memory and human-in-the-loop.

## When not to use an agent

Look again at Auntie Gifty's question. The steps are always the same: look up stock, look up sales, compare. A spreadsheet formula does it for free, the same way every time.

Anthropic's guide to building agents separates a workflow, where your code fixes the order of the model calls, from an agent, where the model picks the next step. Its advice is to start with the simplest thing that works and add more only when results show you need it.

Reach for something simpler when:

- the steps are the same every time (write a script, or a fixed chain of model calls);
- one answer from one prompt, perhaps with retrieval, is good enough;
- a wrong action is costly and can't be undone, and no person can check it first;
- you can't tell whether the result is right, so you can't catch drift.

An agent fits when the path depends on what each step finds, like fixing code until the tests pass.

## In the course

In the second prosit, each group built a platform where someone who can't code describes a backend in plain words and an agent writes, tests and hands back a working API. Section A asked about agents, ReAct, multi-agent systems, memory and human-in-the-loop, and in the presentations the groups argued for one agent or a team.

- Group 1 first planned a Planner, Builder and Tester split, because an agent that judges its own tests tends to mark itself kindly, and measured it against one agent. One agent passed 96.0% of hidden tests at $1.91 for all 15 benchmark tasks; the split passed 87.0% at $4.06. The split locked in a design before any code was tried, so they kept one agent that asks questions first. [Group 1's repo](https://github.com/ASU-MICS-2028/nlp-group-1-prosit-2)
- Group 2 built one agent with Google's Agent Development Kit (ADK), on the free tier of Gemini, which runs the tool-calling loop for them. Their plan left multi-agent work, along with accounts and retrieval, as a design document only, as not feasible in one week.
- Group 3 built a team of four agents on the Claude Agent SDK: Requirements, Architect, Coder and Tester, each its own session with its own prompt, tools and permissions, run in order by a plain Python program, and no code is written until the user approves the spec. [Group 3's repo](https://github.com/ASU-MICS-2028/nlp-group-3-prosit-2)

## Revision

**Key points**

- A chatbot answers once from its weights. An agent works towards a goal over several steps, and the model picks each next step.
- The model only writes text. The agent program is the code around it that holds the prompt, runs the tools, keeps the memory and decides when to stop.
- The loop is observe, think, act: send the transcript, get one action, run it, add the result, repeat.
- ReAct (Yao and colleagues, 2022) mixes written reasoning with actions.
- Agents can loop, drift and cost more than expected, and their mistakes are actions. Stopping rules and checks along the way catch most of this.
- If the steps are fixed, write a script or a fixed chain. Use an agent when the path depends on what each step finds.

**Definitions**

- **Agent**: a language model in a loop that chooses actions, sees their results and keeps going until a goal is met or a rule stops it.
- **Agent program**: the ordinary program around a model that gives it a prompt and tools, runs the actions it asks for, keeps its memory and stops it.
- **ReAct**: a loop where the model writes a thought, then an action, then reads the result before its next thought.

**Practice questions**

1. Someone says, "This new model is an agent, because it can run code." Using the idea of a model and the program around it, what's wrong with that?

    ??? note "Answer"
        The model can only write text, including code. Running the code is done by the agent program, which reads what the model wrote, runs it in a sandbox (a sealed-off space where code can't touch anything else) and sends the result back. Products that look like "a model that runs code" ship the model and its agent program together.

2. An agent answering questions about a school timetable has run 40 steps, mostly searching for the same file name. Name two rules in the agent program that would have stopped this early, and one way to find out why it happened.

    ??? note "Answer"
        A step limit (say 10), and a rule that stops when the same call repeats a few times. To find out why, read the transcript: the thoughts and observations show what the model expected and what came back.

3. A market association wants a program that every evening reads the day's mobile money payments from one file, totals them by trader and emails each trader their total. Should they build an agent? Why or why not?

    ??? note "Answer"
        No. The steps are the same every evening (read, total, email), so a plain script does it reliably and for free. An agent would add cost and the risk of a wrong email, with nothing gained.

## Further reading

- [ReAct: synergizing reasoning and acting in language models](https://arxiv.org/abs/2210.03629), Yao and colleagues, 2022
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), Anthropic's guide to workflows, agents and when to use each
- [LLM powered autonomous agents](https://lilianweng.github.io/posts/2023-06-23-agent/), Lilian Weng's overview of planning, memory and tools
- [Hugging Face agents course](https://huggingface.co/learn/agents-course/unit1/introduction), free lessons that build agents step by step
- [Speech and Language Processing](https://web.stanford.edu/~jurafsky/slp3/), Jurafsky and Martin's free textbook
