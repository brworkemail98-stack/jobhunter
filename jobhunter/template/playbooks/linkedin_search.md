# Finding jobs on LinkedIn (Claude in Chrome)

All LinkedIn work happens in the candidate's own logged-in Chrome through Claude in Chrome. Be gentle:
spread requests out, never hammer, and stop on any warning (CLAUDE.md rule 5).

## Before anything
1. Load the Chrome tools in ONE ToolSearch call (tabs_context_mcp, tabs_create_mcp, navigate, javascript_tool, get_page_text, find, read_page, computer, file_upload, form_input, tabs_close_mcp).
2. `tabs_context_mcp`, then open a NEW tab. Navigate to `https://www.linkedin.com/feed/` and confirm the candidate is logged in. Logged out or a security check -> rule 5, skip all LinkedIn steps.

## Harvest (list cards only, cheap)
LinkedIn's public list endpoint works from a logged-in tab and returns plain HTML cards. Run this with `javascript_tool` from a linkedin.com tab, once per lane keyword (values from `config/search.yaml`):
```
/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=<urlencoded keyword>&geoId=<filters.linkedin_geo_id>&f_TPR=r86400&sortBy=DD&start=0
```
- `f_TPR`: r86400 = past 24 hours, r604800 = past week. `f_E` (experience level): 1 Internship, 2 Entry, 3 Associate, 4 Mid-Senior, 5 Director, 6 Executive (comma-separated, URL-encoded). `f_AL=true` = Easy Apply only (use only if `filters.easy_apply_only`).
- Parse with regex, not DOMParser (DOMParser returns nothing here): split the HTML on `<li>`, then per card take `jobPosting:(\d+)` (job ID), the text inside `base-search-card__title`, `base-search-card__subtitle` (company) and `job-search-card__location`.
- Drop titles matching `skip_if_title_contains`, locations in `locations.reject` (unless remote), `excluded_companies`, and IDs already tracked.
- Wait 1.5-3 seconds (randomised) between keyword requests. On HTTP 429 or an error page: stop harvesting for this run.
- Keep results in `localStorage` under a dated key so a timed-out script call doesn't lose them. A long loop can outlast the tool's 45-second limit: the script keeps running in the page; wait, then read `localStorage` in a new call.
- Tool output gets blocked when it contains raw URL query strings; print IDs and titles, not full URLs. Output is also truncated around 1,000 characters: page through results in chunks.

**Network search** (when `screening.network_search` is true): open `https://www.linkedin.com/jobs/search/?keywords=<lane keywords joined with OR>&geoId=<geoId>&f_JIYN=true&f_TPR=r604800&sortBy=DD` and read it with `get_page_text` (the newer results layout hides job IDs from the DOM). Cards show "N connections work here". Tag those candidates `network: true`.

## Descriptions
- Preferred: `/jobs-guest/jobs/api/jobPosting/<id>` via `fetch` in the page; the description is inside `show-more-less-html__markup`; criteria (seniority, type) in `description__job-criteria-text`. Space calls 2.5-4 seconds apart. This endpoint starts returning 429 after roughly 15 quick calls: on 429, switch to the fallback for the rest of the run.
- Fallback: navigate to `https://www.linkedin.com/jobs/view/<id>/` and read `document.body.innerText` from "About the job" onward. The top card (before "About the job") shows "Easy Apply" vs "Apply", applicant count, workplace type, and "N connections work here".
- For a non-Easy-Apply job, get the company link from the "Apply on company website" anchor (its `href` wraps the real URL in a `url=` parameter). Don't print it raw (query strings get blocked); replace `/` with ` / ` when printing, or navigate to it directly.

## Connections at a company
`https://www.linkedin.com/company/<slug>/people/?facetNetwork=F` -> read "N associated members" (0 = none) and the names. The job page's "N connections work here" can include 2nd-degree contacts; the people page with `facetNetwork=F` is the reliable 1st-degree check.

## Pace
- At most one LinkedIn page view every few seconds; no more than ~40 page views in a run.
- Close the tabs you opened when the run ends, except application tabs left open for the candidate.
