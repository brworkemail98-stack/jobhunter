# Inbox status sync (Gmail or Outlook)

Use the connector named in `config/setup.yaml` -> `email_provider` (Gmail connector, or Microsoft 365 / Outlook connector). **Read-only except for labelling.** Never reply, send or delete in a scheduled run.

1. Search mail since the last run (`logs/state.json` -> `last_run`; first run: 30 days). Several searches:
   - LinkedIn: "application was viewed", "your application was sent", "update on your application", "Your application to";
   - each company in the tracker with an open status (company name and domain);
   - phrases: "interview", "next steps", "schedule a call", "home assignment", "assessment", "unfortunately", "not moving forward", "other candidates", "offer";
   - ATS senders: greenhouse-mail.io, ashbyhq.com, lever.co, workablemail.com, smartrecruiters, myworkday, icims, bamboohr, comeet-notifications.com, Spark Hire, plus any new ones you see.
   - Also check the junk/spam folder for the same searches.
   - Applications the candidate made outside JobHunter show up only here. A confirmation or rejection that matches no row -> add it (`tracker.py add`, Notes "found in inbox").
   - Ignore everything that isn't about a job application. Never open, quote or log personal, financial or government mail.
2. Match each email to a tracker row (company + role; LinkedIn job ID where present). If unsure, list it under "Unmatched emails" in the run log. Don't guess. Note LinkedIn sometimes renames a posting: match by the job ID in the email's links before creating a new row.
3. Map to a status (only ever move forward, except to Rejected/Withdrawn):
   | Email signal | New status |
   |---|---|
   | "application was viewed" | Viewed |
   | a human or ATS says they are reviewing | In Review |
   | recruiter asks for a call / phone screen | Recruiter Screen |
   | interview scheduled with team or manager | Interview |
   | home assignment / case study / test | Home Assignment |
   | final round / meet the exec | Final Interview |
   | offer | Offer |
   | rejection | Rejected |
4. Apply it: `python scripts/tracker.py status <ID> "<Status>" --source email --evidence "<date> <sender>: <one-line summary>" --next-action "<what the candidate should do>" --next-date <YYYY-MM-DD>`. Set `Recruiter` with `update` when a person's name appears.
5. A date/time for a call or interview goes in Next Action / Next Action Date and at the top of the run summary. Don't create calendar events unless the candidate asked.
6. Label matched emails with `config/setup.yaml` -> `email_label` (Gmail label or Outlook category; create it once if missing).

## Receipt check: confirm every application arrived
For each Applied row whose `Receipt` is empty:
1. Search from the Date Applied onward: LinkedIn Easy Apply sends "your application was sent to <Company>" (jobs-noreply@linkedin.com); company sites send an ATS acknowledgement ("we received your application", "thank you for applying").
2. Found -> `tracker.py update <ID> "Receipt=<date> <sender>" "Last Email=<date time> <sender>: '<subject>' (receipt confirmed)"`.
3. Not found 24 hours after Date Applied -> Next Action "No receipt email: check the application was really sent", at the TOP of the run summary. Never resubmit on your own.
4. When the candidate says they submitted something, run this check right away and fill Date Applied.

## Dashboard columns
- `Receipt` = "<date> <sender>"; a referral with no ATS email: "Referral via <name> (no ATS receipt)"; a reply without a receipt: "(implied by reply)".
- `Company Reply` = one short line ("In review <date>", "Rejected <date>", "Interview invite <date>"), overwritten with the latest.
- Status must match the latest reply.
