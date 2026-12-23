# QA: fund edit-cancel-retry

Expense NT$1,350 edited to 1,600, cancelled via sheet close (✕) button
(unsaved warning → close again, warning kept single → discardDraft);
reopened (amount restored), edited to different 1,900, cancelled again.
No Escape, no backdrop. Changes never saved; record/balance/localStorage
byte-identical, unchanged after same-storage reload.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Chromium 390/320 PASS; WebKit/cloud/real device NOT_RUN (overall PARTIAL)
- Run: `python3 tests/qa-aries-fund-edit-cancel-retry/test_fund_edit_cancel_retry.py`
  (needs baseline `index.html`/`app.js`/`style.css` at repo root, Playwright + Chromium)
- Evidence: `evidence/results.txt`, screenshots in Drive QA證據
