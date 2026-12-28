import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from check import check_file  # noqa: E402

FRONT = """---
title: {title}
course: {course}
topic: supervised-learning
order: {order}
video: {{type: {vtype}, youtube: null}}
sources: {sources}
---
"""
QS = "\n".join(f"{n}. Q\n\n    ??? note \"Answer\"\n        A\n" for n in (1, 2, 3))
BODY = """
# A lesson

## What you'll learn

Something.

## Before you start

Nothing.

## The idea

{text}

## In the course

Groups did things.

## Revision

Points.
{qs}

## Further reading

Links.
"""


def lesson(tmp_path, text="Plain text.", course="machine-learning-essentials", folder="machine-learning-essentials",
           topic="01-supervised", name="01-intro.md", title="Intro", order=1, vtype="presenter",
           sources="[notes/Lecture 1.md]", body=None):
    docs = tmp_path / "docs"
    p = docs / folder / topic / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(FRONT.format(title=title, course=course, order=order, vtype=vtype, sources=sources)
                 + (body if body is not None else BODY.format(text=text, qs=QS)), encoding="utf-8")
    return p, docs


def test_good_lesson_passes(tmp_path):
    assert check_file(*lesson(tmp_path)) == []


def test_missing_section(tmp_path):
    body = BODY.format(text="x", qs=QS).replace("## Revision\n", "")
    errs = check_file(*lesson(tmp_path, body=body))
    assert len(errs) == 1 and "Revision" in errs[0]


def test_sections_out_of_order(tmp_path):
    body = BODY.format(text="x", qs=QS).replace("## What you'll learn", "## TMP").replace(
        "## Before you start", "## What you'll learn").replace("## TMP", "## Before you start")
    errs = check_file(*lesson(tmp_path, body=body))
    assert len(errs) == 1 and "order" in errs[0]


def test_bad_front_matter(tmp_path):
    errs = check_file(*lesson(tmp_path, order=2, vtype="vlog", sources="[]"))
    assert len(errs) == 3, errs


def test_course_mismatch(tmp_path):
    errs = check_file(*lesson(tmp_path, course="cloud-computing"))
    assert len(errs) == 1 and "course" in errs[0]


def test_phone_numbers(tmp_path):
    for bad in ["Call +233 24 123 4567 now.", "Call 024 123 4567 now."]:
        assert len(check_file(*lesson(tmp_path, text=bad))) == 1, bad
    for ok in ["It has 1,000,000,000 parameters.", "On 2026-12-27 we met.", "See https://x.org/a/123456789012 here."]:
        assert check_file(*lesson(tmp_path, text=ok)) == [], ok


def test_emails(tmp_path):
    assert len(check_file(*lesson(tmp_path, text="Write to someone@example.com today."))) == 1
    assert check_file(*lesson(tmp_path, text="See https://medium.com/@someone/post here.")) == []


def test_course_codes(tmp_path):
    for bad in ["In ICS 553 we", "In ICS553 we", "in ics553 we"]:
        assert len(check_file(*lesson(tmp_path, text=bad))) == 1, bad
    for ok in ["The MICS 2028 class.", "See github.com/ASU-MICS-2028/mle-group-2-capstone for it."]:
        assert check_file(*lesson(tmp_path, text=ok)) == [], ok


def test_em_dash(tmp_path):
    assert len(check_file(*lesson(tmp_path, text="This — that."))) == 1


def test_unicode_title_ascii_slug(tmp_path):
    assert check_file(*lesson(tmp_path, title="Twɛn's queue")) == []
    errs = check_file(*lesson(tmp_path, topic="01-twɛn"))
    assert len(errs) == 1 and "slug" in errs[0]


def test_forbidden_local(tmp_path):
    p, docs = lesson(tmp_path, text="And jane doe said so.")
    assert check_file(p, docs) == []
    (tmp_path / "forbidden.local.txt").write_text("Jane Doe\n")
    errs = check_file(p, docs)
    assert len(errs) == 1


def test_forbidden_local_matches_whole_words_only(tmp_path):
    (tmp_path / "forbidden.local.txt").write_text("Etse\n")
    p, docs = lesson(tmp_path, text="Get a free certificate from letsencrypt.org.")
    assert check_file(p, docs) == []
    p, docs = lesson(tmp_path, text="Ask Mr Etse.")
    assert len(check_file(p, docs)) == 1


