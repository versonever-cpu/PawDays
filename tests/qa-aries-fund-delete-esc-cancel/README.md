# QA: fund income delete Esc-cancel (item 54)

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data, no product-code change.

Distinct from PR #72 (single Esc, NT$500 deposit): this uses an income-side
deposit NT$800 (baseline fund kinds are only `deposit`/`expense`; deposit is
the income side) and cancels the armed delete with Esc **twice**
(arm → Esc → re-arm → Esc) inside the fundEdit sheet
(`data-action=recordDelete data-table=fund_transactions`).
Armed state force-asserted and screenshotted. Record, balance and
localStorage must stay byte-identical and survive reload.

Run: `python3 test_fund_delete_esc_cancel.py` (needs baseline index.html/style.css/app.js two levels up, sandboxed Chromium on PATH).

WebKit / cloud / real device: NOT_RUN.
