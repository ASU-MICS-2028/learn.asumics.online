"""Lesson rules for docs/. Prints `path: message` per problem; exit 1 if any.

  python3 check.py [docs_dir]

Lessons are docs/<course>/<NN-topic>/<NN-lesson>.md (not index.md). They need front matter and the
required sections in order (pages with kind: pointer need only What it is, In the course and Further reading). Every .md page gets the text rules: no phone numbers, emails, course codes,
em dashes, words on WRITING.md's avoid list, (a line can waive the avoid list with <!-- avoid-ok: reason --> for proper names) or names (whole words) from the gitignored forbidden.local.txt next to docs/. Every page must be in mkdocs.yml nav.
"""
import re
import sys
from pathlib import Path

import yaml

SECTIONS = ["What you'll learn", "Before you start", "In the course", "Revision", "Further reading"]
POINTER_SECTIONS = ["What it is", "In the course", "Further reading"]
VIDEO_TYPES = {"presenter", "animation", "mixed"}
SLUG = re.compile(r"^\d\d-[a-z0-9-]+$")
YOUTUBE = re.compile(r"^[A-Za-z0-9_-]{11}$")
PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")  # same as the homepage build.py
URL = re.compile(r"https?://\S+|\b[\w-]+(\.[\w-]+)+/\S*")
CODE = re.compile(r"(?i)\bics\s?\d{3}\b")
BANNED = re.compile(r"(?i)\b(" + "|".join([  # see WRITING.md
    "delve", "tapestry", "realm", "navigate", "leverage", "robust", "seamless(?:ly)?", "crucial", "pivotal",
    "vital", "testament", "underscores?", "foster", "showcase", "embark", "journey", "unlock", "empower",
    "elevate", "harness", "holistic", "nuanced", "multifaceted", "intricate", "ever-evolving", "game-changer",
    "cutting-edge", "unequivocally", "decisively", "fundamentally", "furthermore", "moreover", "conversely",
    "additionally", "notably", "ultimately", "meanwhile", "it[’']s worth noting", "it[’']s important to note",
    "let[’']s dive in", "here[’']s the thing", "at the end of the day", "in conclusion", "in summary",
    "serves as", "stands as", "a wide range of"]) + r")\b")


def split_front(text):
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[4:end], text[end + 5:]
    return None, text


def text_rules(text, names):
    errs = []
    for n, line in enumerate(text.splitlines(), 1):
        urls = [m.span() for m in URL.finditer(line)]
        in_url = lambda m: any(a <= m.start() and m.end() <= b for a, b in urls)
        for m in PHONE.finditer(line):
            if len(re.sub(r"\D", "", m.group())) >= 9 and not in_url(m):
                errs.append(f"line {n}: looks like a phone number: {m.group()!r}")
        for m in EMAIL.finditer(line):
            if not line[:m.start()].rstrip().endswith(("/", "=")):  # github.com/@user is fine
                errs.append(f"line {n}: looks like an email address: {m.group()!r}")
        for m in CODE.finditer(line):
            errs.append(f"line {n}: course code {m.group()!r}; use the course name")
        if "—" in line:
            errs.append(f"line {n}: em dash; use a comma, colon, brackets or a full stop")
        for m in BANNED.finditer(line):
            if not in_url(m) and "<!-- avoid-ok" not in line:  # waiver for proper names, e.g. WCAG's "Robust"
                errs.append(f"line {n}: {m.group()!r} is on the avoid list in WRITING.md")
        low = line.lower()
        errs += [f"line {n}: name from forbidden.local.txt" for name in names if re.search(rf"\b{re.escape(name)}\b", low)]
    return errs


