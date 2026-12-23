# QA item 117: routine delete outside/backdrop retry cancel

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create bath routine (`care_routines kind=bath`, title `QA洗澡例行刪除點外二次取消`, `next_due_on=2027-01-15`) → open routine edit sheet → tap 「刪除這個例行照護」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除「<title>」」, `.pd-armed`) and screenshotted → click backdrop/outside twice in a row, recording `(sheet_open, armed)` after each click → close sheet, reopen, re-arm → backdrop/outside twice again (retry round) → record kept, localStorage byte-identical → reload same storage → record still present.

Entry note: routine delete is a two-tap arm inside the routine edit sheet (`data-action=routineDelete`), not a confirm dialog. Distinct from routine delete-outside (dental, tap modal title twice with re-arm between), routine delete confirm-cancel, routine delete Esc-cancel, and item 116 deworm delete-outside-retry; this item covers a bath routine with double backdrop click per round plus a reopen retry round, recording honestly whether each outside click disarms and/or closes the sheet.

Run: `python3 test_routine_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
