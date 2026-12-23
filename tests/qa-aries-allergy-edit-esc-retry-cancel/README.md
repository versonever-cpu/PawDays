# QA: allergy edit Esc-retry-cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data, no product-code change.

Allergy text edited in `form[data-form=petEdit] [name=allergies]` (whitelist form), two rounds with different unsaved text: focused Esc → blur+Esc discard warning → Esc again (warning kept) → `discardDraft`; reopen proves value restored/unsaved. Distinct from PR #170 (same-value Esc×2) and PR #222 (outside-retry).

Finding: focused-Esc shows no discard warning (sheet stays, nothing saved); blur+Esc required. Overall PARTIAL: WebKit/cloud/real device NOT_RUN.

Run: `python3 test_allergy_edit_esc_retry_cancel.py` from repo root layout (index.html/app.js/style.css two levels up).
