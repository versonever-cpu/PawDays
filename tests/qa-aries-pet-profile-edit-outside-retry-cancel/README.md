# QA: pet profile edit outside/backdrop cancel x2, close/reopen retry

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Pet name is edited in `form[data-form=petEdit]` `[name=name]` (form in
the `sheetHasUnsavedChanges` whitelist). Distinct from item 108/PR #184
(pet-profile edit outside x2, same name both rounds), PR #168
(pet-profile edit Esc-cancel), PR #60 (pet-profile edit-cancel via
close) and PR #153 (pet-profile delete outside-cancel). Scenario:
create pet via UI (fake data, guest) → open edit sheet → rename pet →
click the backdrop outside the sheet twice, recording honestly whether
each outside click closes the sheet or shows the unsaved-changes
discard warning （還有未儲存的修改 / 繼續編輯 `keepDraft` / 放棄修改
`discardDraft`) → explicitly close the sheet (blur+Esc warning then
`discardDraft`) → reopen edit (name restored to original, proving
unsaved) → rename to a different name → click backdrop twice again
(retry round). Changed names never saved; pet record and localStorage
byte-identical; original name kept; reload same storage, unchanged.
See `evidence/results.txt` for the recorded backdrop outcomes.

Run: `python tests/qa-aries-pet-profile-edit-outside-retry-cancel/test_pet_profile_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
