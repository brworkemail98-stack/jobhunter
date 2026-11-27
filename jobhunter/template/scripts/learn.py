"""Learning loop: read outcomes from the tracker and report what's working.

Usage:
  python scripts/learn.py review          write logs/insights.md + logs/insights.json (weekly, and before scoring)
  python scripts/learn.py snapshot <dir>  save cover_letter.original.txt (+ application_answers.original.md)
                                          right after Claude writes them, so the user's later edits can be detected
  python scripts/learn.py edits           list folders where the user edited the letter/answers -> logs/edits_pending.md

Rules:
- This script only REPORTS. It never changes config. Claude proposes changes; the user approves.
- Groups with fewer than MIN_N decided outcomes are shown but flagged "too early to tell".
"""
import difflib, json, shutil, statistics, sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "tracker" / "JobHunter_Tracker.xlsx"
LOGS = ROOT / "logs"
MIN_N = 5            # decided outcomes needed before a group's rate means anything
NO_RESPONSE_DAYS = 21

ADVANCED = {"Recruiter Screen", "Interview", "Home Assignment", "Final Interview", "Offer", "Accepted"}
POSITIVE = ADVANCED | {"In Review"}          # any human sign of interest
NOT_SUBMITTED = {"Blocked - Needs Info", "Skipped", "External Lead"}

def _lane_aliases():
    """Map lane keys and labels from config/search.yaml to one display label."""
    out = {"other": "Other"}
    try:
        import yaml
        cfg = yaml.safe_load((ROOT / "config" / "search.yaml").read_text(encoding="utf-8")) or {}
        for key, v in (cfg.get("lanes") or {}).items():
            label = (v or {}).get("label") or key
            out[str(key).lower()] = label
            out[str(label).lower()] = label
    except Exception:
        pass
    return out


LANE_ALIASES = _lane_aliases()


def lane(v):
    return LANE_ALIASES.get(str(v or "Other").strip().lower(), str(v or "Other"))


