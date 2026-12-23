# QA: food inventory edit Esc-cancel x2 (item 88)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: food inventory item (`kind=food`, `QA乾糧編輯Esc取消`, 45 days,
2 spare packs) is edited via `supplyEdit` → `form[data-form=supply]`,
name changed to `QA不應儲存的食物名稱修改`, then cancelled with Escape;
whole round repeated twice. Chromium 390/320, fake guest data.

Finding (recorded as-is): `form[data-form=supply]` is **not** in the
`sheetHasUnsavedChanges` whitelist (known since PR #67), so Esc closes
the dirty edit sheet with **no discard warning** (no 還有未儲存的修改 /
繼續編輯 / 放棄修改）, unlike whitelisted forms in items 79–87. The name
change is not saved either way: original name/stock retained,
localStorage byte-identical, unchanged after same-storage reload.

Distinct from PR #67 (food edit-cancel via close button) and PR #135
(food delete Esc-cancel x2).

Run: `python3 test_food_inventory_edit_esc_cancel.py` from repo root
with Playwright + Chromium available. Evidence in `evidence/results.txt`
and `evidence/food-inventory-edit-esc-cancel-{390,320}.png` (edit sheet
with unsaved new name, before Esc).

WebKit / cloud save / real device: NOT_RUN.
