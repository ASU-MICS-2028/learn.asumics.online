---
title: Designing for people with different needs
course: software-engineering-essentials
topic: user-experience-design
order: 2
video: {type: presenter, youtube: null}
sources:
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 1.md (72:56 to 87:51)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 2.md (00:40 to 04:39, 89:52 onward)
  - KB/ashesi/notes/Software Engineering Essentials/Lectures/Lecture 7.md (31:54 to 32:49)
  - School/Software Engineering Essentials/prosit/1 (Prosit 1 brief)
  - School/Software Engineering Essentials/Midsem Interview - Question 1 Rubric.md (topic only)
  - WCAG 2.2, https://www.w3.org/TR/WCAG22/ (1.1.1, 1.4.1, 1.4.3, 1.4.4, 2.1.1, 2.2.1, 2.2.2, 2.4.7, 2.5.8, 3.3.7, 4.1.2; contrast ratio and relative luminance definitions)
  - W3C, Making content usable for people with cognitive and learning disabilities, https://www.w3.org/TR/coga-usable/
  - WHO disability fact sheet, https://www.who.int/news-room/fact-sheets/detail/disability-and-health
  - github.com/ASU-MICS-2028/se-company-a-capstone (changes/2026-12-16-screen-readers-say-number-ending.md, docs/ux/accessibility.md)
  - github.com/ASU-MICS-2028/se-company-b-capstone (docs/requirements/ux-and-requirements.md NFR-04, docs/test/03-test-plan-outline.md, mobile/test/helpers/a11y.dart)
---

# Designing for people with different needs

## What you'll learn

How accessibility differs from inclusive design, why a disability can be permanent, temporary or situational, and how to design for people with visual impairment or ADHD. You'll also meet WCAG 2.2, the standard teams check against, and test a screen with a screen reader and a keyboard.

## Before you start

It helps to have read [What UX design is](01-what-ux-design-is.md) and to know what a non-functional requirement is (see [Requirements](../01-software-engineering-basics/02-requirements.md)). Nothing else is needed.

## A refill page that says "button, button, button"

A pharmacy in Jasikan puts its repeat prescriptions online: tap "Refill", pick a collection time, pay with mobile money, done.

Adzo is 61, a retired teacher, and glaucoma has taken most of her sight. Her phone reads the screen aloud to her. On the refill page it says "button", then "button", then "image", then "button". The three icons at the bottom have no words behind them, so she can't tell which one is "refill" and which is "cancel order". The collection times are shown as green (free) and grey (full) boxes, and her phone says nothing about the colour. After five minutes of guessing she phones her nephew.

So how do you build pages that Adzo can use too, and how do you check before she has to phone anyone?

## Two words that are often mixed up

**Accessibility** means people with disabilities can perceive, understand, use and move around your product. It has a standard you can test against (WCAG, below).

**Inclusive design** is a way of working. You ask who might be left out (someone with a disability, but also someone on a cheap phone with a cracked screen) and design for them from the first sketch, instead of patching things at the end.

A related idea is **universal design**: where you can, make one design that works for everyone, instead of a separate "accessible version" that nobody keeps up to date. Captions on a video help a Deaf viewer, and also the person on a noisy trotro with no earphones.

## Permanent, temporary and situational

