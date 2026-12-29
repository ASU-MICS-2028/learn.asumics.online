---
title: "XSS, CSRF and stolen sessions"
course: cyber-security-essentials
topic: software-and-web-security
order: 3
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 16.md (35:48 lecturer asks whether software and web security were taught; 65:40 web attacks named, SQL injection and cross-site scripting; 66:32 session cookie generated after sign-in; 67:00 session hijacking, OWASP Top 10 named; no lab or assignment on it, 67:41)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 7.md (102:36 to 102:57 session tokens and session cookies named as tokens; 168:37 session theft and session hijacking named in passing, "discuss later")
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 8.md (second recording, 12:22 cross-site request forgery read out from the OWASP broken access control page)
  - KB/ashesi/notes/Cyber Security Essentials/Lectures/Lecture 5.md (10:54 cross-site scripting named as something that could be a lab)
  - KB/ashesi/notes/Cyber Security Essentials/Presentations/ProSit 2 Presentations 2.md (125:51 while setting up ProSit 3, cross-site scripting given as an attack a hypothesis could name)
  - School/Cyber Security Essentials/lectures, L15 Web Security deck (12 slides, never presented; slide 4 lists XSS, CSRF, insecure authentication with session hijacking; slide 5 secure session management, no session IDs in URLs, secure cookies; checking only)
  - School/Cyber Security Essentials/lectures, Web Security Examples sheet (checking only; its comment-box, cookie-theft, bank-transfer and hidden-form examples not reused)
  - School/Cyber Security Essentials/prosits/3, ProSit 3 trigger 1 (problem only); lectures, ProSit 3 trigger 2 (learning needs ask whether a connection involved an authenticated session; problem only)
  - School/Cyber Security Essentials/prosits/2, Authentication and Access Control Assignment (session controls are logout, deny protected requests without a valid session, no tokens or credentials in URLs or logs; session theft listed as a possible residual weakness)
  - github.com/ASU-MICS-2028/cs-group-3-assignment-1 (commit 15d2cc8) server.js lines 101 to 106 (rolling idle expiry, httpOnly true, sameSite 'strict', secure false on localhost with "set true behind HTTPS", maxAge from IDLE_MINUTES) and line 308 (regenerate at sign-in, "stops session fixation"); config.js line 8 (IDLE_MINUTES = 15)
  - top10.owasp.org/2025 (A01 Broken Access Control lists CWE-352 CSRF and CWE-1275 SameSite; A05 Injection lists CWE-79 XSS; A07 Authentication Failures lists CWE-384 session fixation and CWE-613 insufficient session expiration)
  - cheatsheetseries.owasp.org Session Management (64 bits of entropy; idle timeouts 2 to 5 minutes for high-value apps, 15 to 30 for low risk; renew the session ID after any privilege change; timeouts enforced on the server)
  - cheatsheetseries.owasp.org CSRF Prevention (synchronizer token pattern; SameSite Strict, Lax, None; Lax still sends cookies on cross-site top-level GET; Chromium defaults to Lax, Firefox and Safari don't; SameSite is defence in depth; re-authentication for sensitive operations; XSS can defeat all CSRF mitigations; no GET for state changes)
  - cheatsheetseries.owasp.org XSS Prevention (encode for the context; HTML encoding alone doesn't protect JavaScript, CSS or URL contexts; safe sinks such as textContent; don't rely on CSP alone), DOM based XSS Prevention, Content Security Policy (defence in depth)
  - Code run with uv run python3 (Python 3.14.10) on 29 December 2026 on our own Mac, no network use (encode_demo.py, session_demo.py; outputs in the lesson)
---

# XSS, CSRF and stolen sessions

## What you'll learn

How a website remembers you've signed in, and how that gets abused: stolen or planted sessions, scripts slipped into a page (XSS), and requests your browser sends without you meaning to (CSRF). You'll run the defences in code and place each in OWASP's lists.

## Before you start

[Who are you and what may you do?](../04-identity-and-access/01-who-are-you-and-what-may-you-do.md) covers sign-in and session limits. [SQL injection](02-sql-injection.md) is XSS's cousin: data treated as code. [Certificates, PKI and TLS](../05-cryptography/05-certificates-pki-and-tls.md) explains HTTPS, which the Secure cookie flag needs.

## Fourteen sellers who sold nothing

Azumah Abaane is an electrician with a kiosk near Widana market. In the evenings he runs Widana Deals (`widana-deals.example`), a community classifieds site he built himself, where people post things for sale (a used bicycle, a deep freezer, a goat) and others comment to ask or haggle.

One Saturday in November, a new account posted "Sewing machine, works well, 600 cedis" at 06:12. By 09:30, fourteen sellers had messaged Azumah. All their listings showed SOLD, though none had sold anything, and under each sat a comment from the seller's own account: "Gone, sorry."

His logs showed the requests coming from the sellers' own signed-in phones, and each of the fourteen had opened the sewing machine listing that morning. How can opening a page make your own account act, and what would have stopped it?

## Sessions and cookies

HTTP, the web's basic protocol, forgets you between requests. So after you sign in, the server makes up a **session ID**, a long random string, and hands it to your browser in a **cookie**, a small named value the browser sends back with every later request to that site. The browser attaches it whoever caused the request, and the server treats whoever shows the ID as you, so it works like your password until the session ends.

OWASP's [Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) asks for at least 64 bits of randomness in a session ID. Python's `secrets` gives 256:

```python
import hmac
import secrets
from http.cookies import SimpleCookie

# A new session ID: 32 random bytes from the operating system's secure generator
session_id = secrets.token_urlsafe(32)
print(len(session_id), "characters")

# The cookie that carries it, with all three flags set
cookie = SimpleCookie()
cookie["wd_session"] = session_id
cookie["wd_session"]["httponly"] = True
cookie["wd_session"]["secure"] = True
cookie["wd_session"]["samesite"] = "Lax"
cookie["wd_session"]["path"] = "/"
print(cookie.output().replace(session_id, "<id>"))

# 43 characters
# Set-Cookie: wd_session=<id>; HttpOnly; Path=/; SameSite=Lax; Secure
```

`Set-Cookie` is a **header**, a line of extra information sent with a request or reply. This is the first half of `session_demo.py`; the second half is in the CSRF section.

## Stolen, planted and forgotten sessions

**Session hijacking** means someone else gets your session ID and uses it. A script in your page can read a cookie not marked HttpOnly. A cookie sent over plain HTTP can be read by anyone watching the network, such as on open café Wi-Fi. IDs also leak through links and logs.

**Session fixation** runs the other way: the attacker plants a session ID they know in your browser before you sign in, for example through a site that accepts an ID from a link. If the server keeps that ID after sign-in, the attacker's copy is signed in as you. The fix is a brand new ID at sign-in (and whenever rights change).

Akudugu Asampana, a Widana seller, posted her deep freezer from a laptop at her uncle's provisions shop and closed the tab without signing out. Widana's sessions lasted 30 days, so the next person on that laptop posted three rude comments in her name.

An **idle timeout** ends a session after a stretch with no requests; an **absolute timeout** ends it a fixed time after sign-in, however busy. OWASP says common idle timeouts are 2 to 5 minutes for high-value apps and 15 to 30 for low-risk ones, and that the server, not the page, must enforce them. Lesson [04-01](../04-identity-and-access/01-who-are-you-and-what-may-you-do.md) gives NIST's limits. Signing out should destroy the session on the server.

## Three cookie flags

Two addresses are **same-site** when they share a registered domain, so `photos.widana-deals.example` and `widana-deals.example` are same-site and any other domain is cross-site. Set SameSite yourself: OWASP's [CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) notes that Chromium-based browsers treat a cookie with none as Lax, but Firefox and Safari don't.

| Flag | What the browser does | What it stops |
|---|---|---|
| `HttpOnly` | Won't let page scripts read the cookie | A script copying the session ID out |
| `Secure` | Sends it only over HTTPS | Someone on the network reading it off plain HTTP |
| `SameSite=Strict` | Never sends it on requests started by another site | Most CSRF, but you arrive looking signed out when you follow a link in |
| `SameSite=Lax` | Sends it when you follow a link in from another site (a GET, the request a plain link makes), not on other cross-site requests | Cross-site form submissions (POSTs), but not a change made by GET |
| `SameSite=None` | Sends it everywhere; needs `Secure` | Nothing |

HttpOnly doesn't stop XSS: Widana's script never needed the cookie.

## Cross-site scripting

**Cross-site scripting (XSS)** happens when a site puts someone else's text into its page so that the browser runs it as code, as part of the site, with the viewer's session.

The sewing machine's description held a short script. Azumah's page pasted descriptions straight into the HTML, so each signed-in visitor's browser ran it, and it marked each of that visitor's listings sold and posted a comment from their account.

```mermaid
sequenceDiagram
    participant A as New account
    participant W as widana-deals.example
    participant S as A seller's phone
    A->>W: Posts listing, description hides a script
    W->>W: Saves it as typed
    S->>W: Opens the listing (session cookie attached)
    W->>S: Page with the script pasted in
    S->>W: Script marks each of that visitor's listings sold (cookie attached)
    W->>W: Valid session, so it obeys
```

XSS comes in three kinds, by where the script lives:

| Kind | Where the script comes from | A Widana example |
|---|---|---|
| Stored | Saved on the server, shown to everyone who opens the page | The sewing machine description |
| Reflected | A link; the server copies it from the request into its reply | A search page printing "No results for" plus whatever follows `?q=` |
| DOM-based | The page's own JavaScript copies it from the address bar into the DOM (the browser's live copy of the page) | A gallery script putting the part after `#` into the page with `innerHTML`; that part never reaches the server |

