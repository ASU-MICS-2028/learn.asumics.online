---
title: "Software flaws: buffer overflows, incomplete mediation and race conditions"
course: cyber-security-essentials
topic: software-and-web-security
order: 1
video: {type: animation, youtube: null}
sources:
  - School/Cyber Security Essentials/lectures/Software Security (Distilled).pptx (self-study deck on Pfleeger ch. 3; error, fault and failure, buffer overflows and defences, incomplete mediation, TOCTTOU, defensive programming; checking only, its examples and numbers not reused)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 5.md (06:25 to 07:31 a list of common software mistakes, input validation first; 08:08 to 09:27 OWASP Top 10 and the NVD named; 10:04 security by design; 10:42 buffer overrun named, a lab would take three hours; 12:16 input validation; 14:08 to 14:25 error handling, change control, race conditions named; 16:15 OWASP secure coding guidelines, patching, code reviews and peer audits; 71:09 fuzz testing named)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (35:48 the lecturer asks whether software and web security were taught; 64:31 to 65:16 application security needed for ProSit 3, a planned lecture on programming errors such as buffer overflow and their countermeasures; 68:13 to 68:31 read the slides and presentation notes instead)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 2.md (119:12 to 125:51 ProSit 3 is about application security, form hypotheses and connect the theory to the symptoms; 143:14 show the attack's symptoms match the scenario)
  - School/Cyber Security Essentials/prosits/3, ProSit 3 trigger 1 (problem only; resources Pfleeger ch. 3 and Stallings and Brown ch. 11)
  - cwe.mitre.org (CWE-787, CWE-121, CWE-190, CWE-367, CWE-602; 2026 CWE Top 25, page updated 16 December 2026, 81,550 CVE records, CWE-787 12th, down from 5th in 2025)
  - top10.owasp.org/2025 (A01 Broken Access Control, A05 Injection)
  - cisa.gov, Memory Safe Languages - Reducing Vulnerabilities in Modern Software Development (CISA and NSA, 24 June 2025) and the CISA alert of the same day (adopting memory-safe languages offers the most comprehensive mitigation); The Case for Memory Safe Roadmaps (6 December 2023)
  - clang.llvm.org/docs/AddressSanitizer.html; OWASP Input Validation Cheat Sheet
  - Runs on 29 December 2026 on our own Mac (Apple clang 21.0.0, arm64), logger.c with -fsanitize=address and with -D_FORTIFY_SOURCE=0 -fstack-protector-strong; logger_fixed.c with -fsanitize=address; rainform.py with uv run python3 (outputs in the lesson)
---

# Software flaws: buffer overflows, incomplete mediation and race conditions

## What you'll learn

When a bug becomes a security flaw, and three classic kinds: buffer overflows, incomplete mediation and race conditions. You'll watch an overflow get caught on your own machine and fix a web form that trusts the browser.

## Before you start

[Security design principles](../01-security-foundations/02-security-design-principles.md) explains complete mediation and least privilege, which come back here. Software Engineering's [Testing](../../software-engineering-essentials/07-testing-data-and-ethics/01-testing-and-quality-assurance.md) covers writing tests. You can follow the C if you've seen a function and an array before.

## The logger that went quiet

Ayishetu Akanbong is the weather observer at the agricultural office in Tempane. Behind the office, a rain gauge on a pole is wired by a long serial cable to an old PC, where a C program, the logger, saves one line from the station every hour. A web form on the same PC shows farmers the last few days' rainfall before they sow.

After a storm one night in August, the logger wasn't running. The last saved reading was from 03:00. The cable had cracked where it went through the wall, and the station had sent one line of electrical noise: the station code, then dozens of junk characters before the first comma.

One noisy line crashed the program. Could someone send that line on purpose?

## Bugs, flaws and vulnerabilities

A **bug** is a mistake that makes a program do something its writer didn't intend (Pfleeger's textbook calls the human slip an error, the flaw it leaves in the code a fault, and the wrong behaviour you see a failure). It becomes a **vulnerability** when someone can use it against a security goal: the logger crash broke availability by accident, and chosen bytes might do worse.

