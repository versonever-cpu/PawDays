# Routine edit Esc retry cancel QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`. Chromium 390/320, fake guest data, no product change.

Nail routine title edited, Esc-cancelled (focused Esc recorded; blur+Esc unsaved warning; Esc again keeps warning; discardDraft closes). Reopened — title restored — edited to a different title, Esc-cancelled again. Original retained, localStorage byte-identical, reload unchanged.

Overall PARTIAL: WebKit/cloud/real device NOT_RUN.
Run: `python3 test_routine_edit_esc_retry_cancel.py`