def d(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    try:
        return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
    except Exception:
        return None


def band(score, cuts, labels, none="unscored"):
    if score in (None, ""):
        return none
    s = float(score)
    for c, l in zip(cuts, labels):
        if s < c:
            return l
    return labels[-1]


def load():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb["Applications"]
    hdr = [c.value for c in ws[1]]
    apps = [dict(zip(hdr, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
    hs = wb["Status History"]
    hh = [c.value for c in hs[1]]
    hist = [dict(zip(hh, r)) for r in hs.iter_rows(min_row=2, values_only=True) if r[0]]
    return apps, hist


def outcome(a, today):
    st = a.get("Status")
    if st in POSITIVE:
        return "positive"
    if st == "Rejected":
        return "rejected"
    if st in ("No Response", "Withdrawn"):
        return "silent"
    applied = d(a.get("Date Applied"))
    if st in ("Applied", "Viewed") and applied and (today - applied).days >= NO_RESPONSE_DAYS:
        return "silent"
    return "pending"


def review():
    today = date.today()
    apps, hist = load()
    sub = [a for a in apps if a.get("Status") not in NOT_SUBMITTED]
    for a in sub:
        a["_out"] = outcome(a, today)

    dims = {
        "Lane": lambda a: lane(a.get("Lane")),
        "Overall score": lambda a: band(a.get("Overall Score"), [7, 8], ["<7", "7-8", "8+"]),
        "ATS score": lambda a: band(a.get("ATS Score"), [55, 70], ["<55", "55-69", "70+"]),
        "Role fit": lambda a: band(a.get("Role Fit"), [6, 8], ["<6", "6-8", "8+"]),
        "Company stage": lambda a: (str(a.get("Company Stage") or "unknown").split("(")[0].split(",")[0].strip()[:25] or "unknown"),
        "Angle": lambda a: str(a.get("Angle") or "not recorded"),
        "Has tailored CV": lambda a: "yes" if a.get("Folder") else "no (imported / pre-system)",
    }
    tables = {}
    for name, fn in dims.items():
        g = defaultdict(lambda: {"n": 0, "positive": 0, "rejected": 0, "silent": 0, "pending": 0})
        for a in sub:
            k = fn(a)
            g[k]["n"] += 1
            g[k][a["_out"]] += 1
        rows = []
        for k, v in sorted(g.items(), key=lambda kv: -kv[1]["n"]):
            decided = v["positive"] + v["rejected"] + v["silent"]
            v["decided"] = decided
            v["positive_rate"] = round(v["positive"] / decided, 2) if decided else None
            v["enough_data"] = decided >= MIN_N
            rows.append({"group": k, **v})
        tables[name] = rows

    # speed of rejections (Date Applied -> first Rejected in history)
    first_rej = {}
    for h in hist:
        if h.get("To") == "Rejected" and h.get("ID") not in first_rej:
            first_rej[h["ID"]] = d(h.get("Date"))
    lags = []
    for a in sub:
        r, ap = first_rej.get(a["ID"]), d(a.get("Date Applied"))
        if r and ap and r >= ap:
            lags.append((r - ap).days)

    stale = [a["ID"] + " " + str(a.get("Company")) for a in sub
             if a.get("Status") in ("Applied", "Viewed") and a["_out"] == "silent"]
    drafts = [a["ID"] + " " + str(a.get("Company")) for a in apps if a.get("Status") == "Blocked - Needs Info"]

    tot = {k: sum(1 for a in sub if a["_out"] == k) for k in ("positive", "rejected", "silent", "pending")}
    decided = tot["positive"] + tot["rejected"] + tot["silent"]

    # Suggestions: plain rules, only where the data clears MIN_N. Claude turns these into proposals for the user.
    sugg = []
    lanes = [r for r in tables["Lane"] if r["enough_data"]]
    if len(lanes) >= 2:
        best = max(lanes, key=lambda r: r["positive_rate"])
        worst = min(lanes, key=lambda r: r["positive_rate"])
        if best["positive_rate"] - worst["positive_rate"] >= 0.15:
            sugg.append(f"Lane '{best['group']}' gets interest {best['positive_rate']:.0%} of the time vs "
                        f"'{worst['group']}' {worst['positive_rate']:.0%}. Consider shifting the daily mix toward "
                        f"'{best['group']}' (config/search.yaml lanes / min_per_lane).")
    for r in tables["Lane"]:
        if r["decided"] >= MIN_N and r["positive"] == 0:
            sugg.append(f"'{r['group']}': 0 positive responses in {r['decided']} decided applications. "
                        f"Check the CV angle for this lane, or raise its bar.")
    sc = {r["group"]: r for r in tables["Overall score"] if r["enough_data"]}
    if "8+" in sc and "7-8" in sc and sc["8+"]["positive_rate"] <= sc["7-8"]["positive_rate"]:
        sugg.append("8+ scored jobs are NOT converting better than 7-8. The scoring weights may not predict "
                    "responses; review config/scoring.yaml (e.g. role-fit weight vs company potential).")
    rf = {r["group"]: r for r in tables["Role fit"] if r["enough_data"]}
    if "<6" in rf and rf["<6"]["positive"] == 0:
        sugg.append("Jobs with role fit <6 have produced no interest. Consider a hard rule: skip if role fit < 6.")
    if stale:
        sugg.append(f"{len(stale)} applications are {NO_RESPONSE_DAYS}+ days with no reply: mark 'No Response' "
                    f"and consider a follow-up (playbooks/followups.md).")
    if decided < 15:
        sugg.append(f"Only {decided} decided outcomes so far; patterns are early signals, not conclusions. "
                    f"Re-run weekly.")

    out = {"generated": datetime.now().strftime("%Y-%m-%d %H:%M"), "submitted": len(sub), "totals": tot,
           "decided": decided, "positive_rate": round(tot["positive"] / decided, 2) if decided else None,
           "median_days_to_rejection": statistics.median(lags) if lags else None,
           "tables": tables, "stale": stale, "drafts_waiting": drafts, "suggestions": sugg,
           "pending_edits": pending_edits()}
    LOGS.mkdir(exist_ok=True)
    (LOGS / "insights.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    md = [f"# Learning review: {out['generated']}", "",
          f"Submitted: {len(sub)} · decided: {decided} · positive (In Review or further): {tot['positive']} · "
          f"rejected: {tot['rejected']} · silent {NO_RESPONSE_DAYS}d+: {tot['silent']} · still pending: {tot['pending']}",
          f"Median days to rejection: {out['median_days_to_rejection']}", ""]
    for name, rows in tables.items():
        md += [f"## By {name}", "| Group | Sent | Positive | Rejected | Silent | Pending | Positive rate |",
               "|---|---|---|---|---|---|---|"]
        for r in rows:
            rate = "n/a" if r["positive_rate"] is None else f"{r['positive_rate']:.0%}"
            if not r["enough_data"]:
                rate += " (too early)"
            md.append(f"| {r['group']} | {r['n']} | {r['positive']} | {r['rejected']} | {r['silent']} | {r['pending']} | {rate} |")
        md.append("")
    md += ["## Suggestions (Claude proposes, you decide)"] + [f"- {s}" for s in sugg or ["None yet."]]
    if stale:
        md += ["", "## No reply after 21+ days"] + [f"- {s}" for s in stale]
    if drafts:
        md += ["", "## Drafts waiting for you"] + [f"- {s}" for s in drafts]
    if out["pending_edits"]:
        md += ["", "## You edited these (turn into writing rules)"] + [f"- {p}" for p in out["pending_edits"]]
    (LOGS / "insights.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


PAIRS = [("cover_letter.original.txt", "cover_letter.txt"),
         ("application_answers.original.md", "application_answers.md")]


def snapshot(folder):
    f = ROOT / folder if not Path(folder).is_absolute() else Path(folder)
    for orig, cur in PAIRS:
        if (f / cur).exists():
            shutil.copyfile(f / cur, f / orig)
    print("snapshot saved", f.name)


def pending_edits():
    out = []
    for f in sorted((ROOT / "Applications").glob("*/")):
        for orig, cur in PAIRS:
            o, c = f / orig, f / cur
            if o.exists() and c.exists() and o.read_text(encoding="utf-8") != c.read_text(encoding="utf-8"):
                out.append(f"{f.name}/{cur}")
    return out


def edits():
    lines = ["# Your edits to Claude's drafts", "",
             "For each diff: work out the rule behind the change, add it to profile/writing_style.md -> "
             "'Learned from you' with the date, then re-run `learn.py snapshot <folder>` so it isn't counted twice.", ""]
    for p in pending_edits():
        folder, cur = p.rsplit("/", 1)
        orig = dict((c, o) for o, c in PAIRS)[cur]
        f = ROOT / "Applications" / folder
        diff = difflib.unified_diff(
            (f / orig).read_text(encoding="utf-8").splitlines(), (f / cur).read_text(encoding="utf-8").splitlines(),
            "claude", "you", lineterm="", n=1)
        lines += [f"## {p}", "```diff", *diff, "```", ""]
    (LOGS / "edits_pending.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "review"
    if cmd == "review":
        review()
    elif cmd == "snapshot":
        snapshot(sys.argv[2])
    elif cmd == "edits":
        edits()
    else:
        sys.exit(__doc__)
