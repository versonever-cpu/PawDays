# QA: emergency contact edit outside/backdrop cancel x2, close/reopen retry (item 136)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Emergency contact name/phone live in pet profile emergency fields
(`em_contact_name`/`em_contact_phone` in `form[data-form=petEdit]`,
in the `sheetHasUnsavedChanges` whitelist). Distinct from item 106 /
PR #182 (emergency edit outside x2, same unsaved name both rounds),
PR #166 (emergency edit Esc-cancel), PR #62 (emergency edit-cancel
via close) and PR #151 (emergency delete outside-cancel). Scenario:
create pet + save emergency contact via UI (fake data, guest) →
reopen edit sheet → rename contact only → click the backdrop
outside the sheet twice in a row, recording honestly whether each
outside click closes the sheet or shows the unsaved-changes discard
warning （還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改
`discardDraft`) → explicitly close the sheet → reopen edit (field
restored to the original name, proving the change was never saved)
→ rename to a different name → backdrop outside twice again (retry
round). Changed names never saved; pet record and localStorage
byte-identical; emergency card keeps the original contact; reload
same storage, unchanged. See `evidence/results.txt` for the
recorded backdrop outcomes.

Run: `python tests/qa-aries-emergency-edit-outside-retry-cancel/test_emergency_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
