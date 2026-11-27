---
name: jobhunter-run
description: Runs JobHunter, the job-search assistant, on demand or from its scheduled task - searches LinkedIn, scores jobs, tailors CVs and cover letters, prepares applications, syncs the inbox, and handles follow-ups. Use when the user says "run JobHunter", "find me jobs", "run the job hunter", "check my applications", "submit" (open JobHunter applications), "send outreach", "pause/resume JobHunter", or asks to change their JobHunter search settings.
---

# JobHunter run

JobHunter lives in a folder on the user's computer created by the jobhunter-setup skill. Everything about the user (facts, preferences, settings, tracker) is in that folder. This skill only orchestrates; the detailed steps are in the folder's `CLAUDE.md` and `playbooks/`.

## Find the folder
1. If a scheduled-task prompt names the folder, use it.
2. Otherwise look for it: in a cloud session linked to the computer, `get_device_info` -> connected folders, then `device_list_dir` for a `JobHunter` folder containing `CLAUDE.md` and `config/setup.yaml`. Running locally: check the current directory and common locations (Documents/JobHunter).
3. Not found, or `logs/state.json` -> `run_status` is SETUP: tell the user setup isn't finished and offer to start or continue it (jobhunter-setup skill).

## Load
Stage the folder per `playbooks/daily_run.md` section 0 (cloud) or work in place (local). Read `CLAUDE.md` first and treat its hard rules as binding for this whole session.

## What the user asked for
| Request | Do |
|---|---|
| "run JobHunter" / "find me jobs" / scheduled run | `playbooks/daily_run.md`, all steps |
| "check my applications" / "any replies?" | `playbooks/email_sync.md`, then summarise the tracker |
| "submit" | For each application left open in Chrome: re-verify on its review page (files, email, answers, per `browser_apply.md`), list them with company, role, score, and get a clear yes in chat, then submit one at a time and confirm the success message. Update the tracker to Applied, then run the receipt check. Never submit anything they didn't approve. Fields that are the user's call (consent boxes, marketing questions) stay with them. |
| "I submitted X" | Confirm it on the job page or via the receipt email, then mark Applied with the date. |
| "send outreach" | `playbooks/recruiter_outreach.md` section 4: list every drafted message, get approval, send. |
| interview prep | jobhunter-interview-prep skill |
| "pause" / "resume" | set `run_status` to PAUSED / READY_FOR_REVIEW in `logs/state.json`; say what that means |
| change settings ("add X to excluded", "raise daily target", "lower the bar for company sites to 7") | edit the matching value in `config/` with a dated comment, read back the change in plain words, and say what it affects; if the change makes jobs from today's search qualify, offer to prepare them now |
| a new fact or correction about themselves | add it to `profile/master_profile.md` (Verified facts, dated) or `config/screening_answers.yaml`; a wording preference goes to Wording rules or `writing_style.md` |

## Every session
- Before writing the tracker, re-stage it and work from the computer's copy (another run may have changed it); commit with `expectedMtimeMs`.
- Use `python scripts/tracker.py` for every tracker change and finish with `python scripts/tracker.py export` so the dashboard is current.
- End with a short plain-language report: what was done, what's waiting for the user (tabs to submit, questions, drafts to approve), and anything that failed (Chrome not connected, computer asleep, LinkedIn warning).
- Close the Chrome tabs you opened, except application tabs left for the user.
