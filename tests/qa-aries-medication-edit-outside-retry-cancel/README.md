# QA: medication edit outside/backdrop retry cancel (item 129)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 99 / PR #175 (medication edit outside x2) and the
delete-outside-retry series: create pet + active medication course via
UI (fake data, guest) → health screen edit sheet
`form[data-form=medicationEdit]` → change instructions → click backdrop
outside twice → explicitly close sheet → reopen edit → change again →
backdrop twice again (retry round), recording honestly whether each
outside click closes the sheet or shows the unsaved-changes warning.
Changed notes never saved; course stays active, original note and
localStorage byte-identical; reload same storage, unchanged. See
`evidence/results.txt` for outcomes/finding.

Run: `python tests/qa-aries-medication-edit-outside-retry-cancel/test_medication_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
