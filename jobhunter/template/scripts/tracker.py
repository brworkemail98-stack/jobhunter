"""JobHunter tracker: the ONLY way to write to tracker/JobHunter_Tracker.xlsx.

Every write also rebuilds dashboard/data.js so the dashboard is always current.

Commands
  python scripts/tracker.py init                          create the workbook (safe: refuses to overwrite)
  python scripts/tracker.py add app.json                  add an application (see APP_FIELDS); prints its ID
  python scripts/tracker.py status JH-0007 "Interview" --source email --evidence "Invite from Alex, 18/11 10:00"
                                   [--next-action "Prep for interview" --next-date 2026-01-20]
  python scripts/tracker.py update JH-0007 Recruiter="Alex Morgan" Notes="Asked for salary expectations"
  python scripts/tracker.py question "Do you know SQL?" [--job JH-0007]
  python scripts/tracker.py answer 3 "Basic: SELECT/JOIN, used in coursework"
  python scripts/tracker.py runlog run.json               append a run summary
  python scripts/tracker.py find --job-id 4012345678      exit 0 + print ID if this LinkedIn job is already tracked
  python scripts/tracker.py list [--status Applied]       print rows
  python scripts/tracker.py export                        rebuild dashboard/data.js only
"""
import argparse, json, sys
from datetime import datetime, date
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "tracker" / "JobHunter_Tracker.xlsx"
DATA_JS = ROOT / "dashboard" / "data.js"

STATUSES = ["Applied", "Viewed", "In Review", "Recruiter Screen", "Interview", "Home Assignment",
            "Final Interview", "Offer", "Accepted", "Rejected", "Withdrawn", "No Response",
            "Blocked - Needs Info", "Skipped", "External Lead"]
ADVANCED = {"Recruiter Screen", "Interview", "Home Assignment", "Final Interview", "Offer", "Accepted"}
CLOSED = {"Rejected", "Withdrawn", "No Response", "Accepted", "Skipped"}
NOT_SUBMITTED = {"Blocked - Needs Info", "Skipped", "External Lead"}

APP_FIELDS = [
    ("ID", 10), ("Date Applied", 12), ("Company", 22), ("Role", 34), ("Lane", 14), ("Location", 16),
    ("Work Model", 11), ("Seniority", 12), ("Status", 18), ("Status Date", 12), ("Next Action", 30),
    ("Next Action Date", 13), ("Overall Score", 9), ("Company Potential", 9), ("Role Fit", 9),
    ("Culture", 9), ("Location Score", 9), ("Salary Fit", 9), ("Score Notes", 50), ("Salary Info", 18),
    ("Company Size", 12), ("Company Stage", 14), ("Industry", 16), ("Job URL", 30), ("LinkedIn Job ID", 14),
    ("CV File", 30), ("Cover Letter File", 30), ("Folder", 30), ("Recruiter", 18), ("Last Email", 40),
    ("Research Ready", 9), ("Notes", 40),
    # later columns are appended at the end so older files upgrade in place
    ("ATS Score", 9), ("Follow-up Due", 13), ("Outreach Draft", 9),
    ("Angle", 22),
    ("Recruiter Email", 26), ("Recruiter LinkedIn", 30), ("Outreach Channel", 14),
    ("Outreach Status", 16), ("Outreach Date", 12),
    ("Referral Contact", 18), ("Referral Status", 14),
    ("Receipt", 26), ("Company Reply", 34),
]
COLS = [f for f, _ in APP_FIELDS]
SHEETS = {
    "Status History": [("ID", 10), ("Date", 17), ("From", 18), ("To", 18), ("Source", 10), ("Evidence", 70)],
    "Questions": [("#", 5), ("Date", 12), ("Question", 70), ("Blocking Job", 12), ("Answer", 50), ("Status", 10)],
    "Run Log": [("Date", 17), ("Mode", 10), ("Reviewed", 9), ("Qualified", 9), ("Submitted", 9),
                ("Blocked", 9), ("Email Updates", 9), ("Warnings", 40), ("Notes", 60)],
}

