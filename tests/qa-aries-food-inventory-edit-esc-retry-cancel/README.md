# QA: food inventory edit Esc-retry-cancel

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: food inventory item (`kind=food`, `QA乾糧編輯Esc二次取消`, 45 days,
2 spare packs) edited via `supplyEdit` → `form[data-form=supply]`; round 1
name changed to a new value then Escape; reopening proves original name
restored (not saved); round 2 name changed to a different new value then
Escape again. Chromium 390/320, fake guest data.

Finding (recorded as-is): `form[data-form=supply]` is **not** in the
`sheetHasUnsavedChanges` whitelist (known since PR #67), so Esc closes
the dirty edit sheet with **no discard warning** (no 還有未儲存的修改 /
繼續編輯 / 放棄修改）, unlike whitelisted forms. Neither name change is
saved: original name/stock retained, localStorage byte-identical,
unchanged after same-storage reload.

Distinct from PR #164 (food edit Esc-cancel x2, same new name both rounds).

Run: `python3 test_food_inventory_edit_esc_retry_cancel.py` from repo root
with Playwright + Chromium available. Evidence in `evidence/results.txt`
and `evidence/food-inventory-edit-esc-retry-cancel-{390,320}.png` (edit
sheet with first-round unsaved name, before Esc).

WebKit / cloud save / real device: NOT_RUN.
