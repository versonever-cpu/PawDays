# QA item 122: walk record delete outside/backdrop retry cancel

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create 32-min walk record QA散步刪除點外二次取消 → walk list 編輯 (activityEdit sheet) → tap 「刪除這筆紀錄」 once → armed state force-asserted (`data-confirm=1`, 「再按一次確認刪除」, `.pd-armed`) and screenshotted → backdrop/outside click twice in a row, recording (sheet_open, armed) per click → close sheet → reopen edit, re-arm, backdrop x2 again (retry round) → record kept, localStorage byte-identical → reload same storage → record present.

Distinct from walk delete-outside (15-min, tap modal title x2 with re-arm between), walk delete confirm-cancel / Esc-cancel, and items 111–121 delete-outside-retry.

Run: `python3 test_walk_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, 390/320).

Evidence: `evidence/results.txt`; screenshots to Drive `PawDays 團隊檔案/QA證據/`.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