NAVY = "1F2A44"
HDR_FILL = PatternFill("solid", fgColor=NAVY)
HDR_FONT = Font(bold=True, color="FFFFFF", name="Calibri", size=10)
BODY_FONT = Font(name="Calibri", size=10)
THIN = Border(bottom=Side(style="thin", color="E3E6EC"))
STATUS_COLORS = {"Applied": "E8EEF9", "Viewed": "E3F1FB", "In Review": "E3F1FB", "Recruiter Screen": "FFF4D6",
                 "Interview": "FFE9C2", "Home Assignment": "FFE9C2", "Final Interview": "FFDDA8",
                 "Offer": "D9F2E3", "Accepted": "BFE8CF", "Rejected": "F6E1E1", "Withdrawn": "EEEEEE",
                 "No Response": "EEEEEE", "Blocked - Needs Info": "FCE4EC", "Skipped": "F2F2F2",
                 "External Lead": "EDE7F6"}


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def style_header(ws, spec):
    for i, (name, width) in enumerate(spec, 1):
        c = ws.cell(row=1, column=i, value=name)
        c.fill, c.font = HDR_FILL, HDR_FONT
        c.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[c.column_letter].width = width
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = "A2"


def apply_rules(ws):
    """Status dropdown + row colours (re-applied on upgrade)."""
    from openpyxl.formatting.formatting import ConditionalFormattingList
    ws.data_validations.dataValidation = []
    ws.conditional_formatting = ConditionalFormattingList()
    status_col = ws.cell(row=1, column=COLS.index("Status") + 1).column_letter
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{status_col}2:{status_col}5000")
    last_col = ws.cell(row=1, column=len(COLS)).column_letter
    for st, color in STATUS_COLORS.items():
        ws.conditional_formatting.add(
            f"A2:{last_col}5000",
            FormulaRule(formula=[f'${status_col}2="{st}"'], fill=PatternFill("solid", fgColor=color)))
    ws.auto_filter.ref = f"A1:{last_col}1"


def migrate(wb):
    """Add any columns introduced after the workbook was created. Returns True if changed."""
    ws = wb["Applications"]
    hdr = [c.value for c in ws[1]]
    missing = [(n, w) for n, w in APP_FIELDS if n not in hdr]
    if not missing:
        return False
    if hdr != COLS[:len(hdr)]:
        sys.exit("Tracker columns are in an unexpected order. Not upgrading automatically.")
    for i, (name, width) in enumerate(missing, start=len(hdr) + 1):
        c = ws.cell(row=1, column=i, value=name)
        c.fill, c.font = HDR_FILL, HDR_FONT
        c.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[c.column_letter].width = width
    apply_rules(ws)
    return True


def init(force=False):
    if XLSX.exists() and not force:
        sys.exit(f"{XLSX} already exists. Refusing to overwrite.")
    XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Applications"
    style_header(ws, APP_FIELDS)
    ws.freeze_panes = "E2"
    ws.auto_filter.ref = f"A1:{ws.cell(row=1, column=len(COLS)).column_letter}1"
    apply_rules(ws)
    for name, spec in SHEETS.items():
        s = wb.create_sheet(name)
        style_header(s, spec)
    lists = wb.create_sheet("Lists")
    for i, st in enumerate(STATUSES, 1):
        lists.cell(row=i, column=1, value=st)
    lists.sheet_state = "hidden"
    wb.save(XLSX)
    export(wb)
    print(f"Created {XLSX}")


def load():
    if not XLSX.exists():
        sys.exit("Tracker missing. Run: python scripts/tracker.py init")
    wb = load_workbook(XLSX)
    if migrate(wb):
        try:
            wb.save(XLSX)
            print("Tracker upgraded with new columns.", file=sys.stderr)
        except PermissionError:
            sys.exit("ERROR: tracker needs an upgrade but is open in Excel. Close it and retry.")
    return wb


def save(wb):
    try:
        wb.save(XLSX)
    except PermissionError:
        sys.exit("ERROR: tracker is open in Excel (file locked). Close it and retry.")
    export(wb)


def rows(ws):
    hdr = [c.value for c in ws[1]]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if any(v not in (None, "") for v in r):
            out.append({h: (v.strftime("%Y-%m-%d") if isinstance(v, (datetime, date)) else v) for h, v in zip(hdr, r)})
    return out


def append(ws, values):
    ws.append(values)
    r = ws.max_row
    for c in ws[r]:
        c.font, c.border = BODY_FONT, THIN
        c.alignment = Alignment(vertical="top", wrap_text=False)


