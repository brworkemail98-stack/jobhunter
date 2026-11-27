---
name: jobhunter-setup
description: Sets up JobHunter, the automated job-search assistant, for a new user through a guided interview. Use when the user says "set up JobHunter", "start JobHunter", "install the job hunter", "help me set up my job search bot", or opens JobHunter for the first time; also when they want to redo or change their JobHunter profile from scratch.
---

# JobHunter setup

Turn a fresh install into a working job-search assistant for THIS user: interview them, collect their files, build their profile and settings, check their connections, do a test run, and schedule the daily run. Nothing about any previous user exists in this plugin; everything comes from the person in front of you.

The plugin's template folder is at `${CLAUDE_PLUGIN_ROOT}/template` (if that variable isn't expanded, it is the `template` folder two levels above this skill's base directory). It holds the scripts, playbooks, dashboard and blank config the user's JobHunter folder is built from.

## How to run the conversation
- Plain language. The user may not be technical: never show file paths, YAML or JSON unless they ask. Say "your profile", "your settings", "your tracker".
- One topic at a time. Use AskUserQuestion for choices (it always offers a free-text box); ask open questions in plain text. Up to 4 questions per AskUserQuestion call.
- Explain at the start what will happen and that it takes about 20-30 minutes; they can stop and continue later (progress is saved in their folder).
- Record ONLY what they tell you or what is in files they give you. Never fill gaps with guesses; unknown = leave it null and add it to their open questions.
- Keep a task list with the phases below so they can see progress.

## Phase 1: Prerequisites and the folder
1. Explain what JobHunter needs and check each (see `references/prerequisites.md`): Claude desktop app linked to their computer, a folder for JobHunter, Claude in Chrome, LinkedIn logged in, Gmail or Outlook connected.
2. Choose the folder. Ask where they want JobHunter to live (suggest Documents/JobHunter). In a cloud session linked to their computer, use the remote-devices tools: `get_device_info` for connected folders; `device_request_folder_access` if their chosen parent folder isn't connected. Running locally: create it directly.
3. Copy the whole template into that folder (keep the structure). Cloud session: copy the template to `/mnt/user-data/outputs/JobHunter/...` and write each file to `<folder>/<relative path>` with `device_commit_files` (≤ 50 per call). Never overwrite an existing JobHunter folder without asking; if one exists with `config/setup.yaml` -> `setup_completed`, offer to update their settings instead.
4. Record `project_path` and today's date in `config/setup.yaml`. Keep a working copy of the folder in the workspace for the rest of setup and commit changed files back after each phase.

## Phase 2: The interview
Follow `references/interview.md` section by section. Write answers into the right files as you go (the reference says where). At the end of each section, read back a short plain-language summary and fix anything they correct.

## Phase 3: Their CV and documents
1. Ask them to attach their current CV (Word preferred; PDF fine) and, optionally, 1-3 things they've written themselves (a cover letter, a LinkedIn About, a long email) for their writing voice, and their LinkedIn profile URL.
2. Read the CV fully. Draft `profile/master_profile.md` -> Verified facts from it: roles, dates, employers, bullets, education, skills, exactly as written. Do not improve, inflate or add.
3. Show them the extracted facts grouped by role and ask: anything wrong, missing, or that must never be mentioned? Add their corrections and any extra facts they volunteer (dated "confirmed <date>"). Anything uncertain goes under "Needs confirmation".
4. Base CV: `scripts/tailor_cv.py` needs `profile/base_cv/base_cv.docx` with a `SUMMARY` heading followed by one summary paragraph, section headings matching `cv_section_headers` in `config/search.yaml`, and skills as `Label: values` lines. If their Word CV already fits, copy it in under that name (update `cv_section_headers` to their actual headings). Otherwise rebuild it as a clean, ATS-friendly one- or two-page docx with the same content (load the docx skill for this), show them the PDF, and get a yes before using it. Never change facts while rebuilding.
5. From their writing samples, fill `profile/writing_style.md` -> "Your voice" (tone, sentence length, formality, sign-off). Add words they say they never use to "Words to avoid". No samples: leave the default standard and say so.

## Phase 4: Build the settings
Fill `config/search.yaml`, `config/scoring.yaml` and `config/screening_answers.yaml` from the interview (mapping in `references/interview.md`). Then:
- Look up the LinkedIn geoId for their search area: in their logged-in Chrome open `https://www.linkedin.com/jobs/search/?location=<area>` and read `geoId` from the resulting URL, or use the location typeahead. Record it.
- Fill `skills_keywords` (lowercase) from their verified skills, and each lane's `years_key` with a matching entry under `years_experience`.
- Initialise the tracker: `python scripts/tracker.py init`, then `python scripts/tracker.py export`.
- Run the script self-test: `python scripts/quick_screen.py` on two made-up job cards (one clearly matching a lane, one clearly not) and `python scripts/tailor_cv.py` on a spec that only replaces the summary, written to a scratch folder you delete afterwards. Fix any config error it reveals.
- Commit everything to their folder. Show them the dashboard (`dashboard/dashboard.html`): empty but working.

## Phase 5: Check connections
- **Email:** run one search with their Gmail/Outlook connector (e.g. emails from LinkedIn in the last 30 days). No connector -> use SearchMcpRegistry for their provider and SuggestConnectors; wait for them to connect. Record `email_provider`. Offer to import past applications found in their inbox into the tracker (job-related mail only).
- **Chrome + LinkedIn:** load the Claude in Chrome tools, open a new tab on `https://www.linkedin.com/feed/`, confirm it's their account (their name on the page). Logged out -> ask them to log in themselves; never type credentials.
- **Past LinkedIn applications:** offer to read LinkedIn's applied-jobs list and add them to the tracker so JobHunter never applies twice.

## Phase 6: Test run (nothing is submitted)
Run the daily run once with `daily_target_submitted` temporarily 1 and `run_status` READY_FOR_REVIEW (follow the jobhunter-run skill). Walk them through the result: the job found and its score, the tailored CV and cover letter, and the application left open in Chrome. Ask for honest feedback on the CV and letter; turn every correction into a rule in `writing_style.md` -> Learned from you or into a Wording rule. Ask whether they want to submit that application themselves.

## Phase 7: Schedule and hand over
1. Ask which days and what time the daily run should happen (default: weekdays, early morning while the computer is idle; keep any days they want off).
2. Create the scheduled task with the session's scheduling tool (check with ToolSearch; never the local cron tools). Use the prompt in `references/scheduled_task_prompt.md` with their folder path filled in, `requires_local_device: true`, their folder in `folders`, and a cron in their timezone. Call it a "scheduled task" when talking to them. Tell them which approval setting it got.
3. Set `run_status` to READY_FOR_REVIEW, record `run_time_local`, `timezone`, `setup_completed` in `config/setup.yaml`, commit.
4. Hand over in plain language: what happens each day, how to submit, what to say to Claude (the list in the folder's README), the computer-awake requirement, and the LinkedIn risk note. Keep it short.

## Rules that apply throughout
- Never invent facts. Never guess salary, years, visa status or any screening answer.
- Never create accounts, type passwords, accept terms or consents for the user, or get past a CAPTCHA.
- Ask before sending any message or submitting any application.
- Only read job-related email.
- If the user stops midway, save progress (files written so far) and tell them they can say "continue JobHunter setup" later; on resume, read their folder to see which phases are done.