def lesson_rules(path, docs, front, body):
    errs = []
    rel = path.relative_to(docs).parts
    for slug in (rel[1], path.stem):
        if not SLUG.match(slug):
            errs.append(f"slug {slug!r} must look like 01-plain-ascii-words")
    try:
        fm = yaml.safe_load(front) if front is not None else None
    except yaml.YAMLError as e:
        return errs + [f"front matter is not valid YAML: {e}"]
    if not isinstance(fm, dict):
        return errs + ["missing front matter"]
    if not isinstance(fm.get("title"), str) or not fm["title"].strip():
        errs.append("front matter: title must be a non-empty string")
    if fm.get("course") != rel[0]:
        errs.append(f"front matter: course must be {rel[0]!r} (the folder it's in)")
    prefix = path.stem[:2]
    if not (isinstance(fm.get("order"), int) and prefix.isdigit() and fm["order"] == int(prefix)):
        errs.append(f"front matter: order must be {int(prefix) if prefix.isdigit() else 'the NN'} (the file's NN prefix)")
    video = fm.get("video") if isinstance(fm.get("video"), dict) else {}
    if video.get("type") not in VIDEO_TYPES:
        errs.append(f"front matter: video.type must be one of {sorted(VIDEO_TYPES)}")
    yt = video.get("youtube")
    if yt is not None and not (isinstance(yt, str) and YOUTUBE.match(yt)):
        errs.append("front matter: video.youtube must be null or an 11-character YouTube id")
    src = fm.get("sources")
    if not (isinstance(src, list) and src and all(isinstance(s, str) for s in src)):
        errs.append("front matter: sources must be a non-empty list of paths")
    heads = re.findall(r"^## (.+?)\s*$", body, re.M)
    if fm.get("kind") == "pointer":  # short page for a topic the course only listed
        errs += [f"missing section: ## {s}" for s in POINTER_SECTIONS if s not in heads]
        if "Revision" in heads or '??? note "Answer"' in body:
            errs.append("a pointer page can't have Revision or practice questions; drop kind: pointer for a full lesson")
        return errs
    missing = [s for s in SECTIONS if s not in heads]
    errs += [f"missing section: ## {s}" for s in missing]
    found = [h for h in heads if h in SECTIONS]
    if not missing and found != SECTIONS:
        errs.append("required sections are out of order: " + ", ".join(SECTIONS))
    elif not missing and heads.index("Before you start") + 1 >= heads.index("In the course"):
        errs.append("the lesson needs its own ## sections between Before you start and In the course")
    answers = body.count('??? note "Answer"')
    if answers != 3:
        errs.append(f"Revision needs three practice questions with folded answers, found {answers}")
    return errs


def check_file(path: Path, docs: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    names_file = docs.parent / "forbidden.local.txt"
    names = [n.strip().lower() for n in names_file.read_text().splitlines() if n.strip()] if names_file.exists() else []
    errs = text_rules(text, names)
    rel = path.relative_to(docs).parts
    if len(rel) == 3 and path.name != "index.md":
        errs += lesson_rules(path, docs, *split_front(text))
    return errs


class _Loader(yaml.SafeLoader):
    pass


_Loader.add_multi_constructor("tag:yaml.org,2002:python/", lambda loader, suffix, node: None)


def nav_paths(item):
    if isinstance(item, str):
        yield item
    elif isinstance(item, dict):
        for v in item.values():
            yield from nav_paths(v)
    elif isinstance(item, list):
        for v in item:
            yield from nav_paths(v)


def nav_problems(cfg: Path, docs: Path) -> list[str]:
    """Every page must be in nav (Zensical doesn't check), and nav must not point at missing pages."""
    listed = {p for p in nav_paths(yaml.load(cfg.read_text(encoding="utf-8"), _Loader).get("nav", []))
              if not p.startswith(("http://", "https://"))}
    pages = {p.relative_to(docs).as_posix() for p in docs.rglob("*.md")}
    return ([f"{docs / p}: not in nav in {cfg.name}" for p in sorted(pages - listed)]
            + [f"{cfg.name}: nav lists {p}, which doesn't exist" for p in sorted(listed - pages)])


def main(docs="docs"):
    docs = Path(docs)
    problems = [f"{p}: {e}" for p in sorted(docs.rglob("*.md")) for e in check_file(p, docs)]
    problems += nav_problems(docs.parent / "mkdocs.yml", docs)
    print("\n".join(problems)) if problems else None
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
