# Base CV

Setup puts your CV here as `base_cv.docx`. Every tailored CV is built from this file by
`scripts/tailor_cv.py`, which needs:

- a heading paragraph that says exactly `SUMMARY`, followed by one summary paragraph;
- section headings matching `cv_section_headers` in `config/search.yaml`;
- skills written as `Label: value, value, ...` lines (one per line) if you want them reordered per job.

If you update your CV, replace `base_cv.docx` (same name) and tell Claude, so `master_profile.md` stays in sync.
