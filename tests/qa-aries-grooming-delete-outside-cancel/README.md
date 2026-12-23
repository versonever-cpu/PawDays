# QA: grooming delete tap-outside cancel x2 (nail trim)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → grooming menu → 剪指甲 (note `美容／護理｜剪指甲\nQA剪指甲美容點外取消不刪除`, 2026-12-22, stored in `diary_entries`) → open edit sheet → tap 「刪除這篇日記」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除日記（照片保留）」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, original label restored → re-arm → tap elsewhere again → disarmed again → record kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: grooming shares the diary form; delete is a two-tap arm inside the `diaryEdit` sheet (`data-action=diaryDelete`), not a confirm dialog. Distinct from `qa-aries-grooming-delete-cancel` (PR #103, bath Esc), `qa-aries-grooming-delete-confirm-cancel` (PR #122, 5 s auto-cancel + one tap-elsewhere) and `qa-aries-grooming-delete-esc-cancel` (PR #136, combing Esc x2); this item covers tap-outside twice on a nail-trim entry.

Run: `python3 test_grooming_delete_outside_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
