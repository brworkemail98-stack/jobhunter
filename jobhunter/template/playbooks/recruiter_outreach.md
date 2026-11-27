# Recruiter outreach and referrals

Every application can get one friendly, personal note to the recruiter, and a referral request to a connection at the company. Claude drafts; the candidate approves; Claude sends in a chat session. **Scheduled runs only draft and queue.**

Defaults below; the candidate can change any of them during setup or later (record their choices in `master_profile.md` -> Wording rules).

## 1. Find the person (after the application is prepared)
In order, stop at the first hit:
0. The inbox: mail from the company's domain or ATS about this job; a named sender is the recruiter and their address counts as known.
1. The LinkedIn job page -> "Meet the hiring team" / "People you can reach out to".
2. The posting text: a named recruiter or contact email.
3. The company careers / contact page: a published recruiting email.
4. LinkedIn people search at the company: "Talent Acquisition", "Recruiter", "HR", current employees, same country. Prefer one whose headline matches the job's area. Pick ONE.

Rules: public professional info only. Never invent or assume a name, title or email. **Never guess an email pattern** (firstname@company.com). Two equally likely people -> pick neither, note both for the candidate.

Record: `tracker.py update <ID> Recruiter="Name, Title" "Recruiter LinkedIn=<url>" "Recruiter Email=<email>"`, and where the email was published in Notes.

## 2. Pick the channel
| Found | Channel | Outreach Channel |
|---|---|---|
| Published email | Email with CV + cover letter attached (email wins: no LinkedIn message to that person) | `Email` |
| No email, 1st-degree connection | LinkedIn DM with CV + cover letter | `LinkedIn DM` |
| No email, not connected | Connection request, then DM after they accept | `LinkedIn connect` |
| Nobody | none | `Outreach Status=Contact not found` |

## 3. Write the message
The candidate's voice (`profile/writing_style.md`), friendly and short, only verified facts, following the Wording rules.

**Email** (subject `<Role> application – <Full Name>`), 4 short paragraphs max: hello and that they applied today; two or three genuine overlaps with the posting (plus the honest gap in one clause if there's a big one); "I've attached the CV and cover letter I sent with the application", happy to talk; thanks and signature (name, phone, email, LinkedIn from `screening_answers.yaml`).

**Connection note** (≤ 280 characters): Hi <first name>, I just applied for the <Role> role at <Company>. <one-line overlap>. Would be glad to connect. Free LinkedIn accounts get only a few notes a month: by default send notes only for jobs scoring 9.0+, plain requests otherwise.

**DM after accepting / already connected:** the email text, starting with thanks for connecting; CV and cover letter attached.

Save as `outreach_draft.md` (person, source, channel, address and where published, attachments, message), then `tracker.py update <ID> "Outreach Draft=Yes" "Outreach Channel=<value>" "Outreach Status=Drafted"`.

## 4. Approval and sending (chat session only)
1. List every Drafted message in chat: company, person, channel, full text. The candidate approves all, some, or edits. Edits: use their exact wording.
2. **Email:** create the message from the candidate's account. The Gmail/Outlook connectors may not attach files: if so, create a draft with the text and ask the candidate to attach the two PDFs and send; otherwise send and confirm it's in Sent.
3. **LinkedIn connect:** profile -> Connect -> (Add a note) -> Send. If LinkedIn refuses the note, ask before sending without one.
4. **LinkedIn DM:** open the message box, attach the PDFs (file input as in `browser_apply.md`; the messaging overlay may keep its input in a shadow root), verify filenames, paste the text, Send, then re-open the thread to confirm it went.
5. After each send: `tracker.py update <ID> "Outreach Status=Sent" "Outreach Date=<YYYY-MM-DD>"` (connect: `Connection pending`).
6. Pace: one at a time, a few seconds apart, **max 10 LinkedIn invites/DMs a day**. Stop on any LinkedIn warning.

## 5. Follow-through (daily run)
- `Connection pending`: accepted -> draft the DM (`Drafted (DM)`); not accepted after 14 days -> `No response`.
- Replies: the inbox sync catches email; check LinkedIn messaging for that person. Reply -> `Outreach Status=Replied`, handle like a recruiter email.
- No reply after 7-10 days: one nudge allowed (`followups.md`), same approval.
- Bounced email -> `Bounced`, fall back to LinkedIn.

## 6. Referrals from connections
**Check connections before applying.**
1. `profile/referral_contacts.md` (people the candidate named) and `https://www.linkedin.com/company/<slug>/people/?facetNetwork=F` (1st-degree). Record `Referral Status=No connections` when there are none.
2. **Close friend at the company** (marked in referral_contacts.md): ask the candidate whether to go through the friend instead of applying directly.
3. **Any other 1st-degree connection:** after the application, draft the referral request. Prefer people in the same department, max 2 per job.
4. **Message:** use the candidate's own template if they gave one at setup (exact wording, recorded in Wording rules); otherwise draft one and get approval. Default draft:
   > Hi [name], hope all's well! I've just applied for the [Role] role at [Company] ([link]). If you're comfortable with it, would you mind passing my CV on to the recruiter or hiring manager? CV and cover letter attached. Totally fine if not, and thanks either way.
   Send as a LinkedIn DM with that job's CV and cover-letter PDFs.
5. Tracker: `Referral Contact=<names>`, `Referral Status` = No connections / Queued / Sent / Referred / Declined.
