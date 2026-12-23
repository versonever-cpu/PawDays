# QA: fund delete tap-outside cancel x2 (medical expense NT$1,200)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create medical fund expense NT$1,200 (kind=expense, default category 醫療， note `QA醫療支出點外取消不刪除`) → open edit sheet → tap 「刪除這筆紀錄」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除，無法復原」, `.pd-armed`) and screenshotted → tap modal title (elsewhere) → disarmed, original label restored → re-arm → tap elsewhere again → disarmed again → record/balance kept, localStorage byte-identical → close sheet, record still listed → reload same storage → record still present.

Entry note: fund delete is a two-tap arm inside the `fundEdit` sheet (`data-action=recordDelete`, `data-table=fund_transactions`), not a confirm dialog. Distinct from `qa-aries-fund-delete-confirm-cancel` (PR #115, NT$500 deposit, 5 s auto-cancel + one tap-elsewhere) and `qa-aries-fund-delete-esc-cancel` (deposit, Esc x2); this item covers tap-outside twice on a medical expense.

Run: `python3 test_fund_delete_outside_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
