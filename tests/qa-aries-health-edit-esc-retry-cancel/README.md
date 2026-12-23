# Health edit Esc retry cancel QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`. Chromium 390/320, fake guest data only, no product code change.

Weight record 6.35 kg edited to 8.80, Esc-cancelled (focused Esc: no warning, form stays; blur+Esc: unsaved-changes warning; Esc again keeps warning; discardDraft closes). Reopened — value restored to 6.35, proving not saved — edited to a different value 9.90 and Esc-cancelled again the same way. Original record retained, localStorage byte-identical, unchanged after same-storage reload.

Overall PARTIAL: WebKit / cloud / real device NOT_RUN.

Run: `python3 test_health_edit_esc_retry_cancel.py` from repo root with baseline index.html/style.css/app.js alongside tests/.
