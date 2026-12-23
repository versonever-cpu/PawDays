# QA: food edit-cancel-retry (✕ button)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: food inventory item (`kind=food`, `QA原始乾糧編輯關閉取消二次`,
38 days, 5 spare packs) edited via `supplyEdit` →
`form[data-form=supply]`; round 1 name changed to a new value then sheet
close button ✕ (`.modal-top [data-action=close]`, non-Esc non-backdrop);
reopening proves original name restored (not saved); round 2 name changed
to a different new value then ✕ again. Chromium 390/320, fake guest data.

Finding (recorded as-is): `form[data-form=supply]` is **not** in the
`sheetHasUnsavedChanges` whitelist (known since PR #67), so ✕ closes the
dirty edit sheet with **no discard warning** both rounds, unlike
whitelisted forms. Neither name change is saved: original name/stock
retained, localStorage byte-identical, unchanged after same-storage reload.

Distinct from food edit Esc-retry and edit-outside-retry.

Run: `python3 test_food_edit_cancel_retry.py` with Playwright + Chromium.
Evidence in `evidence/results.txt` and
`evidence/food-edit-cancel-retry-{390,320}.png`.

WebKit / cloud save / real device: NOT_RUN.
