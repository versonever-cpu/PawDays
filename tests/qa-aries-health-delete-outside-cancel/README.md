# QA: health delete tap-outside cancel x2 (heartbeat record)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create heartbeat health record (kind=test, note `QA心跳120次/分點外取消不刪除`; baseline has no heartbeat kind, value carried in note) → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除，無法復原」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, original label restored → re-arm → tap elsewhere again → disarmed again → record kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: health delete is a two-tap arm inside the `healthEdit` sheet (`data-action=recordDelete`, `data-table=health_records`), not a confirm dialog. Distinct from `qa-aries-health-delete-confirm-cancel` (weight, 5 s auto-cancel + one tap-elsewhere) and `qa-aries-health-delete-esc-cancel` (temperature, Esc x2); this item covers tap-outside twice on a heartbeat record.

Run: `python3 test_health_delete_outside_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
