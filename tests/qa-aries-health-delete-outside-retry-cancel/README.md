# QA: health delete outside/backdrop retry cancel (visit record)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create visit health record (kind=visit, note `QA原始備註就醫刪除點外二次取消`) → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除，無法復原」, `.pd-armed`) and screenshotted → click backdrop/outside twice in a row, recording (sheet_open, armed) after each click → close sheet, reopen, re-arm, backdrop click twice again (retry round) → record kept, localStorage byte-identical → reload same storage → record still present.

Entry note: health delete is a two-tap arm inside the `healthEdit` sheet (`data-action=recordDelete`, `data-table=health_records`), not a confirm dialog. Distinct from item 66 / PR #142 (heartbeat, tap modal title twice), PR #114 (confirm-cancel) and PR #128 (Esc x2); this item covers double backdrop click plus reopen retry on a visit record, with each click's effect recorded honestly.

Run: `python3 test_health_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
