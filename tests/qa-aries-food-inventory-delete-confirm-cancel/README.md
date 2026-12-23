# QA: food inventory delete-confirm cancel (5 s auto-cancel + tap elsewhere)

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → create food inventory item QA確認取消飼料 (kind=food, 30 days, 3 spare packs) → open supply edit sheet → tap 「刪除這項用品」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除（補貨紀錄也會刪除）」, `.pd-armed`) and screenshotted → advance clock 5.1 s → auto-cancel disarms, original label restored, `r21Live.confirm` cleared → re-arm (proves one tap never deletes) → tap modal title (elsewhere) → disarmed again → item/stock kept, localStorage byte-identical → close sheet, item still listed → reload same storage → item still present.

Entry note: food inventory delete is a two-tap arm inside the supply edit sheet (`data-action=r21SupDel`), not a confirm dialog, and there is no list-row `supplyDelete` link. The Esc cancel path is covered by `qa-aries-food-inventory-delete-cancel` (PR #102); this item covers the 5 s auto-cancel and tap-elsewhere paths.

Run: `python3 test_food_inventory_delete_confirm_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule.

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
