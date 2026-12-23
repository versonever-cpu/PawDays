# QA: health delete-confirm cancel (5 s auto-cancel + tap elsewhere)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create weight record 5.25 kg (note QA確認取消不刪除） → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除，無法復原」, `.pd-armed`) and screenshotted → advance clock 5.1 s → auto-cancel disarms, original label restored → re-arm → tap modal title (elsewhere) → disarmed again → record kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: health delete is a two-tap arm inside the `healthEdit` sheet (`data-action=recordDelete`, `data-table=health_records`), not a confirm dialog. The Esc cancel path is covered by `qa-aries-health-delete-cancel`; this item covers the 5 s auto-cancel and tap-elsewhere paths.

Run: `python3 test_health_delete_confirm_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
