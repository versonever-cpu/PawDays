# QA: diary delete outside/backdrop retry cancel (calm diary)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create calm diary (mood=calm, note `QA原始備註日記刪除點外二次取消`) → open edit sheet → tap 「刪除這篇日記」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除日記」, `.pd-armed`) and screenshotted → click backdrop/outside twice in a row, recording `(sheet_open, armed)` after each click → close sheet, reopen, re-arm → backdrop/outside twice again (retry round) → entry kept, localStorage byte-identical → reload same storage → entry still present.

Entry note: diary delete is a two-tap arm inside the `diaryEdit` sheet (`data-action=diaryDelete`), not a confirm dialog. Distinct from diary delete-outside (happy diary, tap modal title twice with re-arm between), diary delete confirm-cancel, and diary delete Esc-cancel; this item covers double backdrop click per round plus a reopen retry round on a calm diary, recording honestly whether each outside click disarms and/or closes the sheet.

Run: `python3 test_diary_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
