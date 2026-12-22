# QA: food inventory edit-cancel does not save

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → supplies list → add food inventory item (kind=food, name, stock = days it lasts 30 + unopened spare packs 3) and save → edit, change name/days/spare → close modal → list still shows original name/stock, localStorage byte-identical → reload same storage → original still present.

Finding: `form[data-form=supply]` is not in the `sheetHasUnsavedChanges` whitelist, so closing discards silently with **no discardDraft confirmation dialog** (force-asserted in test). Cancel still does not save; whether a warning should be added is a product decision, not changed here.

Run: `python3 test_food_inventory_edit_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots `evidence/food-inventory-edit-cancel-390.png` / `-320.png`, to be uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule (Chrome, per Verso 2026-12-22 instruction).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
