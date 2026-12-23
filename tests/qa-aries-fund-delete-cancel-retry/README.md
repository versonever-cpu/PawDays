# Fund delete-cancel-retry QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Fund expense NT$1,200 (note `QA原始備註基金刪除關閉取消二次`): open fundEdit, arm two-tap delete, press sheet close button ✕ (`.modal-top [data-action=close]`, not Esc/backdrop); reopen edit (delete entry disarmed), arm again, press ✕ again (retry round). Distinct from fund delete Esc-retry-cancel and delete-outside-retry-cancel. Finding: ✕ while armed closes the sheet directly with no unsaved/discard warning and does not execute the delete, both rounds. Record/balance kept, localStorage byte-identical, present after reload.

Run: `python3 test_fund_delete_cancel_retry.py` from repo root with baseline `index.html`/`style.css`/`app.js` two levels up. WebKit/cloud/real device NOT_RUN.
