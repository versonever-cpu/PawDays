# QA: food inventory edit outside/backdrop retry cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 104/PR #180 (food edit outside x2, same new name
both rounds), PR #164 (food edit Esc-cancel) and PR #67 (food
edit-cancel via close button). Scenario: create pet + food supply
via UI (fake data, guest, kind=food, `QA主食罐編輯點外二次取消`,
40 days, 5 spare packs) → supplies list edit sheet
`form[data-form=supply]` → change name → click backdrop outside the
sheet twice → explicitly close and reopen the edit sheet (name must
have reverted, proving nothing saved) → change to a different name
→ click backdrop twice again (retry round). `supply` is NOT in the
`sheetHasUnsavedChanges` whitelist (known since PR #67). Finding is
recorded honestly in `evidence/results.txt`: backdrop clicks in
both rounds neither close the dirty edit sheet nor show any discard
warning (form stays, nothing saved); blur+Esc is needed to leave,
also without warning. Changed names never saved; record and
localStorage byte-identical; reload same storage, unchanged.

Run: `python tests/qa-aries-food-edit-outside-retry-cancel/test_food_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
