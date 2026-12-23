# QA: fund edit Esc cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #56 (fund edit-cancel via close button, deposit
NT$500 → 750/expense) and PR #130 (fund delete Esc x2, deposit).
Scenario: create pet + medical fund expense NT$1,200 via UI (fake
data, guest) → fund screen edit sheet `form[data-form=fundEdit]` →
change amount to NT$1,500 → press Escape. `fundEdit` is in the
`sheetHasUnsavedChanges` whitelist. Finding: Esc while the amount
field is focused shows no warning (form stays, nothing saved); after
blur, Esc shows the unsaved-changes warning （還有未儲存的修改 /
繼續編輯 `keepDraft` / 放棄修改 `discardDraft`) instead of saving; a
second Esc keeps the warning; `discardDraft` closes. Repeat the whole
edit-Esc-cancel a second time. Changed amount never saved; record,
balance and localStorage byte-identical; reload same storage,
unchanged.

Run: `python tests/qa-aries-fund-edit-esc-cancel/test_fund_edit_esc_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