def find_row(ws, app_id):
    for r in range(2, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == app_id:
            return r
    sys.exit(f"No application {app_id}")


def next_id(ws):
    n = 0
    for r in rows(ws):
        try:
            n = max(n, int(str(r["ID"]).split("-")[1]))
        except Exception:
            pass
    return f"JH-{n + 1:04d}"


def cmd_add(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    wb = load()
    ws = wb["Applications"]
    jid = str(data.get("LinkedIn Job ID", "") or "")
    if jid and any(str(r.get("LinkedIn Job ID")) == jid for r in rows(ws)):
        sys.exit(f"Job {jid} is already tracked.")
    unknown = set(data) - set(COLS)
    if unknown:
        sys.exit(f"Unknown fields: {sorted(unknown)}. Allowed: {COLS}")
    app_id = next_id(ws)
    data["ID"] = app_id
    data.setdefault("Status", "Applied")
    if data["Status"] not in NOT_SUBMITTED:
        data.setdefault("Date Applied", date.today().isoformat())
    data.setdefault("Status Date", date.today().isoformat())
    data.setdefault("Research Ready", "No")
    append(ws, [data.get(c) for c in COLS])
    append(wb["Status History"], [app_id, now(), "", data["Status"], "run", "Application recorded"])
    save(wb)
    print(app_id)


def cmd_status(app_id, to, source, evidence, next_action=None, next_date=None):
    if to not in STATUSES:
        sys.exit(f"Status must be one of: {STATUSES}")
    wb = load()
    ws = wb["Applications"]
    r = find_row(ws, app_id)
    sc = COLS.index("Status") + 1
    old = ws.cell(row=r, column=sc).value
    ws.cell(row=r, column=sc, value=to)
    ws.cell(row=r, column=COLS.index("Status Date") + 1, value=date.today().isoformat())
    if next_action is not None:
        ws.cell(row=r, column=COLS.index("Next Action") + 1, value=next_action)
    if next_date is not None:
        ws.cell(row=r, column=COLS.index("Next Action Date") + 1, value=next_date)
    if source == "email" and evidence:
        ws.cell(row=r, column=COLS.index("Last Email") + 1, value=evidence[:250])
    append(wb["Status History"], [app_id, now(), old, to, source, evidence])
    save(wb)
    flag = " -> NEEDS NEXT-STEP RESEARCH" if to in ADVANCED else ""
    print(f"{app_id}: {old} -> {to}{flag}")


def cmd_update(app_id, pairs):
    wb = load()
    ws = wb["Applications"]
    r = find_row(ws, app_id)
    for p in pairs:
        k, v = p.split("=", 1)
        if k not in COLS or k in ("ID", "Status"):
            sys.exit(f"Can't update '{k}' (use the status command for Status)")
        ws.cell(row=r, column=COLS.index(k) + 1, value=v)
    save(wb)
    print(f"Updated {app_id}")


def cmd_question(text, job):
    wb = load()
    ws = wb["Questions"]
    n = len(rows(ws)) + 1
    append(ws, [n, date.today().isoformat(), text, job or "", "", "Open"])
    save(wb)
    print(f"Question #{n} added")


def cmd_answer(num, answer):
    wb = load()
    ws = wb["Questions"]
    for r in range(2, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == int(num):
            ws.cell(row=r, column=5, value=answer)
            ws.cell(row=r, column=6, value="Answered")
            save(wb)
            print(f"Question #{num} answered")
            return
    sys.exit(f"No question #{num}")


def cmd_runlog(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    wb = load()
    append(wb["Run Log"], [d.get("Date", now()), d.get("Mode", "auto"), d.get("Reviewed", 0), d.get("Qualified", 0),
                           d.get("Submitted", 0), d.get("Blocked", 0), d.get("Email Updates", 0),
                           d.get("Warnings", ""), d.get("Notes", "")])
    save(wb)
    print("Run logged")


def read_text(p: Path, limit=60000):
    try:
        return p.read_text(encoding="utf-8")[:limit]
    except Exception:
        return ""


def profile_questions():
    """Unanswered questions from profile/open_questions.md, shown on the dashboard."""
    import re
    text = read_text(ROOT / "profile" / "open_questions.md")
    out = []
    for m in re.finditer(r"^(\d+)\. \*\*(.+?)\*\*:?\s*(.*?)\n\s*- Answer:(.*?)$", text, re.M):
        if not m.group(4).strip():
            out.append({"#": "P" + m.group(1), "Date": "", "Question": f"{m.group(2)}: {m.group(3)}".strip(),
                        "Blocking Job": "", "Answer": "", "Status": "Open"})
    return out


def export(wb=None):
    wb = wb or load()
    apps = rows(wb["Applications"])
    for a in apps:
        folder = ROOT / str(a.get("Folder") or "")
        a["_advanced"] = a.get("Status") in ADVANCED
        a["_closed"] = a.get("Status") in CLOSED
        if a.get("Folder") and folder.exists():
            a["_research"] = read_text(folder / "research_brief.md")
            a["_cover_letter"] = read_text(folder / "cover_letter.txt", 8000)
            a["_files"] = sorted(f.name for f in folder.iterdir() if f.is_file())
    owner = ""
    try:
        import yaml
        c = (yaml.safe_load(read_text(ROOT / "config" / "screening_answers.yaml")) or {}).get("contact", {}) or {}
        owner = " ".join(str(c.get(k) or "") for k in ("first_name", "last_name")).strip()
    except Exception:
        pass
    target, run_days = 5, 5
    try:
        import yaml
        sc = yaml.safe_load(read_text(ROOT / "config" / "search.yaml")) or {}
        target = int(sc.get("daily_target_submitted") or 5)
        run_days = len(sc.get("run_days") or []) or 5
    except Exception:
        pass
    payload = {
        "generated": now(),
        "owner": owner,
        "daily_target": target,
        "run_days_count": run_days,
        "statuses": STATUSES,
        "advanced": sorted(ADVANCED),
        "applications": apps,
        "history": rows(wb["Status History"]),
        "questions": rows(wb["Questions"]) + profile_questions(),
        "runs": rows(wb["Run Log"]),
        "state": json.loads(read_text(ROOT / "logs" / "state.json") or "{}"),
        "insights": json.loads(read_text(ROOT / "logs" / "insights.json") or "{}"),
    }
    DATA_JS.parent.mkdir(parents=True, exist_ok=True)
    DATA_JS.write_text("window.JOBHUNTER_DATA = " + json.dumps(payload, ensure_ascii=False, default=str) + ";\n",
                       encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("--force", action="store_true")
    s = sub.add_parser("add"); s.add_argument("json")
    s = sub.add_parser("status"); s.add_argument("id"); s.add_argument("to")
    s.add_argument("--source", default="manual", choices=["email", "manual", "run", "linkedin"])
    s.add_argument("--evidence", default=""); s.add_argument("--next-action"); s.add_argument("--next-date")
    s = sub.add_parser("update"); s.add_argument("id"); s.add_argument("pairs", nargs="+")
    s = sub.add_parser("question"); s.add_argument("text"); s.add_argument("--job")
    s = sub.add_parser("answer"); s.add_argument("num"); s.add_argument("answer")
    s = sub.add_parser("runlog"); s.add_argument("json")
    s = sub.add_parser("find"); s.add_argument("--job-id", required=True)
    s = sub.add_parser("list"); s.add_argument("--status")
    sub.add_parser("export")
    a = ap.parse_args()

    if a.cmd == "init": init(a.force)
    elif a.cmd == "add": cmd_add(a.json)
    elif a.cmd == "status": cmd_status(a.id, a.to, a.source, a.evidence, a.next_action, a.next_date)
    elif a.cmd == "update": cmd_update(a.id, a.pairs)
    elif a.cmd == "question": cmd_question(a.text, a.job)
    elif a.cmd == "answer": cmd_answer(a.num, a.answer)
    elif a.cmd == "runlog": cmd_runlog(a.json)
    elif a.cmd == "find":
        hit = [r for r in rows(load()["Applications"]) if str(r.get("LinkedIn Job ID")) == str(a.job_id)]
        if hit:
            print(hit[0]["ID"]); sys.exit(0)
        sys.exit(1)
    elif a.cmd == "list":
        for r in rows(load()["Applications"]):
            if not a.status or r.get("Status") == a.status:
                print(f'{r["ID"]}  {r.get("Status",""):<20} {r.get("Company","")} | {r.get("Role","")}')
    elif a.cmd == "export":
        export(); print(f"Wrote {DATA_JS}")


if __name__ == "__main__":
    main()
