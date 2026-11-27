# ATS check: run it twice per CV

Adapted from Open to Work's ATS rubric (MIT, rwtibbs). Its only job is to find gaps. Fixing happens in tailoring, and only where it's true.

## Inputs
- CV text: `pdftotext -layout <cv.pdf> -` (or pypdf)
- The FULL job posting text (`job_posting.md`)

## Step 1: classify the posting before scoring
| Section | Signals | Treatment |
|---|---|---|
| Role description | "You will...", "Responsibilities" | Context only. Don't score gaps against it. |
| Qualifications | "Requirements", "You have...", "Who you are" | The real hiring bar. Score against this. |
| Mixed | no clear split | Pull out implied qualifications (years, domain, tools) |

**Role-native rule:** never penalise for knowledge you can only get in that exact seat (internal tools, their product areas).
Write down: *Qualifications identified*, *Excluded terms*, *Scoring basis* (one sentence).

## Step 2: score 1-100
Be calibrated. Most CVs land between 40 and 75. 90+ means a near-perfect match.

| Category | Weight | What |
|---|---|---|
| Keyword match | 35 | Hard skills, tools, role terms from the qualifications present in the CV. ATS matches strings; synonyms get partial credit. |
| Title & level | 20 | How close recent titles and seniority are to the role |
| Experience relevance | 40 | Whether past work actually matches the responsibilities |
| Education & credentials | 5 | Degrees / certifications the posting calls out |

## Step 3: gap list
Numbered, highest impact first. Each gap is:
- **SOFT:** the candidate has it (in Verified facts) but the CV doesn't show it, or uses a different word -> fix in tailoring with the posting's exact term.
- **HARD:** the candidate doesn't have it -> do NOT fix. Log it under "Honest gaps (not papered over)". A hard must-have should already have lowered `role_fit`.

## The loop
Round 1: score -> fix soft gaps in `cv_spec.json` -> rebuild -> Round 2: score again.
Save `ats_report.md` with both scores, what changed and the hard gaps; put the round-2 score in the tracker's `ATS Score`.
Then `python scripts/check_copy.py parse <cv.pdf>` and fix anything flagged (scrambled extraction is a silent ATS killer).

Add a 2-3 sentence **Human reviewer take**: where a recruiter's impression will differ from the ATS score.
