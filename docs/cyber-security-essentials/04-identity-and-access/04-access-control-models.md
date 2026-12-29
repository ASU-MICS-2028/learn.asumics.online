---
title: "Access control models: DAC, MAC, RBAC and ABAC"
course: cyber-security-essentials
topic: identity-and-access
order: 4
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 8.md, first recording (06:06 practical announced; 07:07 to 07:45 RFC 4949 and access control; 10:32 subject and object; 20:11 to 23:42 access control structures, ACL, capability list, each capability entry like a token; 24:51 to 28:53 discretionary vs non-discretionary; 45:39 to 49:04 mandatory access control, labels; 48:03 both rules, 49:00 no read up again)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 8.md, second recording (00:04 to 01:52 MAC labels and lattice categories, the subject's label must dominate; 00:13 rules transcribed backwards, see cyber-taught D2; 05:14 RBAC; 09:04 mutually exclusive roles; 11:43 OWASP 2025, 100% of applications tested; 14:30 to 15:18 prerequisite roles, cardinality, mutually exclusive roles; 15:29 to 22:51 ABAC attributes; 29:08 to 30:34 in-class work in groups of four, one document per group)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (173:19 to 174:34 the access-control activity tied to ProSit 2, due Friday)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 2.md (85:08 to 89:04 RBAC with ABAC, role is itself an attribute, why both)
  - School/Cyber Security Essentials/lectures/L07 Access Control deck (slides 5, 12 to 24; checking only, no examples reused)
  - School/Cyber Security Essentials/prosits/ Authentication and Access Control practical brief and the access-control design activity (problem only)
  - github.com/ASU-MICS-2028/cs-group-3-assignment-1 policy.js lines 22 to 38
  - top10.owasp.org/2025/A01_2025-Broken_Access_Control (100% of applications tested; IDOR wording; "Except for public resources, deny by default"; record ownership)
  - csrc.nist.gov NIST SP 800-162 (ABAC definition)
  - Ross Anderson, Security Engineering, 3rd ed., multilevel security chapter (Bell-LaPadula, Biba)
---

# Access control models: DAC, MAC, RBAC and ABAC

## What you'll learn

The four main ways a system decides what a signed-in person may do, two ways to store those decisions, and the two checks most web apps forget: saying no unless a rule says yes, and checking that the record belongs to the person asking.

## Before you start

[Identification, authentication, authorisation and accountability](01-who-are-you-and-what-may-you-do.md) separates proving who you are from deciding what you may do; this lesson is about the second half. Cloud Computing's [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) shows how a cloud account starts from no and grants only what a job needs. [Thirteen design principles](../01-security-foundations/02-security-design-principles.md) explains fail-safe defaults and complete mediation, which come back below.

## A bill with the wrong name on it

The district water board in Zabzugu has about 2,300 metered customers. Fourteen meter readers walk the town with phones, three cashiers take payments, two engineers handle leaks and new connections, and one manager signs off on the rest. They all use one web app for readings and bills, which Nambil Lambon, the junior engineer, looks after (he set it up, so it's his now).

After signing in, a customer sees her bill at an address like this:

```text
https://bills.zabzugu-water.example/bills?account=ZB-0418
```

In December a customer rang the office. Out of curiosity she had changed `0418` to `0419`, and the app showed her the neighbour's bill: name, phone number, house description, three months of arrears. Every number she tried worked.

The bill page checked that the visitor was signed in as a customer. It never asked whether this was their bill.

So what should the app have checked, and how do you write rules like that so they don't leak the next time someone adds a page?

## Subjects, objects and rights

Every access control question has three parts: a subject (whoever is asking, a person or a program acting for one), an object (the bill, file or table asked for) and a right, or permission (read, write, delete, approve).

An access control model is a way of answering yes or no for each subject, object and right. The course split them in two: discretionary, where the owner decides, and non-discretionary, where the organisation sets rules users can't change. Mandatory, role-based and attribute-based control are all in the second group.

## Writing the decisions down: matrix, ACLs and capabilities

An access matrix puts subjects down the side, objects across the top and rights in each cell. A slice of the water board's:

| | Readings, Zone A | Readings, Zone C | Customer bills | Tariff sheet | Pump-house codes |
|---|---|---|---|---|---|
| Meter reader, Zone A | record | none | none | read | none |
| Cashier | read | read | read | read | none |
| Engineer | read, correct | read, correct | none | read | read |
| Manager | read | read | read | read, edit | read |

Add a column for each of 2,300 customers' bills and the matrix is huge and nearly empty, so real systems store it one of two ways.

An access control list (ACL) cuts the matrix by column. Each object carries its own list of who may do what. The "Tariff sheet" column becomes a note attached to the tariff sheet: everyone may read it, only the manager may edit it. To check a request, look at the object.

A capability list cuts it by row. Each subject carries a list of what they may reach, and each entry works like a ticket: show it and you're in. To check a request, look at what the subject holds.

The two answer different questions quickly. To see everyone who can touch the pump-house codes, an ACL gives the answer in one place; with capabilities you search every user's list. To see everything one cashier can reach, capabilities give you one list; with ACLs you check every object. File systems store permissions with each file, which is an ACL; a share link ("anyone with this link can view") is a capability. The water board's account number is not: anyone can guess the next one, so the app must check a rule every time.

## Discretionary access control (DAC)

In DAC, the owner of an object decides who else may use it, as with Linux file permissions: read, write and execute bits for the owner, the group and everyone else. Nambil exports the customer list every night to the billing server and sets the file to `-rw-r-----`: he can read and write, the `billing` group can read, everyone else gets nothing.

One afternoon a contractor needs the file for a mapping job. In a hurry, Nambil runs `chmod 644`, which makes it `-rw-r--r--`. Now every account on the server can read 2,300 customers' phone numbers.

Each owner's judgement becomes the policy, and anyone who can read a file can copy it on. DAC is flexible, but the organisation can't promise who has seen what.

## Mandatory access control (MAC)

In MAC, a central policy compares security labels on every subject and object, and users can't override it, even for their own files.

Suppose the water board labelled its information at three levels:

- Public: the tariff sheet, outage notices.
- Staff: readings, bills, customer contact details.
- Restricted: the treatment works' security plan, where the chlorine is stored, the codes for the pump house.

Each person gets a clearance. Cashiers are cleared to Staff; the two engineers and the manager to Restricted.

### Bell-LaPadula: keeping secrets in

The Bell-LaPadula model (Bell and LaPadula, 1973) is the classic MAC model for secrecy. It has two rules:

- No read up (the simple security property): you can't read anything labelled above your clearance. A cashier can read bills, but not the pump-house codes.
- No write down (the star property): you can't write into anything labelled below your level, while you're working at your level. An engineer reading the security plan can't paste from it into a Public outage notice.

The second rule stops leaks by a careless paste or by malware running under a trusted engineer's account.

```mermaid
flowchart TB
    R["Restricted<br/>pump-house codes"]
    S["Staff<br/>bills, readings"]
    P["Public<br/>outage notices"]
    C(("Cashier<br/>cleared to Staff"))
    C -- "read: allowed" --> S
    C -- "read: allowed" --> P
    C -. "read up: blocked" .-> R
    E(("Engineer working<br/>at Restricted"))
    E -- "read and write: allowed" --> R
    E -. "write down: blocked" .-> P
```

Labels can also carry categories, so access needs the right level and the right compartment. A label of {Restricted, new dam project} would keep out an engineer cleared to Restricted who isn't on that project. The course called this lattice-based access control.

### Biba: keeping bad data out

Ken Biba's model, in a 1977 MITRE report, flips the rules to protect integrity (whether data can be trusted): no read down, no write up. Under Biba, readings customers text in can't flow into the billing run at all; in practice a meter reader checks each one and enters it herself.

MAC is mostly used in military and government systems; Linux's SELinux brings it to ordinary servers.

## Role-based access control (RBAC)

In RBAC, permissions go to roles, and people get roles. When a new meter reader starts, Nambil gives her the `meter_reader` role and she gets exactly what the other thirteen have.

The roles are the rows of the matrix above. One person can hold more than one role, and one role can have many people. RBAC also supports constraints:

- Mutually exclusive roles: no one may hold both `meter_reader` and `engineer`, so whoever records a reading never corrects it. This is separation of duties, which [Accounts over time](05-accounts-over-time.md) takes further.
- Cardinality: a limit on how many people hold a role. The board might allow at most two managers.
- Prerequisite roles: you can only hold one role if you already hold another, such as a `zone_cover` role (reading a sick colleague's zone) open only to someone who already holds `meter_reader`.

RBAC is easy to review: four roles, not 20 people's separate rights. Its gap is the opening story. A role says what kind of thing you may do, not which records. "Customers may view bills" is true, and it's not enough.

## Attribute-based access control (ABAC)

NIST SP 800-162 defines ABAC as deciding requests from attributes of the subject, the object and the environment, combined by a policy. Role is one attribute among many.

With RBAC alone, any meter reader can record a reading for any meter in town. What Nambil wants is:

> A meter reader may record a reading if the meter is in the reader's assigned zone, and the billing cycle for that zone is still open.

That uses a subject attribute (the reader's zone), an object attribute (the meter's zone) and an environment attribute (whether the cycle is open).

Finer control has a price: every attribute is one more thing to keep correct, so add one only when a role can't express the rule.

## Deny by default and the ownership check

In code, two habits matter most. The first is deny by default: the answer is no unless a rule says yes. OWASP's list of fixes for broken access control starts with "Except for public resources, deny by default." It's the fail-safe defaults principle from [Thirteen design principles](../01-security-foundations/02-security-design-principles.md).

The second is the object ownership check. OWASP's Top 10:2025 puts broken access control at number one (A01) and reports that 100% of the applications tested had some form of it. One of the patterns it lists is "Permitting viewing or editing someone else's account by providing its unique identifier", known as an insecure direct object reference (IDOR). That's the water board's bill page.

Here's the check the bill page had. It's the wrong way:

```python
def can_view_bill(user, account):
    return user["role"] in ("customer", "cashier", "manager")

print(can_view_bill({"role": "customer", "id": "c-77"}, "ZB-0419"))
# True
```

The account number is never compared with anything.

Here's one that denies by default and checks role, ownership and attributes together (made-up accounts, plain Python):

```python
# The Zabzugu water board's rules, deny by default.
READINGS = {
    "ZB-0418": {"customer": "c-77", "zone": "A", "cycle_open": True},
    "ZB-0419": {"customer": "c-81", "zone": "A", "cycle_open": True},
    "ZB-1102": {"customer": "c-90", "zone": "C", "cycle_open": True},
}

def can(user, action, account):
    meter = READINGS.get(account)
    if meter is None:
        return False                      # unknown account: no
    role = user["role"]
    if action == "view_bill":
        if role == "customer":
            return user["id"] == meter["customer"]   # own bill only
        if role in ("cashier", "manager"):
            return True
    if action == "record_reading":
        if role == "meter_reader":
            return user["zone"] == meter["zone"] and meter["cycle_open"]
    return False                          # anything not allowed above

customer = {"role": "customer", "id": "c-77"}
reader = {"role": "meter_reader", "zone": "A"}
cashier = {"role": "cashier"}

print(can(customer, "view_bill", "ZB-0418"))     # True: her own bill
print(can(customer, "view_bill", "ZB-0419"))     # False: the neighbour's
print(can(reader, "record_reading", "ZB-0419"))  # True: her zone, cycle open
print(can(reader, "record_reading", "ZB-1102"))  # False: another zone
print(can(cashier, "record_reading", "ZB-0418")) # False: no rule for cashiers
print(can(cashier, "delete_bill", "ZB-0418"))    # False: nobody wrote a rule
```

In a real app, take the user from the server's session, never from the request, or a customer could send `"id": "c-81"` and become the neighbour. Call the check on every route, every time (complete mediation), and run it on the server, as Cloud Computing's [IAM and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) does for cloud requests.

## In the course

We met access control in Lecture 8, recorded in two parts whose clocks restart. Part one covered RFC 4949 (07:07 to 07:45), the matrix, ACLs and capability lists (20:11 to 23:42), discretionary against non-discretionary control (24:51 to 28:53), and MAC with Bell-LaPadula (45:39 to 49:04; both rules at 48:03, no read up again at 49:00). The part two transcript gets the rules backwards at 00:13; the slides and part one have them right. Part two went on to labels with categories (00:46 to 01:52), RBAC and its constraints (05:14 to 15:18), OWASP's 2025 ranking (11:43) and ABAC (15:29 to 22:51). Biba and the term IDOR weren't covered.

At the end of Lecture 7 (173:19 to 174:34) we got a 40-minute, ungraded design activity on ProSit 2's fictional Ghanaian label and logistics company: build its access matrix, mark the conditional cells, pick a model. Lecture 8 ended with that day's lab handed in by our groups of four, one document per group (29:08 to 30:34); the recording doesn't say whether it was the same activity. In the ProSit 2 feedback, the lecturer pushed groups that proposed both RBAC and ABAC to say why they needed both, since a role is itself an attribute (85:08 to 89:04).

The authentication and access control practical asked for a small student records portal with passkey sign-in, where the server itself decides who sees which record, so typing an address by hand gets a student nothing extra.

- Group 3's [`cs-group-3-assignment-1`](https://github.com/ASU-MICS-2028/cs-group-3-assignment-1) puts every rule in one short file, `policy.js`. Lines 22 to 38 hold three rules. A student reads only their own record, a lecturer only students in a course they teach, and any other role gets `false`. A lecturer edits a grade only for their own course and a student enrolled in it, and sees a roster only for their own course. Each rule checks a role, then an ownership fact.

## Revision

**Key points**

- DAC lets the owner decide; MAC lets a central policy decide using labels; RBAC grants rights through roles; ABAC decides from attributes of the person, the object and the situation.
- Bell-LaPadula protects secrecy: no read up, no write down. Biba flips it for integrity.
- An ACL stores rights with each object; a capability list stores them with each subject.
- A role check alone says what kind of action you may do, not which record. Check ownership on every request, on the server, with the user taken from the session.
- Deny by default: anything no rule allows is refused, including actions added later.

**Definitions**

- **Access control model**: a way of deciding whether a subject may use an object in a given way.
- **Discretionary access control (DAC)**: the object's owner decides who else may use it.
- **Mandatory access control (MAC)**: a central policy compares security labels on subjects and objects; users can't change it.
- **Role-based access control (RBAC)**: rights belong to roles, and people get rights by holding roles.
- **Attribute-based access control (ABAC)**: decisions use attributes of the subject, object and environment, combined by a policy.
- **Access control list (ACL)**: the list of who may do what, stored with an object.
- **Capability**: a token held by a subject that grants a right to an object.
- **Insecure direct object reference (IDOR)**: an app lets you reach someone else's record by changing its identifier, because it doesn't check ownership.

**Practice questions**

1. A seed bank in Nsoatre has two stores and gives its storekeepers one role. A new rule says a storekeeper may release a farmer's seed bags only if the bags are held at the storekeeper's own store and the seed batch has passed its germination test. Which model does the new rule need, and why isn't RBAC enough?

    ??? note "Answer"
        ABAC. The rule uses attributes beyond the role: the storekeeper's store (subject), and the bags' store and the batch's test result (object). RBAC can say storekeepers may release seed; it can't say which bags.

2. A records system uses Bell-LaPadula with three levels: Open, Staff and Sealed. A clerk is cleared to Staff. Can she (a) read an Open file, (b) read a Sealed file, (c) write an Open file while working at Staff? Give the rule for each.

    ??? note "Answer"
        (a) Yes: reading below your level is allowed. (b) No: no read up (the simple security property). (c) No: no write down (the star property), which stops Staff material leaking into an Open file.

3. A shop's order page at `/orders/5512` checks that the visitor is signed in as a customer, then shows the order. What's wrong, what's it called, and what one line of logic fixes it?

    ??? note "Answer"
        Any signed-in customer can see any order by changing the number: an insecure direct object reference, a form of broken access control. The fix is an ownership check on the server, for example: allow only if the order's customer ID equals the ID in the session, and refuse otherwise.

## Further reading

- [OWASP Top 10:2025, A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/), free; common patterns and fixes
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), free; deny by default and checks on every request
- [OWASP Insecure Direct Object Reference Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html), free; the ownership check in more detail
- [NIST SP 800-162, Guide to Attribute Based Access Control](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), free; how ABAC policies are built and run
- [Ross Anderson, Security Engineering, 3rd edition](https://www.cl.cam.ac.uk/~rja14/book.html), free chapters; the access control and multilevel security chapters cover Bell-LaPadula and Biba
