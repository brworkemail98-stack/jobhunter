# Learning loop

Goal: every application makes the next one better. Three feedback signals.

## 1. Outcomes -> targeting (`python scripts/learn.py review`)
- Groups every submitted application by lane, overall score, ATS score, role fit, company stage, angle and tailored-vs-not, and counts interest (In Review or further), rejected, silent (21+ days) and pending.
- Writes `logs/insights.md` (readable) and `logs/insights.json` (dashboard "What's working" panel).
- A group needs 5+ decided outcomes before its rate means anything; smaller groups are flagged "too early".
- Suggestions are proposals. Claude puts them in the run summary; the candidate approves before `config/` changes. Log approved changes at the bottom of this file with the date.

## 2. Angle -> which framing works
The tracker column **Angle** records which pitch/CV framing each application used. Once each angle has 5+ outcomes, compare them per lane and prefer the winner.

## 3. The candidate's edits -> writing rules
- `python scripts/learn.py snapshot <folder>` saves `cover_letter.original.txt` and `application_answers.original.md` right after Claude writes them.
- If the candidate edits `cover_letter.txt` / `application_answers.md`, `python scripts/learn.py edits` writes the diffs to `logs/edits_pending.md`.
- Claude turns each diff into a rule in `profile/writing_style.md` -> "Learned from you" (dated), then re-snapshots.
- Corrections the candidate gives in chat ("don't say I built a company") become rules the same way, immediately.

## Approved changes log
- (none yet)