**CWE** (Common Weakness Enumeration), run by MITRE, numbers the kinds of weakness, such as CWE-787, out-of-bounds write. A **CVE** is one real flaw in one product ([How networks look to an attacker](../06-network-security/01-networks-and-reconnaissance.md)). In MITRE's 2026 CWE Top 25, built from 81,550 CVE records, out-of-bounds write is 12th, down from 5th in 2025.

## Buffer overflows

A **buffer** is a fixed piece of memory set aside for data. A **buffer overflow** happens when a program writes more into it than it holds, and the extra spills into the memory next to it.

C allows this because it trusts the programmer. An array in C is just a starting address: C doesn't record its length or check the index when you write. That keeps C fast and small (it still runs loggers, routers and printers), and one missing length check can corrupt memory.

Here is the heart of the Tempane logger:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Each sensor line looks like: TMP1,06,12.4 (station, hour, rain in mm) */
static void log_line(const char *line)
{
    char station[8];               /* room for 7 letters and the closing \0 */
    const char *comma = strchr(line, ',');
    if (comma == NULL)
        return;

    size_t len = comma - line;
    memcpy(station, line, len);    /* FLAW: never checks len against 8 */
    station[len] = '\0';

    printf("station %s: %s", station, comma + 1);
}

int main(void)
{
    char line[256];
    while (fgets(line, sizeof line, stdin) != NULL)
        log_line(line);
    return 0;
}
```

It copies everything before the first comma into `station`. `TMP1` is 4 bytes; the storm's line had 42 bytes before the comma.

### What the spill can reach

`station` lives on the **stack**, the area of memory where each running function keeps its local variables. Beside them the computer keeps bookkeeping, including the **return address**: where to carry on when the function finishes.

```mermaid
flowchart TB
    subgraph Frame["log_line's stack frame (simplified)"]
        direction TB
        A["station: 8 bytes"] --> B["other saved values"] --> C["return address"]
    end
    N["42 bytes of noise"] -- "memcpy writes past the end" --> A
```

Noise turns the return address into nonsense, so the program crashes when the function returns. **Stack smashing** is the deliberate version: an attacker shapes the extra bytes so the return address points where they choose, and the program runs their instructions with its own rights. We won't show how to build such input.

### Watching it get caught

Save the program as `logger.c` and make `noisy.txt`, with one normal line and one like the storm's (4 letters, 38 tildes, then the comma):

```text
TMP1,06,12.4
TMP1~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~,07,3.0
```

**AddressSanitizer** (ASan), built into clang and gcc, stops the program at the first bad memory access. On our Mac (Apple clang 21, 29 December 2026):

```bash
cc -g -fsanitize=address logger.c -o logger_asan
./logger_asan < noisy.txt
```

It printed the first line, then stopped with exit status 134 and a report (addresses trimmed):

```text
station TMP1: 06,12.4
ERROR: AddressSanitizer: stack-buffer-overflow on address ...
WRITE of size 42 at ... thread T0
    #1 ... in log_line logger.c:14
    #2 ... in main logger.c:24
    [32, 40) 'station' (line 8) <== Memory access at offset 40 overflows this variable
SUMMARY: AddressSanitizer: stack-buffer-overflow logger.c:14 in log_line
```

It names the variable, the line and the size of the write. ASan slows a program, so it's for testing.

A **stack canary** works in the field: the compiler puts a secret random value next to the return address and checks it just before the function returns. We turned off another protection to see the canary alone:

```bash
cc -g -D_FORTIFY_SOURCE=0 -fstack-protector-strong logger.c -o logger_canary
./logger_canary < noisy.txt
```

```text
station TMP1: 06,12.4
station TMP1~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~: 07,3.0
Abort trap: 6
```

The overflow happened (the junk got printed), and the canary stopped the program as the function returned (exit status 134). Run these in a terminal; piped output can lose the printed lines when the program aborts.

### The fix

Those are safety nets. The fix is one check before the copy:

```c
    size_t len = comma - line;
    if (len >= sizeof station) {   /* FIX: check the length first */
        fprintf(stderr, "rejected: station name is %zu bytes\n", len);
        return;
    }
    memcpy(station, line, len);
    station[len] = '\0';
