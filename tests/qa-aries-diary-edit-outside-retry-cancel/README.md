# QA: diary edit outside/backdrop cancel, close/reopen retry (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 97 / PR #173 (calm diary edit backdrop x2,
two rounds), item 81 / PR #157 (diary edit Esc-cancel) and
items 125–126 (observation/health edit outside-retry). Scenario:
create pet + playful-mood diary entry via UI (fake data, guest,
original note) → edit sheet `form[data-form=diaryEdit]` → change
note only → click the backdrop outside the sheet twice, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning （還有未儲存的修改 / 繼續編輯
`keepDraft` / 放棄修改 `discardDraft`) → explicitly close the sheet
(blur + Esc + `discardDraft` if warning) → reopen edit, change
note again → backdrop twice again (retry round). Changed note
never saved; entry and localStorage byte-identical; reload same
storage, unchanged. See `evidence/results.txt` for the recorded
backdrop outcomes.

Run: `python tests/qa-aries-diary-edit-outside-retry-cancel/test_diary_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
