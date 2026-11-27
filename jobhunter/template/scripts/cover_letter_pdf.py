"""Make a clean cover-letter docx + PDF from cover_letter.txt.

Usage: python scripts/cover_letter_pdf.py <application folder>

The header (name, email, phone, LinkedIn, city) comes from config/screening_answers.yaml -> contact.
Output: <First>_<Last>_Cover_Letter_<Company>_<Role>.docx/.pdf in the same folder.
"""
import re, shutil, subprocess, sys
from pathlib import Path

import docx
import yaml
from docx.shared import Pt, Cm

ROOT = Path(__file__).resolve().parent.parent


def contact():
    c = (yaml.safe_load((ROOT / "config" / "screening_answers.yaml").read_text(encoding="utf-8")) or {}).get("contact", {}) or {}
    name = " ".join(str(c.get(k) or "") for k in ("first_name", "last_name")).strip()
    phone = " ".join(str(c.get(k) or "") for k in ("phone_country_code", "phone")).strip()
    city = ", ".join(str(c.get(k)) for k in ("city", "country") if c.get(k))
    line = " | ".join(x for x in (c.get("email"), phone, c.get("linkedin"), city) if x)
    return name, line


def main(folder):
    folder = Path(folder)
    txt = (folder / "cover_letter.txt").read_text(encoding="utf-8").strip()
    company_role = folder.name.split("_", 1)[1] if "_" in folder.name else folder.name
    name, line = contact()
    if not name:
        sys.exit("contact.first_name / last_name missing in config/screening_answers.yaml. Run setup first.")

    d = docx.Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2.5)
        s.top_margin = s.bottom_margin = Cm(2.2)
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    r = d.add_paragraph().add_run(name)
    r.bold = True
    r.font.size = Pt(16)
    if line:
        d.add_paragraph(line).runs[0].font.size = Pt(9.5)
    for para in txt.split("\n\n"):
        p = d.add_paragraph(para.strip())
        p.paragraph_format.space_after = Pt(9)

    stem = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
    out = folder / f"{stem}_Cover_Letter_{company_role}.docx"
    d.save(out)
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(folder), str(out)],
                       check=True, capture_output=True, timeout=180)
    else:
        try:
            from docx2pdf import convert  # Windows/macOS with Microsoft Word
            convert(str(out), str(out.with_suffix(".pdf")))
        except Exception as e:  # noqa
            print(f"WARNING: no PDF converter ({e}). Upload the docx instead.")
            print(out)
            return
    print(out.with_suffix(".pdf"))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
