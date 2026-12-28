---
title: "DevOps and CI/CD pipelines"
course: cloud-computing
topic: devops-and-automation
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 4.md (41:14 to 45:24, DevOps and why CI/CD exists)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 13.md (42:46, CI/CD mentioned while discussing drift)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 infra/modules/compute/main.tf (falls back to latest)
  - School/Cloud Computing/prosit 2/week09_lab_Students.docx (Lab 9 Parts A to C and the homework extension on blue/green)
  - School/lessons/cloud-taught.md (CI/CD taught in Lab 9, light in lecture)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (.github/workflows/deploy.yml)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (.github/workflows/tests.yml)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (.github/workflows/deploy.yml, infra/README.md Rollback section)
  - docs.github.com (workflow syntax, environments and required reviewers, protected branches and required status checks)
  - martinfowler.com/articles/continuousIntegration.html
  - sre.google/sre-book/release-engineering/
---

# DevOps and CI/CD pipelines

## What you'll learn

What DevOps means in plain words, what continuous integration and continuous delivery do, the usual stages of a pipeline, and how teams test a release on staging, roll it back, or release it to a few users first. You'll read a short GitHub Actions workflow that does all of it.

## Before you start

[Virtual machines and containers](../03-containers-and-microservices/01-virtual-machines-and-containers.md), since most pipelines build a container image. Know what a Git commit, branch and push are.

## An evening release

A Techiman team runs a ticket-booking app for intercity buses. Evenings are their busiest time: students heading home, traders heading to Kumasi.

At 5 pm, Kofi finishes a change to how seat prices are worked out. It works on his laptop. He connects to the server, copies the new files across and restarts the app.

By 5:20 nobody can pay. His laptop had a newer version of one library than the server, and the payment page now crashes on every request. Kofi can't remember which files he copied, so he can't put the old ones back. The app is down for two hours.

How do big companies change their apps many times a day without nights like Kofi's?

## What DevOps means

Two groups used to run an app. **Developers** wrote the code and wanted to ship features quickly. **Operations** (the IT people who run the servers) wanted the app to stay up, so they were wary of every change.

**DevOps** joins the two jobs. The same team writes the code and looks after it in production, so they care about both speed and staying up. In practice that means shipping small changes often and automating every step a person used to do by hand. The tools for that are called **CI/CD**, short for continuous integration and continuous delivery (or deployment).

We met this only briefly in class: a few minutes in the containers lecture. The point made there explains why CI/CD exists. You don't patch a running container; you fix the code, build a new image and redeploy. That only works if building and redeploying are cheap and safe, which means automated.

## Continuous integration: every push builds and tests

Kofi's change was only ever tested on his laptop. **Continuous integration (CI)** means every change is merged into the shared code often (at least daily) and, on every push, a server builds the app and runs the tests. If anything fails, the team knows within minutes, while the change is still small.

A **CI service** such as GitHub Actions runs these steps. You describe them in a file kept in the repository, and the service runs them on a fresh machine every time. That fresh machine is the point: the code has to work with only what the repository says it needs, so Kofi's newer library would have shown up there.

A typical CI run for the bus app does this:

1. Check out the code.
2. Install the exact library versions listed in the repository.
3. **Lint** the code: a tool reads it, without running it, and flags mistakes such as an unused variable.
4. Run the **unit tests** (small tests that check one function at a time).
5. Build the container image.

If any step fails, the run stops and goes red.

## Branch protection: the red cross has to mean something

A red cross is only a warning if people can merge anyway. So teams turn on **branch protection** for the main branch. On GitHub, two rules do most of the work:

- Require a pull request before merging. Nobody pushes straight to `main`. Every change goes through a pull request (a request to merge one branch into another), which a teammate reviews.
- Require status checks to pass. You name the CI jobs that must be green, and GitHub greys out the merge button until they are.

Now a broken test blocks the merge.

## Continuous delivery or continuous deployment

CI ends with a tested image. "CD", getting it to users, has two meanings that people mix up:

| | Continuous delivery | Continuous deployment |
|---|---|---|
| After tests pass | The release is ready to go at any time | The release goes to production straight away |
| Who decides when | A person presses a button or approves | No one; passing the checks is the decision |
| Good for | Apps where someone must sign off (health, money) | Teams with very strong tests and monitoring |

In both, the release itself is automatic. The difference is whether a human approval sits in front of production. We built continuous delivery in the lab.

## The stages of a pipeline

A **pipeline** is the whole chain of automatic steps from a push to a running release. Each stage only starts if the one before it passed:

```mermaid
flowchart LR
  P[Push or pull request] --> L[Lint and unit tests]
  L --> B[Build image, tagged with the commit ID]
  B --> S[Deploy to staging]
  S --> ST[Smoke test staging]
  ST --> A{Approve?}
  A -->|yes| PR[Deploy to production]
  PR --> SP[Smoke test production]
  SP -->|fails| RB[Roll back]
```

