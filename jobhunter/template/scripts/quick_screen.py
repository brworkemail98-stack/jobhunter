"""quick_screen.py: cheap first-pass score (0-10) for job candidates. No web research, no AI tokens.

Only candidates at or above `screening.quick_threshold` (config/search.yaml) go on to deep research and
full scoring. Saves the expensive work for jobs that are plausibly a fit.

Usage:
  python scripts/quick_screen.py candidates.json [--out screened.json]

candidates.json = list of objects:
  {"job_id","title","company","location","workplace","easy_apply": true/false,"posted","description","url"}
"description" may be empty (scored on title/location only). The full posting text gives a better score.

Score parts (max):
  title fit 3 · seniority/years 2 · location 2 · skills overlap 2 · bonus 1 (watchlist company, AI/automation)
Hard drops: excluded company, banned title words, hard-requirement phrases, location outside the corridor,
years required far above the candidate's (config/screening_answers.yaml).
"""
import argparse, json, re, sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / "config" / "search.yaml").read_text(encoding="utf-8"))
ANS = yaml.safe_load((ROOT / "config" / "screening_answers.yaml").read_text(encoding="utf-8"))
SCR = CFG.get("screening", {})

LOC = CFG.get("locations", {}) or {}
LOC_TOP = [x.lower() for x in LOC.get("top", [])]          # best: home area
LOC_GOOD = [x.lower() for x in LOC.get("good", [])]        # fine commute
LOC_FAR = [x.lower() for x in LOC.get("far", [])]          # acceptable, better with hybrid
LOC_OUT = [x.lower() for x in LOC.get("reject", [])]       # drop unless remote
LOC_COUNTRY = [x.lower() for x in LOC.get("country_level_names", [])]  # postings that only name the country/region

SKILLS = [x.lower() for x in CFG.get("skills_keywords", [])]

LANES = CFG.get("lanes", {}) or {}
LANE_WORDS = {k: [w.lower() for w in ((v or {}).get("title_words") or (v or {}).get("keywords") or [])]
              for k, v in LANES.items()}
LANE_YEARS = {k: (v or {}).get("years_key", k) for k, v in LANES.items()}
GENERIC_TITLE_WORDS = [w.lower() for w in CFG.get("generic_title_words", [])]


def low(s):
    return (s or "").lower()


def lane_of(title):
    t = low(title)
    for lane, words in LANE_WORDS.items():
        if any(w in t for w in words):
            return lane
    return None


def years_required(desc):
    yrs = [int(m) for m in re.findall(r"(\d{1,2})\s*\+?\s*(?:-\s*\d+\s*)?(?:years|yrs|שנות|שנים)", low(desc))]
    yrs = [y for y in yrs if 0 < y < 20]
    return min(yrs) if yrs else None   # the bar is usually the smallest "X+ years" mentioned


def my_years(lane):
    ye = ANS.get("years_experience", {}) or {}
    v = ye.get(LANE_YEARS.get(lane, ""), None)
    if isinstance(v, (int, float)):
        return v
    # no confirmed years for this lane: be conservative
    return SCR.get("unknown_lane_years", 1)


