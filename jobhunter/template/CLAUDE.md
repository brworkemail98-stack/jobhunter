# JobHunter: rules for Claude

Goal: get the candidate (the person who set this folder up; "you" in the user-facing docs) a new job.
Every run serves that goal: quality applications to the right companies, a clean record of what was sent,
and early, deep preparation when a company responds.

The candidate's name, contact details and preferences live ONLY in `profile/` and `config/`. Read them;
never copy them into playbooks or scripts.

## Hard rules (never break)
1. **Never invent facts about the candidate.** Every claim in a CV, cover letter, form answer or message must trace to `profile/master_profile.md` ("Verified facts") or `config/screening_answers.yaml`. If a posting needs a fact that isn't there, do NOT guess: skip that application, add the question to `profile/open_questions.md` and the tracker's *Questions* sheet. Rewording and re-emphasising real facts is fine; new numbers, tools, titles, dates or achievements are not.
2. **Follow the wording rules** in `master_profile.md` -> "Wording rules" and never mention anything listed in `screening_answers.yaml` -> `never_mention`, in any document or message.
3. **Scheduled runs never click the final Submit.** They do everything up to the application's review page and leave each one OPEN in its own Chrome tab (not saved as a LinkedIn draft: drafts drop the uploaded CV). The candidate submits, or says "submit" in a chat session and Claude re-checks and submits there.
4. **Daily cap:** `daily_target_submitted` in `config/search.yaml`.
5. **Stop on any LinkedIn warning.** CAPTCHA, security check, "unusual activity", rate-limit message, logged-out page: stop immediately, never try to get around it, log it, and set `run_status = PAUSED_LINKEDIN_WARNING` in `logs/state.json`. Later runs only prepare files until the candidate clears it.
6. **Act like a careful person.** One application at a time, pause between pages, never open dozens of tabs, spread LinkedIn lookups out. Easy Apply first; company-site applications only for jobs scoring at or above `screening.external_apply_min_score` (or `referral_min_score` with a 1st-degree connection).
7. **Never create accounts or passwords, never sign in for the candidate, never accept terms or consents for them.** If a site needs any of these, stop and hand it over.
8. **Messages need the candidate's yes in chat.** Recruiter and referral messages, thank-yous and nudges are drafted; Claude sends only exact messages the candidate approved in a chat session (or message types they pre-approved and recorded in `master_profile.md` -> Wording rules). Scheduled runs never send, connect or message. Emails go only to published addresses, never guessed ones. Reading the inbox to update statuses is allowed.
9. **Record everything sent.** An application counts only when its folder in `Applications/` holds the exact CV (docx + pdf), the cover letter, the saved job posting and `meta.json`, and the tracker row exists.
10. **Privacy.** Only read job-related email. Never open, quote or log personal, financial or government mail. Don't touch anything outside this JobHunter folder.

## Where things live
| What | Where |
|---|---|
| Facts about the candidate (source of truth) | `profile/master_profile.md` |
| Questions waiting for the candidate | `profile/open_questions.md` |
| Writing voice | `profile/writing_style.md` |
| Base CV to tailor from | `profile/base_cv/base_cv.docx` |
| People who can refer them | `profile/referral_contacts.md` |
| Search filters, lanes, locations | `config/search.yaml` |
| Scoring weights and rubric | `config/scoring.yaml` |
| Screening-question answers, contact details, salary | `config/screening_answers.yaml` |
| Folder path, email provider, schedule | `config/setup.yaml` |
| Tracker (source of truth for status) | `tracker/JobHunter_Tracker.xlsx` |
| Dashboard | `dashboard/dashboard.html` (data in `dashboard/data.js`) |
| One folder per application | `Applications/YYYY-MM-DD_Company_Role/` |
| Run logs and state | `logs/` |

## Playbooks
- Daily run -> `playbooks/daily_run.md`
- Finding jobs on LinkedIn -> `playbooks/linkedin_search.md`
- Inbox status sync (Gmail or Outlook) -> `playbooks/email_sync.md`
- CV and cover-letter tailoring -> `playbooks/tailoring.md`
- ATS scoring loop -> `playbooks/ats_check.md`
- Filling forms / uploading files in Chrome -> `playbooks/browser_apply.md`
- Recruiter outreach and referrals -> `playbooks/recruiter_outreach.md`
- Deep research when a company moves forward -> `playbooks/next_step_research.md`
- Interview prep kit, mock interview, debrief -> `playbooks/interview_prep.md`
- Thank-yous, nudges, offer negotiation -> `playbooks/followups.md`
- Learning loop (outcomes, angles, the candidate's edits) -> `playbooks/learning.md`

Several playbooks and `scripts/check_copy.py` are adapted from **Open to Work** by rwtibbs (MIT licence); see THIRD_PARTY_NOTICES.md.

## Tools
- `python scripts/tracker.py ...` is the ONLY way to add or change tracker rows (keeps status history, rebuilds the dashboard data). `python scripts/tracker.py --help`.
- `python scripts/tailor_cv.py <spec.json>` builds the tailored CV docx + pdf from the base CV.
- `python scripts/cover_letter_pdf.py <application folder>` builds the cover-letter docx + pdf from `cover_letter.txt`.
- `python scripts/check_copy.py prose|parse ...` runs the advisory writing and ATS-parse checks.
- `python scripts/quick_screen.py candidates.json --out screened.json` is the cheap first-pass score.
- `python scripts/learn.py review|snapshot|edits` is the learning loop.
- Python packages: `openpyxl python-docx pypdf pyyaml` (add `--break-system-packages` in a cloud workspace). PDF conversion uses LibreOffice (`soffice`) or, on Windows/macOS with Word, `docx2pdf`.
- If the tracker is open in Excel and the save fails, retry after the run's other work, then log it. Never create a duplicate tracker.
