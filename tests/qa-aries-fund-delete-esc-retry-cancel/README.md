# Fund delete Esc-retry-cancel QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Fund expense NT$1,200 (note `QA原始備註基金刪除Esc二次取消`): open fundEdit, arm two-tap delete, Esc disarms; close sheet, reopen edit, arm again, Esc again (retry round). Distinct from PR130 (deposit, Esc twice without reopening). Record/balance kept, localStorage byte-identical, present after reload.

Run: `python3 test_fund_delete_esc_retry_cancel.py` from repo root with baseline `index.html`/`style.css`/`app.js` two levels up. WebKit/cloud/real device NOT_RUN.