## Encoding by context

The main fix is **output encoding**: when you put someone's text into a page, turn characters that mean something to the browser into harmless stand-ins, so `<` becomes `&lt;` and shows on screen instead of starting a tag. The encoding depends on where the text lands. Three places (the text is invented and harmless):

```python
import html
from urllib.parse import quote

# A listing description as a seller typed it (invented, and harmless)
desc = 'Sewing machine, works well <script>document.body.innerHTML="Shop closed"</script>'

# Wrong: paste the text straight into the page
print("<p>" + desc + "</p>")

# Right for the page body: HTML-encode it
print("<p>" + html.escape(desc) + "</p>")

# An attribute needs its quotes encoded too (html.escape does this by default)
title = 'Freezer" onmouseover="document.title=1'
print('<img alt="' + html.escape(title) + '">')

# A value going into a link's query string needs URL encoding
print('<a href="/search?q=' + quote("freezer & stand") + '">search</a>')

# <p>Sewing machine, works well <script>document.body.innerHTML="Shop closed"</script></p>
# <p>Sewing machine, works well &lt;script&gt;document.body.innerHTML=&quot;Shop closed&quot;&lt;/script&gt;</p>
# <img alt="Freezer&quot; onmouseover=&quot;document.title=1">
# <a href="/search?q=freezer%20%26%20stand">search</a>
```

