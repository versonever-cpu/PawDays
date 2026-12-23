# QA: grooming edit outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Grooming is diary-backed (`groomingMenu` → `groomingDiary` 洗澡 →
`diary_entries`, note prefix 美容／護理｜洗澡）. Distinct from
PR #165 (toothbrushing grooming edit Esc-cancel), PR #171–#180
(edit backdrop x2 series), PR #70 (grooming edit-cancel via close)
and PR #150 (nail-trim grooming delete outside-cancel). Scenario:
create pet + bath grooming entry via UI (fake data, guest, original
note) → edit sheet `form[data-form=diaryEdit]` (in
`sheetHasUnsavedChanges` whitelist) → change note only → click the
backdrop outside the sheet twice in a row, recording honestly
whether each outside click closes the sheet or shows the
unsaved-changes discard warning （還有未儲存的修改 / 繼續編輯
`keepDraft` / 放棄修改 `discardDraft`). Repeat the whole
edit-outside-cancel a second time. Changed note never saved; entry
and localStorage byte-identical; reload same storage, unchanged.
See `evidence/results.txt` for the recorded backdrop outcomes.

Run: `python tests/qa-aries-grooming-edit-outside-cancel/test_grooming_edit_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
