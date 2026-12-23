# QA: deworm edit Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Deworming routine (kind=deworm) title edited, Esc sequence (focused Esc → blur+Esc warning → Esc again → discardDraft), reopened (original title restored, proving unsaved), edited to a different title, Esc sequence again. Changed titles must never be saved; localStorage byte-identical and unchanged after same-storage reload.

Run from repo root copy: `python3 tests/qa-aries-deworm-edit-esc-retry-cancel/test_deworm_edit_esc_retry_cancel.py` (requires index.html/style.css/app.js at parents[2], Playwright + Chromium).

WebKit / cloud / real device: NOT_RUN. Overall PARTIAL.
