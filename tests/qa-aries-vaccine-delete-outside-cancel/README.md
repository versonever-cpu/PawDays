# QA: vaccine delete tap-outside cancel x2 (cat triple vaccine)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create cat triple vaccine health record (kind=vaccine, occurred_on=2026-12-20, note `QA貓三合一疫苗點外取消不刪除`) → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除，無法復原」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, original label restored → re-arm → tap elsewhere again → disarmed again → record kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: vaccine delete is a two-tap arm inside the `healthEdit` sheet (`data-action=recordDelete`, `data-table=health_records`), not a confirm dialog. Distinct from PR #98 (combined vaccine, single Esc), PR #117 (vaccine, 5 s auto-cancel + one tap-elsewhere) and PR #131 (rabies vaccine, Esc x2); this item covers tap-outside twice on a cat triple vaccine record.

Run: `python3 test_vaccine_delete_outside_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
