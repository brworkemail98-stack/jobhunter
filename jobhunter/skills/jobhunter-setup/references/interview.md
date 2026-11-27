# Setup interview

Ask section by section. Use AskUserQuestion where there are natural options (offer sensible choices; the
user can always type their own), plain-text questions otherwise. After each section, summarise in plain
language and write the answers to the files named. Anything they skip stays null and goes to
`profile/open_questions.md`.

## A. About you -> `config/screening_answers.yaml` -> contact
- Full name as it should appear on applications.
- Email for applications (should be the inbox that will be connected).
- Phone with country code.
- City and country they live in.
- LinkedIn URL; personal website/portfolio (optional).

## B. What you're looking for -> `config/search.yaml` -> lanes, filters; `master_profile.md` -> Job-search preferences
- Which kinds of role? Collect 1-5 "lanes" (e.g. "Product Manager", "Data Analyst", "Project Manager"). For each lane, agree the job titles to search for (`keywords`) and title words that count as a match (`title_words`).
- Seniority: which LinkedIn levels (Entry, Associate, Mid-Senior, Director). Titles to always skip (e.g. Intern, VP, Head of).
- Industries or kinds of company they're drawn to, and any to avoid.
- What they want from the next job and what they're moving away from (culture, pace, learning, stability). This drives the culture score.
- Companies they'd love to work at -> `watchlist`.
- Companies never to apply to (current employer, its competitors, others) -> `excluded_companies`.

## C. Where -> `config/search.yaml` -> filters.country, locations; `screening_answers.yaml`
- Country to search in, home city.
- Towns/areas: best (home), fine, far-but-OK-if-hybrid, never -> `locations.top/good/far/reject`. Also how postings name just the country/region -> `country_level_names` (lowercase).
- Remote / hybrid / on-site preferences; maximum office days a week -> `onsite_days_ok`.
- Willing to relocate? Driver's licence / car (only if jobs ask).
- Work authorisation per country, and whether they'd need sponsorship -> `work_authorization`, `requires_sponsorship`.

## D. Money and timing -> `screening_answers.yaml`
- Currency and period (monthly/yearly).
- Target salary and the floor they'd never go below.
- How to answer "expected salary" questions: always give the target / research the market for each role (never below the floor) / ask me each time -> `expected_salary_rule`.
- Notice period at their current job.

## E. Experience numbers -> `screening_answers.yaml` -> years_experience, languages, education
- Total years of professional experience, and years per lane (create one `years_experience` key per lane and set that lane's `years_key` to it). Ask how they count it (e.g. whether a side business counts) and write down their rule as a comment.
- Years with tools forms commonly ask about (Excel, SQL, Python, or the main tools of their lanes). Unknown stays null.
- Languages and levels (Native / Fluent / Professional / Conversational). Use their word; don't upgrade it.
- Degree, school, graduation year. GPA only if they want it used when a form demands it.
- Military or national service, if relevant in their country: what may be said about it.

## F. Wording rules -> `master_profile.md` -> Wording rules; `screening_answers.yaml` -> never_mention
Ask directly: "Is there anything I must never mention, or must always describe a certain way?" Prompt with kinds of things people usually have: client names from their current job; confidential projects; a project that needs a disclaimer; how much detail about a past role or service; a title they don't want inflated. Write each as a hard rule in their words.
Also ask: "How should I handle experience you don't have when a form asks about it?" (default: answer honestly and bridge to real adjacent experience).

## G. Your stories (optional now, needed for interviews) -> `master_profile.md` -> Story bank, Personal hooks, Elevator pitch, Honest gaps
- Elevator pitch: 1-2 sentences on who they are professionally (one per lane if they differ). Offer to draft from the CV for them to edit.
- 3-6 real stories (built something, a failure, a conflict, leading under pressure, going off the standard process). One line each is enough to start.
- Real personal connections to companies or industries they'd apply to.
- Things roles often ask for that they don't have (honest gaps) and their real adjacent strength.
If they'd rather skip, note it; interview prep will ask later.

## H. How JobHunter should work -> `config/search.yaml`, `config/scoring.yaml`, `config/setup.yaml`, `master_profile.md` -> Wording rules
- Applications per day (suggest starting at 3).
- Apply on company websites too, or LinkedIn Easy Apply only? (`filters.easy_apply_only`; if company sites are on, the bar is `external_apply_min_score`, default 8.0).
- What matters most when choosing jobs: let them rank company quality, role fit, culture, location, salary; set `weights` to match (sum 1.0).
- Recruiter outreach: draft a note to the recruiter for every application, only for top matches, or never?
- Referrals: may Claude message their 1st-degree connections at a company to ask for a referral after they approve? Do they want their own message template (record it verbatim in Wording rules)?
- People they know at target companies -> `profile/referral_contacts.md`.
- Email provider (Gmail or Outlook) -> `config/setup.yaml` -> email_provider.
