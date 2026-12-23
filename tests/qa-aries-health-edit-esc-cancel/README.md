# QA: health edit Esc cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #58 (health weight edit-cancel via close button,
4.50 → 9.90) and PR #128 (health delete Esc x2). Scenario: create pet
+ weight record via UI (fake data, guest, 6.25 kg, original note) →
health screen edit sheet `form[data-form=healthEdit]` → change weight
to 8.80 → press Escape. `healthEdit` is in the
`sheetHasUnsavedChanges` whitelist. Finding: Esc while the weight
input is focused shows no warning (form stays, nothing saved); after
blur, Esc shows the unsaved-changes warning （還有未儲存的修改 /
繼續編輯 `keepDraft` / 放棄修改 `discardDraft`) instead of saving;
a second Esc keeps the warning; `discardDraft` closes. Repeat the
whole edit-Esc-cancel a second time. Changed value never saved;
record and localStorage byte-identical; reload same storage,
unchanged.

Run: `python tests/qa-aries-health-edit-esc-cancel/test_health_edit_esc_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