Save it as `encode_demo.py` and run `uv run python3 encode_demo.py` (output from our Mac, 29 December 2026). Opened as a local HTML file, the first line replaces the page with "Shop closed"; the second shows the text, tags and all. Unencoded, the attribute's quote would close `alt` early and start an attribute that runs code. OWASP's [XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) has rules for each place text can land (page body, attribute, JavaScript, CSS, URL), and HTML encoding alone doesn't protect the last three, so keep other people's text out of scripts and styles. Flask's Jinja2 templates and React encode by default; the risk is in the switches that turn it off (`|safe`, `dangerouslySetInnerHTML`). In the browser, `textContent` shows text as text while `innerHTML` parses it as HTML, so that swap fixes the DOM-based example.

## Content Security Policy

A **Content Security Policy (CSP)** is a header telling the browser which scripts a page may run. A tight one for Widana:

```text
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'
```

`script-src 'self'` allows only script files from Widana's own address. Without `'unsafe-inline'`, scripts written inside the page and `onmouseover=` attributes are blocked, so the sewing machine script wouldn't have run. OWASP's stronger "strict" policies use a nonce or hash instead of 'self'. It is a second layer behind encoding, never a replacement.

## Cross-site request forgery

Reviewing the site, Azumah found a second way listings got marked sold. Each listing had a "Mark as sold" link, `widana-deals.example/listing/88/mark-sold`, and tapping it marked the listing sold at once. A WhatsApp message could carry that link under a friendly label ("more photos here"); if listing 88's seller tapped it while signed in, the cookie went along and the server obeyed.

