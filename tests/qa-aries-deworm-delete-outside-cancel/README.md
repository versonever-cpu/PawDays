# QA: deworm delete tap-outside cancel x2 (internal deworm)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create internal deworm routine (kind=deworm, title `QA體內驅蟲點外取消不刪除`, next_due_on=2027-04-15) → open routine edit sheet → tap 「刪除這個例行照護」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除「QA體內驅蟲點外取消不刪除」」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, original label restored → re-arm → tap elsewhere again → disarmed again → record kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: deworm delete is a two-tap arm inside the routine edit sheet (`data-action=routineDelete`), not a confirm dialog. Distinct from PR #99 (single Esc), PR #118 (5 s auto-cancel + one tap-elsewhere) and PR #132 (external deworm, Esc x2); this item covers tap-outside twice on an internal deworm routine.

Run: `python3 test_deworm_delete_outside_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
