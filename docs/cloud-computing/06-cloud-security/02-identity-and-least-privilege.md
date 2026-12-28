---
title: "IAM and least privilege"
course: cloud-computing
topic: cloud-security
order: 2
video: {type: mixed, youtube: null}
sources:
  - School/Cloud Computing/lectures/week06_lecture.pptx (slides 7 to 10, 14 and 15)
  - School/Cloud Computing/Complete/prosit 1/week01_lab.docx (Lab 1, MFA on the root account and an IAM user for daily work)
  - School/Cloud Computing/prosit 2/week06_lab_Students.docx (Lab 6, Part A)
  - School/Cloud Computing/Student_Pack/04_Cloud_Security_and_Terraform_Slides.pptx (slides 9, 10 and 42)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 13.md (29:00 to 29:16, 32:09 to 32:26)
  - docs.aws.amazon.com/IAM/latest/UserGuide (best practices, roles, policy evaluation logic, root user)
  - docs.github.com OpenID Connect in GitHub Actions
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 (deploy/terraform/iam.tf, deploy/verify/verify_least_privilege.sh)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-2 (README.md section 5 and the security table; backend/auth.py require_role)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (infra/modules/cicd/main.tf, OIDC trust condition)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-2 (infra/modules/cicd/main.tf, OIDC trust condition)
---

# IAM and least privilege

## What you'll learn

How a cloud account decides who may do what, why each person and program should get only the permissions its job needs, and how servers and deploy pipelines can get short-lived credentials instead of keys that sit in a file forever.

## Before you start

Read [security goals and who is responsible for what](./01-security-goals-and-shared-responsibility.md) first. It explains which parts of security are yours; deciding who can touch your resources is one of them. [VPCs, subnets and CIDR](../05-networking/01-vpcs-subnets-and-cidr.md) covers security groups, the network side of the same question.

## One key that opens every door

A microfinance company with six branches around Sunyani builds an app for its loan officers. Officers photograph each applicant's Ghana Card and the app keeps the scan. The owner created the cloud account, so her login can do anything in it. When the app's server needs to save scans to storage, the quickest fix is to make an access key for her login and paste it into the server's settings file. It works.

Six months later, an attacker sends a crafted image to the library the app uses to shrink photos, and a hole in it lets them run commands on the server. The key in the settings file can do whatever the owner can. So they download every ID card scan, delete the loans database and its backups, create a login to come back later, and start fifty large servers to mine cryptocurrency on the company's card.

The bug was bad luck. Everything after it came from a server holding a key that could do everything. So how much should each person and each program be allowed to do, and how should they prove who they are?

## Who's asking, and what may they do

**Identity and access management (IAM)** is the part of a cloud account that checks two things about every request: who is making it, and whether they're allowed to do it. The first is called authentication and the second authorisation. Every click in the web console and every command from a script is a request to the provider's API (the set of commands programs use to talk to it), so IAM sees all of them.

On AWS, the pieces are:

- A **user** is a long-term identity for one person. It can have a password for the console and access keys (an ID and a secret, like a username and password for scripts) for the command line.
- A **group** is a set of users who get the same permissions. Put the company's two developers in a `developers` group and give the permissions once; when someone leaves, take them out.
- A **role** is an identity with no password and no long-term keys. Someone or something you trust takes on the role for a while and receives temporary credentials.
- A **policy** is a JSON document (JSON is a plain-text format of names and values) that lists what is allowed or denied. You attach policies to users, groups or roles.

A role carries two policies. Its **trust policy** lists who can step into the role, such as the EC2 service or a GitHub Actions job from one repository. Its **permissions policy** lists the actions open to whoever is in it.

### The root user and MFA

When you open an AWS account, the email address and password you sign up with become the **root user**. It can do everything, including close the account and change the billing details, and no IAM policy can limit it.

So check MFA is on for root (AWS now requires it on most accounts), never create access keys for it, and do daily work as a separate identity.

**Multi-factor authentication (MFA)** means signing in needs your password plus proof that you hold something: a six-digit code from an authenticator app on your phone that changes every 30 seconds, or a hardware key you plug in or tap. A password leaked in a phishing email is then not enough on its own.

## Reading a policy

