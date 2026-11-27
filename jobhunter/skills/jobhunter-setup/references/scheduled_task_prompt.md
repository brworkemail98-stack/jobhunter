# Scheduled task prompt

Create the scheduled task with this prompt. Replace `<FOLDER>` with the absolute path of the user's JobHunter
folder on their computer. Name: "JobHunter daily run". `requires_local_device: true`; `folders: [<parent of FOLDER or FOLDER>]`.
Cron in the user's timezone, e.g. `CRON_TZ=Europe/London 37 4 * * 1-5` (pick a minute that isn't :00 or :30).

```
Run the JobHunter daily job-application run.

The project lives on this computer at:
<FOLDER>

1. Use the remote-devices tools (get_device_info, device_list_dir, device_stage_files) to stage CLAUDE.md, README.md and everything in profile/, config/, playbooks/, scripts/, tracker/, logs/ and dashboard/ (plus Applications/*/meta.json) into a working copy in your workspace.
2. Read CLAUDE.md first, then follow playbooks/daily_run.md step by step: inbox status sync (the connector named in config/setup.yaml), LinkedIn applied-list sync, learning check, next-step research, LinkedIn search with the two-stage screen, CV and cover-letter tailoring, then filling applications in the user's logged-in Chrome (Claude in Chrome), up to daily_target_submitted in config/search.yaml.
3. This scheduled run never clicks the final Submit. For each application: upload the tailored files, fill only answers on file, stop on the review page, verify the filenames, and leave it OPEN in its own Chrome tab (never save a LinkedIn draft). Record it in the tracker as "Blocked - Needs Info" with Next Action "Open tab in Chrome: review and submit".
4. Hard rules from CLAUDE.md always win: never invent facts (only master_profile.md Verified facts and config/screening_answers.yaml); unknown required answers -> leave blank, log a question, say so; stop and set PAUSED_LINKEDIN_WARNING on any CAPTCHA, security check or unusual-activity warning and never bypass it; if logs/state.json run_status is SETUP, PAUSED or PAUSED_LINKEDIN_WARNING, don't open application forms; never create accounts, type passwords or accept terms; never send messages or email (drafts only).
5. Write every new or changed file back to the same relative path in the JobHunter folder with device_commit_files (copy to /mnt/user-data/outputs/JobHunter/... first; use expectedMtimeMs for the tracker).
6. Finish with a short message: applications open in Chrome and ready to submit (company, role, score), replies from companies, anything needing action, questions blocking applications, research briefs prepared. Point to dashboard/dashboard.html and say they can reply "submit" to have Claude re-check and submit.

If Chrome, LinkedIn, email or the computer can't be reached, do whatever still can be done, log what failed in logs/<date>_run.md and the tracker run log, and say so in the message.
```
