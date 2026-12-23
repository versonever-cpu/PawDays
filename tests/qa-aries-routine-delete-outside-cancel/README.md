# QA: routine delete tap-outside cancel x2 (tooth-brushing)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create tooth-brushing routine (kind=dental, title `QA刷牙例行點外取消不刪除`, next_due_on=2026-12-24) → open routine edit sheet → tap 「刪除這個例行照護」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除「QA刷牙例行點外取消不刪除」」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, original label restored → re-arm → tap elsewhere again → disarmed again → record kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: routine delete is a two-tap arm inside the routine edit sheet (`data-action=routineDelete`), not a confirm dialog. Distinct from PR #100 (dental, single Esc), PR #119 (dental, 5 s auto-cancel + one tap-elsewhere) and PR #133 (nail routine, Esc x2); this item covers tap-outside twice on a tooth-brushing routine.

Run: `python3 test_routine_delete_outside_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
