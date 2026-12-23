# QA: observation edit outside/backdrop cancel x2 + close/reopen retry x2

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 95 / PR #171 (stool edit outside-cancel x2 x2
rounds) and item 111 (urine withdraw-confirmation delete
outside-retry). Scenario: create pet + urine observation via UI
(fake data, guest, `kind=urine`, `status=more`, event_count=3,
original note) → health screen edit sheet
`form[data-form=observation]` → change note only → click the backdrop
outside the sheet twice in a row, recording honestly whether each
outside click closes the sheet or shows the unsaved-changes discard
warning （還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改
`discardDraft`) → close the sheet without saving → reopen the edit,
change the note again → click the backdrop outside twice again
(retry round). Changed notes never saved; record and localStorage
byte-identical; reload same storage, unchanged. See
`evidence/results.txt` for the recorded backdrop outcomes.

Run: `python tests/qa-aries-observation-edit-outside-retry-cancel/test_observation_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
