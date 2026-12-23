# QA: food inventory delete outside cancel (tap elsewhere x2)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create treat inventory item QA零食點外取消 (kind=treat, 20 days, 2 spare packs) → supply edit sheet → tap 「刪除這項用品」 once → armed state force-asserted (`data-confirm=1`, 「再按一次確認刪除（補貨紀錄也會刪除）」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, label restored, `r21Live.confirm` cleared → re-arm (one tap never deletes) → tap elsewhere again → disarmed → item/stock kept, localStorage byte-identical → reload same storage → item present.

Distinct from PR #102 (Esc), PR #121 (5 s auto-cancel + elsewhere once), PR #135 (wet food Esc x2).

Run: `python3 test_food_inventory_delete_outside_cancel.py` (Playwright + sandboxed Chromium, 390/320).

Evidence: `evidence/results.txt`; screenshots to Drive `PawDays 團隊檔案/QA證據/`.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
