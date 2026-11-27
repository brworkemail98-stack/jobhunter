# JobHunter plugin

A job-search assistant for Claude. After you install it, say **"set up JobHunter"** and Claude will:

1. interview you about what you're looking for (roles, locations, salary, what to never mention);
2. ask for your CV and a writing sample, and build your profile from them, using only facts you give it;
3. create a JobHunter folder on your computer with your settings, a tracker and a dashboard;
4. check that your email (Gmail or Outlook) and Chrome with LinkedIn are connected;
5. do a test run so you can see and correct a real tailored CV and cover letter;
6. schedule a daily run.

Each day after that, JobHunter finds new LinkedIn jobs that fit, scores them, writes a tailored CV and cover
letter for each, fills the application and leaves it open in Chrome for you to check and submit. It reads
your inbox for replies, keeps the tracker and dashboard up to date, drafts recruiter and referral messages
for your approval, and prepares you when a company wants to talk.

## Skills
| Skill | Say |
|---|---|
| jobhunter-setup | "set up JobHunter", "continue JobHunter setup" |
| jobhunter-run | "run JobHunter", "submit", "send outreach", "pause JobHunter", "change my search to..." |
| jobhunter-interview-prep | "prep me for my interview at X", "mock interview", "debrief my interview" |

## What you need
- Claude desktop app on the computer that will do the job search, linked to your chat.
- Claude in Chrome, with you logged into LinkedIn.
- Gmail or Outlook connected to Claude.
- A paid Claude plan with scheduled tasks for the automatic daily run (without it, say "run JobHunter" whenever you like).
- The computer awake at the scheduled time.

## Safety built in
- Uses only facts you've confirmed; asks instead of guessing.
- Never clicks the final Submit on its own, never sends messages without your yes in chat.
- Never creates accounts, types passwords, accepts terms for you or gets past CAPTCHAs.
- Goes slowly on LinkedIn and stops at any warning. LinkedIn's terms prohibit automated activity, so some risk to the account remains; you decide whether to use it.
- Reads only job-related email.

The plugin contains no personal data. Your data stays in the JobHunter folder on your computer.

Parts are adapted from Open to Work by rwtibbs (MIT); see THIRD_PARTY_NOTICES.md.
