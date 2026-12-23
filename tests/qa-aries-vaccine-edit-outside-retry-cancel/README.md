# QA: vaccine edit outside/backdrop retry cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 102/PR #178 (vaccine edit backdrop x2, two rounds
same changed note), PR #162 (vaccine edit Esc-cancel), PR #66
(vaccine edit-cancel via close button) and PR #145 (vaccine delete
tap-outside x2). Scenario: create pet + vaccine health record via UI
(fake data, guest, kind=vaccine, 2026-12-19, original note) → health
screen edit sheet `form[data-form=healthEdit]` → change note → click
backdrop outside the sheet twice → close sheet (blur+Esc warning then
`discardDraft`) → reopen edit (note back to original, proving
unsaved) → change to a different new note → click backdrop twice
again (retry round). `healthEdit` is in the
`sheetHasUnsavedChanges` whitelist. Finding: four backdrop clicks
neither close the dirty edit sheet nor show any discard warning
(form stays, nothing saved); blur+Esc warning then `discardDraft`
is needed to leave. Changed notes never saved; record and
localStorage byte-identical; reload same storage, unchanged.

Run: `python tests/qa-aries-vaccine-edit-outside-retry-cancel/test_vaccine_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
