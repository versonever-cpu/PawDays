# QA: food inventory edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #164 (food edit Esc-cancel), PR #67 (food
edit-cancel via close button), PR #149 (treat delete tap-outside x2)
and PR #171–#179 (whitelisted edit backdrop x2 series). Scenario:
create pet + wet food supply via UI (fake data, guest, kind=food,
`QA濕糧編輯點外取消`, 30 days, 3 spare packs) → supplies list edit
sheet `form[data-form=supply]` → change name → click backdrop
outside the sheet twice, whole round repeated twice. `supply` is
NOT in the `sheetHasUnsavedChanges` whitelist (known since PR #67;
item 88 found Esc closes the dirty sheet with no discard warning).
Finding: backdrop click twice neither closes the dirty edit sheet
nor shows any discard warning (form stays, nothing saved);
blur+Esc is needed to leave, also without warning. Changed name
never saved; record and localStorage byte-identical; reload same
storage, unchanged.

Run: `python tests/qa-aries-food-inventory-edit-outside-cancel/test_food_inventory_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