That's **cross-site request forgery (CSRF)**: another site or message makes your browser send a request to a site where you're signed in. The attacker never sees the reply or your session ID; the request only has to act.

OWASP's CSRF cheat sheet says to use your framework's built-in CSRF protection first if it has one. Its defences:

1. Never change anything with a GET; use POST. Lax still sends the cookie on a link in.
2. Set SameSite, but as an extra layer: OWASP says it is enough alone only when several conditions all hold.
3. Put an **anti-CSRF token** in every form: a random value kept in the session and checked on each change. Another site can't read Widana's pages, so it can't learn the token.
4. Check that the browser's `Origin` header matches the site's own address.
5. Ask for the password or passkey again before risky actions, such as deleting the account.

The token check is a few lines. The second half of `session_demo.py`:

```python
# An anti-CSRF token, kept in the server's session and put in each form
sessions = {session_id: {"user": "azumah", "csrf": secrets.token_urlsafe(32)}}

def mark_sold(sid, form):
    s = sessions.get(sid)
    if s is None:
        return "401: not signed in"
    if not hmac.compare_digest(form.get("csrf", ""), s["csrf"]):
        return "403: missing or wrong form token"
    return "200: listing marked sold"

real_form = {"listing": "88", "csrf": sessions[session_id]["csrf"]}
forged_form = {"listing": "88"}  # another site can't read the token, so it can't send it
print(mark_sold(session_id, real_form))
print(mark_sold(session_id, forged_form))
print(mark_sold("made-up-id", real_form))

# 200: listing marked sold
# 403: missing or wrong form token
# 401: not signed in
```

`hmac.compare_digest` takes the same time wherever the strings differ, so the response time doesn't show how much of the token was right.

Saturday's script ran inside Widana's own page, so its requests were same-site and it could read any token there. As OWASP warns, XSS can defeat all CSRF defences, so fix the XSS first.

## What Azumah changed

He encoded every listing, comment and search term, used `textContent` in the gallery and added the CSP. The cookie became HttpOnly, Secure and SameSite=Lax, with a new ID at sign-in, a 30-minute idle timeout and a 7-day absolute one. "Mark as sold" became a POST with a token, and deleting an account asks for the password again. He removed the listing, ended every session and restored the fourteen from his logs.

