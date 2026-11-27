# Daily run

Goal: up to `daily_target_submitted` strong applications prepared (left open on their review page for the
candidate to submit), every one fully recorded, statuses updated from the inbox, and research ready for any
company that moved the candidate forward.

## 0. Setup and mode
- Read `config/setup.yaml` for `project_path` and `email_provider`. Skip the run if today isn't in `config/search.yaml` -> `run_days` (log "not a run day").
- **Cloud session linked to the candidate's computer** (scheduled task, or a chat with the device bridge): stage the project into the workspace first. `device_list_dir` (recursive) on `project_path`, then `device_stage_files` for `CLAUDE.md`, `profile/`, `config/`, `playbooks/`, `scripts/`, `tracker/`, `logs/`, `dashboard/` and every `Applications/*/meta.json`. Copy them into a working copy (e.g. `~/JobHunter`) and run the scripts there (`pip install openpyxl python-docx pypdf pyyaml --break-system-packages` if needed). At the end, copy every new or changed file to `/mnt/user-data/outputs/JobHunter/<same relative path>` and write each back with `device_commit_files` (at most 50 files per call). Pass the tracker's staged mtime as `expectedMtimeMs`; on a conflict, re-stage, re-apply your tracker commands, and commit again. Files to upload in a browser form must be committed to the computer and then **staged**; upload from the staged path under `/mnt/user-data/uploads/`.
- **Running locally (Claude Code on the computer):** work in the folder directly.
- Read `CLAUDE.md`, `profile/master_profile.md`, `profile/writing_style.md`, all of `config/`, and `logs/state.json`.
- Mode from `run_status`: SETUP = stop, tell the candidate to finish setup. READY_FOR_REVIEW (default) = prepare everything and leave each application OPEN on its review page. ACTIVE = submit, only in a chat session where the candidate said so. PAUSED / PAUSED_LINKEDIN_WARNING = prepare files only, no browser forms.

## 1. Absorb the candidate's answers
Check `profile/open_questions.md` and the tracker's *Questions* sheet for answers.
- Move each answered fact into `master_profile.md` "Verified facts" (with the date) and into `config/screening_answers.yaml` where relevant.
- `python scripts/tracker.py answer <n> "<answer>"`, and remove it from `open_questions.md`.
- Jobs blocked on that answer become retry candidates in step 4.

## 2. Inbox sync
Follow `playbooks/email_sync.md`, including the receipt check. Do this before applying, so research covers anyone who replied overnight.

## 2b. LinkedIn applied-list sync
Open `https://www.linkedin.com/jobs-tracker/` -> **Applied** (all pages), plus **In Progress -> Clicked apply**. If that page has moved, use LinkedIn's "My jobs" -> Applied. Collect job IDs from `a[href*="/jobs/view/"]`. Add any job the candidate applied to themselves that isn't tracked (`Notes` "applied manually"), so the run never applies twice.

## 3. Next-step research
For every application in Recruiter Screen / Interview / Home Assignment / Final Interview / Offer with `Research Ready` = No: follow `playbooks/next_step_research.md`, then build the round's prep kit per `playbooks/interview_prep.md`. For an Offer, also write `offer_brief.md` (`playbooks/followups.md` section 4).

## 4. Find candidates (cheap: list cards only)
Follow `playbooks/linkedin_search.md` -> Harvest. Drop already-tracked IDs (`tracker.py find --job-id`). Stop at `max_candidates_reviewed_per_run`. Fewer than 15 left: widen to the past week.

## 4b. Learning check (before scoring)
Read `logs/insights.md` (refresh with `python scripts/learn.py review` if older than 7 days). Apply only changes the candidate already approved. New suggestions go in the run summary as proposals; never change `config/` on your own. Run `python scripts/learn.py edits`: turn each edit the candidate made into a rule in `profile/writing_style.md` -> "Learned from you", then re-snapshot that folder.

## 5. Score in two stages (don't spend research on weak matches)
**Stage A, quick screen (no research):**
1. `python scripts/quick_screen.py candidates.json --out screened.json --no-cap` on the list cards; drop the hard fails.
2. For the rest, fetch each posting's description (`playbooks/linkedin_search.md` -> Descriptions), run quick_screen again (with the cap). Save `logs/<date>_screened.json`.
3. Only cards marked **deep** go on.