def score(c):
    title, desc, loc = c.get("title", ""), c.get("description", "") or "", low(c.get("location", ""))
    wp = low(c.get("workplace", "")) + " " + loc
    hay = " " + low(title + " " + desc) + " "
    reasons, drop = [], None

    if any(re.search(r"(?<![a-z])" + re.escape(low(x)) + r"(?![a-z])", low(c.get("company", ""))) for x in CFG.get("excluded_companies", [])):
        drop = "excluded company"
    bad = [w for w in CFG.get("skip_if_title_contains", []) if re.search(r"\b" + re.escape(low(w)) + r"\b", low(title))]
    if bad and not drop:
        drop = f"title contains '{bad[0]}'"
    req = [w for w in CFG.get("skip_if_requires", []) if low(w) in hay]
    if c.get("requires_hit"):
        req = [c["requires_hit"]]
    if req and not drop:
        drop = f"requires '{req[0]}'"

    # title fit (3)
    lane = lane_of(title)
    if lane:
        t = 3.0
    elif any(w in low(title) for w in GENERIC_TITLE_WORDS):
        t, lane = 1.5, lane_of(desc[:400]) or next(iter(LANES), None)
    else:
        t = 0.0
    reasons.append(f"title {t:g}/3 ({lane or 'no lane'})")

    # seniority / years (2)
    yr = c["years_req"] if "years_req" in c else years_required(desc)
    by = my_years(lane)
    if yr is None:
        s = 1.5 if "senior" in low(title) else 2.0
    else:
        gap = yr - by
        s = 2.0 if gap <= 0 else 1.0 if gap <= 1 else 0.3 if gap <= 3 else 0.0
        if gap >= 4 and not drop:
            drop = f"needs {yr}+ yrs (you {by})"
    if "senior" in low(title) and s > 1.0:
        s -= 0.5
    reasons.append(f"seniority {s:g}/2" + (f" (asks {yr}+ yrs, you {by})" if yr else ""))

    # location (2)
    remote = "remote" in wp
    hybrid = "hybrid" in wp
    if any(x in loc for x in LOC_TOP) or remote:
        l = 2.0
    elif any(x in loc for x in LOC_GOOD):
        l = 1.6
    elif any(x in loc for x in LOC_FAR):
        l = 1.2 if hybrid else 0.6
    elif any(x in loc for x in LOC_OUT):
        l = 0.0
        if not drop:
            drop = f"location {c.get('location')}"
    elif loc.strip() in LOC_COUNTRY or not loc.strip():
        l = 1.2
    else:
        l = 1.0
    reasons.append(f"location {l:g}/2")

    # skills overlap (2)
    hits = c["skill_hits"] if "skill_hits" in c else sorted({k.strip() for k in SKILLS if k in hay})
    has_desc = bool(desc) or "skill_hits" in c
    k = min(2.0, len(hits) / 4) if has_desc else 1.0
    reasons.append(f"skills {k:.1f}/2" + (f" ({', '.join(hits[:6])})" if hits else ""))

    # bonus (1)
    b = 0.0
    wl = [low(w.get("company", "")) for w in CFG.get("watchlist", []) or []]
    if any(w and w in low(c.get("company", "")) for w in wl):
        b += 0.6
    if c.get("ai_hit") or re.search(r"\b(ai|llm|automation|genai|gen ai)\b", hay):
        b += 0.4
    reasons.append(f"bonus {b:g}/1")

    total = round(min(10.0, t + s + l + k + b), 1)
    return {**c, "lane": lane, "quick_score": total, "quick_reasons": "; ".join(reasons), "drop_reason": drop}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("candidates")
    ap.add_argument("--out")
    ap.add_argument("--no-cap", action="store_true", help="stage A (title/location only): don't apply max_deep_per_run")
    a = ap.parse_args()
    cands = json.loads(Path(a.candidates).read_text(encoding="utf-8"))
    th = SCR.get("quick_threshold", 6.0)
    cap = 10**6 if a.no_cap else SCR.get("max_deep_per_run", 15)
    res = sorted((score(c) for c in cands), key=lambda r: (r["drop_reason"] is not None, -r["quick_score"]))
    ok = [r for r in res if not r["drop_reason"] and r["quick_score"] >= th]
    per = SCR.get("min_per_lane", 0)
    deep = []
    for lane in LANES:          # reserve the best `per` of each lane
        deep += [r for r in ok if r["lane"] == lane][:per]
    deep = deep[:cap]
    for r in ok:                                            # fill the rest by score
        if len(deep) >= cap:
            break
        if r not in deep:
            deep.append(r)
    deep.sort(key=lambda r: -r["quick_score"])
    deep_ids = {id(r) for r in deep}
    for r in res:
        r["decision"] = "deep" if id(r) in deep_ids else ("drop: " + r["drop_reason"] if r["drop_reason"] else
                                                          "below threshold" if r["quick_score"] < th else "over cap")
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in res:
        print(f'{r["quick_score"]:>4}  {r["decision"]:<26} {r.get("company","")[:22]:<22} | {r.get("title","")[:48]:<48} | {r.get("location","")[:20]}')
    print(f"\n{len(deep)} of {len(res)} go to deep scoring (threshold {th}, cap {cap})")


if __name__ == "__main__":
    main()
