# QA: vaccine edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #162 (vaccine edit Esc-cancel), PR #171–#177
(edit backdrop x2 series), PR #66 (vaccine edit-cancel via close
button) and PR #145 (vaccine delete tap-outside x2). Scenario:
create pet + vaccine health record via UI (fake data, guest,
kind=vaccine, 2026-12-18, original note) → health screen edit sheet
`form[data-form=healthEdit]` → change note → click backdrop outside
the sheet twice, whole round repeated twice. `healthEdit` is in
the `sheetHasUnsavedChanges` whitelist. Finding: backdrop click
twice neither closes the dirty edit sheet nor shows any discard
warning (form stays, nothing saved); blur+Esc warning then
`discardDraft` is needed to leave. Changed note never saved;
record and localStorage byte-identical; reload same storage,
unchanged.

Run: `python tests/qa-aries-vaccine-edit-outside-cancel/test_vaccine_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
