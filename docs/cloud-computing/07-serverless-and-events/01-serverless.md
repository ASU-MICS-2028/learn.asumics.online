---
title: "Serverless and functions as a service"
course: cloud-computing
topic: serverless-and-events
order: 1
video: {type: presenter, youtube: null}
sources:
  - School/Cloud Computing/lectures/week07_lecture.pptx (slides 4 to 7 and 21 to 23)
  - School/Cloud Computing/prosit 2/week07_lab_students.docx (Lab 7 Parts A and B, lab report questions)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 2.md (25:39, Lambda in the history list)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 (deploy/terraform/events.tf, aws_lambda_function.event)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (backend/lambda_handler.py; README.md migration notes and honest status)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-2 (learnings/infra.md, serverless fit paragraph)
  - aws.amazon.com/lambda/pricing/ (request and GB-second prices, free tier, 1 ms rounding, init code billed)
  - docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html (timeout, memory, concurrency, payload)
  - aws.amazon.com/ec2/pricing/on-demand/ (c7g.medium and t4g.small, US East)
  - docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html (cold starts, static initialisation)
  - docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html (30-second integration timeout)
  - aws.amazon.com/api-gateway/pricing/ (HTTP APIs)
---

# Serverless and functions as a service

## What you'll learn

What "serverless" means, how functions run when an event arrives, and how pay-per-use billing works, with real prices. Also cold starts, limits, when serverless is the wrong choice, and lock-in.

## Before you start

It helps to know the service models (IaaS, PaaS, SaaS) from [Service and deployment models](../01-cloud-foundations/02-service-and-deployment-models.md). For who patches what, see [Security goals and shared responsibility](../06-cloud-security/01-security-goals-and-shared-responsibility.md).

## A server that waits all term

A day secondary school in Takoradi puts its results and fees online. The IT teacher rents a small cloud server and leaves it running, so parents can check a child's results or what's still owed.

For about three days at the end of each term, hundreds of parents arrive at once and the server falls over twice. For the other eleven weeks it handles a few dozen requests a day. The school pays for every hour either way. The teacher also patches it and restarts it when it hangs.

What the school wants is the opposite deal: pay only when a parent asks for something, and have more copies appear by themselves on results day. Is there a way to run code like that, and what's the catch?

## What serverless means

Almost all of the school's bill pays for a machine sitting idle. **Serverless** flips that: the code still runs on someone's machines, but the provider picks them, starts more when parents pile in, patches them and puts them away afterwards. The school pays only while its code is running.

The best-known form is **functions as a service (FaaS)**. You write one function, upload it, and tell the platform which event should start it. The main platforms are AWS Lambda, Azure Functions and Google's Cloud Run functions (once called Cloud Functions).

## Functions start when something happens

A function sleeps until an **event** arrives: a record that something happened. Whatever sends it is the **trigger**. Three triggers cover what the Takoradi school needs.

```mermaid
flowchart LR
    P[Parent's phone] -->|HTTPS request| G[API Gateway]
    G --> F1[fees function]
    C[Schedule: 6pm every Friday] --> F2[reminder function]
    T[Teacher uploads results.csv] --> S[(File storage bucket)]
    S -->|new file event| F3[report card function]
    F3 --> R[(Report cards bucket)]
```

A parent opening the fees page sends a web request. An **API gateway** (a managed front door that takes HTTPS requests from the internet and passes each one to the right function) turns the request into an event and calls the fees function.

Every Friday at 6pm the school wants to text parents whose fees are overdue, so the second trigger is a schedule. A scheduler (on AWS, EventBridge Scheduler) fires an event at that time and the reminder function runs.

