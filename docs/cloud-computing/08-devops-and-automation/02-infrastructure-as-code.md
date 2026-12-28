---
title: "Infrastructure as code with Terraform"
course: cloud-computing
topic: devops-and-automation
order: 2
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 13.md (40:57 to 57:03)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 11.md (100:37 to 101:20, configuration drift)
  - School/Cloud Computing/Student_Pack/04_Cloud_Security_and_Terraform_Slides.pptx (slides 38, 39, 41 and 47)
  - School/Cloud Computing/prosit 2/week09_lab_Students.docx (Lab 9, Part D and troubleshooting)
  - developer.hashicorp.com/terraform (intro, state, S3 backend, modules, drift tutorial)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (deploy/terraform/database.tf, compute.tf, datalake.tf, bootstrap/main.tf)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (infra/aws/vpc.yaml, docs/deploy-aws.md)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-1 (infra/README.md, infra/backend.tf, infra/main.tf)
---

# Infrastructure as code with Terraform

## What you'll learn

Why building cloud resources by clicking through a web console stops working, and how Terraform lets you describe them in text files instead. You'll see the write, plan, apply loop, why the state file lives in shared storage with a lock, how modules build several copies of one system, what drift is, and why `terraform destroy` saves money.

## Before you start

Read [VPCs, subnets and CIDR](../05-networking/01-vpcs-subnets-and-cidr.md) first, since the examples build network pieces. [IAM and least privilege](../06-cloud-security/02-identity-and-least-privilege.md) explains the credentials Terraform runs with, and [DevOps and CI/CD pipelines](01-devops-and-ci-cd.md) covers the pipelines that can run it for you.

## The setup nobody could rebuild

A small company in Elmina runs a booking app for a cold store at the fishing harbour. Fish traders book shelf space by the day and pay by mobile money. Kwesi, the only developer, built everything on AWS by clicking through the console: a network, a database, a server, a bucket for payment receipts, and a firewall rule he opened "just for a minute" to fix something from home.

A year later the owner wants a second copy for testing. Kwesi has left for Accra. His replacement, Efua, opens the console and finds forty-odd resources with names like `test2` and `new-db-final`. Nobody wrote down which ones the app uses.

She spends two weeks rebuilding a copy by hand, picks a different database version, and a report that works in production breaks in testing. Then she finds Kwesi's firewall rule, still open to the whole internet.

How do you build cloud resources so anyone can see what exists, make a matching copy in minutes, and tear it down when it's no longer needed?

## Why clicking breaks

Building infrastructure by hand is called **click-ops**. It's fine for learning, but on a real project it fails the way Efua found:

- There's no record. The only description of the system is the system itself.
- Nobody can review a click.
- A second copy means redoing every step from memory.
- Test resources keep running, and billing, because nothing lists them.

**Infrastructure as code (IaC)** describes your servers, networks, databases and permissions in text files. A tool reads the files and calls the cloud provider's API (the commands programs use to talk to it) to make the real resources match. The files live in Git, so every change has an author and a reviewer.

## Declarative and imperative

**Imperative** means you list the steps. A shell script that runs `aws ec2 create-vpc`, then `aws ec2 create-subnet` twice, is imperative. Run it twice and you get two networks, or an error halfway through, because the script doesn't check what exists.

**Declarative** means you describe the end result, "one network with two subnets", and the tool works out the steps. Run it again with nothing changed and it does nothing. That property, where repeating a run gives the same result, is called **idempotency**.

Terraform is declarative. So is AWS CloudFormation, AWS's own tool written in YAML or JSON.

## Terraform's building blocks

**Terraform**, from HashiCorp, reads files in its own language, HCL (HashiCorp Configuration Language), and builds what they describe. It works with AWS, Azure, Google Cloud and many more. Since 2023 its licence isn't fully open source; OpenTofu is an open-source fork that still works almost the same way.

The pieces:

- A **provider** is a plugin that turns your HCL into API calls for one service, such as `aws`.
- A **resource** is one thing you want to exist: a subnet, a server, a bucket.
- A **variable** is an input you can change without editing the files. An **output** is a value Terraform hands back after building, such as a server's address.
- A **module** is a folder of Terraform files you can reuse, like a function.
- The **state** is Terraform's record of which real resource each block belongs to.

Here's a short illustrative file for the cold-store app. It passes `terraform validate`, but the names are made up.

```hcl
terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "eu-west-1"
}

variable "environment" {
  type        = string
  description = "staging or production"
}

resource "aws_s3_bucket" "receipts" {
  bucket = "example-coldstore-receipts-${var.environment}"
}

resource "aws_s3_bucket_versioning" "receipts" {
  bucket = aws_s3_bucket.receipts.id

  versioning_configuration {
    status = "Enabled"
  }
}
```

Each resource has a type and a name you choose. The second one keeps old copies of each receipt, and its `bucket` line points at the first one's ID. Terraform reads references like that to build a **dependency graph**, so it creates the bucket before switching on versioning, and removes them in the opposite order. You never write the order yourself.

## Write, plan, apply

