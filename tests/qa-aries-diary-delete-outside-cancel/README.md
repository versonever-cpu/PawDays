# QA: diary delete tap-outside cancel x2 (happy diary)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create happy diary (mood=happy, note `QA開心點外取消不刪除日記`) → open edit sheet → tap 「刪除這篇日記」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除日記（照片保留）」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, original label restored → re-arm → tap elsewhere again → disarmed again → entry kept, localStorage byte-identical → close sheet, entry still listed → reload same storage → entry still present.

Entry note: diary delete is a two-tap arm inside the `diaryEdit` sheet (`data-action=diaryDelete`), not a confirm dialog. Distinct from `qa-aries-diary-delete-confirm-cancel` (PR #114, 5 s auto-cancel + one tap-elsewhere) and `qa-aries-diary-delete-esc-cancel` (mood=other, Esc x2); this item covers tap-outside twice on a happy diary.

Run: `python3 test_diary_delete_outside_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
