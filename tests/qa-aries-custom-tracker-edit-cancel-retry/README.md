# QA: custom-tracker edit cancel-button retry

Sleep custom tracker `QA原始睡眠追蹤編輯取消按鈕二次取消` (unit 小時,
record 6.5, guest fake data) definition edited twice: name changed to a
different value each round, cancelled with the sheet close button
(`.modal-top [data-action=close]` ✕ — not Esc, not backdrop). Dirty edit
(`form[data-form=customDefinition]`, whitelist) shows
「還有未儲存的修改」 warning （繼續編輯／放棄修改）; ✕ again keeps a
single warning; `discardDraft` closes. Reopen shows original name,
proving the change was never saved.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Chromium 390/320 PASS; original name/record kept, localStorage +
  custom-tracker snapshot byte-identical, unchanged after same-context
  reload, no horizontal overflow/pageerror
- Overall PARTIAL: WebKit / cloud / real device NOT_RUN

Run: `python3 test_custom_tracker_edit_cancel_retry.py` (needs baseline
index.html/style.css/app.js two levels up, Playwright + Chromium).
