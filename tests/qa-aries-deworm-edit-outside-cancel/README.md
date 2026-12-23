# QA: deworming routine edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #163 (deworm routine edit Esc-cancel), PR #171–#178
(observation/health/diary/fund/medication/routine/custom-tracker/
vaccine edit backdrop x2), PR #68 (deworm edit-cancel via close
button) and PR #146 (deworm delete outside-cancel). Scenario: create
pet + deworming routine (`kind=deworm`, fake data, guest) → edit sheet
`form[data-form=routine]` → change title only → click the backdrop
outside the sheet twice in a row, recording honestly whether each
outside click closes the sheet or shows the unsaved-changes discard
warning （還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改
`discardDraft`). Repeat the whole edit-outside-cancel a second
time. Changed title never saved; record and localStorage
byte-identical; reload same storage, unchanged.
See `evidence/results.txt` for the recorded backdrop outcomes.

Run: `python tests/qa-aries-deworm-edit-outside-cancel/test_deworm_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
