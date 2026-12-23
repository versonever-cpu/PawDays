# QA: fund edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #158/item 82 (medical expense NT$1,200 edit
Esc-cancel), PR #171/item 95 (observation edit backdrop x2),
PR #172/item 96 (health edit backdrop x2), PR #173/item 97 (diary
edit backdrop x2) and PR #56 (fund edit-cancel via close button).
Scenario: create pet + fund deposit NT$2,000 via UI (fake data,
guest) → fund screen edit sheet `form[data-form=fundEdit]` → change
amount to NT$2,500 → click the backdrop outside the sheet twice in a
row, recording honestly whether each outside click closes the sheet
or shows the unsaved-changes discard warning. `fundEdit` is in the
`sheetHasUnsavedChanges` whitelist. Repeat the whole
edit-outside-cancel a second time. Changed amount never saved;
record, balance and localStorage byte-identical; reload same
storage, unchanged. See `evidence/results.txt` for the recorded
outcomes/finding.

Run: `python tests/qa-aries-fund-edit-outside-cancel/test_fund_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
