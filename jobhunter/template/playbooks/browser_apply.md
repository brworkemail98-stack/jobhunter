# Filling an application in Chrome (Claude in Chrome)

## Rules
1. **One tab per application.** Never reuse a tab: navigating away wipes a filled form.
2. **Contact fields from `config/screening_answers.yaml` -> contact.** Use exactly that email, phone and city.
3. **Fields that are the candidate's call:** consent/terms/acknowledgement checkboxes, "have you read/attended" marketing questions, relocation, demographic/EEO questions. Answer only if `screening_answers.yaml` holds an explicit answer; never tick consent or terms boxes for them. In a scheduled run, leave these blank and list them in the summary ("left for you: consent box").
4. **Pre-filled answers:** LinkedIn pre-fills answers from earlier applications. Check each against `screening_answers.yaml` and correct it (e.g. a language level that's higher than the profile states).
5. **Pull the form's own questions.** Copy open-ended questions into `application_answers.md` and answer them per `playbooks/tailoring.md` before continuing.
6. **Verify before Submit:** resume slot shows this job's tailored PDF filename, cover-letter slot shows this job's cover letter, email correct, every answer matches `screening_answers_sent.md`.
7. **Submit** only if `logs/state.json` run_status is ACTIVE (the candidate approved in chat this session). Otherwise stop on the review page and leave the tab open.

## LinkedIn Easy Apply: uploading files
The Easy Apply modal is invisible to `javascript_tool` queries but visible to `find` / `read_page`. Screenshots of that tab can time out; prefer `find`/`read_page`.
LinkedIn creates its file `<input>` only when "Upload resume" / "Upload cover letter" is clicked, which normally opens a native file dialog. What works:
1. Make the file readable by the upload tool: commit the PDF to the computer and **stage** it (`device_stage_files`); use the staged `/mnt/user-data/uploads/...` path. (Running locally: use the file's real path.)
2. Before clicking Upload, run in the page:
   ```js
   if(!window.__jhClick){window.__jhClick=HTMLInputElement.prototype.click;
   HTMLInputElement.prototype.click=function(){if(this.type==="file"){this.setAttribute("aria-label","JH resume input");
   if(!this.isConnected){this.style.display="none";document.body.appendChild(this);}window.__jhInput=this;return;}
   return window.__jhClick.call(this);};}
   ```
3. Click the "Upload resume" button (via its `find` ref). Then `find` "JH resume input" to get the input's ref and call `file_upload` with that ref, origin `https://www.linkedin.com`, and the path.
4. Wait ~3 seconds for "Resume uploaded successfully". Confirm the selected radio is the new file: `[...document.querySelectorAll('input[type=radio]')].filter(r=>r.checked).map(r=>r.getAttribute('aria-label'))` should return this job's filename.

**LinkedIn pre-selects the most recently uploaded CV** (often another company's). Never accept the default.
**LinkedIn drafts drop uploaded files.** Never save an Easy Apply as a draft; leave it open on the review page.
After the candidate submits, the job page shows "Application submitted"; check that before marking a row Applied.

## Company sites (Greenhouse, Lever, Ashby, Comeet, Workday, ...)
- Follow the posting's apply link. Accept only the minimum cookies (decline non-essential).
- Many careers pages embed the ATS form in a cross-origin iframe that the tools can't reach. Read the iframe `src` with JS and navigate the tab to it directly (set `location.href` to it in the page rather than printing the URL; query strings get blocked in output). Examples: Greenhouse `https://job-boards.greenhouse.io/embed/job_app?for=<board>&token=<job id>`; Comeet `https://www.comeet.co/jobs/<company uid>/<position uid>/apply?...`.
- Find `input[type=file]` elements directly (label them with an `aria-label` via JS if `find` can't name them), then `file_upload` the CV and cover letter into the right slots.
- Type into text fields with click + type (React forms ignore values set by script). Phone fields with a country picker: choose the country from the list, then type the number.
- Verify values with a JS read-back of every input before leaving it for the candidate.
- Never create an account or password. If the site requires one, stop: Next Action "Apply on company site, account needed".
- A visible CAPTCHA, or a reCAPTCHA challenge on Submit, is always the candidate's.

## Never
- Use Google Drive / Dropbox import buttons.
- Try to get past a CAPTCHA, a security check or a browser/antivirus security warning.