The image is tagged with the commit ID (the long code Git gives every commit, called the SHA). The image that passed on staging is the exact image that goes to production, with nothing rebuilt in between.

Most pipelines also run a **secret scan**, which fails the build if a commit holds a password or key. The [encryption and secrets lesson](../06-cloud-security/03-encryption-and-secrets.md#secrets-stay-out-of-code) covers why and how, so it isn't repeated here.

The deploy jobs need permission to change your cloud account. Don't paste a cloud access key into the repository's settings for this. Use short-lived credentials through OIDC, as the [IAM and least privilege lesson](../06-cloud-security/02-identity-and-least-privilege.md#short-lived-credentials-for-deploy-pipelines) shows.

## Staging: a rehearsal before the real thing

**Production** is the app real customers use. **Staging** is a copy of it that only the team uses: same image, same kind of servers and database, same settings, but with test data and a different web address.

Staging checks what unit tests can't: does the whole app start with the real settings, reach the database and load the payment page? The closer staging is to production, the more it catches.

Right after each deploy, the pipeline runs a **smoke test**: a quick check that the app is alive, such as calling its health address (`/health`) and expecting a 200 OK (the code a web server sends back when a request worked). It doesn't prove the app is correct, only that it started and can answer.

## When a release goes wrong anyway

Some bugs only show up with real users, so every pipeline needs a way back. A **rollback** puts the last good version back.

If every release is an image tagged with its commit ID, a rollback is just "deploy the previous tag again". Kofi's two-hour outage becomes a few minutes. Some teams make it automatic: if the smoke test fails, the pipeline puts the previous image back.

One caution: rollbacks are easy for code and hard for data. If the new release changed the database (say it renamed a column), the old code may not work with the new database. Teams avoid this by making database changes in small steps the old code can live with, such as adding the new column first and removing the old one in a later release.

Two ways of releasing make rolling back even quicker.

**Blue/green deployment** keeps two full copies of production. Blue runs the current version and gets all the traffic. You deploy the new version to green, test it there, then switch the [load balancer](../05-networking/02-load-balancers-and-cdns.md) (the front door that spreads requests across servers) to send traffic to green. If something goes wrong, you switch back to blue in seconds, because blue is still running. The cost is two copies while you release.

**Canary release** sends a small share of users to the new version first, say 5%, and watches the error rate and response time. If they look normal, you raise the share step by step. If not, you pull the 5% back.

## A small GitHub Actions workflow

Here is a pipeline for the bus app, a small Python web service. GitHub Actions reads YAML files (a plain-text format for settings, where indentation shows what belongs to what) in a repository's `.github/workflows/` folder. This one is illustrative: the YAML is valid, but `deploy.sh` stands in for your own deploy commands, and the web addresses are made up.

```yaml
# .github/workflows/ci-cd.yml
name: ci-cd

on:
  pull_request:          # CI on every pull request
  push:
    branches: [main]     # CI and deploy after a merge to main

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt ruff pytest
      - name: Lint
        run: ruff check .
      - name: Unit tests
        run: pytest

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - name: Build the image, tagged with the commit ID
        run: docker build -t tickets-api:${{ github.sha }} .

  deploy-staging:
    needs: build
    if: github.event_name == 'push'   # never deploy from a pull request
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - uses: actions/checkout@v7
      - run: ./deploy.sh staging ${{ github.sha }}
      - name: Smoke test
        run: curl --fail --retry 10 --retry-delay 3 --retry-all-errors https://staging.tickets.example.com/health

  deploy-production:
    needs: deploy-staging
    runs-on: ubuntu-latest
    environment: production           # waits here until a reviewer approves
    steps:
      - uses: actions/checkout@v7
      - run: ./deploy.sh production ${{ github.sha }}
      - name: Smoke test
        run: curl --fail --retry 10 --retry-delay 3 --retry-all-errors https://tickets.example.com/health
```

Left out on purpose: a real build job would also push the image to a registry (a store for images) so the deploy jobs can pull it. Reading it from the top:

- Each item under `jobs` runs on its own fresh machine. `needs` makes them run in order, and a failed job stops everything after it.
- `${{ github.sha }}` is the commit ID, so every job uses the same tag.
- On a pull request, only `test` and `build` run, because of the `if` line on `deploy-staging`.
- `environment: production` points at a GitHub **environment**, a named target you set up under the repository's Settings. Give it **required reviewers** (on a free account this works only in a public repository) and the job pauses until one of them clicks approve. That pause is what makes this continuous delivery and not continuous deployment.
- `curl --fail` turns the job red if the page doesn't return success; the retries give the new version time to start.

To roll back, run `./deploy.sh production <previous SHA>`, or add a manual trigger (`workflow_dispatch`) that takes a tag.

## In the course

CI/CD never got a lecture of its own. Apart from those few minutes on DevOps early on, and a passing mention in the security and Terraform seminar (automated checks stop hand edits slipping into production), we learnt it in Lab 9, the last lab of the second prosit, which was telehealth for rural health workers. The lab asked each team to build a pipeline that built and tested their service on every push, ran a secret scan and paused for a human approval before deploying. The lab then had us prove each guard worked: break a test on purpose and watch the pipeline go red, commit a fake key on purpose and watch the scan catch it. Blue/green deployment was an optional homework task.

- Group 1's farmer platform deploys automatically to staging on a push to the `staging` branch, and to production on a push to `main`, where the workflow says it pauses for the DevOps lead's approval. After starting the new containers, the deploy script checks the app's health address up to 40 times, 3 seconds apart. If it never answers, the script starts the previous image tag again, if there is one, and marks the deploy as failed. A manual run can also redeploy any older tag. [Group 1's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's telehealth app runs its tests on every push and every pull request. The frontend job runs lint, then the tests, then the build. A separate job checks every library against public lists of known security holes: `pip-audit` for the backend, and `npm audit` for the frontend, which fails on high and critical ones. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3's farmer platform deploys only from `main`. It replaces its servers with new ones without letting healthy servers drop below 100% of the normal number, then smoke-tests the live API's `/health` and `/ready` addresses, up to 20 tries each, 3 seconds apart; a failure marks the deploy red. Their pipeline stores the commit ID in a setting the servers read when they start, so their README documents rollback as two commands: point that setting at the last good commit and replace the servers. An older line in the same README still lists `:latest` as a known gap, and a server falls back to `latest` if it can't read the setting. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- DevOps puts building an app and running it in the same team's hands, with small, frequent, automated releases.
- CI builds and tests every push on a clean machine. Branch protection with required checks makes a failed check block the merge.
- Continuous delivery keeps every passing build ready and lets a person approve the release; continuous deployment releases it with no human step.
- Tag images with the commit ID and promote that same image from staging to production. Smoke-test after every deploy.
- A rollback redeploys the last good tag. Blue/green and canary releases make going back quicker and limit how many users see a bad release.

**Definitions**

- **DevOps**: a way of working where the same team builds the software and runs it in production.
- **Continuous integration (CI)**: merging changes often and building and testing every one automatically.
- **Continuous delivery**: every change that passes the pipeline is ready to release, and a person decides when.
- **Continuous deployment**: every change that passes the pipeline goes to production automatically.
- **Branch protection**: rules that stop changes reaching a branch unless they meet conditions, such as passing checks.
- **Staging**: a private copy of production used to test a release before real users get it.
- **Smoke test**: a quick check after a deploy that the app started and answers.
- **Rollback**: putting the last good version back after a bad release.
- **Blue/green deployment** / **canary release**: switching traffic between two copies of production; or trying a new version on a few users first.

**Practice questions**

1. A team's CI runs on every pull request and often goes red, but people merge anyway "because the test is flaky". Last week a real bug got through. What setting would have stopped it, and what else should they fix?

    ??? note "Answer"
        Branch protection on `main` with the CI job as a required status check, so the merge button stays disabled until it's green. They should also fix or remove the flaky test. A test that fails at random teaches people to ignore red.

2. A clinic booking app deploys to production automatically whenever tests pass. The health director wants someone to sign off every release. Is that still CI/CD? What changes in the pipeline?

    ??? note "Answer"
        Yes. It moves from continuous deployment to continuous delivery. The production deploy job targets an environment with a required reviewer, so it pauses until someone approves. Everything else stays the same.

3. A new release passes its smoke test, but ten minutes later users report that receipts show the wrong totals. The release also renamed a database column. Why might "deploy the previous image tag" not be enough, and how could blue/green or canary have helped?

    ??? note "Answer"
        The old code expects the old column name, so after a rollback it may fail against the changed database. The rename should have been done in steps: add the new column, move the code over, drop the old column in a later release. A canary would have shown the wrong totals to a small share of users first. Blue/green would let them switch traffic back in seconds, but both copies usually share one database, so the column still needs the step-by-step change.

## Further reading

- [Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html), Martin Fowler's long, readable article on why and how teams integrate often
- [Release engineering](https://sre.google/sre-book/release-engineering/), a chapter of Google's free Site Reliability Engineering book on how Google builds and releases software
- [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), the reference for every key in the example above
- [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), GitHub's guide to environments and required reviewers
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), including required status checks
- [Blue/green deployments on AWS](https://docs.aws.amazon.com/whitepapers/latest/blue-green-deployments/welcome.html), AWS's whitepaper on blue/green