```

Rebuilt with ASan and run on `noisy.txt`, it printed `station TMP1: 06,12.4`, then `rejected: station name is 42 bytes`, and exited with status 0.

### The defences, layer by layer

| Defence | What it does | Where it comes from |
|---|---|---|
| Bounds checks | Compare the length with the space before writing; use calls that take a size, such as `fgets` (never `gets`, which C11 removed) | You, in the code |
| Stack canary | Detects a smashed return address before it's used | The compiler (`-fstack-protector-strong`) |
| ASLR | Address space layout randomisation: moves the stack and libraries each run, so an attacker can't predict where to jump | The operating system |
| Non-executable memory | Marks the stack and heap as data, so bytes there can't run as instructions | The processor and operating system |
| Memory-safe languages | The language checks every index and length for you | Rust, Go, Java, C#, Python and others |

Only the last row removes the whole class. When CISA and the NSA published [Memory Safe Languages: Reducing Vulnerabilities in Modern Software Development](https://www.cisa.gov/resources-tools/resources/memory-safe-languages-reducing-vulnerabilities-modern-software-development) on 24 June 2025, CISA's notice said adopting memory-safe languages "offers the most comprehensive mitigation". The other rows protect the C already out there.

### Integer overflow, briefly

An unsigned C number has a fixed size and wraps round past the top (signed ones are worse: the result is undefined). In 16 bits, 65,535 + 1 gives 0, which is **integer overflow** (CWE-190), and if that number is a buffer size the program sets aside far too little room. Check sizes before you add or multiply.

## Incomplete mediation

**Mediation** means checking that a request is allowed before carrying it out. **Complete mediation** checks every request, every time, at a place the user can't skip; **incomplete mediation** leaves a path without the check. On the web the usual gap is the browser. The Tempane rainfall form:

```html
<form action="/v1/rain">
  <select name="station"><option>TMP1</option></select>
  <input type="number" name="days" min="1" max="31">
  <input type="hidden" name="file" value="tmp1_rain.csv">
</form>
```

The `max="31"` stops a farmer typing 5000 in the box, and the **hidden field** is a value the page sends without showing it. Both live in the user's browser, and anyone can edit the page or send their own request instead. CWE calls this CWE-602, client-side enforcement of server-side security.

This script runs both versions on `127.0.0.1` (your own machine) with invented data, and sends four requests:

```python
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from urllib.request import urlopen

# Invented data in a throwaway folder
data = Path(tempfile.mkdtemp())
(data / "tmp1_rain.csv").write_text("2026-08-01,12.4\n2026-08-02,0.0\n2026-08-03,31.6\n")
(data / "officer_notes.txt").write_text("TMP2 gauge blocked by a wasp nest, 4 to 9 Aug\n")

STATIONS = {"TMP1": "tmp1_rain.csv"}  # the only files the form may show


