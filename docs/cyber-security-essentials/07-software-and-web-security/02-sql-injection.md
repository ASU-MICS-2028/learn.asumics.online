---
title: "SQL injection and how parameterised queries stop it"
course: cyber-security-essentials
topic: software-and-web-security
order: 2
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 5.md (STRIDE exercise on a login page, 31:30 to 62:08; students place SQL injection under tampering and say it also reveals data, 38:02 to 39:45; lecturer says it is information disclosure first and can then lead to changes, deletion or dropping the database, 50:25 to 51:01, at 51:50 to 52:13 says it can span several categories, naming information disclosure, tampering and denial of service, with a student adding elevation of privilege at 52:03; pick the category from the entry point, 52:33 to 52:56. The 57:58 "which field was wrong" login message is the class's example and is not reused)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (35:48 to 36:05 software and web security not taught; 65:40 to 67:41 SQL injection, XSS, session hijacking, insecure authentication and broken access control named as what the web lecture would have covered)
  - School/Cyber Security Essentials/lectures, L15 Web Security deck (slide 4 SQL injection defined; slide 5 input validation as a best practice; slide 10 ZAP and Burp; never presented; checking only)
  - School/Cyber Security Essentials/lectures/SQL Injection Countermeasure Examples.pdf (type checking, pattern matching, parameterised queries, SQL DOM, signature and anomaly detection, code analysis, run-time query checking; its tables, queries and inputs not reused)
  - School/Cyber Security Essentials/prosits/Mock Final Exam (offline search demo comparing a string-built query with a fixed one; problem only, its code, names and inputs not reused)
  - top10.owasp.org/2025 (A05:2025 Injection; A01 broken access control, A04 cryptographic failures) and top10.owasp.org/2025/A05_2025-Injection (37 CWEs mapped; more than 14k CVEs for SQL injection; down from third to fifth; prefers a safe parameterised interface or ORM; stored procedures can still concatenate; table and column names can't be escaped)
  - cheatsheetseries.owasp.org SQL Injection Prevention Cheat Sheet (primary defences are parameterised queries, allow-list validation for names and sort order, manual escaping strongly discouraged; stored procedures not automatically safe, "Binding procedure arguments protects the call, not dynamic SQL constructed inside the procedure"; least privilege, no admin access for application accounts, separate accounts, views, input validation complements binding; ORM query languages can be injectable)
  - docs.python.org sqlite3 (placeholders; warning against assembling queries with string operations)
  - Code run with uv run python3 (Python 3.14.10) on 29 Dec 2026 on the author's Mac, in-memory SQLite only, no network
---

# SQL injection and how parameterised queries stop it

## What you'll learn

How a program builds a database query by joining strings, and how someone can type text that the database runs as part of the command. You'll break a local copy of a register, fix it with parameterised queries, and add the layers that limit the damage when something else slips.

## Before you start

[Attack surface and defence in depth](../01-security-foundations/03-attack-surface-and-defence-in-depth.md) first named SQL injection as a leaf on an attack tree. [Threat modelling and STRIDE](../03-threat-modelling-and-risk/01-threat-modelling-and-stride.md) gives you the STRIDE letters, and [Software flaws](01-software-flaws.md) covers incomplete mediation, the broader mistake of trusting input you never checked. Cloud Computing's [Identity and least privilege](../../cloud-computing/06-cloud-security/02-identity-and-least-privilege.md) explains least privilege. You need Python (we use `uv run python3`), which comes with SQLite.

## Every donor gave blood on the same day

Awinbe Azongo is the biomedical scientist in charge of the blood bank at the district hospital in Binduri. The hospital keeps a donor register: a small web app on the hospital's own network, built in-house a few years ago, with 412 donors in it. When stock runs low, staff look donors up by phone number or by blood group and call them in. The app hides anyone who gave in the last three months, so nobody gets called too soon.

On a Thursday night in December the maternity ward needed O-negative blood, and the fridge was short. Awinbe searched the register and found nobody he could call. All 412 donors, of every group, now said they had last given blood on 1 December.

On 1 December the blood bank had held a donation drive, with a laptop at the registration table running the register's "record a donation" form. About 30 people gave blood that day.

Awinbe found O-negative donors in the old paper book, and one came in that night. The next morning he asked how a form meant to change one donor's row had changed all 412.

## How the register builds its queries

The register keeps its data in a **relational database**: tables with fixed columns, like a spreadsheet with rules. You talk to it in **SQL** (Structured Query Language). A request in SQL is called a **query**. To find a donor by phone number, the app sends something like:

```sql
SELECT name, blood_group FROM donors WHERE phone = '555 0142'
```

The single quotes mark where a piece of text starts and ends. Everything outside them is the command.

The register's programmer pasted whatever the user typed into the middle of the query. In Python that looks like `f"... WHERE phone = '{phone}'"`. Joining text like this is called **string concatenation**, and it's the root of the problem. The database gets one long string and can't tell the programmer's part from the phone box's.

So if someone types a quote, they close the programmer's text early, and whatever they type next is read as SQL. That's **SQL injection**: input that changes the shape of a query instead of just filling in a value. OWASP (the Open Worldwide Application Security Project) files it under [A05:2025 Injection](https://top10.owasp.org/2025/A05_2025-Injection/) in its current Top 10, and counts more than 14,000 published flaws, each with a CVE number, for SQL injection alone.

## Trying it on a copy you own

Everything below runs on your own machine, in a database that lives in memory. The donors, their short phone numbers (real Ghanaian ones have ten digits) and the dates are made up. Try these inputs only on programs you wrote or have written permission to test; Ghana's law on this is set out in [How networks look to an attacker](../06-network-security/01-networks-and-reconnaissance.md#permission-first).

Here is the register's mistake in miniature. Save it as `register_unsafe.py`:

```python
import sqlite3

db = sqlite3.connect(":memory:")  # a database that lives only while the script runs
db.execute("CREATE TABLE donors (name TEXT, phone TEXT, blood_group TEXT, last_gave TEXT)")
db.executemany("INSERT INTO donors VALUES (?, ?, ?, ?)", [
    ("Ayine Atanga", "555 0142", "O-", "2026-08-03"),
    ("Atiah Agambila", "555 0187", "A+", "2026-10-21"),
    ("Asibiga Anyagre", "555 0219", "O+", "2026-06-14"),
])

def find_by_phone(phone):
    sql = f"SELECT name, blood_group FROM donors WHERE phone = '{phone}'"  # the mistake
    print(sql)
    return db.execute(sql).fetchall()

def record_donation(phone, day):
    sql = f"UPDATE donors SET last_gave = '{day}' WHERE phone = '{phone}'"  # same mistake
    return db.execute(sql).rowcount

print(find_by_phone("555 0142"))
print(find_by_phone("x' OR phone LIKE '%"))
print(record_donation("x' OR phone LIKE '%", "2026-12-01"), "rows changed")
print(db.execute("SELECT name, last_gave FROM donors").fetchall())

# SELECT name, blood_group FROM donors WHERE phone = '555 0142'
# [('Ayine Atanga', 'O-')]
# SELECT name, blood_group FROM donors WHERE phone = 'x' OR phone LIKE '%'
# [('Ayine Atanga', 'O-'), ('Atiah Agambila', 'A+'), ('Asibiga Anyagre', 'O+')]
# 3 rows changed
# [('Ayine Atanga', '2026-12-01'), ('Atiah Agambila', '2026-12-01'), ('Asibiga Anyagre', '2026-12-01')]
```

Run it with `uv run python3 register_unsafe.py`. The comments are what our run printed on 29 December 2026.

Look at the second query it printed. The input `x' OR phone LIKE '%` closed the quote after `x`, then added a condition of its own: "or the phone matches anything" (`%` means "any text" in a `LIKE` pattern). Its last quote pairs up with the programmer's closing quote, so the SQL is still valid, and every donor comes back. In the donation form the same input turns "set the date for this donor" into "set the date for every donor": an `UPDATE` or `DELETE` built by joining strings can be widened to every row. Three rows here, 412 in Binduri. Some databases also run several statements sent together, so an injection can add a new command; Python's `sqlite3` refuses that, but one statement was enough.

## What an injection can do

Injection can reveal data, change it or get someone past a check, so it fits several STRIDE letters.

### Skipping a login check

Suppose the staff sign-in checked the staff code and PIN in one query built the same way. (Storing PINs as typed is a second mistake; [Storing and attacking passwords](../04-identity-and-access/02-storing-and-attacking-passwords.md) explains why.) Type `BB-LEAD' --` in the code box and the query becomes:

```sql
SELECT code FROM staff WHERE code = 'BB-LEAD' --' AND pin = 'whatever'
```

Two dashes start a comment in SQL, so the database ignores the PIN check and returns the `BB-LEAD` row. Against an in-memory `staff` table we got `[('BB-LEAD',)]` back: signed in as that staff member.

### Reading other tables with UNION

`UNION` joins the results of two `SELECT` queries into one list, as long as both return the same number of columns. Through an injectable phone box, someone can add `UNION SELECT ...` and pull rows from another table into the donor results.

They don't know the column count at first, so they guess. When we sent `x' UNION SELECT name FROM sqlite_master --` (`sqlite_master` is SQLite's own list of tables) to the unsafe lookup, the database answered:

```text
OperationalError SELECTs to the left and right of UNION do not have the same number of result columns
```

The error says the guess was wrong and that the box is injectable. Once the column count matches, any table the app's account can read is open, staff records included.

## Why escaping and blocklists don't fix it

**Escaping** means changing dangerous characters so the database reads them as text, for example doubling every single quote. You have to remember it in every query, the rules differ between databases, and it does nothing where the input isn't inside quotes. (This is about SQL; showing text safely in a web page is a different job, covered in [XSS, CSRF and stolen sessions](03-xss-csrf-and-sessions.md).) Picture a "donors who have given at least N times" box that builds `WHERE times_given >= ` plus the number. The input `100 OR last_gave IS NOT NULL` has no quote in it, so escaping leaves it alone, and everyone comes back. OWASP's cheat sheet calls manual escaping "strongly discouraged".

A **blocklist** rejects input containing words or symbols that look like attacks, such as `OR`, `UNION` or `--`. Attackers change the case, put comments inside keywords or use a feature the list forgot. The list also blocks honest input: refuse any name containing "or" and the registration desk can't add a donor called Doris.

## The fix: parameterised queries

A **parameterised query** (also called a **prepared statement**) sends the database two things separately: the SQL with a **placeholder** where each value goes, and the values. The database works out the shape of the query from the SQL alone, and the values can only fill a slot. A quote inside a value is just a character in a phone number nobody has.

In Python's `sqlite3` the placeholder is `?`, and the values go in a tuple as the second argument to `execute()`. Save this as `register_safe.py`:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE donors (name TEXT, phone TEXT, blood_group TEXT, last_gave TEXT)")
db.executemany("INSERT INTO donors VALUES (?, ?, ?, ?)", [
    ("Ayine Atanga", "555 0142", "O-", "2026-08-03"),
    ("Atiah Agambila", "555 0187", "A+", "2026-10-21"),
    ("Asibiga Anyagre", "555 0219", "O+", "2026-06-14"),
])

def find_by_phone(phone):
    sql = "SELECT name, blood_group FROM donors WHERE phone = ?"  # ? is a placeholder
    return db.execute(sql, (phone,)).fetchall()  # the value travels separately

def record_donation(phone, day):
    sql = "UPDATE donors SET last_gave = ? WHERE phone = ?"
    return db.execute(sql, (day, phone)).rowcount

attack = "x' OR phone LIKE '%"
print(find_by_phone("555 0142"))
print(find_by_phone(attack))
print(record_donation(attack, "2026-12-01"), "rows changed")
print(find_by_phone("x' UNION SELECT name FROM sqlite_master --"))

# [('Ayine Atanga', 'O-')]
# []
# 0 rows changed
# []
```

The ordinary lookup still works. The attacks are looked up as phone numbers, nobody has one like that, and nothing changes. The `UNION` attempt doesn't even raise an error, so it gives no hint.

Most languages' database libraries work this way, with `?`, `%s` or `:name` as the placeholder, and Python's documentation warns against building queries with string operations.

### Stored procedures and ORMs, used safely

A **stored procedure** (a named query saved inside the database) is safe only if it uses its arguments as values; one that glues them into a string and runs it is as injectable as the register. An **ORM** (object-relational mapper, a library such as Django's that builds queries from code) parameterises for you, but its raw-SQL options, such as Django's `raw()` or SQLAlchemy's `text()`, need parameters too, never an f-string.

## Layers for when something slips

These layers limit the damage from the one query someone forgets.

Placeholders stand in for values only, never for a table name, a column name or the sort words `ASC` and `DESC` (oldest or newest first). If staff can choose the sort order, map the choice to a fixed string the program owns, and refuse anything else. OWASP calls this allow-list validation:

```python
ORDER = {"oldest": "ASC", "newest": "DESC"}  # the only two sort words SQL will ever see
sort = ORDER.get("newest")  # the user's pick; None for anything else, so refuse
sql = f"SELECT name, last_gave FROM donors WHERE blood_group = ? ORDER BY last_gave {sort}"
```

The f-string is safe here only because it inserts text from the program's own dictionary, never from the user.

**Input validation** checks that input looks right before it reaches the database: a phone number in the register's format, a blood group from the eight real ones. It catches junk early, but honest names and notes can contain quotes, so it can't replace parameters. OWASP's cheat sheet says it complements parameter binding and does not replace it.

**Least privilege** gives the app's database account only what its job needs. In PostgreSQL (another database), the lookup screens could use an account with only `SELECT` on the donors table, and the donation form one that may update only the `last_gave` column (and read `phone` to find the row). OWASP's cheat sheet says, in capitals, not to give application accounts administrator access.

Last, errors: the `UNION` error above helped the attacker. Detailed errors belong in the server's log; the screen should just say the search failed.

## What Binduri changed

Awinbe and the hospital's IT officer restored the backup from the night before the drive and re-entered the real donations from the paper sign-in sheet. The IT officer tested on a copy of the register, never the live one, then rewrote all 23 queries to use placeholders, gave the lookup screens a read-only database account and the donation form one that can change only the donation date, and sent database errors to a log file.

The laptop at the drive had been left signed in all day, and the log couldn't say who typed the input. Who may use which screen is an access-control question ([Access control models](../04-identity-and-access/04-access-control-models.md)).

## In the course

This topic wasn't lectured. In the last class the lecturer said software and web security hadn't been taught (Lecture 16, 35:48 to 36:05) and named the web attacks the lecture would have covered (65:40 to 67:41). The Web Security deck, never presented, defines SQL injection and lists input validation as a best practice. A three-page SQL Injection Countermeasure Examples sheet, left for self-study, covers input checks, parameterised queries and ways to detect attacks.

SQL injection came up in class during Lecture 5's STRIDE exercise on a login page. Students placed it under tampering (38:02 to 39:45); the lecturer said it is information disclosure first, which can then lead to changes or deleting the database (50:25 to 51:01), that it can span several categories, naming information disclosure, tampering and denial of service, with a student adding elevation of privilege (51:50 to 52:13), and that you choose the category from where the input enters the system (52:33 to 52:56).

The mock final, a practice paper, had a hands-on part: an offline demo on a fictional public portal whose search query was built by joining strings, and asked teams to run it beside a fixed version and compare the results.

## Revision

**Key points**

- SQL injection happens when user input is joined into the text of a query and changes its shape.
- It can skip a login check, read other tables through `UNION`, and change or delete rows (OWASP A05:2025 Injection).
- Escaping and blocklists guess which input is dangerous, and keep missing cases.
- Parameterised queries send the SQL and the values separately, so values never become commands. Stored procedures and ORMs are safe only when they do the same.
- Allow-lists, input validation, a least-privilege database account and plain error messages limit the damage when something slips.

**Definitions**

- **SQL**: the language used to ask a relational database for data or tell it to change data.
- **SQL injection**: input written so the database runs part of it as SQL instead of treating it as a value.
- **Parameterised query**: a query sent with placeholders, with the values passed separately so they can only fill the placeholders. Also called a prepared statement.
- **Placeholder**: the marker (`?`, `%s` or `:name`) where a value goes in a parameterised query.
- **Stored procedure**: a named query saved in the database and called by the app.
- **ORM**: a library that turns code objects into database rows and builds the queries for you.
- **Allow-list**: a short list of the only values accepted; anything else is refused.
- **Least privilege**: giving an account only the access its job needs.

**Practice questions**

1. A mattress maker in Mirigu lets customers track an order by typing its order number. The code is `cur.execute("SELECT item, status FROM orders WHERE order_no = " + order_no)`, with no quotes because the number is a number. Rewrite it safely for Python's `sqlite3`, and say what a customer who types `1042 OR order_no > 0` would see before and after your change.

    ??? note "Answer"
        `cur.execute("SELECT item, status FROM orders WHERE order_no = ?", (order_no,))`. Before, the input needs no quote at all: `OR order_no > 0` is true for every row, so they see everyone's orders. After, the whole input is one value, no order has that number, and they see none. (Checking that the input is digits only would also help, as a second layer.)

2. The mattress maker's developer says: "We double every quote and reject any input with `UNION` or `--` in it, so we don't need placeholders." Give two reasons this isn't enough.

    ??? note "Answer"
        Any two of these. Escaping does nothing where the input isn't inside quotes, as question 1 shows. Escaping rules differ between databases, and one forgotten query is enough. Blocklists miss variations (other case, comments inside keywords) and block honest input.

3. The Mirigu order page shows this when a search goes wrong: `no such column: custmer_phone in "SELECT ... FROM orders JOIN customers ..."`. The app connects to the database as its administrator account. What two changes would you make, and what does each protect against?

    ??? note "Answer"
        Log the detailed error and show the customer a plain "Search failed": the message gives away table and column names and the query's shape, which helps someone build a working injection. Give the order page its own account that can only read what it needs (`SELECT` on orders and the customer columns the page shows (nothing else)), so an injection that gets through can't change data or read other tables.

## Further reading

- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html), the defences in order, with examples in several languages
- [OWASP Top 10:2025, A05 Injection](https://top10.owasp.org/2025/A05_2025-Injection/), with how often it was found and the related weaknesses
- [OWASP Query Parameterization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html), the placeholder syntax for many languages and libraries
- [Python's sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html), including how to use placeholders
