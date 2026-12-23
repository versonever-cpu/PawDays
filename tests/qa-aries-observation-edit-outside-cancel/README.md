# QA: observation edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #155 (appetite edit Esc-cancel) and PR #141 (vomit
withdraw-confirmation backdrop x2). Scenario: create pet + stool
observation via UI (fake data, guest, `kind=stool`, `status=soft`,
event_count=2, original note) → health screen edit sheet
`form[data-form=observation]` → change note only → click the backdrop
outside the sheet twice in a row, recording honestly whether each
outside click closes the sheet or shows the unsaved-changes discard
warning （還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改
`discardDraft`). Repeat the whole edit-outside-cancel a second time.
Changed note never saved; record and localStorage byte-identical;
reload same storage, unchanged. See `evidence/results.txt` for the
recorded backdrop outcomes.

Run: `python tests/qa-aries-observation-edit-outside-cancel/test_observation_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
