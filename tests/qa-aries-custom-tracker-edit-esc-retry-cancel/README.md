# QA custom-tracker edit-esc-retry-cancel

Sleep custom tracker `QA原始睡眠追蹤編輯Esc二次取消` (unit 小時, record 7.5), baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Two rounds, different new name each round: edit name → focused Esc (finding: no warning, sheet stays, nothing saved) → blur+Esc shows 「還有未儲存的修改」 → Esc again warning kept → discardDraft closes → reopen proves original name restored. Storage byte-identical, reload unchanged.

Overall PARTIAL: WebKit / cloud / real device NOT_RUN.

Run: `python3 test_custom_tracker_edit_esc_retry_cancel.py` (needs baseline app.js/index.html/style.css at repo root two levels up, Playwright + Chromium).
