# Health edit cancel retry QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`. Chromium 390/320, fake guest data only, no product code change.

Weight record 7.15 kg edited to 8.25, cancelled with the sheet close (X) button only — no Escape, no backdrop tap: unsaved-changes warning appears, pressing close again keeps a single warning, `discardDraft` （放棄修改） closes. Reopened — value restored to 7.15, proving not saved — edited to a different value 9.35 and cancelled the same way again. Original record retained, localStorage byte-identical, unchanged after same-storage reload.

Overall PARTIAL: WebKit / cloud / real device NOT_RUN.

Run: `python3 test_health_edit_cancel_retry.py` from repo root with baseline index.html/style.css/app.js alongside tests/.
