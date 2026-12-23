# QA: observation edit Esc cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #127 (appetite delete/withdraw confirmation Esc x2) and
X-button edit-cancel items. Scenario: create pet + appetite observation
via UI (fake data, guest, `kind=appetite`, `status=left`, 罐頭， 60 g,
original note) → health screen edit sheet
`form[data-form=observation]` → change note only → press Escape.
`observation` is in the `sheetHasUnsavedChanges` whitelist. Finding:
Esc while the note textarea is focused shows no warning (form stays,
nothing saved); after blur, Esc shows the unsaved-changes warning （還有未儲存的修改 / 繼續編輯 `keepDraft` /
放棄修改 `discardDraft`) instead of saving; a second Esc keeps the
warning; `discardDraft` closes. Repeat the whole edit-Esc-cancel a
second time. Changed note never saved; record and localStorage
byte-identical; reload same storage, unchanged.

Run: `python tests/qa-aries-observation-edit-esc-cancel/test_observation_edit_esc_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
