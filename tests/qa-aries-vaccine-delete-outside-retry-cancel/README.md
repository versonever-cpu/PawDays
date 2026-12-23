# QA item 115: vaccine delete outside/backdrop retry cancel

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create vaccine record (`kind=vaccine`, `occurred_on=2026-12-19`, note `QA原始備註疫苗刪除點外二次取消`) → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除」, `.pd-armed`) and screenshotted → click backdrop/outside twice in a row, recording `(sheet_open, armed)` after each click → close sheet, reopen, re-arm → backdrop/outside twice again (retry round) → record kept, localStorage byte-identical → reload same storage → record still present.

Entry note: vaccine delete is a two-tap arm inside the `healthEdit` sheet (`data-action=recordDelete data-table=health_records`), not a confirm dialog. Distinct from vaccine delete-outside (tap modal title twice with re-arm between), vaccine delete confirm-cancel, and vaccine delete Esc-cancel; this item covers double backdrop click per round plus a reopen retry round, recording honestly whether each outside click disarms and/or closes the sheet.

Run: `python3 test_vaccine_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
