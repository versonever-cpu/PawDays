# QA: water edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Water records are `health_observations` with `kind='water'`; edit sheet
`form[data-form=observation]` (in the `sheetHasUnsavedChanges`
whitelist). Distinct from PR #169 (water edit Esc-cancel, note change),
PR #171–#184 (edit backdrop x2 series), PR #52 (water-record cancel)
and PR #154 (water delete outside-cancel). Scenario: create pet +
water record via UI (fake data, guest; status=less, 340 mL) → open
edit sheet → change amount to 777 only → click the backdrop outside
the sheet twice in a row, recording honestly whether each outside
click closes the sheet or shows the unsaved-changes discard warning
（還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改 `discardDraft`).
Repeat the whole edit-outside-cancel a second time. Changed amount
never saved; record and localStorage byte-identical; original record
kept; reload same storage, unchanged. See `evidence/results.txt` for
the recorded backdrop outcomes.

Run: `python tests/qa-aries-water-edit-outside-cancel/test_water_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
