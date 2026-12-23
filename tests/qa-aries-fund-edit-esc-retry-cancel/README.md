# QA: fund edit Esc retry cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from fund edit-Esc-cancel x2 (same new amount both rounds):
here a medical expense NT$1,200 is edited to NT$1,500 and
Esc-cancelled (focused-Esc no warning; blur+Esc shows
還有未儲存的修改 warning; second Esc keeps warning; `discardDraft`
closes), then reopened (amount back to -1200, proving unsaved),
edited to a different NT$1,800, and Esc-cancelled again the same
way. Neither change saved; record/balance/localStorage
byte-identical; reload unchanged.

Run: `python tests/qa-aries-fund-edit-esc-retry-cancel/test_fund_edit_esc_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
