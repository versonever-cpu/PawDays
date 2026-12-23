# QA: deworm edit outside/backdrop retry cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 103/PR #179 (deworm routine edit backdrop x2, two
rounds same changed title), PR #163 (deworm routine edit Esc-cancel),
PR #68 (deworm edit-cancel via close button) and PR #146 (deworm
delete outside-cancel). Scenario: create pet + deworming routine via
UI (fake data, guest, kind=deworm, due 2027-01-21) → health screen
edit sheet `form[data-form=routine]` → change title → click backdrop
outside the sheet twice → close sheet (blur+Esc warning then
`discardDraft`) → reopen edit (title back to original, proving
unsaved) → change to a different new title → click backdrop twice
again (retry round). `routine` is in the `sheetHasUnsavedChanges`
whitelist. Finding: four backdrop clicks neither close the dirty
edit sheet nor show any discard warning (form stays, nothing saved);
blur+Esc warning then `discardDraft` is needed to leave. Changed
titles never saved; record and localStorage byte-identical; reload
same storage, unchanged.

Run: `python tests/qa-aries-deworm-edit-outside-retry-cancel/test_deworm_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
