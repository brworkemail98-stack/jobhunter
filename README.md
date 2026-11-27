# JobHunter

A job-search assistant that runs inside Claude. It interviews you, builds your profile from your CV, then
every day finds LinkedIn jobs that fit, scores them, writes a tailored CV and cover letter for each one, fills
in the application in your Chrome and leaves it open for **you** to check and submit. It also reads your inbox
to track replies, keeps a tracker and dashboard, drafts recruiter and referral messages for your approval,
and prepares you for interviews.

## Install

**Easiest (Claude desktop app):** download [`jobhunter.plugin`](jobhunter.plugin) (click it, then the
download button), open it with Claude, and accept the plugin.

**Claude Code:**
```
/plugin marketplace add brworkemail98-stack/jobhunter
/plugin install jobhunter@jobhunter
```

Then say **"set up JobHunter"**. Setup takes about 20-30 minutes: an interview about what you're looking for,
your CV and a writing sample, connection checks, a test run, and scheduling the daily run.

## What you need
- The Claude desktop app on the computer that will do the job search.
- The Claude in Chrome extension, with you logged into LinkedIn.
- Gmail or Outlook connected to Claude.
- A paid Claude plan with scheduled tasks for the automatic daily run (without it, just say "run JobHunter").
- The computer awake at the scheduled time.

## Using it
| Say | What happens |
|---|---|
| "run JobHunter" | find, score and prepare applications now |
| "submit" | re-check the open applications and submit the ones you approve |
| "send outreach" | review and send drafted recruiter/referral messages |
| "prep me for my interview at X" | research brief, likely questions, mock interview |
| "pause JobHunter" / "resume JobHunter" | stop or restart form-filling |

Your data (profile, CVs, tracker, applications) lives only in the JobHunter folder on your own computer.
This repository contains no personal data.

## Safety
- Uses only facts you've confirmed; asks instead of guessing.
- Never clicks the final Submit on its own and never sends a message without your yes.
- Never creates accounts, types passwords, accepts terms for you or gets past CAPTCHAs.
- Goes slowly on LinkedIn and pauses itself at any warning. LinkedIn's terms prohibit automated activity, so
  some risk to your account remains; you decide whether to use it.
- Reads only job-related email.

## Licence
MIT. Parts are adapted from [Open to Work](https://github.com/rwtibbs/Open-to-work) by rwtibbs (MIT); see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