class RainForm(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/v1/rain":
            name = q["file"]  # FLAW: trusts the hidden field and max="31"
        else:
            # FIX: the server decides which file, and checks days itself
            if q.get("station") not in STATIONS:
                return self.send_error(400, "unknown station")
            if not q.get("days", "").isdigit() or not 1 <= int(q["days"]) <= 31:
                return self.send_error(400, "days must be 1 to 31")
            name = STATIONS[q["station"]]
        lines = (data / name).read_text().splitlines()
        body = "\n".join(lines[: int(q["days"])])
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass  # keep the output short


server = HTTPServer(("127.0.0.1", 8077), RainForm)  # your own machine only
threading.Thread(target=server.serve_forever, daemon=True).start()


def ask(query):
    try:
        with urlopen("http://127.0.0.1:8077" + query) as r:
            return r.read().decode()
    except Exception as e:
        return str(e)


print(ask("/v1/rain?station=TMP1&days=2&file=tmp1_rain.csv"))  # what the form sends
print(ask("/v1/rain?station=TMP1&days=2&file=officer_notes.txt"))  # hidden field edited
print(ask("/v2/rain?station=TMP1&days=2&file=officer_notes.txt"))  # file ignored
print(ask("/v2/rain?station=TMP1&days=5000"))  # browser limit skipped
server.shutdown()

# 2026-08-01,12.4
# 2026-08-02,0.0
# TMP2 gauge blocked by a wasp nest, 4 to 9 Aug
# 2026-08-01,12.4
# 2026-08-02,0.0
# HTTP Error 400: days must be 1 to 31
```

Save it as `rainform.py` and run `uv run python3 rainform.py` (output from our run, 29 December 2026). Changing one hidden value made version 1 hand over a staff file. Version 2 maps the station code to a file itself and checks `days` even though the browser already did.

The same mistake sits behind broken access control (trusting a user ID in the request, A01 in the OWASP Top 10:2025, see [Access control models](../04-identity-and-access/04-access-control-models.md)) and injection (A05, [SQL injection](02-sql-injection.md)).

## Race conditions and TOCTOU

In a **race condition** the result depends on the timing of things running at once; Software Engineering's [queues, storage and concurrency](../../software-engineering-essentials/05-software-architecture/06-queues-storage-and-concurrency.md) shows the lost-update kind. The security kind is **TOCTOU**, time of check to time of use (CWE-367): a program checks something, acts on it a moment later, and in between the thing changes.

The logger PC has an export tool, run with administrator rights, that copies a day's readings to a file name a technician chooses. It first asks "may this technician write to that file?", then opens the file and writes, still as administrator.

```mermaid
sequenceDiagram
    participant T as Technician's account
    participant E as Export tool (admin rights)
    participant F as File system
    T->>F: create my_day.csv (his own file)
    T->>E: export to my_day.csv
    E->>F: check: may he write my_day.csv? yes
    Note over T,F: the gap
    T->>F: swap my_day.csv for a link to the calibration file
    E->>F: open my_day.csv and write (as admin)
    Note over F: the calibration file is overwritten
```

The fix is to make check and use one step: drop to the technician's own rights before opening, so the operating system checks at the moment of opening, and open the file once, refusing a symbolic link at the end of the path (`O_NOFOLLOW`), then check the opened file itself. A real race, in OpenSSH's server, appears in [How networks look to an attacker](../06-network-security/01-networks-and-reconnaissance.md).

## Habits that stop flaws being written

Validate input on the side you control: say what good input looks like (a station code of 1 to 7 letters and digits, 1 to 31 days) and reject the rest, which OWASP's Input Validation Cheat Sheet calls allow-list validation.

Give each program the least rights it needs. Ayishetu's logger now runs as its own user that can write only its data folder, so an exploited overflow gets little.

Have someone else read security-sensitive code. A reviewer seeing "copy into `station`" asks how long it can be.

Test with bad input. Run the tests with ASan on, and add cases for a 42-byte station code and `days=0`. **Fuzzing** goes further: a tool feeds the program huge numbers of random or altered inputs and reports any that crash it, so it would have found the storm's line before the storm did.

Every demo here runs on your own machine with invented data. Test only programs you wrote or systems you own or have written permission to test; [Permission first](../06-network-security/01-networks-and-reconnaissance.md#permission-first) explains Ghana's law, including the [Electronic Transactions Act 2008 (Act 772)](https://csa.gov.gh/resources/Electronic%20Transactions%20Act.pdf) and the [Cybersecurity Act 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf).

## In the course

Software security wasn't lectured. In Lecture 5 the lecturer ran through a list of common software mistakes (06:25 to 16:15), from input validation to race conditions, calling buffer overrun worth a three-hour lab of its own (10:42); fuzz testing got a mention later (71:09). In Lecture 16 he pointed out that he hadn't taught it (35:48), named the missing lecture on programming errors such as buffer overflow (64:31 to 65:16), and asked us to read its slides and notes instead (68:13 to 68:31).

So we learned it from the Software Security (Distilled) slides and used it in ProSit 3's first trigger, where a status screen and the main order record disagreed about whether a batch had passed its quality check. At its kickoff the lecturer said ProSit 3 was about application security and asked us to tie each hypothesis to a flaw's symptoms (ProSit 2 presentations, 119:12 to 125:51). We never compiled or ran C: the planned Lab 4, a SEED system and software security exercise, never ran. The demos here are our own.

## Revision

**Key points**

- A bug is a vulnerability when someone can use it against a security goal. Validate with an allow-list, run with least privilege, get code reviewed, and test with bad input, ASan and fuzzing.
- C doesn't check bounds, so a missing length check lets data spill over the return address. Check lengths; canaries, ASLR and non-executable memory are safety nets; memory-safe languages remove the class.
- The user can change anything the browser holds, hidden fields and `max` limits included. The server must decide and check.
- TOCTOU races live in the gap between a check and the action it guards, so make them one step.

**Definitions**

- **Buffer overflow**: writing more data into a fixed block of memory than it holds, so it overwrites what's next to it.
- **Stack canary**: a secret value placed beside the return address and checked before a function returns.
- **Incomplete mediation**: a request that reaches an action without being checked at a place the user can't skip.
- **TOCTOU**: time of check to time of use, a race where the thing checked changes before it's used.
- **Fuzzing**: feeding a program large numbers of random or mutated inputs to find ones that crash it.

**Practice questions**

1. A stone quarry in Kandiga logs each truck at the gate with a C program that copies the number plate into `char plate[12]` with `strcpy`. In a test on the quarry's own copy, a 60-character plate crashes it. The owner says a crash isn't a security problem. What would you tell him, and what would you change?

    ??? note "Answer"
        A crash already breaks availability, and an overflow that crashes on random bytes may run chosen code if someone shapes them. Check the length before copying and reject anything over 11 characters, build with stack protection, and test with ASan. A memory-safe rewrite would rule the class out.

2. On the quarry's website, the Order button turns grey once a builder has used up their credit. The server takes any order that arrives and never checks the credit. What's wrong, and what's the fix?

    ??? note "Answer"
        Incomplete mediation: the only check is in the builder's browser, so anyone can re-enable the button or post the order directly. The server must check the builder's credit itself on every order, and refuse it when the credit is used up.

3. A backup script at the quarry runs as administrator. It checks that `/home/clerk/report.txt` belongs to the clerk, then opens it by name and copies it to a shared folder. How could the clerk misuse it, and what's the fix?

    ??? note "Answer"
        A TOCTOU race: between the check and the open, the clerk can swap `report.txt` for a link to a file only the administrator may read, and the script copies it out. Run the copy with the clerk's own rights, or open the file once, refusing links, and check the opened file.

## Further reading

- The [2026 CWE Top 25](https://cwe.mitre.org/top25/archive/2026/2026_cwe_top25.html), with entries for [CWE-787](https://cwe.mitre.org/data/definitions/787.html), [CWE-602](https://cwe.mitre.org/data/definitions/602.html), [CWE-367](https://cwe.mitre.org/data/definitions/367.html) and [CWE-190](https://cwe.mitre.org/data/definitions/190.html)
- CISA and NSA, [Memory Safe Languages: Reducing Vulnerabilities in Modern Software Development](https://www.cisa.gov/resources-tools/resources/memory-safe-languages-reducing-vulnerabilities-modern-software-development) (2025), and the earlier joint guide [The Case for Memory Safe Roadmaps](https://www.cisa.gov/resources-tools/resources/case-memory-safe-roadmaps) (2023)
- [Clang AddressSanitizer documentation](https://clang.llvm.org/docs/AddressSanitizer.html)
- OWASP [Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) and [Secure Code Review Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html)
- [SEED Labs: buffer overflow](https://seedsecuritylabs.org/Labs_20.04/Software/Buffer_Overflow_Setuid/), a free lab, in the SEED virtual machine on your own computer, where you attack a practice program and then switch the defences back on to see what each stops
