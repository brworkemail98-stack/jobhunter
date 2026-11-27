# JobHunter: your job-search assistant

JobHunter finds jobs on LinkedIn that fit you, scores them, writes a tailored CV and cover letter for each
one, fills in the application in your Chrome and leaves it open for you to check and submit. It also
reads your inbox to keep track of replies, prepares you for interviews, and drafts recruiter and referral
messages for you to approve.

## Your daily routine (a few minutes)
1. Open the Chrome tabs JobHunter left for you. Check each application and click **Submit** (or tell Claude "submit").
2. Open **`dashboard/dashboard.html`** (bookmark it): replies, interviews, and questions waiting for you.
3. Answer any questions in `profile/open_questions.md` (or just tell Claude in chat).

## What you can say to Claude
- "run JobHunter" - run now instead of waiting for the schedule
- "submit" - Claude re-checks the open applications and submits them
- "send outreach" - review and send the drafted recruiter/referral messages
- "prep me for my interview at X" - research brief, likely questions, mock interview
- "pause JobHunter" / "resume JobHunter"
- "change my search to ..." / "add X to my excluded companies" / "raise the daily target to 5"

## Where things are
| | |
|---|---|
| Dashboard | `dashboard/dashboard.html` |
| Tracker | `tracker/JobHunter_Tracker.xlsx` (close it before the scheduled run so Claude can write to it) |
| What was sent to each company | `Applications/<date>_<Company>_<Role>/` |
| Facts Claude may use about you | `profile/master_profile.md` |
| Your writing voice | `profile/writing_style.md` |
| Search, scoring, screening answers | `config/` |
| Run reports | `logs/` |

## For the scheduled run to work
- Your computer is **on and awake** at the run time (set sleep to "never" when plugged in; the screen can still turn off).
- The **Claude desktop app** is open and signed in, with this folder connected.
- **Chrome** is open with **Claude in Chrome**, and you're **logged into LinkedIn**.
- Your email (Gmail or Outlook) is connected to Claude.
- The tracker Excel file is closed.

## Pause / resume
Tell Claude, or set `"run_status"` in `logs/state.json` to `"PAUSED"` (prepare files only) or back to `"READY_FOR_REVIEW"`.
If LinkedIn ever shows a security check, JobHunter pauses itself (`PAUSED_LINKEDIN_WARNING`). Log in to LinkedIn yourself, check everything is fine, then tell Claude to resume.

## Honest limits
- LinkedIn's terms prohibit automated activity, and automated applying can get an account restricted. JobHunter goes slowly, caps itself, stops at any warning and leaves the final Submit to you, but it can't remove that risk.
- It only uses facts you gave it. If an application needs something it doesn't know, it asks instead of guessing.
- It never creates accounts, enters passwords, accepts terms for you or gets past CAPTCHAs. Those stay with you.
