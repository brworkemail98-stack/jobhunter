"""check_copy.py: advisory checks for what JobHunter writes. Never rewrites anything.

Adapted from Open to Work's lint_copy.py (MIT, (c) 2026 rwtibbs, github.com/rwtibbs/Open-to-work).

  python scripts/check_copy.py prose <cover_letter.txt | application_answers.md | ->
      Flags AI-sounding structures (see profile/writing_style.md) and the candidate's banned words.
  python scripts/check_copy.py parse <cv.pdf> [--expect "Full Name" "SKILLS" ...]
      ATS parse-safety: extracts the PDF text the way a parser would and checks the key
      strings survive, in order. Default expects the candidate's name and email (config/screening_answers.yaml)
      plus the section headers listed in config/search.yaml -> cv_section_headers.

Exit 0 = nothing flagged, 1 = findings (judge each; it's advisory).
"""
import argparse, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROSE_TELLS = [
    (r"\b(?:isn'?t|wasn'?t|aren'?t|not)\b[^.?!\n]{1,60}?,?\s+it'?s\b",
     "false-negative setup ('not X, it's Y'): state the thing directly"),
    (r"(?:^|[.!?]\s+)(?:the result|the catch|the kicker|the best part|why does this matter|so what'?s the (?:point|catch))\?\s",
     "rhetorical-question transition: just make the statement"),
    (r"\b(?:here'?s the thing|what if i told you|let that sink in|make no mistake|here'?s the kicker)\b",
     "empty-intensifier opener: start at the point"),
    (r"\b(?:delve|tapestry|testament to|seamlessly|in today'?s world|navigating the landscape|ever-evolving|it'?s worth noting|not only\b[^.\n]{0,40}\bbut also)\b",
     "known AI-tell word/phrase"),
    (r"\bno\s+\w+,\s*no\s+\w+,\s*no\s+\w+\b",
     "asyndeton ('no X, no Y, no Z'): write it as a normal sentence"),
    # common words that read as generic in applications (extend via profile/writing_style.md -> Words to avoid)
    (r"\b(?:passionate|thrilled|resonates? deeply|aligns? perfectly|synergy|dynamic environment)\b",
     "overused application word: rewrite plainly"),
    (r"\bi am writing to (?:apply|express)\b|\bi hope this (?:message|email) finds you\b|\bi believe i would be a great fit\b",
     "dead-on-arrival opener/closer"),
]


def user_banned_words():
    """Extra words from profile/writing_style.md: lines under '## Words to avoid' in quotes."""
    try:
        t = (ROOT / "profile" / "writing_style.md").read_text(encoding="utf-8")
        sec = t.split("## Words to avoid", 1)[1].split("\n## ", 1)[0]
        return [w for w in re.findall(r'"([^"]{2,40})"', sec)]
    except Exception:
        return []


def default_expect():
    exp = []
    try:
        import yaml
        c = (yaml.safe_load((ROOT / "config" / "screening_answers.yaml").read_text(encoding="utf-8")) or {}).get("contact", {}) or {}
        name = " ".join(str(c.get(k) or "") for k in ("first_name", "last_name")).strip()
        exp += [x for x in (name, c.get("email")) if x]
        cfg = yaml.safe_load((ROOT / "config" / "search.yaml").read_text(encoding="utf-8")) or {}
        exp += cfg.get("cv_section_headers") or []
    except Exception:
        pass
    return exp or ["SUMMARY", "EXPERIENCE", "EDUCATION", "SKILLS"]


def lint_prose(text):
    out = []
    for w in user_banned_words():
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", text, re.I):
            out.append((text.count("\n", 0, m.start()) + 1, "word on your avoid list (writing_style.md)", m.group(0)))
    for rx, label in PROSE_TELLS:
        for m in re.finditer(rx, text, re.I | re.M):
            out.append((text.count("\n", 0, m.start()) + 1, label, re.sub(r"\s+", " ", m.group(0)).strip()[:70]))
    run = []
    for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text).strip()):
        if 0 < len(s.split()) <= 4:
            run.append(s)
            if len(run) == 3:
                out.append((0, "staccato fragment run (3+ ultra-short sentences): let clauses flow", " / ".join(run)[:70]))
        else:
            run = []
    dashes, words = text.count("—"), max(1, len(text.split()))
    if dashes >= 2:
        out.append((0, f"{dashes} em dashes in {words} words: avoid decorative em dashes", ""))
    if words > 260:
        out.append((0, f"{words} words: cover letters should be 150-230", ""))
    seen, uniq = set(), []
    for f in out:
        k = (f[0], f[2].lower())
        if k not in seen:
            seen.add(k)
            uniq.append(f)
    return sorted(uniq, key=lambda f: f[0])


def pdf_text(path):
    if shutil.which("pdftotext"):
        return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    try:
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
    except Exception:
        return None


def lint_parse(path, expect):
    text = pdf_text(path)
    if text is None:
        print("WARN: no text extractor (install poppler or pypdf)")
        return []
    norm = re.sub(r"\s+", " ", text)  # case-sensitive: section headers are upper-case
    key = lambda s: re.sub(r"\s+", " ", s)
    out = [(0, "ATS parse: expected text missing after extraction", s) for s in expect if key(s) not in norm]
    present = [s for s in expect if key(s) in norm]
    pos = [norm.find(key(s)) for s in present]
    if pos != sorted(pos):
        out.append((0, "ATS parse: key sections extract OUT OF ORDER", ""))
    return out


def report(findings, what):
    if not findings:
        print(f"clean: no {what} flagged (advisory)")
        return 0
    print(f"{len(findings)} finding(s), advisory:")
    for ln, label, snip in findings:
        print(f"  [{'L'+str(ln) if ln else ' . '}] {label}" + (f'  ->  "{snip}"' if snip else ""))
    return 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("prose"); p.add_argument("file")
    q = sub.add_parser("parse"); q.add_argument("pdf")
    q.add_argument("--expect", nargs="*", default=None)
    a = ap.parse_args()
    if a.mode == "prose":
        t = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
        sys.exit(report(lint_prose(t), "writing issues"))
    sys.exit(report(lint_parse(a.pdf, a.expect or default_expect()), "parse issues"))
