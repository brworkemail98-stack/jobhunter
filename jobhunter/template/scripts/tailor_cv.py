"""Build a tailored CV (docx + pdf) from the candidate's base CV using a JSON spec.

Usage:  python scripts/tailor_cv.py path/to/cv_spec.json

Spec format (all keys optional except output_dir and file_stem):
{
  "output_dir": "Applications/2026-01-15_Acme_FPA-Analyst",
  "file_stem":  "Firstname_Lastname_CV_Acme_FPA-Analyst",
  "summary":    "New summary paragraph (replaces the one under SUMMARY)",
  "replace":    [{"find": "start of existing paragraph", "with": "new text"}],
  "delete":     ["start of paragraph to delete"],
  "insert_after": [{"after": "start of paragraph", "text": "new bullet text"}],
  "skills":     {"<Existing skills label>": "reordered values, ..."}
}
"find"/"after"/"delete" match the START of a paragraph's text (case-insensitive) and must
match exactly one paragraph, otherwise the script stops, so nothing lands in the wrong place.
Inserted paragraphs copy the formatting (bullet style) of the paragraph they follow.
Every edit is logged to <output_dir>/cv_changes.md so the candidate can see what changed.
"""
import copy, json, os, shutil, subprocess, sys
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "profile" / "base_cv" / "base_cv.docx"   # created during setup


def find_one(doc, prefix):
    pre = prefix.strip().lower()
    hits = [p for p in doc.paragraphs if p.text.strip().lower().startswith(pre)]
    if len(hits) != 1:
        sys.exit(f"ERROR: '{prefix[:60]}' matched {len(hits)} paragraphs (need exactly 1)")
    return hits[0]


def set_text(par, text):
    """Replace paragraph text, keeping the first run's formatting."""
    runs = par.runs
    if not runs:
        par.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def set_label_text(par, label, text):
    """For 'Label: values' lines, keep the label as-is (and bold if it was) and replace values."""
    runs = par.runs
    first = runs[0]
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    first.text = f"{label}: "
    new = copy.deepcopy(first._r)
    first._r.addnext(new)
    from docx.text.run import Run
    nr = Run(new, par)
    nr.text = text
    nr.bold = False


def to_pdf(docx_path: Path):
    out_dir = docx_path.parent
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(docx_path)],
                       check=True, capture_output=True, timeout=180)
        return docx_path.with_suffix(".pdf")
    try:  # Windows with Microsoft Word installed
        from docx2pdf import convert
        convert(str(docx_path), str(docx_path.with_suffix(".pdf")))
        return docx_path.with_suffix(".pdf")
    except Exception as e:  # noqa
        print(f"WARNING: no PDF converter available ({e}). Upload the docx instead.")
        return None


def page_count(pdf):
    try:
        from pypdf import PdfReader
        return len(PdfReader(str(pdf)).pages)
    except Exception:
        return None


def main(spec_path):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    out_dir = (ROOT / spec["output_dir"]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = docx.Document(str(BASE))
    log = [f"# CV changes vs base CV\nSpec: {spec_path}\n"]

    if spec.get("summary"):
        idx = [i for i, p in enumerate(doc.paragraphs) if p.text.strip().upper() == "SUMMARY"][0]
        target = next(p for p in doc.paragraphs[idx + 1:] if p.text.strip())
        log.append(f"- SUMMARY replaced:\n  - old: {target.text}\n  - new: {spec['summary']}")
        set_text(target, spec["summary"])

    for r in spec.get("replace", []):
        p = find_one(doc, r["find"])
        log.append(f"- REPLACED:\n  - old: {p.text}\n  - new: {r['with']}")
        set_text(p, r["with"])

    for ins in spec.get("insert_after", []):
        p = find_one(doc, ins["after"])
        new_el = copy.deepcopy(p._p)
        p._p.addnext(new_el)
        from docx.text.paragraph import Paragraph
        np_ = Paragraph(new_el, p._parent)
        set_text(np_, ins["text"])
        log.append(f"- INSERTED after '{p.text[:50]}...': {ins['text']}")

    for d in spec.get("delete", []):
        p = find_one(doc, d)
        log.append(f"- DELETED: {p.text}")
        p._p.getparent().remove(p._p)

    for label, text in spec.get("skills", {}).items():
        p = find_one(doc, label + ":")
        log.append(f"- SKILLS '{label}':\n  - old: {p.text}\n  - new: {label}: {text}")
        set_label_text(p, label, text)

    stem = spec["file_stem"]
    docx_out = out_dir / f"{stem}.docx"
    doc.save(str(docx_out))
    pdf = to_pdf(docx_out)
    pages = page_count(pdf) if pdf else None
    log.append(f"\nOutput: {docx_out.name}" + (f", {pdf.name} ({pages} pages)" if pdf else ""))
    if pages and pages > 2:
        log.append("WARNING: CV is longer than 2 pages. Trim bullets.")
    (out_dir / "cv_changes.md").write_text("\n".join(log), encoding="utf-8")
    print(json.dumps({"docx": str(docx_out), "pdf": str(pdf) if pdf else None, "pages": pages}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
