# QA: custom-tracker edit outside/backdrop retry cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 101/PR #177 (water-intake tracker `QA飲水量追蹤`
mL/250 edit backdrop x2, two rounds same changed name), PR #161
(sleep tracker edit Esc-cancel), PR #65 (custom-tracker edit-cancel
via close button) and PR #134/#148 (tracker delete Esc/outside).
Scenario: create pet + food-intake tracker `QA進食量追蹤` (unit g,
record 85, fake data, guest) → edit sheet
`form[data-form=customDefinition]` → change name → click the backdrop
outside the sheet twice in a row, recording honestly whether each
outside click closes the sheet or shows the unsaved-changes discard
warning （還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改
`discardDraft`) → close sheet → reopen edit (name back to original,
proving unsaved) → change to a different new name → backdrop twice
again (retry round). Changed names never saved; localStorage +
custom-tracker snapshot byte-identical; reload same context, unchanged.
See `evidence/results.txt` for the recorded backdrop outcomes.

Run: `python tests/qa-aries-custom-tracker-edit-outside-retry-cancel/test_custom_tracker_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest local only; custom trackers local IndexedDB.
