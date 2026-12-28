---
title: "What the cloud costs, and its carbon"
course: cloud-computing
topic: running-at-scale
order: 3
video: {type: presenter, youtube: null}
sources:
  - School/Cloud Computing/prosit 3/week11_lab_Students.docx (Lab 11 Parts A to D, homework extension)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 1.md (50:24 to 53:14, green computing aside)
  - School/Cloud Computing/lectures/week02_lecture.pptx (slide 8 Well-Architected pillars)
  - School/Cloud Computing/lectures/week07_lecture.pptx (slide 21 serverless cost surprises)
  - School/Cloud Computing/final exam/index.html (cost and carbon section)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-3 (deploy/terraform/budget.tf, versions.tf default_tags, variables.tf budget_limit_usd)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (docs/deploy-aws.md, Cost section)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (decisions/13-region-choice-carbon.md, carbon figures only)
  - AWS Price List API, us-east-1, published 14 to 17 Dec 2026 (AmazonS3, AmazonVPC, AWSDataTransfer, AmazonCloudWatch)
  - b0.p.awsstatic.com meteredUnitMaps used by aws.amazon.com/ec2/pricing/on-demand/, /vpc/pricing/ and /ebs/pricing/ (t4g, t3.small, NAT gateway, gp3)
  - aws.amazon.com/ec2/pricing/on-demand/ (100 GB free data out, global)
  - aws.amazon.com/savingsplans/compute-pricing/ (up to 66% and 72%, 1 or 3 years)
  - AWS Savings Plans price list, AWSComputeSavingsPlan us-east-1, published 24 Dec 2026 (t4g.small 1yr No Upfront 0.0121)
  - docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html (about 5 weeks for forecasts; billing data is updated at least once per day)
  - aws.amazon.com/ec2/spot/pricing/ (up to 90% off)
  - docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html (two-minute notice)
  - docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html (activation, up to 24 hours)
  - docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html (budget actions)
  - docs.aws.amazon.com/sustainability/latest/userguide/what-is-sustainability.html (AWS Sustainability, data the month after)
  - cloud.google.com/sustainability/region-carbon (CFE% and grid gCO2eq/kWh per region)
  - cloudcarbonfootprint.org/docs/methodology/
---


# What the cloud costs, and its carbon

## What you'll learn

How a cloud bill is built, where the surprises hide, and the main ways to pay less. Then budgets, alerts and tags, so you hear about a problem before the month ends. Last, how to estimate a region's carbon, and how cost, speed and carbon pull against each other.

## Before you start

