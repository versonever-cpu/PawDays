# QA: custom-tracker edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #161 (sleep tracker edit Esc-cancel), PR #171–#176
(observation/health/diary/fund/medication/routine edit backdrop x2),
PR #65 (custom-tracker edit-cancel via close button) and
PR #134/#148 (tracker delete Esc/outside). Scenario: create pet +
water-intake tracker `QA飲水量追蹤` (unit mL, record 250, fake data,
guest) → edit sheet `form[data-form=customDefinition]` → change name
only → click the backdrop outside the sheet twice in a row, recording
honestly whether each outside click closes the sheet or shows the
unsaved-changes discard warning （還有未儲存的修改 / 繼續編輯 `keepDraft` /
放棄修改 `discardDraft`). Repeat the whole edit-outside-cancel a second
time. Changed name never saved; localStorage + custom-tracker snapshot
byte-identical; reload same context, unchanged.
See `evidence/results.txt` for the recorded backdrop outcomes.

Run: `python tests/qa-aries-custom-tracker-edit-outside-cancel/test_custom_tracker_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest local only; custom trackers local IndexedDB.
