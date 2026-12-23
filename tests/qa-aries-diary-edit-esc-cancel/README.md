# QA: diary edit Esc cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #59 (diary edit-cancel via close button) and
PR #129 (diary delete Esc x2, mood=other). Scenario: create pet +
happy-mood diary entry via UI (fake data, guest, original note) →
diary screen edit sheet `form[data-form=diaryEdit]` → change note →
press Escape. `diaryEdit` is in the `sheetHasUnsavedChanges`
whitelist. Finding: Esc while the note field is focused shows no
warning (form stays, nothing saved); after blur, Esc shows the
unsaved-changes warning （還有未儲存的修改 / 繼續編輯 `keepDraft` /
放棄修改 `discardDraft`) instead of saving; a second Esc keeps the
warning; `discardDraft` closes. Repeat the whole edit-Esc-cancel a
second time. Changed note never saved; entry and localStorage
byte-identical; reload same storage, unchanged.

Run: `python tests/qa-aries-diary-edit-esc-cancel/test_diary_edit_esc_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
