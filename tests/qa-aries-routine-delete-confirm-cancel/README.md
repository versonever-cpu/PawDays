# QA: routine delete-confirm cancel

Isolated QA (tests only, no product-code change) for the routine care
(kind=dental) delete-confirm cancel paths, distinct from PR #100 Esc path:
armed two-tap state (`data-action=routineDelete`) cancelled by 5 s
auto-cancel and by tapping elsewhere in the sheet. Record kept,
localStorage byte-identical, survives reload.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Chromium 390/320 PASS; WebKit/cloud/real device NOT_RUN
- Run: `python3 test_routine_delete_confirm_cancel.py` from repo root layout
  (index.html/style.css/app.js two levels up), fake guest data only.
- Evidence: `evidence/results.txt`, screenshots in Drive QA證據.
