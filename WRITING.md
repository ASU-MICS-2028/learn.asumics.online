# How to write a lesson

Someone should be able to read a lesson once, on a phone, with no Ashesi background, and follow every line. These rules are how we get there. `check.py` catches the banned words and em dashes; the rest is on you and your reviewer.

## Keep it simple

- Use the plain word. "Use", not "utilise". "Before you split", not "prior to partitioning".
- Write the action, not a noun made from it. "How we tested it", not "the evaluation methodology".
- One idea per paragraph. If a paragraph needs a second idea, start a new one.
- Mostly short sentences. Mix in a longer one now and then so it doesn't read like a list of orders.
- Explain every technical term the first time it appears, in the same sentence or the next. If a term isn't needed to follow the lesson, leave it out.
- Say it the way you'd explain it to a friend sitting next to you. If a sentence would sound odd out loud, rewrite it.
- Talk to the reader as "you". Use "we" for the class.
- British spelling ("normalise", "colour", "modelling"). Ghanaian examples are welcome.

## Show, don't tell

- Start with something happening: a model that looks perfect and isn't, a clinic with 25 cases when the rest have 3. Put the question the lesson answers in the first few lines, and answer it later.
- Use real numbers and real details instead of words that describe them. Don't say a model was "poor"; say it caught 0 of 20 defaults.
- Show the wrong way first, then why it breaks, then the fix. Readers learn more from the wrong turn.
- After an example, stop. Don't add a line explaining what the example just showed.

## Cut what isn't needed

- If a word can go, cut it. If a paragraph is a side point, cut it or move it to Further reading.
- One caveat where it matters, not a hedge on every claim. No "may potentially" or "could possibly".
- Don't end a section on a line that repeats what it just said. The Revision section is where the summary goes.

## Facts don't move

The worst mistake is a fact that changes while the wording gets smoother. Every number, name and claim must match its source. Check each one before you hand the lesson over. Don't add, merge or soften facts, and don't invent details about what a group did.

## Words and shapes to avoid

These make writing sound machine-made or padded. `check.py` flags the words.

- Words: delve, tapestry, realm, navigate, leverage, robust, seamless, crucial, pivotal, vital, testament, underscore, foster, showcase, embark, journey, unlock, empower, elevate, harness, holistic, nuanced, multifaceted, intricate, ever-evolving, game-changer, cutting-edge, unequivocally, decisively, fundamentally.
- Connectives: furthermore, moreover, conversely, additionally, notably, ultimately, meanwhile. Use "but", "so" or "also", or just let the order of the sentences do the work.
- Phrases: "it's worth noting", "it's important to note", "let's dive in", "here's the thing", "at the end of the day", "in conclusion", "in summary", "plays a crucial role", "serves as", "stands as", "a wide range of".
- Shapes:
  - "Not just X, but Y" and "It's not X, it's Y".
  - Lists of three by habit, and pairs of words that mean the same thing ("clear and concise").
  - Questions answered straight away ("The result? ...").
  - Sentences that open with an "-ing" clause ("Highlighting the need for...").
  - Hype and empty praise ("powerful", "innovative", "impactful").
- Formatting:
  - No em dashes. Use a comma, a colon, brackets or a full stop.
  - No bold at the start of list items, except glossary terms in Definitions.
  - Headings in sentence case, not Title Case.
  - No emojis.

## Before you open the pull request

1. Does the opening put the reader in a specific situation with a question they want answered?
2. Is every technical term explained where it first appears?
3. Could you read each paragraph aloud without stumbling?
4. Is there anything you could cut without the reader losing the thread? Cut it.
5. Has every number, name and claim been checked against its source?