def test_avoid_list_can_be_waived_for_a_proper_name(tmp_path):
    p, docs = lesson(tmp_path, text="WCAG's fourth principle is Robust.")
    assert len(check_file(p, docs)) == 1
    p, docs = lesson(tmp_path, text="WCAG's fourth principle is Robust. <!-- avoid-ok: proper name -->")
    assert check_file(p, docs) == []


def test_index_pages_get_text_rules_only(tmp_path):
    docs = tmp_path / "docs"
    idx = docs / "machine-learning-essentials" / "index.md"
    idx.parent.mkdir(parents=True)
    idx.write_text("# Machine learning\n\nNo front matter needed.\n")
    assert check_file(idx, docs) == []
    idx.write_text("# Machine learning\n\nFrom ICS 553.\n")
    assert len(check_file(idx, docs)) == 1


def test_template_passes_when_filled(tmp_path):
    import re
    tpl = (Path(__file__).resolve().parent.parent / "templates" / "lesson.md").read_text(encoding="utf-8")
    fill = {"course": "machine-learning-essentials", "order": "1", "topic": "x", "video_type": "presenter"}
    text = re.sub(r"\{\{\s*(\w+)\s*\}\}", lambda m: fill.get(m.group(1), "Sample text"), tpl)
    p = tmp_path / "docs" / "machine-learning-essentials" / "01-x" / "01-y.md"
    p.parent.mkdir(parents=True)
    p.write_text(text, encoding="utf-8")
    assert check_file(p, tmp_path / "docs") == []


def test_every_page_is_in_nav(tmp_path):
    from check import nav_problems
    docs = tmp_path / "docs"
    (docs / "machine-learning-essentials" / "01-x").mkdir(parents=True)
    for p in ["index.md", "machine-learning-essentials/index.md", "machine-learning-essentials/01-x/01-y.md"]:
        (docs / p).write_text("# Page\n")
    cfg = tmp_path / "mkdocs.yml"
    cfg.write_text("site_name: x\nnav:\n  - Home: index.md\n  - ML:\n    - machine-learning-essentials/index.md\n")
    errs = nav_problems(cfg, docs)
    assert len(errs) == 1 and "01-y.md" in errs[0]
    cfg.write_text(cfg.read_text() + "    - Y: machine-learning-essentials/01-x/01-y.md\n    - Gone: nope.md\n")
    errs = nav_problems(cfg, docs)
    assert len(errs) == 1 and "nope.md" in errs[0]


def test_banned_words(tmp_path):
    errs = check_file(*lesson(tmp_path, text="Moreover, we leverage a Robust model. It's worth noting this."))
    assert len(errs) == 4 and all("WRITING.md" in e for e in errs)
    assert check_file(*lesson(tmp_path, text="The loss landscape is bumpy; a robustness check helps.")) == []



def test_three_practice_questions(tmp_path):
    path, docs = lesson(tmp_path)
    text = path.read_text()
    path.write_text(text.replace(QS, QS.rsplit("\n3.", 1)[0] + "\n"))
    assert any("three practice questions" in e for e in check_file(path, docs))


POINTER = """---
title: Autoencoders
course: machine-learning-essentials
topic: further-topics
order: 1
kind: pointer
video: {type: presenter, youtube: null}
sources: [notes/Lecture 8.md]
---

# Autoencoders

## What it is

A short explanation.

## In the course

Mentioned once.

## Further reading

Links.
"""


def test_pointer_page_skips_full_lesson_sections(tmp_path):
    path, docs = lesson(tmp_path, body="")
    path.write_text(POINTER)
    assert check_file(path, docs) == []


def test_pointer_page_needs_further_reading(tmp_path):
    path, docs = lesson(tmp_path, body="")
    path.write_text(POINTER.replace("## Further reading", "## Links"))
    assert any("Further reading" in e for e in check_file(path, docs))


def test_pointer_page_cannot_hide_a_full_lesson(tmp_path):
    path, docs = lesson(tmp_path, body="")
    path.write_text(POINTER.replace("## Further reading", "## Revision\n\n1. Q\n\n    ??? note \"Answer\"\n        A\n\n## Further reading"))
    assert any("pointer" in e for e in check_file(path, docs))
