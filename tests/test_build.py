import re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_money_is_text_and_maths_renders(tmp_path):
    proj = tmp_path / "proj"
    shutil.copytree(ROOT, proj, ignore=shutil.ignore_patterns(".git", ".venv", "site", ".superpowers", "tests"))
    (proj / "docs" / "money.md").write_text(
        "# Money\n\nIt went from $32 to $3 a month.\n\n$$p = \\frac{1}{1+e^{-z}}$$\n")
    cfg = proj / "mkdocs.yml"
    out = proj / "out"
    cfg.write_text(cfg.read_text().replace("\nnav:\n", "\nnav:\n  - Money: money.md\n", 1) + f"\nsite_dir: {out}\n")
    zensical = Path(sys.executable).parent / "zensical"
    r = subprocess.run([str(zensical), "build", "--strict", "-f", str(cfg)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    html = (out / "money" / "index.html").read_text()
    assert "$32" in html and "$3 a month" in html
    assert len(re.findall(r'class="arithmatex"', html)) == 1
