# QA: fund delete outside/backdrop retry cancel (deposit NT$3,500)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create fund deposit NT$3,500 (note `QA原始備註基金刪除點外二次取消`) → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除」, `.pd-armed`) and screenshotted → click backdrop/outside twice in a row, recording `(sheet_open, armed)` after each click → close sheet, reopen, re-arm → backdrop/outside twice again (retry round) → record/balance kept, localStorage byte-identical → reload same storage → record still present.

Entry note: fund delete is a two-tap arm inside the `fundEdit` sheet (`data-action=recordDelete data-table=fund_transactions`), not a confirm dialog. Distinct from fund delete-outside (PR #144, medical expense NT$1,200, tap modal title twice with re-arm between), fund delete confirm-cancel (PR #115), and fund delete Esc-cancel; this item covers double backdrop click per round plus a reopen retry round on a deposit, recording honestly whether each outside click disarms and/or closes the sheet.

Run: `python3 test_fund_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
