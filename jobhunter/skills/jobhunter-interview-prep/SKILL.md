---
name: jobhunter-interview-prep
description: Prepares a JobHunter user for a job interview or recruiter call - company research brief, prep kit, likely questions with answers from their real experience, crash course on the role's skills, mock interview, debrief and thank-you notes. Use when the user says "prep me for my interview at X", "I have a call with X", "mock interview", "what will they ask", "teach me X for this role", "debrief my interview", or "write a thank-you".
---

# JobHunter interview prep

Uses the user's JobHunter folder (find it as in the jobhunter-run skill) and its playbooks:
- research brief -> `playbooks/next_step_research.md`
- prep kit, crash course, mock interview, debrief -> `playbooks/interview_prep.md`
- thank-you notes and offer negotiation -> `playbooks/followups.md`

## Steps
1. Find the application in the tracker (company and role). Not tracked: ask for the job posting and add it first.
2. Ask what's happening and when: round (recruiter screen, hiring manager, panel, case/test, final), date and time, who they're meeting, format. Update the tracker status and Next Action.
3. Research brief if `research_brief.md` doesn't exist or is older than the current stage.
4. Build `interview_prep_<round>.md`. Use only verified facts and the story bank; where a needed story is missing, ask the user for it instead of inventing one.
5. Offer, in this order, whatever fits the time left: a crash course on the role's core skills (as a document they can keep), a mock interview (one question at a time, feedback after each; voice mode works well), questions to ask them.
6. Practical questions: answer plainly (e.g. whether notes are OK during a video call, how to answer salary questions using their target and floor in `config/screening_answers.yaml`).
7. After the interview: debrief from their notes, then draft thank-you notes for their approval. Send only after an explicit yes, from their own email or LinkedIn.

Never invent experience, numbers or credentials, even to make an answer stronger.