He tested it all on a copy of the site on his own laptop at `127.0.0.1`. Do the same: test only code you wrote or a site whose owner gave you written permission. For practice, run OWASP Juice Shop, a deliberately broken shop, on your own machine (the syllabus's planned Lab 5 named it, WebGoat or a SEED web exercise). The law in Ghana is in [Permission first](../06-network-security/01-networks-and-reconnaissance.md#permission-first).

## Where these sit in OWASP

The CWE numbers are MITRE's IDs for types of weakness.

| Problem | OWASP Top 10:2025 |
|---|---|
| XSS (CWE-79) | A05 Injection |
| CSRF (CWE-352), wrong SameSite (CWE-1275) | A01 Broken Access Control |
| Session fixation (CWE-384), sessions that don't expire (CWE-613) | A07 Authentication Failures |

A01 also holds the checks in [Access control models](../04-identity-and-access/04-access-control-models.md).

## In the course

Web security wasn't lectured; [Software flaws](01-software-flaws.md) tells how this part of the course reached us. In the last class the session cookie a site issues after sign-in (Lecture 16, 66:32) and session hijacking, with a pointer to the OWASP Top 10 (67:00), got a few minutes. Lecture 7 named session tokens (102:36 to 102:57) and session theft in passing (168:37), Lecture 8's second recording read CSRF off OWASP's broken access control page (12:22), and Lecture 5 said XSS could fill a lab (10:54). We were told a ProSit 3 hypothesis could name XSS (ProSit 2 presentations, second session, 125:51), and ProSit 3's second release asked what records would show whether an unexplained connection came from a signed-in session. The Web Security Examples sheet covered XSS, cookie theft and CSRF; this lesson's setting and code are new.

The Authentication and Access Control practical, a student records portal with passkey sign-in, asked for a working logout, refusal of requests with no valid session, and no tokens in URLs or logs. Group 3's Node and Express portal ([cs-group-3-assignment-1](https://github.com/ASU-MICS-2028/cs-group-3-assignment-1)) sets its session cookie HttpOnly and SameSite=Strict, with a 15-minute idle timeout that each request pushes forward (`server.js` lines 101 to 106, `config.js` line 8), and issues a new session ID once the passkey checks out, commented as stopping session fixation (`server.js` line 308). Secure is off because the app runs on plain HTTP on localhost, with a note to turn it on behind HTTPS (line 105).

## Revision

**Key points**

- A session ID works like your password until the session ends, and the browser sends its cookie with every request to that site.
- Issue a new ID at sign-in, keep IDs out of links and logs, and end sessions on the server after idle and absolute limits.
- HttpOnly hides the cookie from scripts, Secure keeps it off plain HTTP, and SameSite decides whether other sites' requests carry it.
- XSS is someone's text run as code in your page: encode for where it lands, use `textContent`, add a CSP.
- CSRF is another site making your browser act: no changes by GET, plus SameSite, tokens and Origin checks. XSS gets past all of them.

**Definitions**

- **Session ID**: a random string the server issues at sign-in and treats as proof it's you.
- **Session fixation**: planting a known session ID in a victim's browser before they sign in.
- **Cross-site scripting (XSS)**: other people's text run as script in a site's pages; stored, reflected or DOM-based.
- **Output encoding**: turning characters the browser treats as code into harmless stand-ins, for where the text goes.
- **Content Security Policy**: a header saying which scripts a page may run.
- **Cross-site request forgery (CSRF)**: another site causing your signed-in browser to send a request you didn't mean.
- **Anti-CSRF token**: a random session value required in every form that changes something.

**Practice questions**

1. Traders in Doba post market prices on a small website whose search page prints "No prices found for" plus whatever follows `?item=` in the link. A link shared in a traders' group has a script in its `item=` part. What kind of XSS is this, and what's the fix?

    ??? note "Answer"
        Reflected XSS: the server copies the script from the link into its reply. HTML-encode the search term (`html.escape`, or a template that encodes by default), with a CSP blocking inline scripts as a second layer.

2. The Doba price site sends `Set-Cookie: doba_sid=...; Path=/` after sign-in, over HTTPS, and sessions last until the trader signs out. What would you change, and what does each change stop?

    ??? note "Answer"
        Add `HttpOnly` (scripts can't read the ID), `Secure` (never over plain HTTP) and `SameSite=Lax` or `Strict` (most other sites' requests don't carry it). Add server-side idle and absolute timeouts, so a session left open on a shared phone ends, and a new ID at each sign-in against fixation.

3. The Doba site deletes a price post with a POST to `/post/31/delete`, and its session cookie is `SameSite=Lax`. A page on another domain offers a "Claim a free listing" button whose form posts to that address. If a signed-in trader presses it, is the post deleted? Is Lax enough?

    ??? note "Answer"
        In a browser that applies Lax, no: Lax doesn't send the cookie on a cross-site POST, so the request arrives signed out. But Lax isn't enough alone. Some browsers and old clients ignore SameSite, and a subdomain counts as same-site, so add an anti-CSRF token to the form and check that `Origin` is the site's own address.

## Further reading

- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OWASP Cross Site Scripting Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) and [DOM based XSS Prevention](https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html) cheat sheets
- [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OWASP Top 10:2025](https://top10.owasp.org/2025/)
- [MDN: Using HTTP cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies)
- [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/)
