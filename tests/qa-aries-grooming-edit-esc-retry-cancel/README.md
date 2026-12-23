# QA: grooming edit Esc retry cancel

Isolated QA, no product changes. Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`.
Grooming diary entry (梳毛) edited two rounds with different unsaved notes; each focused Esc → blur+Esc → Esc again → discardDraft; reopen proves unsaved. Chromium 390/320, fake guest data. Finding in evidence/results.txt. WebKit/cloud/real device NOT_RUN.
Run: `python tests/qa-aries-grooming-edit-esc-retry-cancel/test_grooming_edit_esc_retry_cancel.py`
