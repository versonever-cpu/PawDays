# QA: health weight delete-cancel keeps the record

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create weight record 4.50 kg (note QA原始體重不刪除） → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除，無法復原」, `.pd-armed`) → cancel with Esc → disarmed, original label restored → record kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: health delete is a two-tap arm inside the `healthEdit` sheet (`data-action=recordDelete`, `data-table=health_records`, wide button), not a confirm dialog. Cancel paths: Esc (exercised here), tap elsewhere, 5 s auto-cancel (not exercised).

Run: `python3 test_health_delete_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
