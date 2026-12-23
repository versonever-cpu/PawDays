# QA: diary edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #157 (happy diary edit Esc-cancel), PR #171
(observation edit backdrop x2), PR #172 (health edit backdrop x2)
and PR #59 (diary edit-cancel via close button). Scenario: create
pet + calm-mood diary entry via UI (fake data, guest, original
note) → edit sheet `form[data-form=diaryEdit]` → change note only
→ click the backdrop outside the sheet twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning （還有未儲存的修改 / 繼續編輯
`keepDraft` / 放棄修改 `discardDraft`). Repeat the whole
edit-outside-cancel a second time. Changed note never saved; entry
and localStorage byte-identical; reload same storage, unchanged.
See `evidence/results.txt` for the recorded backdrop outcomes.

Run: `python tests/qa-aries-diary-edit-outside-cancel/test_diary_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
