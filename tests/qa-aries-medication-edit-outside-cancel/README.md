# QA: medication edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #159/item 83 (medication edit Esc-cancel),
PR #171–174/items 95–98 (observation/health/diary/fund edit backdrop
x2) and PR #57 (medication edit-cancel via close button).
Scenario: create pet + active medication course via UI (fake data,
guest) → health screen edit sheet `form[data-form=medicationEdit]` →
change instructions (note) → click the backdrop outside the sheet
twice in a row, recording honestly whether each outside click closes
the sheet or shows the unsaved-changes discard warning.
`medicationEdit` is in the `sheetHasUnsavedChanges` whitelist. Repeat
the whole edit-outside-cancel a second time. Changed note never
saved; course stays active, original note and localStorage
byte-identical; reload same storage, unchanged. See
`evidence/results.txt` for the recorded outcomes/finding.

Run: `python tests/qa-aries-medication-edit-outside-cancel/test_medication_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
