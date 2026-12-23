# QA item 120: grooming delete outside/backdrop retry cancel (toothbrushing)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → grooming menu → 刷牙 (note `美容／護理｜刷牙\nQA刷牙美容刪除點外二次取消`, 2026-12-23, stored in `diary_entries`) → open edit sheet → tap 「刪除這篇日記」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除日記（照片保留）」, `.pd-armed`) and screenshotted → tap backdrop/outside twice in a row, recording `(sheet_open, armed)` after each click → close sheet, reopen edit, re-arm → tap backdrop/outside twice again (retry round) → record kept, localStorage byte-identical → reload same storage → record still present.

Entry note: grooming shares the diary form; delete is a two-tap arm inside the `diaryEdit` sheet (`data-action=diaryDelete`), not a confirm dialog. Distinct from grooming delete-outside (nail trim, tap modal title twice with re-arm between), delete-confirm-cancel and delete-Esc-cancel, and items 111–119 delete-outside-retry; this item covers double backdrop click plus close/reopen retry on a toothbrushing entry.

Run: `python3 test_grooming_delete_outside_retry_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