The third is a file upload. A teacher puts `results.csv` in a storage bucket (AWS's is S3), and the bucket sends an event saying a new file arrived, and a function turns each row into a PDF report card in a second bucket.

Write the report cards to a different bucket. If the function writes into the bucket it listens to, each PDF starts the function again, and the loop runs until someone notices the bill.

A fourth common trigger, a message landing in a queue, is the subject of [Event-driven design](02-event-driven-design.md).

## What a function looks like

Here is the fees function for AWS Lambda in Python. Lambda calls `handler` with `event` (what happened, such as a request's path and body) and `context` (facts about this run).

```python
import json

# Init phase: runs once per cold start, then warm calls reuse it
FEES_OWED = {"TDS-0412": 350.00, "TDS-0977": 0.00}  # stands in for a database
calls = 0

def handler(event, context):
    global calls
    calls += 1
    student = event["pathParameters"]["student_id"]
    if student not in FEES_OWED:
        return {"statusCode": 404, "body": json.dumps({"error": "unknown student"})}
    body = {"student": student, "owed_cedis": FEES_OWED[student], "call_in_this_copy": calls}
    return {"statusCode": 200, "body": json.dumps(body)}

# Try it on your laptop with fake API Gateway events
if __name__ == "__main__":
    for sid in ["TDS-0412", "TDS-0977", "TDS-9999"]:
        print(handler({"pathParameters": {"student_id": sid}}, None))

# {'statusCode': 200, 'body': '{"student": "TDS-0412", "owed_cedis": 350.0, "call_in_this_copy": 1}'}
# {'statusCode': 200, 'body': '{"student": "TDS-0977", "owed_cedis": 0.0, "call_in_this_copy": 2}'}
# {'statusCode': 404, 'body': '{"error": "unknown student"}'}
```

`call_in_this_copy` counts up because the same copy was reused. On results day there might be forty copies, each with its own count, and any can vanish at any moment, so anything that must last goes in a database.

## Paying per use

A function's bill has two parts. There's a small charge for each request, and a charge for duration: how long it ran, multiplied by how much memory you gave it. Duration is counted in **GB-seconds**. One GB of memory for one second is 1 GB-second, so a run with 256 MB that takes 200 milliseconds uses \( 0.25 \times 0.2 = 0.05 \) GB-seconds. Multiply by the number of requests to get the month's total.

On AWS's pricing page in December 2026, for x86 functions in US East (N. Virginia), Lambda charges \$0.20 per million requests and \$16.6667 per million GB-seconds, with each run rounded up to the nearest millisecond. Functions on Arm processors cost 20% less per GB-second (\$13.3334 per million). Every month the first 1 million requests and 400,000 GB-seconds are free. Prices change and differ by region, so check the page before you plan a budget.

One detail is easy to miss: the time spent running your setup code (the part outside the handler) is billed too, not only the handler.

### A worked example

```python
# AWS Lambda prices, US East (N. Virginia), x86, checked December 2026
PER_REQUEST = 0.20 / 1_000_000      # dollars per request
PER_GB_SECOND = 16.6667 / 1_000_000 # dollars per GB-second
FREE_REQUESTS = 1_000_000           # free each month
FREE_GB_SECONDS = 400_000           # free each month

def lambda_bill(requests, memory_mb, avg_ms, free_tier=True):
    gb_seconds = requests * (memory_mb / 1024) * (avg_ms / 1000)
    paid_requests, paid_gbs = requests, gb_seconds
    if free_tier:
        paid_requests = max(0, requests - FREE_REQUESTS)
        paid_gbs = max(0, gb_seconds - FREE_GB_SECONDS)
    cost = paid_requests * PER_REQUEST + paid_gbs * PER_GB_SECOND
    return gb_seconds, round(cost, 2)

# 1. One school's results portal: 60,000 requests a month
print(lambda_bill(60_000, 256, 200))
print(lambda_bill(60_000, 256, 200, free_tier=False))

# 2. Every school in the region: 20 million requests a month
print(lambda_bill(20_000_000, 512, 120))

# 3. A function kept busy every second of a 730-hour month at 1 GB
busy_seconds = 730 * 3600
print(round(busy_seconds * 1 * PER_GB_SECOND, 2))

# (3000.0, 0.0)
# (3000.0, 0.06)
# (1200000.0, 17.13)
# 43.8
```

Case 1 is the Takoradi school: 3,000 GB-seconds, inside the free tier, and only 6 cents without it. The `t4g.small` server it replaces (2 GB, \$0.0168 an hour in the same region) costs about \$12.26 for a 730-hour month, busy or not.

Case 2, a service for every school in the region, costs \$17.13 for Lambda. Add the front door: API Gateway's HTTP APIs cost \$1.00 per million requests, so another \$20 a month once any free tier or credits run out.

Case 3 is the trap. A function busy every second of the month at 1 GB costs \$43.80 in duration alone, before request charges. A `c7g.medium` server, with one full processor of its own and 2 GB, costs \$0.0363 an hour, about \$26.50 for 730 hours.

The slides warned that scary bills come from mistakes, not the base price: a function retrying bad input forever, or a trigger firing far more often than intended (like the report card loop).

## Cold starts

When an event arrives and no copy of your function is ready, the platform has to make one. First comes the init phase: it starts a fresh, isolated environment, loads your code and its libraries, and runs everything outside the handler once. Then the invoke phase runs the handler on the event. If another event arrives soon, the same copy (now called warm) runs the handler again and skips init. After a while with no events, the platform shuts the copy down, and the next event pays for init again.

A run that has to go through init first is a **cold start**. AWS says cold starts take from under 100 ms to over 1 second, and typically happen in under 1% of calls. A function that's called rarely is the exception: its copies keep getting thrown away, so far more of its calls start cold. Group 3's lab functions, called only a handful of times, started cold on 4 of their 9 runs.

AWS names what makes init slow: a big package (all the libraries and dependencies you bundle), a lot of setup code, and libraries that are slow to set up their connections to other services. So:

- Do one-off work (creating the SMS provider's client, reading the fees table, fetching secrets) outside the handler, so warm runs reuse it. `FEES_OWED` in the example is set up there.
- Don't bundle libraries you don't call.
- For the few paths where delay hurts, AWS sells **provisioned concurrency**: copies kept warm all the time. You pay for them whether they're used or not, which takes back part of the serverless deal.

## Limits to design around

These are AWS Lambda's, from its quotas page in December 2026.

| Limit | AWS Lambda |
|---|---|
| Longest single run (timeout) | 30 minutes (1,800 seconds); you set your own, from 1 second up |
| Memory | 128 MB to 10,240 MB; CPU grows with memory, about one full CPU at 1,769 MB |
| Request or reply size (web requests) | 6 MB each |
| Copies running at once, per region | 1,000 by default; new accounts start lower |

The week 7 slides gave a 15-minute timeout; AWS has since doubled it. Set your own timeout close to how long the job should take, so a stuck call can't run (and bill) for half an hour. A function behind an API Gateway HTTP API has a tighter fence anyway: the gateway gives up after 30 seconds.

Memory is also your CPU dial: doubling it sometimes halves the run time, so the bill barely moves. Measure a few sizes.

The copies limit is shared by every function in the account and region. If one function eats it all, the others get **throttled**: turned away until a copy is free. You can reserve copies for an important function or cap a minor one.

## When not to use it

Case 3 is the first warning sign: code that's busy all day is cheaper on a rented server. Length is the second. Say the regional education office wants to recompute every student's ranking across all its schools each night, and the job takes three hours. No Lambda run can last past 30 minutes, so you'd have to chop it up and stitch the results together. A container that starts at midnight, runs the job and stops is simpler.

The third is how each request must be answered. Group 3 moved their booking side jobs to functions but kept their patient-record API on two always-on servers: every request there needs a fast answer and a database transaction, which they found simpler in one long-running service than in functions that often start cold. That split is common: the main app on servers or containers, the bursty side jobs on functions.

## Lock-in

The fees function only runs on Lambda as written. The `handler(event, context)` shape, the `event` layout, the triggers and the permissions are all AWS's, so functions are one of the easiest places to slide into [vendor lock-in](../01-cloud-foundations/02-service-and-deployment-models.md#getting-stuck-vendor-lock-in).

You can keep it small. Put the real work in plain code that knows nothing about Lambda, and keep the handler thin: read the event, call that code, shape the reply. Then the real work runs anywhere, including your tests, and moving providers means rewriting a few lines of handler.

The slides' advice: pick the function platform that matches the cloud your team already chose, rather than reopening that choice for every new service.

## In the course

Serverless was never lectured on record. Week 7, around the mid-semester break, has no recording, so we learnt it from the slides and Lab 7 (Lambda got one line in the first week's history of computing). The second prosit was telehealth for rural health workers. In Lab 7, booking an appointment published one event that two functions picked up: a reminder for the patient and a notice for the specialist. The lab report asked what we moved to serverless and one thing we deliberately didn't.

- Group 1's two Lab 7 functions run Python 3.12 on Arm with 128 MB and a 10-second timeout. Their account's Lambda limit was 10, and AWS keeps 10 unreserved, so they reserved none; each function's trigger caps it at 5 copies instead. [Group 1's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's work on the farmer platform isn't public. Their telehealth README says the SMS reminder Lambda isn't built yet: for now the reminder job runs inside the API. The handler they wrote loads secrets once, in the init phase, and calls the same `reminders.py` code. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3 measured their two functions in a live run: each did 1 to 20 ms of work using at most 32 MB, and 4 of 9 runs per function started cold. That, and the API decision above, went into their answer to the lab report question. [Group 3's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-2)

## Revision

**Key points**

- Serverless means the provider runs, scales and patches the servers, and you pay for the work done, not for idle time.
- A function sleeps until a trigger sends it an event: a web request through an API gateway, a schedule, a file landing in storage, a message in a queue.
- Lambda bills per request plus GB-seconds (memory × time). Bursty, light work is often free or pennies; steady, heavy work is cheaper on a rented server.
- A cold start is the init a new copy must go through; put slow setup outside the handler and keep packages small. Functions also live inside a timeout, a memory range and a shared limit on copies.
- Keep provider-specific code in a thin handler to limit lock-in.

**Definitions**

- **Serverless**: running code where the provider manages the servers and scaling, billed per use.
- **Functions as a service (FaaS)**: serverless computing where you upload single functions that run in response to events.
- **API gateway**: a managed front door that turns HTTPS requests into events for functions.
- **GB-second**: one gigabyte of memory used for one second; the unit of function duration billing.
- **Cold start**: a run that must first set up a fresh copy of the function (the init phase).
- **Provisioned concurrency**: copies kept warm all the time, for a fixed fee.

**Practice questions**

1. A clinic's booking function gets 3 million requests a month, uses 512 MB and runs for 250 ms on average. Using the prices in this lesson (with the free tier), what is the monthly Lambda bill?

    ??? note "Answer"
        GB-seconds: \( 3{,}000{,}000 \times 0.5 \times 0.25 = 375{,}000 \), which is under the free 400,000, so duration costs nothing. Requests: 3 million minus 1 million free leaves 2 million, at \$0.20 per million, so \$0.40 a month.

2. A team's report function opens a new database connection at the top of the handler and closes it at the end. Users complain every request is slow, even when traffic is steady. What would you change, and why does it help?

    ??? note "Answer"
        Open the connection outside the handler, in the init phase, so it's made once per copy and warm runs reuse it. As written, every run pays the connection cost, warm or cold. (If many copies run at once, also check the database can take that many connections.)

3. A weather startup wants to run a service that reads sensor data from 2,000 stations every second, all day, and keeps a live connection to each. Someone suggests Lambda "because it's cheaper". Do you agree?

    ??? note "Answer"
        No. The load is steady around the clock, so pay-per-use loses to a rented server or container (case 3), and functions can't hold long-lived connections open. Functions might still suit side jobs, like an alert text when a reading crosses a line.

## Further reading

- [What is AWS Lambda?](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html), AWS's free guide to functions, triggers and the handler
- [AWS Lambda pricing](https://aws.amazon.com/lambda/pricing/), the current prices and free tier, with worked examples
- [Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html), the current timeout, memory and concurrency limits
- [Understanding the Lambda execution environment lifecycle](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html), the init, invoke and shutdown phases in detail
- [Azure Functions overview](https://learn.microsoft.com/en-us/azure/azure-functions/functions-overview), Microsoft's version of the same idea
- [Cloud Run functions](https://cloud.google.com/functions/docs), Google's function platform
