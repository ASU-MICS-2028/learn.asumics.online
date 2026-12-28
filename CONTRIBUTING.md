# Adding or fixing a lesson

Thanks for helping. Fixes to typos and mistakes are as welcome as new lessons.

## Steps

1. Copy `templates/lesson.md` to `docs/<course>/<NN-topic>/<NN-lesson>.md`, for example `docs/machine-learning-essentials/02-supervised-learning/01-linear-regression.md`. Folder and file names are lowercase ASCII with a two-digit number in front.
2. Fill in every `{{...}}` and add the page to `nav:` in `mkdocs.yml`.
3. Run the checks:
   ```sh
   .venv/bin/python check.py
   .venv/bin/zensical serve
   ```
   `check.py` prints nothing when the page is fine. Open http://localhost:8000 to read it.
4. Open a pull request. A lesson goes live when its pull request is merged.

A topic the course only listed, and never taught, gets a short pointer page instead of a lesson. Add `kind: pointer` to the front matter and use three sections: `## What it is`, `## In the course` (say it was only listed) and `## Further reading` (two or three free resources).

## The rules

These keep the lessons fair to our lecturers and classmates. `check.py` catches some of them; the rest are on you.

- **Write it yourself.** Use the slides, transcripts and briefs to check facts, never as text to copy. No slide text, no lecturer quotes, no paid case studies.
- **Course names, not course codes.** "Machine Learning Essentials", never the code.
- **No lecturer names**, and describe a prosit by its problem, not its official title.
- **No classmates' names.** Say "our group" or "Group 3". Every group gets its turn in "In the course", not just yours.
- **No restricted data.** Don't link a repo that holds licensed datasets (for example the DHS extract, Zindi or Findex data, AfriSpeech), passwords or `.env` files.
- **No contact details**: no emails, phone numbers, birthdays or home addresses.
- **Plain writing.** Read [WRITING.md](WRITING.md) before you start. Short version: everyday words, explain every term, British spelling, no em dashes, and check every fact. If a proper name contains a word on the avoid list (WCAG's "Robust" principle, a paper title), add `<!-- avoid-ok: proper name -->` at the end of that line and `check.py` will let it through.

## Licence

By contributing you agree that lesson text is shared under [CC BY 4.0](LICENSE) and code under [MIT](LICENSE-CODE).
