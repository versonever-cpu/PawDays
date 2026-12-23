# QA: medication edit cancel-button retry

Active medication course `QA療程藥取消按鈕` (original instructions
`QA原始備註用藥編輯取消按鈕二次取消`, guest fake data) edited twice:
instructions changed to a different value each round, cancelled with the
sheet close button (`.modal-top [data-action=close]` ✕ — not Esc, not
backdrop). Dirty edit shows 「還有未儲存的修改」 warning
（繼續編輯／放棄修改）; `discardDraft` closes. Reopen shows original
instructions, proving the change was never saved.

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Chromium 390/320 PASS; record kept, localStorage byte-identical,
  unchanged after same-storage reload, no horizontal overflow/pageerror
- Overall PARTIAL: WebKit / cloud / real device NOT_RUN

Run: `python3 test_medication_edit_cancel_retry.py` (needs baseline
index.html/style.css/app.js two levels up, Playwright + Chromium).