The [WHO](https://www.who.int/news-room/fact-sheets/detail/disability-and-health) estimates that about 1.3 billion people, 16% of the world's population, live with significant disability. Many more are disabled for a while, or in a certain place. Microsoft's inclusive design toolkit splits any need into three kinds:

| Need | Permanent | Temporary | Situational |
|---|---|---|---|
| Seeing the screen | blind since birth | eyes dilated after an eye test | reading a phone in full sun at the Jasikan market |
| Using both hands | one arm | a sprained wrist | holding a sack of gari while paying |
| Hearing | Deaf | ears blocked after a flight | a loud generator next door |
| Keeping focus | ADHD | a fever that makes it hard to think | three children asking for things at once |

Design for the first column and you usually cover the other two.

## Designing for people who can't see the screen well

People who are blind use a **screen reader**: software that reads out what's on the screen and lets them move through it with gestures or keys. What they get is a list of things, each with a name ("Refill"), a role ("button") and sometimes a state ("selected"). So:

- Every image that carries meaning needs **alt text**, a short written description the screen reader reads instead. A photo of the tablet packet could say "Amlodipine 5 mg, 28 tablets". Decorative images get empty alt text so they're skipped.
- Every button and form field needs a real name. An icon of a bin should be announced as "Remove from order", not "button".
- The reading order should match the order of the task. If "Pay" is read out before the price, people pay without knowing how much.
- Things that change on their own ("Your refill is ready") should be announced, not just shown.

People with low vision zoom in, enlarge text or raise the contrast. So text must still fit at twice the size, with enough contrast against its background (the number is below).

People who are colour blind can't tell some colours apart, often red from green. Add a word or a symbol ("Full", a cross) as well as the colour.

## Designing for people with ADHD

ADHD (attention deficit hyperactivity disorder) affects how people hold attention, how easily they're pulled away, and how much they can keep in mind at once. Two people with ADHD can find very different things hard, so walk through the refill page itself and ask where someone could lose the thread.

On the pharmacy page that gives you a short list:

- The home screen shows a malaria-test banner, offers and the refill button all at once. Put refills first.
- Picking a time, confirming the tablets and paying come one after another with no sign of how far along you are. Add "Step 2 of 3: choose a collection time".
- A customer who leaves to answer a call should find the half-filled order still there.
- A sliding photo of new products keeps pulling the eye. Let people stop it, or leave it out.
- The payment screen gives up after a minute. Drop the limit, or let people ask for more time.

## WCAG 2.2: the rules you test against

The **Web Content Accessibility Guidelines** (WCAG) are published free by the W3C, the body that writes web standards. Version 2.2 is current, and teams use it for apps too.

WCAG is built on four principles, often remembered as **POUR**. Under them sit testable rules called **success criteria**, each with a level: A (the minimum), AA (the usual target) or AAA (the strictest).

| Principle | The question it asks | Some success criteria (level) |
|---|---|---|
| Perceivable | Can people take in the content, with whatever senses they use? | 1.1.1 Non-text Content (A): images and icons have a text alternative. 1.4.1 Use of Color (A): colour is never the only way information is shown. 1.4.3 Contrast (Minimum) (AA): text has a contrast ratio of at least 4.5:1, or 3:1 for large text. 1.4.4 Resize Text (AA): text can be resized up to 200% without losing content. |
| Operable | Can people use every control, however they interact? | 2.1.1 Keyboard (A): everything works from a keyboard. 2.2.1 Timing Adjustable (A): time limits can be turned off, adjusted or extended. 2.2.2 Pause, Stop, Hide (A): anything that starts moving on its own and lasts more than five seconds can be paused, stopped or hidden. 2.4.7 Focus Visible (AA): you can see which control the keyboard is on. 2.5.8 Target Size (Minimum) (AA, new in 2.2): tap targets are at least 24 by 24 CSS pixels (a size unit that stays about the same on every screen, whatever its sharpness), with some exceptions. |
| Understandable | Can people follow the content and predict what will happen? | 3.3.7 Redundant Entry (A, new in 2.2): information already given in the same process is filled in or offered, not asked for again. |
| Robust | Does it work with assistive technology (screen readers, magnifiers, switches)? | 4.1.2 Name, Role, Value (A): every control's name and role can be read by software such as a screen reader. <!-- avoid-ok: proper name --> |

"Large text" in WCAG means at least 18 point, or 14 point if bold.

### Checking contrast yourself

A **contrast ratio** compares how bright the text is with how bright its background is. It runs from 1:1 (same colour) to 21:1 (black on white). The code below writes colours in hex, such as #767676: red, green and blue amounts, each from 00 to FF. WCAG gives the formula, and it's short enough to write yourself:

```python
def luminance(hex_colour):
    """How bright a colour looks, from 0 (black) to 1 (white), as WCAG defines it."""
    channels = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(text, background):
    lighter, darker = sorted([luminance(text), luminance(background)], reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


white = "#FFFFFF"
for grey in ["#AAAAAA", "#767676", "#595959"]:
    ratio = contrast(grey, white)
    verdict = "passes" if ratio >= 4.5 else "fails"
    print(f"{grey} on white: {ratio:.2f}:1, {verdict} for normal text")

# #AAAAAA on white: 2.32:1, fails for normal text
# #767676 on white: 4.54:1, passes for normal text
# #595959 on white: 7.00:1, passes for normal text
```

That pale grey (#AAAAAA), popular for hints under form fields, fails even the large-text rule. In practice you'd use a free checker such as WebAIM's (linked below).

## Screen readers and keyboards

Common screen readers are TalkBack (Android), VoiceOver (iPhone and Mac), and [NVDA](https://www.nvaccess.org/) (free) and JAWS on Windows. All of them depend on the code saying what each part of the screen is.

Here's the refill page's bin icon done two ways:

```html
<!-- Wrong: looks like a button, but a screen reader may just say "image" or the file name, and Tab skips it -->
<div class="icon-bin" onclick="removeItem()"><img src="bin.svg"></div>

<!-- Right: a real button with a name -->
<button type="button" onclick="removeItem()">
  <img src="bin.svg" alt="">
  <span class="visually-hidden">Remove from order</span>
</button>
```

In the second version the browser tells the screen reader "Remove from order, button", and the keyboard can reach it with Tab and press it with Enter or Space. (`visually-hidden` is a common CSS class that hides text from the eye but not from screen readers.)

People who are blind, have tremors or use a single switch often move with a keyboard or something like one. For them, Tab should move through the controls in a sensible order, the control you're on should have a clear outline (the "focus" ring, which designers are often tempted to remove), and a pop-up should close with Escape and put you back where you were.

## Testing with assistive technology

Checking accessibility goes in layers, cheapest first.

1. Automated checkers. Tools such as axe and Lighthouse scan a page for things a computer can measure: missing alt text, low contrast, fields with no label. They can't tell whether your alt text makes sense or whether the order of a task works, so a page can pass every automated check and still be hard to use. Accessibility toolbars that sit on top of a page have a similar limit: they let people change contrast or text size, but they can't give a name to a button nobody labelled.
2. A keyboard-only pass. Put the mouse away and do the main task with Tab, Shift+Tab, Enter and Space. Can you always see where you are, and can you finish?
3. A screen reader pass. Turn on TalkBack or VoiceOver, turn the brightness to zero, and do the task. Listen for "button" with no name, images read as file names, and steps in the wrong order.
4. Zoom and settings. Set text to 200%, switch on large fonts and reduced motion, and check that nothing breaks or overlaps.
5. Real users. Nothing replaces watching someone like Adzo use the page on her own phone (see [checking a design with users](04-double-diamond-and-testing-with-users.md)).

Write what you find as requirements with numbers ("text contrast at least 4.5:1") so a tester can say yes or no.

## In the course

Inclusion ran through the first half of Software Engineering Essentials. The first lecture (72:56 to 87:51) put accessibility first: most developers build for the functional requirements and forget who they leave out, and almost everyone will live with some disability at some point. Much of what helps, like contrast and text size, is CSS following WCAG.

The first prosit asked for an inclusive ordering system for a campus cafeteria, one team designing for students with visual impairment and one for students with ADHD, with personas, requirements and a Figma prototype. The feedback in the second lecture (00:40 to 04:39) asked the visual-impairment team to state the screen-reader flow plainly and to add alt text, which they had missed. Later in that session (89:52 onward) we worked through designing for people with hearing loss: captions, vibration alerts, screens and signs. In the second prosit's presentations (Lecture 7, 31:54 to 32:49) a team pointed out a universal design opportunity: showing every user which step they're on, and letting anyone save and resume an order. The midsemester interview asked us to name problems these two groups would hit in an ordinary cafeteria ordering app and turn them into requirements. None of the prosit work is public.

In the final project, both companies wrote accessibility in.

- Company A built [Twɛn](https://github.com/ASU-MICS-2028/se-company-a-capstone), a virtual queue for outpatient departments. Its ticket page shows a masked phone number such as "+233 24\*\*\*\*\*11", and a screen reader read it out as "star star star star star". They added hidden text so screen readers now say "number ending 11", while the screen still shows the masked number.
- Company B built Nkenten AutoCare, service reminders and checked mechanics for drivers in Accra. Their requirement NFR-04 says touch targets at least 44 px, text contrast at least 4.5:1 and no status shown by colour alone. A test helper runs tap-target, label and contrast checks on each main screen of the driver app. Their 44 px is stricter than WCAG's 24 by 24 minimum. [Company B's repo](https://github.com/ASU-MICS-2028/se-company-b-capstone)

## Revision

**Key points**

- Accessibility is meeting a standard so people with disabilities can use the product. Inclusive design is the habit of asking who's left out, from the first sketch.
- Needs can be permanent, temporary or situational, so designing for disability helps far more people than it seems.
- Blind users need names, roles and a sensible reading order; low vision needs zoom and contrast; colour blindness needs more than colour.
- For ADHD: walk through the task, find where someone could lose the thread (clutter, no sense of progress, lost work, moving things, timers) and remove it.
- WCAG 2.2 has four principles (perceivable, operable, understandable, Robust) and testable success criteria at levels A, AA and AAA. Normal text needs a contrast ratio of at least 4.5:1. <!-- avoid-ok: proper name -->
- Test in layers: automated checker, keyboard only, screen reader, zoom and settings, then real users.

**Definitions**

- **Accessibility**: how well people with disabilities can perceive, understand and use a product, usually checked against WCAG.
- **Inclusive design**: designing from the start for the full range of people who might use a product, especially those usually left out.
- **Assistive technology**: a tool a person uses to get around a barrier, such as a screen reader, magnifier or switch.
- **Screen reader**: software that reads the screen aloud and lets the user move through it by gestures or keys.
- **Alt text**: a short text description of an image, read out instead of the image.
- **WCAG**: the Web Content Accessibility Guidelines from the W3C; version 2.2 is current.
- **Contrast ratio**: how much brighter the lighter of two colours is than the darker, from 1:1 to 21:1.

**Practice questions**

1. A ride-booking app shows available drivers as green dots and busy drivers as red dots on a map. Which WCAG success criterion does this risk failing, who does it hurt, and how would you fix it?

    ??? note "Answer"
        1.4.1 Use of Color. It hurts people who are colour blind (red and green are a common pair) and anyone squinting at a screen in the sun. Add a second cue, such as a different shape for each state or a label that says "Available" or "Busy".

2. Your team's checkout passes every automated accessibility check. A blind tester still can't finish paying. Give two reasons this could happen.

    ??? note "Answer"
        Automated tools only check what a computer can measure. Two things they miss: alt text that says nothing useful ("image123"), and a "Payment failed" message that is shown but never announced.

3. A form for booking a driving test on a phone times out after 90 seconds and clears everything typed so far. Which WCAG success criterion does this break, who does it hurt, and what would you change?

    ??? note "Answer"
        2.2.1 Timing Adjustable. It hurts anyone who gets pulled away (someone with ADHD, a parent with a crying child) and anyone slower through the form, such as a screen reader user. Remove the limit if you can. If not, warn people first and give them at least 20 seconds to extend it with one tap (at least ten times), and keep what they typed.

## Further reading

- [Introduction to web accessibility](https://www.w3.org/WAI/fundamentals/accessibility-intro/), the W3C's plain-language starting point
- [How to meet WCAG 2.2](https://www.w3.org/WAI/WCAG22/quickref/), every success criterion with examples
- [Easy checks](https://www.w3.org/WAI/test-evaluate/preliminary/), simple tests you can do in a browser
- [WebAIM contrast checker](https://webaim.org/resources/contrastchecker/), type two colours and get the ratio
- [Making content usable for people with cognitive and learning disabilities](https://www.w3.org/TR/coga-usable/), W3C's guidance on designing for attention, memory and reading differences
- [Microsoft inclusive design](https://inclusive.microsoft.design/), where the permanent, temporary and situational idea comes from
