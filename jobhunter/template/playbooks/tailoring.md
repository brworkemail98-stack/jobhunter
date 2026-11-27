# Tailoring the CV, cover letter and form answers

## Principle
Re-select, re-order and re-word **verified** facts so a recruiter sees in 10 seconds that the candidate matches the top requirements. Never add a fact, number, tool, title or date that isn't in `profile/master_profile.md` -> Verified facts. Follow `master_profile.md` -> Wording rules and `screening_answers.yaml` -> `never_mention` everywhere.

## Steps
1. **Read the posting.** Pull out the top 5-8 requirements and repeated keywords, with their exact phrases.
2. **Map each requirement to verified facts.** A must-have that isn't covered but the candidate might have -> open question. One they clearly don't have -> honest gap (step 7).
3. **Choose the angle.** Pick the framing of the candidate's real experience that best matches this lane (`master_profile.md` -> Elevator pitch per lane). Record it in the tracker column `Angle` so the learning loop can compare framings.
4. **Write `cv_spec.json`** (format in `scripts/tailor_cv.py`):
   - `summary`: 2-3 sentences in the role's language. Echo the posting's **nouns** (tools, domain, methods), never its personality adjectives.
   - `replace`: reword up to ~6 bullets toward the posting's terms. Same facts. Vary how bullets open; lead with the outcome.
   - `insert_after` / `delete`: surface a relevant verified fact, or drop an irrelevant line to stay within length.
   - `skills`: reorder so the posting's tools come first. Only skills already listed.
   - Keep job titles, employers, dates and education exactly as they are. Maximum 2 pages (aim for the base CV's length).
5. **Build:** `python scripts/tailor_cv.py <folder>/cv_spec.json`. Read `cv_changes.md` and check every changed line against the profile. If it spilled onto an extra page, trim and rebuild.
6. **ATS check, two rounds:** `playbooks/ats_check.md`. Fix only soft gaps, then rebuild. Save `ats_report.md`.
7. **Plan the cover letter and form answers as one set:**
   - Give each piece a **different** main story, so the reader sees range, not the same anecdote three times.
   - **Opener:** (1) a genuine personal connection from `master_profile.md` -> Personal hooks, if one really applies; (2) otherwise the elevator pitch. Banned: big statements about the industry, "I am writing to apply...".
   - **One honest gap sentence** where the posting needs something the candidate can't claim ("I haven't worked inside a SaaS company, so I'll say that plainly. What I bring is..."). Never invent adjacent experience.
   - **Company paragraph:** name the actual product or problem from today's research (source in `scoring.md`). No generic praise.
   - Close in one line.
8. **Write the files:**
   - `cover_letter.txt`: plain text, 150-230 words, per `profile/writing_style.md`. Then `python scripts/cover_letter_pdf.py <folder>`.
   - `application_answers.md`: every open-ended question from the actual form (often visible only after clicking Apply), each under a heading with the exact question. Match length to the question; answer it in the first sentence.
9. **Check the writing:** `python scripts/check_copy.py prose cover_letter.txt` (and `application_answers.md`). Advisory: fix real problems.
10. **Self-check before uploading:** name and contact block intact; no invented claims; company name right; nothing left over from another company.

## When the candidate edits a draft
Use their exact wording. If they change a fact, check it against the profile; if it's new, confirm it and add it to Verified facts. If they dislike a phrase, add a rule to `writing_style.md` -> Learned from you.
