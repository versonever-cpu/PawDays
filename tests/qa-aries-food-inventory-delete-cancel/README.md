# QA: food inventory delete-cancel keeps the item

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → supplies list → add food inventory item (kind=food, name QA原始飼料, stock = days it lasts 30 + unopened spare packs 3) and save → edit sheet → tap 「刪除這項用品」 once → armed confirm state force-asserted (`data-confirm=1`, label 「再按一次確認刪除（補貨紀錄也會刪除）」, `.pd-armed`) → cancel with Esc → disarmed, original label restored → item/stock kept, localStorage byte-identical → close sheet, item still listed → reload same storage → item/stock still present.

Entry note: supplies delete is a two-tap arm inside the supply edit sheet (`data-action=r21SupDel`, wide button), not a confirm dialog; the old list-row `supplyDelete` link is removed (asserted absent) and no delete button appears when creating a new item (asserted). Cancel paths: Esc (exercised here), tap elsewhere, 5 s auto-cancel (not exercised).

Run: `python3 test.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots `evidence/food-inventory-delete-cancel-390.png` / `-320.png`, to be uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule (Chrome, per Verso 2026-12-22 instruction).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