It helps to know what a NAT gateway is from [VPCs, subnets and CIDR](../05-networking/01-vpcs-subnets-and-cidr.md), and why the region you pick matters for the law from [Sensitive data and the law](../06-cloud-security/04-sensitive-data-and-the-law.md). Function pricing is in [Serverless](../07-serverless-and-events/01-serverless.md#paying-per-use).

## A bill nearly seven times the plan

Mawuli runs a small tour company in Hohoe. Visitors book walks to Wli Falls and up Mount Afadjato on his website, and guides upload trip photos to a gallery.

He moved the site to AWS and did the sums first: one small server at about \$12 a month, a disk, some photo storage. Call it \$19. His nephew set it up, following a tutorial and making a test copy of the server along the way.

The first full bill was \$124.34. Nothing was hacked. Every dollar paid for something real. Where did the other \$106 come from, and how could Mawuli have found out sooner?

## How a cloud bill is built

A cloud bill is a list of meters, each counting one thing at a unit price. Almost every line is one of four kinds:

- Compute: hours a server (or container, or function) existed. A forgotten server is billed exactly like a busy one.
- Storage: gigabytes kept per month. A disk is billed on its size, not on how full it is.
- Requests: small jobs, such as fetching one photo, priced per thousand or per million.
- Data out: gigabytes leaving the provider's network for the internet. Data coming in is free.

Each line is quantity × unit price, so you can estimate a bill before it comes. Here is Mawuli's month at AWS's December 2026 list prices for US East (N. Virginia). Prices differ by region (a NAT gateway is \$0.057 an hour in Cape Town against \$0.045 in Virginia) and change over time, so look them up again before you plan. The estimate ignores free credits, apart from the 100 GB of data out every AWS account gets free each month.

```python
# AWS list prices, US East (N. Virginia), checked December 2026
HOURS = 730                       # AWS prices a month as 730 hours
FREE_OUT_GB = 100                 # free data out to the internet each month
PRICE = {
    "t4g.small server, per hour": 0.0168,
    "t4g.medium server, per hour": 0.0336,
    "gp3 disk, per GB-month": 0.08,
    "public IPv4 address, per hour": 0.005,
    "S3 Standard, per GB-month": 0.023,
    "S3 GET, per 1,000": 0.0004,
    "S3 PUT, per 1,000": 0.005,
    "data out to internet, per GB": 0.09,
    "NAT gateway, per hour": 0.045,
    "log ingestion, per GB": 0.50,
    "log storage, per GB-month": 0.03,
}

def line(name, unit, qty):
    return name, round(qty * PRICE[unit], 2)

def show(title, items):
    print(title)
    for name, cost in items:
        print(f"  {name:<24} ${cost:>6.2f}")
    return round(sum(cost for _, cost in items), 2)

planned = [
    line("booking server", "t4g.small server, per hour", HOURS),
    line("server disk 20 GB", "gp3 disk, per GB-month", 20),
    line("photos 150 GB", "S3 Standard, per GB-month", 150),
    line("photo views 3M", "S3 GET, per 1,000", 3_000_000 / 1000),
    line("uploads 20k", "S3 PUT, per 1,000", 20_000 / 1000),
]
surprises = [
    line("public IPv4 on server", "public IPv4 address, per hour", HOURS),
    line("data out 420 GB", "data out to internet, per GB", 420 - FREE_OUT_GB),
    line("NAT gateway (tutorial)", "NAT gateway, per hour", HOURS),
    line("test server left on", "t4g.medium server, per hour", HOURS),
    line("debug logs 30 GB", "log ingestion, per GB", 30),
    line("logs kept 30 GB", "log storage, per GB-month", 30),
]
after_fixes = [
    line("public IPv4 on server", "public IPv4 address, per hour", HOURS),
    line("data out 160 GB", "data out to internet, per GB", 160 - FREE_OUT_GB),
    line("info logs 3 GB", "log ingestion, per GB", 3),
    line("logs kept 2 GB", "log storage, per GB-month", 2),
]

plan = show("Planned", planned)
extra = show("Surprises", surprises)
fixed = show("Extras after the clean-up", after_fixes)
print(f"Planned total:  ${plan:.2f}")
print(f"Actual total:   ${plan + extra:.2f} ({100 * extra / (plan + extra):.0f}% surprises)")
print(f"After clean-up: ${plan + fixed:.2f}")

# Planned
#   booking server           $ 12.26
#   server disk 20 GB        $  1.60
#   photos 150 GB            $  3.45
#   photo views 3M           $  1.20
#   uploads 20k              $  0.10
# Surprises
#   public IPv4 on server    $  3.65
#   data out 420 GB          $ 28.80
#   NAT gateway (tutorial)   $ 32.85
#   test server left on      $ 24.53
#   debug logs 30 GB         $ 15.00
#   logs kept 30 GB          $  0.90
# Extras after the clean-up
#   public IPv4 on server    $  3.65
#   data out 160 GB          $  5.40
#   info logs 3 GB           $  1.50
#   logs kept 2 GB           $  0.06
# Planned total:  $18.61
# Actual total:   $124.34 (85% surprises)
# After clean-up: $29.22
```

A spreadsheet or the providers' free pricing calculators work just as well. What matters is that every line has a quantity you stated and a price you looked up.

## Where the surprises hide

His planned lines were right, but 85% of the bill came from lines he never thought about.

Data out was the biggest. Every gallery view sends full-size photos out of AWS, at 9 cents a GB past the free 100 GB. That came to \$28.80, more than the server. Resizing photos for phone screens brought it down to 160 GB.

The NAT gateway came with the tutorial, so private servers could reach the internet. Mawuli's one server sits in a public subnet, so nothing used it. It costs \$0.045 an hour whether traffic flows or not (plus 4.5 cents for each GB that does pass through): \$32.85 a month at list price, for nothing.

Then idle resources. The nephew's test server ran all month with no visitors. Quieter leaks: a stopped server's disk, old snapshots, a load balancer with nothing behind it. AWS also charges \$0.005 an hour for every public IPv4 address, in use or idle, which is \$3.65 a month each.

Last, logs. The app was left logging every request in detail (debug level) to CloudWatch Logs. Sending logs in costs \$0.50 per GB, more than sixteen times the \$0.03 per GB-month to keep them. Logging at info level with a 14-day retention period turned \$15.90 into \$1.56.

## Paying less for the same work

The processor matters. An x86 `t3.small` with the same 2 GB costs \$0.0208 an hour, so the Arm-based `t4g.small` Mawuli runs is already 19% cheaper. That only works if your software runs on Arm, so check any library that ships compiled code.

Switching off is the next easiest. A test server that runs only in working hours (10 hours a day, 22 days a month) runs 220 hours instead of 730, about 70% less.

**Right-sizing** means picking the smallest server that does the job, based on monitoring rather than a guess. If Mawuli's server never passes 5% CPU and uses under a third of its 2 GB of memory, a `t4g.micro` (1 GB, \$0.0084 an hour) halves that line. Check memory too, since running out crashes the app ([monitoring](02-monitoring-and-slos.md) covers collecting these numbers).

**On-demand**, the price so far, means paying by the hour with no promise. A **Savings Plan** on AWS is a promise to spend a fixed amount per hour for one or three years, in return for lower rates on that usage. AWS says Compute Savings Plans cut costs by up to 66%, and EC2 Instance Savings Plans (tied to one family of servers in one region) by up to 72%. Reserved Instances are an older form of the same deal. For Mawuli's `t4g.small`, AWS's December 2026 price list gives \$0.0121 an hour on a one-year Compute Savings Plan with nothing paid upfront, against \$0.0168 on-demand: 28% less, or \$8.83 a month instead of \$12.26. The catch: you pay for the committed hours even if you switch the server off, so commit only for steady load you're sure of.

**Spot** servers are the provider's spare capacity at up to 90% off on-demand. The provider can take one back with two minutes' warning, so they suit work that can restart (resizing photos overnight), not a booking site.

## Budgets, alerts and tags

A **budget** with alerts would have warned Mawuli in the first week. In AWS Budgets you set a monthly amount and ask for an email when spend passes, say, 50%, 80% and 100% of it. An actual alert fires when real spend crosses the line. A forecast alert fires when AWS predicts the month will end above it, but AWS needs about five weeks of usage before it forecasts at all, so a new account like Mawuli's gets none in its first month. Low actual alerts cover that gap: with a \$25 budget and an alert at 50%, his NAT gateway and test server would have pushed spend past \$12.50 within about four days.

An alert switches nothing off. A budget action can block new resources or stop chosen servers, but only if you set one up.

To see *which* project is spending, you need **tags**: key and value labels on resources, such as `Project=wli-bookings` or `Env=test`. Cost Explorer can then split the bill by tag, and a budget can count only one project. Tag everything from the start, ideally in your infrastructure code, then turn the key on as a **cost allocation tag** in the Billing console, or the bill ignores it.

With `Env=test` on the nephew's server, one filter would have shown \$24.53 spent on a machine with no traffic.

## The carbon side

Every server-hour also uses electricity, and its carbon depends on how the local grid makes power. Coal and gas release a lot per kilowatt-hour; hydro, wind, solar and nuclear release little. **Grid carbon intensity** measures this in grams of CO₂ equivalent per kilowatt-hour (gCO₂e/kWh), where "equivalent" counts other greenhouse gases as the CO₂ that would warm the planet as much.

$$
\text{kg CO}_2\text{e} = \frac{\text{energy (kWh)} \times \text{grid intensity (g/kWh)}}{1000}
$$

Google publishes these numbers for its regions. Google's figures for 2025 list africa-south1 (Johannesburg) at 641 gCO₂e/kWh with 15% carbon-free energy, us-east4 (Northern Virginia) at 343 with 57%, and europe-west9 (Paris) at 16 with 96%. So 100 kWh of work releases about 64 kg of CO₂e in Johannesburg, 34 kg in Virginia and 1.6 kg in Paris.

The energy figure is the hard part, since providers don't show watts per server. The open-source Cloud Carbon Footprint method estimates it from usage (vCPU-hours, memory, storage). The providers' own tools use your real usage: AWS Sustainability (formerly the Customer Carbon Footprint Tool) shows emissions by region and service the month after, and Google Cloud Carbon Footprint does the same for Google. Say whether a figure is **location-based** (the local grid's average) or **market-based** (after clean energy the provider bought by contract, so usually lower).

## Cost, speed and carbon pull different ways

For a Ghanaian app, the closest regions (all in South Africa) give users the shortest wait but cost more and sit on a coal-heavy grid. Virginia is cheaper and cleaner, and Paris far cleaner still, but both are further away and take the data out of Africa, with the legal questions from [Sensitive data and the law](../06-cloud-security/04-sensitive-data-and-the-law.md).

A pattern helps. Keep work users wait for (bookings, payments) in the region that serves them fastest within the law. Move work nobody waits for (nightly reports, photo resizing) somewhere cleaner if the law allows.

## In the course

Cost was never lectured. We learnt it in Lab 11, during the smart-city prosit (sensor data for a city), with asides: green computing in the first lecture (switching off idle servers), the week 2 slides' cost and sustainability pillars, and a week 7 slide warning that serverless bills blow up from mistakes, not base prices. Lab 11 had each team audit its real spend, make two savings with evidence, budget the city system (and say what to cut at half the money), and estimate its region's carbon.

- Group 1 tags every resource with a project tag through Terraform's provider defaults. Their budget counts only that tag and emails at 50%, 80% and 100% of a \$60 default limit, and again when the forecast passes 100%. A comment in their code warns that the tag must be activated as a cost allocation tag in Billing, "otherwise the filter matches nothing", a lesson from the telehealth prosit. [Group 1's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-3)
- Group 2's work on the farmer platform isn't public. For their smart-city deployment they note that the server, its disk and the public IPv4 address use free-plan credits while they exist, so their instructions say to stop the server when it's not in use, and list the steps to remove everything. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3 estimated their region's carbon by hand with the Cloud Carbon Footprint method, because AWS's tool only reports past usage. For about 19 to 21 kWh a month, they put af-south-1 (757 gCO₂e/kWh) at 14.5 kg CO₂e a month and us-east-1 (365) at 7.0, about twice as much; Paris on Google Cloud came to 0.3 kg. They proposed staying in South Africa and cutting carbon by turning off what isn't used. [Group 3's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- A cloud bill is a list of meters (compute hours, storage, requests, data out), each quantity × unit price, so you can estimate it in advance.
- The usual surprises are data out, NAT gateways, idle resources (including stopped servers' disks and public IPv4 addresses) and logs.
- Right-size from monitoring data, switch off what isn't needed, commit only for steady load, and use Spot for work that can be interrupted.
- Set a budget with low alerts from day one (forecast alerts need about five weeks of history), tag every resource, and activate the tag for cost allocation.
- Carbon is energy × grid intensity, and the same work can release 40 times more in one region than another. Keep work users wait for close; move batch work somewhere cleaner.

**Definitions**

- **Data out**: data leaving the provider's network for the internet, billed per GB after a free allowance.
- **Right-sizing**: choosing the smallest resource that meets real, measured demand.
- **Savings Plan**: a one- or three-year promise to spend a fixed amount per hour, in return for lower rates.
- **Spot**: spare capacity sold cheaply that the provider can take back with two minutes' warning.
- **Tags**: key and value labels on resources; a **cost allocation tag** is one switched on in billing so costs can be split by it.
- **Grid carbon intensity**: grams of CO₂ equivalent released per kilowatt-hour of electricity on a grid.

**Practice questions**

1. Using this lesson's prices, a clinic app sends 600 GB of data out to the internet each month and has one NAT gateway that processes 50 GB. What do these two lines cost?

    ??? note "Answer"
        Data out: 600 minus the free 100 is 500 GB at \$0.09, so \$45.00. NAT gateway: 730 hours at \$0.045 is \$32.85, plus 50 GB at \$0.045 is \$2.25, so \$35.10. Together \$80.10.

2. A team sets a \$200 monthly budget with only an actual alert at 100%. On day 3 someone launches a large server by mistake. When will they hear about it, and what would you change?

    ??? note "Answer"
        Only when real spend passes \$200, which could be weeks later. Add actual alerts at lower levels (say 50% and 80%), and a forecast alert at 100% once the account has the five or so weeks of history AWS needs. Tag resources too, so the culprit is easy to find.

3. A startup's nightly job trains a model for two hours on anonymised data. Its users are in Ghana. Where would you run the app, and where the training job?

    ??? note "Answer"
        The app goes in the region that gives Ghanaian users the shortest wait and meets the data law. Nobody waits on the training job, so it can run in a region with a much cleaner grid (and on Spot servers, since it can restart), as long as moving that anonymised data is allowed.

## Further reading

- [AWS Well-Architected cost optimisation pillar](https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html), AWS's free guide to spending well
- [AWS Well-Architected sustainability pillar](https://docs.aws.amazon.com/wellarchitected/latest/sustainability-pillar/sustainability-pillar.html), the same for carbon
- [What is FinOps?](https://www.finops.org/introduction/what-is-finops/), the FinOps Foundation's introduction to managing cloud costs as a team
- [Using cost allocation tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html), how tags show up in the bill
- [Carbon-free energy for Google Cloud regions](https://cloud.google.com/sustainability/region-carbon), grid intensity per region
- [Cloud Carbon Footprint methodology](https://www.cloudcarbonfootprint.org/docs/methodology/), an open method for estimating cloud emissions