Here is a short policy for the company's server. It's illustrative, with a made-up bucket name, but valid JSON.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "IdCardScansOnly",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::example-loans-media/id-scans/*"
    }
  ]
}
```

`Version` is the policy language version (`2012-10-17` is the current one, not a date to update). Each statement has an `Effect` (allow or deny), the `Action`s it covers, written as service and action (`s3:GetObject` means "read a file from S3 storage"), and the `Resource`s it applies to. The resource here is every file under `id-scans/` in one bucket. `Sid` is a label.

The server can't list the bucket, delete scans, touch other buckets, start servers or create logins.

That works because IAM starts from no. AWS checks a request like this:

```mermaid
flowchart TD
    R[A request arrives] --> D{Does any policy<br/>explicitly deny it?}
    D -- yes --> X[Denied]
    D -- no --> A{Does a policy on the identity<br/>or the resource allow it?}
    A -- yes --> OK[Allowed]
    A -- no --> X2[Denied by default]
```

Bigger setups add guardrails (permissions boundaries, organisation service control policies) that cap what an allow can grant; see the policy evaluation page in Further reading. Most of your safety comes from leaving things out. The opposite is `"Action": "*"` with `"Resource": "*"`, every action on everything. That's AWS's ready-made `AdministratorAccess` policy. The owner's key in the opening story could do that, and more.

## Least privilege

The **principle of least privilege** says every identity gets only the permissions its job needs, and only for as long as it needs them.

Give the company's server the policy above and replay the break-in. The attacker still gets in through the photo bug and can read and write ID card scans. But they can't delete the database, can't make themselves a login, and can't start a single server on the company's bill. The reach of a stolen identity is called its **blast radius**; least privilege keeps it small.

In practice:

1. Write what the job does in plain words ("save a scan", "read a scan"), then find the matching IAM actions.
2. Name the exact resources: one bucket, one folder, one secret. Use `*` only for the few actions AWS won't let you limit to a resource.
3. Give each job its own identity. The web server and the deploy pipeline get separate roles.
4. Prove it both ways: run one action that should work and one that shouldn't, and check that AWS refuses the second.
5. When something breaks, find the exact action that was refused (the error message names it) and add only that one. Don't go back to `*`.

## Roles for servers and functions

The wrong way to give a program access is a long-term access key in a settings file or the code. It never expires, and sooner or later it gets copied somewhere it shouldn't be. [Encryption and secrets](./03-encryption-and-secrets.md) covers secrets you can't avoid; for AWS access, the better answer is no key at all.

Attach a role instead. On AWS:

- an EC2 virtual machine gets a role through an **instance profile**, a small wrapper that ties one role to the machine;
- a container running on ECS gets a **task role**;
- a Lambda function gets an **execution role**.

The role's trust policy lets that AWS service take it on. The platform fetches temporary credentials from AWS and renews them before they run out, and the AWS SDK (the library your code uses to call AWS) picks them up, so `boto3.client("s3")` in Python works with no key in sight. If the server is broken into, the attacker can use that role's rights, and only those, while they control the machine; credentials they copy away stop working once AWS rotates them. Azure calls this a managed identity; Google Cloud attaches a service account.

## Short-lived credentials for deploy pipelines

A deploy pipeline needs to reach your cloud account too. Most teams use continuous integration (CI), a service such as GitHub Actions that builds, tests and deploys code on every push. The old way was an IAM user like `github-deployer` with an access key pasted into the repository's secrets. That key works from anywhere, forever, for anyone who gets it.

The better way uses **OpenID Connect (OIDC)**, a standard for one system to vouch for who someone is (it's what "Sign in with Google" uses). GitHub Actions can give each job a signed token that says, in effect, "this is a job from repository X, on branch main". You tell AWS once to trust GitHub's tokens. The token goes to AWS STS (Security Token Service), the part of AWS that gives out temporary credentials:

```mermaid
sequenceDiagram
    participant J as GitHub Actions job
    participant G as GitHub's token service
    participant S as AWS STS
    participant C as Your AWS resources
    J->>G: Ask for a signed token
    G-->>J: Token: repo, branch, audience
    J->>S: Swap this token for the deploy role
    S->>S: Check the role's trust policy
    S-->>J: Temporary credentials (1 hour by default)
    J->>C: Push the new version
```

Nothing secret is stored in GitHub. The workflow only needs the role's ARN, its full address in AWS, which isn't a secret. Here's an illustrative workflow (valid YAML; the bucket and variable names are made up):

```yaml
name: deploy
on:
  push:
    branches: [main]
permissions:
  id-token: write   # lets the job ask GitHub for an OIDC token
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ vars.DEPLOY_ROLE }}
          aws-region: eu-west-1
      - run: aws s3 sync ./site s3://example-loans-site
```

The care goes into the role's trust policy. The token carries a `sub` (subject) claim such as `repo:example-org/loans-app:ref:refs/heads/main`. If the trust policy accepts `repo:example-org/loans-app:*`, a job on any branch can deploy, including one someone pushed to try something out. Narrow it to `main`, or to a GitHub environment that needs a reviewer's approval (the subject then ends `environment:production`), and check the `aud` (audience) claim is `sts.amazonaws.com`. The deploy role gets least privilege too: push the new files and restart the app, but no reading the database or changing the network.

## Roles inside your app

Everything so far decides what the app's server may do in AWS, not which of the app's own users may see which records.

Inside the app you need your own access control, and the usual pattern is **role-based access control (RBAC)**: each user has a role, and each role has a set of things it may do. Back at the microfinance company, a loan officer sees only her own borrowers. A branch manager approves loans for his branch. A cashier records repayments but never sees the ID card scans. An admin who creates and disables staff accounts doesn't need to see any borrower at all.

Two rules make RBAC hold up. First, check the role on the server for every request. Anyone can send a request straight to your API, whatever buttons you hide, so the server must refuse it (usually with HTTP status 403, "forbidden"). Second, don't write your own login system: use a managed identity provider such as AWS Cognito or Auth0.

## In the course

There's no recording of the week 6 class; we learnt this from the slides and two labs. In Lab 1 each team turned on MFA for the root account and made an IAM user for daily work, with full admin rights "for now". Lab 6 took that shortcut away: each team made a separate role for its telehealth service, wrote a policy naming exact actions and resources, attached the role instead of putting keys on the server, and showed one allowed and one denied action. The later security and Terraform seminar returned to roles and trust policies for deploy roles. The first prosit was a platform for smallholder farmers; the second was telehealth for rural health workers.

- Group 1's telehealth server runs as its own role through an instance profile, so there are no access keys on the machine. Its policy names each secret, bucket, log group and image store it may use, and grants no database management actions. A script, `verify_least_privilege.sh`, checks three allowed actions and then tries to delete the database, list every bucket, list other secrets and create an IAM user, printing PASS for each only when AWS refuses it. [Group 1's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's work on the farmer platform isn't public. Their telehealth app has six roles (community health volunteer, nurse, doctor, pharmacist, a health-service officer who sees only district totals, and admin), and the backend checks the role on every request, returning 403 for the wrong one. The system admin can create, disable and re-enable staff accounts but sees no patient data. [Group 2's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-2)
- Group 3 deployed both apps from GitHub Actions through OIDC, with no AWS keys in GitHub. On the farmer platform, the deploy role's trust policy accepted `repo:<repo>:*`, so a job from any branch could take it on. On the telehealth app they narrowed it to `ref:refs/heads/main`. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1), [Group 3's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-2)

## Revision

**Key points**

- IAM checks who is asking and whether they may do this. Users are for people, groups hold users who share permissions, roles hand out temporary credentials, and policies say what's allowed.
- Everything is denied unless a policy allows it, and an explicit deny beats any allow.
- Least privilege: give each identity only the actions and resources its job needs. Prove it with one allowed and one denied action.
- Servers, containers and functions get roles, not stored keys. Deploy pipelines swap an OIDC token for temporary credentials, and the trust policy should name the repository and branch.
- Cloud IAM controls what your server may do in AWS; RBAC controls what each app user may see, checked on the server.

**Definitions**

- **Identity and access management (IAM)**: the part of a cloud account that decides who can do what to which resources.
- **Role**: an identity with no long-term keys that someone or something trusted takes on to get temporary credentials.
- **Root user**: the identity that created the account; it can do everything and no IAM policy in the account can limit it.
- **MFA**: signing in with a password plus a second proof, such as a code from your phone.
- **OIDC**: a standard that lets one system vouch for an identity with a signed token, here letting CI jobs get temporary credentials.
- **RBAC**: role-based access control, where what a user can do depends on their role in the app.

**Practice questions**

1. A nightly function reads yesterday's sales from one database table and writes a summary file into `daily-sales/` in one bucket. Its role has the `AdministratorAccess` policy because "it's only a small function". What could go wrong, and what should its permissions be instead?

    ??? note "Answer"
        If the function is broken into, the attacker gets admin rights over the whole account. Give it its own execution role that can read that one table and write files under `daily-sales/` in that one bucket (plus write its own logs). Test it with one allowed and one denied action.

2. A team's deploy role trusts GitHub tokens whose subject matches `repo:example-org/clinic-app:*`. Why is this a problem, and how would you fix it?

    ??? note "Answer"
        The `*` matches any branch, so anything pushed to a test branch can take on the deploy role and reach production without review. Narrow the condition to `repo:example-org/clinic-app:ref:refs/heads/main`, or to a protected GitHub environment that needs approval, check the audience is `sts.amazonaws.com`, and protect main so changes need a review.

3. A clinic app hides the "Delete patient" button from nurses. But the API route `DELETE /patients/{id}` has no role check of its own. A nurse copies her login token and sends that request with `curl`. What happens, and what should the server do?

    ??? note "Answer"
        The patient is deleted, because hiding a button doesn't stop anyone sending the request directly. The server must check the caller's role on that route for every request, refuse a nurse with 403 "forbidden", and log the refused attempt so someone can see it happened.

## Further reading

- [Security best practices in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html), AWS's own list, starting with temporary credentials and MFA
- [IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html), how roles, trust policies and temporary credentials work
- [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html), the full rules for how AWS decides allow or deny
- [AWS account root user](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_root-user.html), what root can do and how to protect it
- [About security hardening with OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect), GitHub's guide to deploying without stored keys
- [Broken access control](https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/), top of OWASP's 2025 list of web app risks, with ways to check permissions inside your own app