```mermaid
flowchart LR
    W[Write or change .tf files] --> I[terraform init<br/>download providers]
    I --> P[terraform plan<br/>compare files, state<br/>and the real cloud]
    P --> R{Plan looks right?}
    R -- no --> W
    R -- yes --> A[terraform apply<br/>make changes,<br/>update state]
    A --> W
```

`terraform init` downloads the providers. `terraform plan` is where you slow down. Terraform reads your files, the state and what really exists in AWS, then prints what it would do. For the file above it ends like this (illustrative and trimmed):

```text
  # aws_s3_bucket.receipts will be created
  + resource "aws_s3_bucket" "receipts" {
      + bucket = "example-coldstore-receipts-staging"
      + id     = (known after apply)
    }

Plan: 2 to add, 0 to change, 0 to destroy.
```

`+` means create, `~` change in place, `-` delete, and `-/+` delete and create again. That last one matters: some settings can't change on a live resource, so Terraform replaces it. On a database, that means a new, empty database. Reading the plan is how you catch it.

`terraform apply` shows the plan again, waits for you to type `yes`, makes the changes and records them in the state. Run it again with no file changes and it reports "No changes."

## State, and why it lives somewhere shared

After `apply`, Terraform writes `terraform.tfstate`, a JSON file mapping each block to the real resource's ID along with the settings AWS reported back. Next time, that's how Terraform knows `aws_s3_bucket.receipts` is that particular bucket and not one to create.

By default it sits on your laptop, which breaks with two people. Efua's colleague Yaw clones the repo without the state, runs `plan`, and Terraform offers to create everything again. If both have copies and both run `apply` at once, one overwrites the other's record. And the state can hold database passwords in plain text, so a state file pushed to GitHub leaks them.

The fix is a **remote backend**: the state lives in shared storage, such as an S3 bucket, that everyone's Terraform uses. Add a **lock**, so only one run can hold the state at a time. Add encryption and tight access rules. In the `terraform` block:

```hcl
  backend "s3" {
    bucket       = "example-coldstore-tfstate"
    key          = "staging/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true
  }
```

`key` is the file's path inside the bucket. `use_lockfile`, added in Terraform 1.10, writes a small lock file next to the state during a run. Terraform 1.11 deprecated the older DynamoDB lock table in its favour.

Where does the bucket itself come from? It has to exist before Terraform can store anything in it, so it can't be one of the things that state tracks. Efua makes it once, from a small Terraform folder of its own, and switches on versioning so a broken state file can be rolled back.

## Modules and environments

Efua needs staging and production. Copying every file into a second folder works until someone fixes one copy and forgets the other. So she moves the app's resources into `modules/booking-app` and calls it twice. Staging only holds test bookings, so it gets the smallest database size:

```hcl
module "staging" {
  source            = "./modules/booking-app"
  environment       = "staging"
  db_instance_class = "db.t4g.micro"
}

module "production" {
  source            = "./modules/booking-app"
  environment       = "production"
  db_instance_class = "db.t4g.small"
}
```

A fix goes into the module once and reaches both copies on the next `apply`, and the only differences between them are the two lines you can read side by side.

Many teams go further and give each environment its own root folder and its own backend, so a mistake in staging can't touch production's state. Terraform's **workspaces** keep several states for one folder, but they share the same backend and credentials, so HashiCorp says they don't isolate environments well enough for this.

Once state is remote, the CI pipeline can run `terraform validate` and `terraform plan` on every pull request and post the plan for review. After the merge it runs `apply`, usually behind a manual approval for production.

## Drift

**Drift** is when the real cloud no longer matches your files. Someone changes a resource in the console ("just this once, the app is down"), a script edits something, or AWS creates something on your behalf.

Efua's code lists the production firewall's rules inline, inside the security group block. One evening the app hangs, and Yaw opens port 22 in the console so he can log in and look. Next morning Efua runs `plan`. Because Terraform owns the whole list of rules, it spots one it doesn't know and proposes to remove it.

She doesn't apply straight away. `terraform plan -refresh-only` shows what changed in the real cloud without proposing fixes, and she asks Yaw why the rule is there. He was only checking a hung server, so the rule was a mistake, and a normal `apply` closes it. Had he opened a port the app really needs, she would write that rule into the `.tf` files instead, so the next plan shows no changes.

Drift only shows up for things Terraform manages. A resource it doesn't know about never appears in a plan; you only find it when it clashes with something an `apply` tries to do. That's why the failure in the course story below was silent.

A resource built by hand before Terraform arrived is a cousin of this: `apply` tries to create it again and fails because the name is taken. `terraform import` tells Terraform "this block is that existing resource" without touching it.

The best defence: give most people read-only console access and let the pipeline do the writing.

## Destroy what you don't need

`terraform destroy` deletes everything the state lists, in the right order, after showing you the plan. For a test environment, that's Terraform's cheapest feature. A copy that comes back with one `apply` needn't run overnight.

Some resources resist on purpose: a bucket with files in it, an image registry with images in it, a database with deletion protection on. `destroy` stops with an error until you empty them or change the setting. Teams loosen that only for throwaway copies, still taking a final database snapshot. Keep the state bucket out of any stack you destroy; Terraform's `prevent_destroy` setting makes a plan that would delete it fail.

