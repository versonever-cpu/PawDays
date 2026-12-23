# QA: routine edit outside/backdrop retry cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 100 / PR #176 (bath routine edit backdrop x2),
PR #160 (dental routine edit Esc-cancel) and PR #64 (routine
edit-cancel via close button). Scenario: create pet + nail routine
(`kind=nail`, fake data, guest) → edit sheet
`form[data-form=routine]` → change title only → click the backdrop
outside the sheet twice in a row, recording honestly whether each
outside click closes the sheet or shows the unsaved-changes discard
warning （還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改
`discardDraft`) → close the sheet → reopen edit, change title
again, click backdrop twice again (retry round). Changed title
never saved; record and localStorage byte-identical; reload same
storage, unchanged. See `evidence/results.txt` for the recorded
backdrop outcomes.

Run: `python tests/qa-aries-routine-edit-outside-retry-cancel/test_routine_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