**Stage B, deep score:**
4. Light company research (2-4 web searches): what they do, size/stage, latest funding or results, layoffs in the last 12 months, culture signals, hybrid policy, salary benchmarks for the role and country.
5. Score the five dimensions in `config/scoring.yaml` (0-10, one-line reason each) and compute the weighted overall.
6. **Connection check:** `https://www.linkedin.com/company/<slug>/people/?facetNetwork=F`; read the "N associated members" count and names. At least one 1st-degree connection -> the job qualifies at `screening.referral_min_score` even without Easy Apply, and ranks ahead of equal-scored jobs.
7. Keep jobs at or above `min_overall_score_to_apply`; jobs without Easy Apply need `screening.external_apply_min_score` (or the referral bar). Rank them; today's batch is the top `daily_target_submitted`.

## 6. Prepare each application (one at a time)
1. Folder `Applications/<YYYY-MM-DD>_<Company>_<Role>/` (letters, numbers, dashes).
2. `job_posting.md`: URL, job ID, title, company, location, work model, seniority, salary if shown, full description, date captured.
3. `scoring.md`: five scores, reasons, overall, research notes with source links.
4. Tailor CV, ATS check, cover letter and form answers per `playbooks/tailoring.md`. A required fact missing -> add the question, record the job as "Blocked - Needs Info", move on.
5. Write the files to the computer, stage the CV and cover-letter PDFs, open the application in a NEW tab and fill it per `playbooks/browser_apply.md` (Easy Apply, or the posting's company-site link for qualifying non-Easy-Apply jobs). Right after writing `cover_letter.txt` and `application_answers.md`, run `python scripts/learn.py snapshot <folder>`.
6. On the review page, run the browser_apply checks. READY_FOR_REVIEW: stop there, leave the tab open, record status "Blocked - Needs Info" with Next Action "Open tab in Chrome: review and submit". ACTIVE (chat approval this session): Submit and confirm the success message. Company sites with a CAPTCHA are always left for the candidate.
7. Save `screening_answers_sent.md` (every question and answer given) and `meta.json` (job id, url, prepared_at, cv file, cover letter file, scores, ats score).
8. Record it: write `app.json` and `python scripts/tracker.py add app.json` with Company, Role, Lane, Location, Work Model, Seniority, Overall Score + five sub-scores, Score Notes, ATS Score, Salary Info, Company Size, Company Stage, Industry, Angle, Job URL, LinkedIn Job ID, CV File, Cover Letter File, Folder, Next Action, Next Action Date.
9. Outreach and referrals: draft per `playbooks/recruiter_outreach.md`. Never send in a scheduled run.
10. Wait 20-60 seconds before the next job. Stop at `daily_target_submitted`.

## 6b. Watchlist
For each `watchlist` company, fetch its careers board (WebFetch; URL patterns in `config/search.yaml`). Keep roles that match the lanes, locations and skip rules and aren't tracked yet. Score them; add those at or above the bar as status "External Lead" with the URL and scores. Max `max_external_leads_per_run`.

## 6c. Follow-ups and outreach queue
Per `playbooks/followups.md` and `playbooks/recruiter_outreach.md`: draft thank-yous for interviews in the last 24 hours, one nudge for applications with a named contact quiet for 7-10 days, outreach for applications submitted since the last run, and check pending connection requests. Drafts only.

## 7. Wrap up
1. "Applied" with no reply for 30 days -> "No Response" (`--source run`).
2. `python scripts/tracker.py runlog run.json` (Reviewed / Qualified / Submitted / Blocked / Email Updates / Warnings / Notes).
3. Update `logs/state.json` (`last_run`), write `logs/<date>_run.md`: what was prepared (with scores), what was blocked and why, status changes from email, research briefs prepared, anything that failed.
4. `python scripts/learn.py review`, `python scripts/tracker.py export`, then commit everything back to the computer.
5. Message the candidate: "N applications ready to submit in Chrome (top: Company, Role, 8.4). X replies: [Company -> Interview]. Y questions need you. Z messages drafted: say 'send outreach' to review them." Put anything needing a reply from them (interview scheduling, deadlines) at the top.