## In the course

We learnt this mostly in two places near the end of the course. The security and Terraform seminar covered the building blocks, the init, plan, apply and destroy cycle, and remote state with encryption and locking. Asked why destroy exists, one of us answered cost: tear down what you've finished checking so idle resources stop billing. Lab 9, Part D, had each team take something they'd built by clicking, such as their network or database, write it as Terraform, and hand in the file with its `terraform plan` output. During the telehealth presentations, one team said resources they hadn't declared appeared in their AWS account and kept blocking `terraform apply`; it failed quietly and paused their deployments mid-week before they found the cause.

The three prosits were a platform for smallholder farmers, telehealth for rural health workers, and a smart-city system for Accra.

- Group 1 wrote what their telehealth teardown taught them into their smart-city Terraform. Comments say that teardown was blocked by non-empty buckets, container images and database deletion protection, so the data lake has `force_destroy` on, the image repositories have `force_delete` on, and deletion protection is off on purpose, with a final snapshot still taken on destroy. [Group 1's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2's work on the farmer platform isn't public. For the smart-city system they used CloudFormation: `vpc.yaml` defines the VPC, subnets, routes, security groups, network ACLs, an S3 endpoint and flow logs as one stack. The server was started by scripts outside it, so their teardown is four steps: terminate the instance, release the Elastic IP, delete the key pair and delete the stack. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3's farmer platform Terraform is a thin root file that wires together modules for the network, NAT, load balancer, compute, image registry, database, storage, secrets, monitoring, CI/CD and frontend. Their infra README says the state lives in S3 with Terraform's native lock file and no DynamoDB table, and that the state bucket comes from a separate `bootstrap` folder, since it can't live in the state it stores. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- Declarative tools such as Terraform and CloudFormation describe the end result and work out the steps. Running them again with no changes does nothing.
- Terraform's loop is write, `init`, `plan`, `apply`. Read every plan, especially `-` and `-/+` lines.
- State maps code to real resources. Keep it in a remote backend with encryption, tight access and a lock, created once from a separate bootstrap folder.
- Modules let the same code build staging and production. Keep each environment's state separate.
- Drift is reality no longer matching the code. Find it with `plan -refresh-only`, then undo it or write it into the code.
- `terraform destroy` removes a whole environment; test copies you can rebuild in minutes shouldn't run when unused.

**Definitions**

- **Infrastructure as code (IaC)**: describing cloud resources in text files that a tool reads to build and change them.
- **Declarative**: describing the result you want and letting the tool work out the steps.
- **Idempotency**: repeating a run gives the same result and makes no extra changes.
- **Provider**: a Terraform plugin that turns HCL into API calls for one service.
- **State**: Terraform's record of which real resource each block refers to.
- **Remote backend**: shared storage for the state, usually encrypted and locked.
- **Module**: a reusable folder of Terraform files with its own inputs.
- **Drift**: a difference between what the code describes and what really exists.

**Practice questions**

1. Efua and Yaw each run Terraform from their own laptop with a local state file. On the same afternoon, Efua adds a bucket and Yaw changes the server size, and both run `apply`. What can go wrong, and what should they set up instead?

    ??? note "Answer"
        Each state file knows only its owner's changes, so neither record matches reality. Move the state to a remote backend (an S3 bucket with encryption, versioning and `use_lockfile = true`) so both share one state and only one run can hold it at a time.

2. You set `storage_encrypted = true` on a production database that was created without encryption. The plan marks `aws_db_instance.main` with `-/+` and ends `Plan: 1 to add, 0 to change, 1 to destroy`. What does this mean, and what should you do?

    ??? note "Answer"
        Terraform will delete the database and create a new, empty one, because AWS can't switch on encryption for an existing database. Don't apply. Take a snapshot, make an encrypted copy of it, plan a maintenance window to restore from that copy, then point Terraform at the restored database: update the config to match it and import it into the state, so the next plan shows no replacement. Have someone else review each plan.

3. Your staging environment, fully managed by Terraform, costs about as much as production, but nobody tests on weekends. What would you change, and what might stop `terraform destroy` working?

    ??? note "Answer"
        Destroy staging on Friday evening and `apply` it again on Monday. `destroy` can fail on buckets with files, registries with images, or a database with deletion protection on. For staging only, turn on `force_destroy` and `force_delete`, switch deletion protection off (keeping a final snapshot), and keep the state bucket outside the stack.

## Further reading

- [What is Terraform?](https://developer.hashicorp.com/terraform/intro), HashiCorp's short introduction
- [State](https://developer.hashicorp.com/terraform/language/state), what the state file holds and why it matters
- [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3), every setting for keeping state in S3, including the lock file
- [Manage resource drift](https://developer.hashicorp.com/terraform/tutorials/state/resource-drift), a free hands-on tutorial using `-refresh-only`
- [Running Terraform in automation](https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform), plan and apply from a pipeline
- [What is AWS CloudFormation?](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html), AWS's own infrastructure-as-code tool
