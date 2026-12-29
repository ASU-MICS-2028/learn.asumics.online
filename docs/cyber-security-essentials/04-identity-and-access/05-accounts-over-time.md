---
title: "Accounts over time: joiners, movers, leavers, shared and service accounts"
course: cyber-security-essentials
topic: identity-and-access
order: 5
video: {type: presenter, youtube: null}
sources:
  - School/Cyber Security Essentials/prosits/2, ProSit 2 trigger 1 brief (the problem only)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 9.md (134:44 to 153:54 ProSit 2 progress check; 141:45 joiner, mover, leaver named by a group; 147:12 to 147:16 access granted but never removed; 147:48 to 148:41 the lecturer frames it as a hypothesis, regular access reviews, RBAC as roles change)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 1.md (05:17 to 06:10 findings, comparing HR records with access)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 2.md (76:05 to 76:40 the shared vendor login is the first place non-repudiation fails; 93:37 to 94:15 a group's joiner-mover-leaver slide with IT and HR)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 8.md (L8a 14:24 to 15:57 NIST SP 800-171 access control requirements, 15:19 separating duties; L8b 27:43 to 28:02 the single sign-on slides left for reading)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (133:51 HR tells IT at termination)
  - School/Cyber Security Essentials/lectures, L07 Access Control deck (slide 25, federation and SSO)
  - NIST SP 800-53 Rev. 5, AC-2 (e, j, k, l), AC-2(2), AC-2(3), AC-2(9), AC-5, AC-6(2), AC-6(5), AC-6(9) (OSCAL catalogue text)
  - NIST SP 800-171 Rev. 3, 03.01.04, 03.01.05, 03.01.06, 03.09.02 (OSCAL catalogue text)
  - github.com/ASU-MICS-2028/cs-group-4-assignment-1 (backend/StudentPortal.Api/Authorization/CourseAssignmentRules.cs lines 7 to 11; backend/StudentPortal.Tests/SecurityMatrixTests.cs lines 236 to 248)
---

# Accounts over time: joiners, movers, leavers, shared and service accounts

## What you'll learn

How access that was right when it was given goes wrong as people join, move and leave, and how to keep shared, service and admin accounts, reviews and single sign-on in order.

## Before you start

[Identification, authentication, authorisation and accountability](01-who-are-you-and-what-may-you-do.md) explains the four steps this lesson keeps returning to, and [access control models](04-access-control-models.md) explains roles (RBAC). Cloud Computing's [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) covers least privilege in the cloud.

## A price only one rep should give

Mwinbelle Kuuyelle runs a phone-accessories wholesaler in Nandom: chargers, cases, earpieces and screen protectors. Her sales reps ride out to phone shops in the town and the villages around it and take orders on a phone app. In the store, three storekeepers and a head storekeeper pick and pack orders. The accounts office invoices customers and handles returns. A courier firm collects the packed orders, and its system talks to hers through an API key (a long secret string a program sends instead of a password) to fetch delivery addresses and post back "delivered".

When the June figures came in, her margin had dropped from 24% to 17% while sales were up. One of her biggest customers, a shop that takes about 400 phone cases a month, had been ordering at the special price only her senior rep is meant to give, and the orders came from Dauda, a rep hired in March. Dauda hadn't hidden anything: the app let him set the price, so he assumed he was allowed to.

How did a new rep get the senior rep's powers? That evening Mwinbelle put the app's user list next to her staff list and went through every account:

| # | Account | What it could do | What it should do |
|---|---|---|---|
| 1 | The 6 reps hired in March | Take orders, and set special prices | Take orders only |
| 2 | `store` | Used by all three storekeepers | One account per storekeeper |
| 3 | Puoru Naab, in accounts | Issue credit notes for returns, and book returned goods back into stock | Issue credit notes |
| 4 | The 4 reps who left during the year | Still able to sign in and take orders | Nothing |
| 5 | The key of the courier firm she dropped last year | Read and change every record, never expires | Nothing |
| 6 | Mwinbelle's own login | Everything, used every day to read sales | Everything, but only when she needs it |

How do six problems grow in a system with fewer than thirty users, and how does she stop them coming back?

## Joiners: start from the role, not from a colleague

A **joiner** is someone getting an account for the first time. When the six new reps started in March, Mwinbelle pressed the app's "copy user" button on her senior rep's account, six times, because it was quick. His account can set special prices, so theirs could too.

Copying hands over everything that colleague picked up over the years. Define roles once ("sales rep", "senior rep", "storekeeper", "accounts") and give each joiner a role, as in [role-based access control](04-access-control-models.md). NIST SP 800-53, the US government's catalogue of security controls, puts account management in control AC-2. AC-2 e asks you to "require approvals" before accounts are created. For Mwinbelle that's one line on the hiring form: which role, approved by whom, and until when. Staff on fixed contracts get an end date when the account is made, and AC-2(3) asks you to disable accounts once they've expired.

## Shared accounts

A **shared account** is one login used by more than one person. The storekeepers share `store` because signing in and out at a busy packing table was slow. It breaks accountability, the fourth step in [lesson 01](01-who-are-you-and-what-may-you-do.md): the log names the login, never the person. It also breaks [non-repudiation](../01-security-foundations/01-what-security-protects.md), since any of the three can deny a change and nobody can prove otherwise. And when one storekeeper leaves, the password has to change for everyone; AC-2 k asks for a process to do exactly that whenever someone leaves a shared account's group.

The fix has to be as quick as sharing was: one account each, switched on the store PC with a short PIN. AC-2(9) allows shared accounts only under conditions you set.

## Movers, privilege creep and separation of duties

A **mover** is someone who changes jobs inside the same organisation. Puoru Naab was a storekeeper until last year, when she moved to accounts to handle returns. She got the accounts role. Nobody removed the storekeeper role, because nobody asked.

This piling-up is called **privilege creep**, and it's hard to spot because every right was approved once, for a real reason. When a shop returns a box of faulty chargers, the store books them back into stock and accounts issues a credit note, a document that takes the value off the customer's next invoice. Different people do the two steps so each record checks the other: a credit note with no matching return shows up at the stock count. With both roles, Puoru could issue the credit and book the chargers in, and both records would agree on a return that never happened.

The rule this breaks is **separation of duties**: a task where one step checks another needs different people for each step. It's the people side of [separation of privilege](../01-security-foundations/02-security-design-principles.md). AC-5 asks you to identify which duties need separating and set access to match, and 800-171 says the same (03.01.04). The app can enforce it by making the storekeeper and accounts roles mutually exclusive, so no account can hold both ([access control models](04-access-control-models.md)).

Treat a move as a leave plus a join: remove the old role, then add the new one, with an end date on the old role if a handover needs both. NIST SP 800-171, a shorter list drawn from 800-53 for organisations outside the US government, says that when someone is moved you "review and confirm the ongoing operational need" for their access and change it to match (03.09.02 b).

## Leavers: end dates beat reminders

A **leaver** is someone whose work with you has ended. Problem 4 was the four reps who left during the year and could still take orders. The log shows none since, but any of their phones could have.

AC-2(3) asks you to disable accounts that have expired, are no longer tied to a person, or have been inactive for a set time. Inactivity is a good backstop: a rep's account with no order in 60 days belongs to a leaver nobody reported or to someone who doesn't need it.

Now the accounts office tells Mwinbelle on each person's last working day, because it always knows when someone stops being paid, and she disables the account that day. That's AC-2 l: tie account management to the steps that end or move someone's job. Disable first and delete later, so old orders still show who took them.

```mermaid
flowchart LR
    J["Joiner<br/>role + approval + end date"] --> W["Working"]
    W -->|"changes job"| M["Mover<br/>remove old role, add new"]
    M --> W
    W -->|"leaves"| L["Leaver<br/>disable now, delete later"]
    W -.->|"every review"| R["Does this account still<br/>match this person's job?"]
    R -.-> W
```

## Service accounts and long-lived keys

A **service account** is an account used by a program instead of a person. Problem 5 is one. Two years ago the courier firm she used then asked for a key, and the settings page offered "full access" or nothing. Last year she switched to a new courier and gave it a new key, but the old key still works and never expires. Nobody switched it off because it was nobody's job: it isn't a person, so it was on no staff list.

The old key goes today. For the new courier:

- One service account per connection, named for its job (`courier-deliveries`).
- Only the rights it needs: read addresses and post "delivered" for its own collections.
- A named owner on each side, at Mwinbelle's company and at the courier firm.
- A key that expires and is replaced on a schedule.
- An end date tied to the contract, so when a courier firm leaves, its service account leaves too.

## Privileged access

A **privileged account** is one that can change the system itself: create users, change roles, edit settings, delete records. Problem 6 is Mwinbelle's own login, which can do all of that and which she uses every morning to read sales. A stolen phone or one phishing click would hand over everything.

AC-6(2) says people with privileged access should use a non-privileged account for ordinary work, and 800-171 says the same (03.01.06 b). So she gets two logins: an everyday one for reports, and an admin one used only to add users or change roles. The admin one gets a hardware security key kept in the office, the strongest sign-in in [lesson 01's assurance levels](01-who-are-you-and-what-may-you-do.md). Three more habits:

- Keep the list of admins short and named (AC-6(5)). Here it's Mwinbelle alone, plus an emergency login sealed in an envelope in the office safe for when she can't be reached. Log every use of it and change its password afterwards; AC-2(2) goes further and asks that emergency accounts be removed or disabled automatically after a set time.
- Log every admin action (AC-6(9)), and read the log. A new user added at 11 p.m. is worth a phone call.
- Where the system allows it, give admin rights for a set time and let them lapse ("just-in-time" access), so nobody has to remember to take them back.

## Access reviews

An **access review** is what Mwinbelle did that evening: put each account next to the person's actual job and ask whether it still fits. AC-2 j asks you to review accounts at a set frequency, and 800-171 asks you to review the privileges given to each role (03.01.05 c).

In a useful review:

- The person who knows the work signs it off. The app shows Puoru has two roles; only the head storekeeper knows she no longer works in the store.
- Compare the payroll list (who works here, in which job) with the user list (who can sign in, as what). An account with no matching person, or a role that doesn't match the job, is a finding. Give service accounts an owner on the list, or they never get looked at.
- Write down each decision (keep, change, remove) and who made it, and repeat at a rhythm that fits the business. For Mwinbelle that's every quarter, plus a monthly look at admin accounts.

If most findings are things the joiner, mover or leaver step should have caught, fix the step.

## Single sign-on and federation

An **identity provider** is a service that checks who someone is and vouches for them to other systems; a company's work email system is often one. **Single sign-on (SSO)** lets people sign in once, to the identity provider, and reach several applications. If Mwinbelle's orders app accepted her staff's work email logins, each leaver would have one account to disable instead of one per system.

**Federation** is SSO across organisations: courier staff could sign in to a shared tracking page with their own firm's logins, and Mwinbelle's system would trust the courier firm to vouch for them. Standards such as SAML and OpenID Connect carry that vouching.

Switching on SSO doesn't fix roles: a March rep who can set special prices still can. Federation also means trusting the other organisation's leaver process: if the courier firm forgets to disable a rider who left, that rider still gets in.

## In the course

ProSit 2's first trigger was an access review at a fictional Ghanaian label and logistics company, with a shared vendor login, a mover who kept payment rights and an over-privileged long-lived service account among its problems. Lecture 9 ended with a progress check on it (134:44 to 153:54). One group named the joiner-mover-leaver process (141:45), and another said access was granted but never removed (147:12 to 147:16). The lecturer pushed that group to turn the fact into a testable hypothesis, for example that regular access reviews, or RBAC applied as roles change, would have helped (147:48 to 148:41).

In the presentations, one group compared HR records with access (part 1, 06:10). In part 2 the lecturer said the shared vendor login is the first place non-repudiation fails (76:05 to 76:40), and one group argued that joiners, movers and leavers must involve both HR and IT (93:37 to 94:15). The governance guest in Lecture 16 said HR should tell IT when someone's contract ends (133:51). Lecture 8 part 1 introduced NIST SP 800-171's access control requirements (14:24), with separating duties as one of them (15:19). Single sign-on and federation got one slide in the access control deck (slide 25), left for us to read at the end of Lecture 8 (L8b 27:43 to 28:02).

The Authentication and Access Control practical asked for a small student records portal with passkey sign-in and server-side role and ownership checks. Group 4 ([cs-group-4-assignment-1](https://github.com/ASU-MICS-2028/cs-group-4-assignment-1)) gives each lecturer's course assignment a start date and an optional end date, and checks the current assignments on every request, so rights come from a live assignment, not the lecturer role alone. One of their tests gives a lecturer an assignment that ended on 1 May 2026, signs them in, and checks that their attempt to record a grade is refused. Group 2's repo is empty.

## Revision

**Key points**

- Joiners get a role, an approval and an end date; movers lose the old role before gaining the new; leavers are disabled on time and deleted later.
- Privilege creep can quietly put two steps that check each other in one person's hands, breaking separation of duties. Mutually exclusive roles stop it.
- Shared accounts break accountability and non-repudiation. Give each person an account and make switching quick.
- Service accounts need one purpose, only the rights it needs, a named owner, an expiring key and an end date.
- Admin work happens on a separate, strongly protected, logged account. Reviews compare the payroll list with the user list. SSO gives one off switch but doesn't fix roles.

**Definitions**

- **Joiner, mover, leaver**: a person arriving, changing jobs and going, the three moments their access must change.
- **Privilege creep**: rights building up on one account as a person moves, because old rights are never removed.
- **Separation of duties**: giving the steps of a task that check each other to different people.
- **Service account**: an account used by a program, not a person.
- **Access review**: a regular check that each account's rights still match the person's job.
- **Identity provider**: a service that checks who someone is and vouches for them to other systems.
- **Single sign-on (SSO)**: signing in once to an identity provider to reach several applications.
- **Federation**: one organisation trusting another's identity provider to vouch for its users.

**Practice questions**

1. A cinema's ticket clerk, who can sell and cancel tickets, moves to counting each night's takings against the sales report. The manager adds the counting role and leaves the ticket role on "in case it's busy". Name the problem, the rule it breaks, and what the manager should do instead.

    ??? note "Answer"
        Privilege creep from a mover. She could cancel a paid ticket, keep the money, and count a total that matches the changed sales report, so neither record would disagree: separation of duties is broken. Remove the ticket role (or give it an end date if she must help for a while) and make the two roles mutually exclusive.

2. A firm's payroll software pulls staff hours from its time-clock system using a key made five years ago by a developer who has since left. Nobody knows what else the key can reach. List four things you'd change.

    ??? note "Answer"
        Any four of: a service account just for this connection, named for its job; read access to hours only; a named owner on each side; a key that expires and is replaced on a schedule; logging the old key's use until it's cancelled; an end date tied to the software contract.

3. In a review you find an account called `temp2` that nobody on the payroll list matches. It last signed in eight months ago. What do you do with it, and what should you change so the next review doesn't find another?

    ??? note "Answer"
        Disable it now (AC-2(3) covers accounts no longer tied to a person), then check the admin log for who made it and why before deleting it. For next time: every account gets a named person or owner and an end date when it's made, and accounts unused for a set time are disabled automatically.

## Further reading

- [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), free; AC-2 (account management), AC-5 (separation of duties) and AC-6 (least privilege)
- [NIST SP 800-171 Rev. 3](https://csrc.nist.gov/pubs/sp/800/171/r3/final), free; the shorter list, with movers and leavers in 03.09.02
- [NIST SP 800-63-4, Digital Identity Guidelines](https://csrc.nist.gov/pubs/sp/800/63/4/final), free; volume C covers federation
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), free; least privilege and deny by default in code
