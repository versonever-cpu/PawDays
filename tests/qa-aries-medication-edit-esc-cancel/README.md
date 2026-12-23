# QA: medication course edit Esc-cancel x2 (item 83)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create an active medication course via UI (original
instructions/獸醫指示 note) → open edit, change the instructions →
Escape to cancel (focused-Esc recorded as-is; blur+Esc shows the
unsaved-changes warning, Esc again keeps the warning, `discardDraft`
closes) → reopen and repeat the whole edit/Esc-cancel a second time →
course stays active with original instructions, localStorage
byte-identical → reload with same storage, still unchanged.

Distinct from PR #57 medication edit-cancel via close button (rename +
mark ended) and PR #107 medication delete-cancel (no delete entry).

Finding (recorded as-is, same as items 79–82): Esc while the
instructions field is focused shows no discard warning (form stays,
nothing saved); blur+Esc is required to surface the warning.

Run: `python tests/qa-aries-medication-edit-esc-cancel/test_medication_edit_esc_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in
`evidence/results.txt`; screenshots kept locally / Drive QA證據.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
