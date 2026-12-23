# QA: tooth-brushing routine edit Esc-cancel x2 (item 84)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a tooth-brushing routine (kind=dental) via UI →
open edit, change the title → Escape to cancel (focused-Esc recorded
as-is; blur+Esc shows the unsaved-changes warning, Esc again keeps
the warning, `discardDraft` closes) → reopen and repeat the whole
edit/Esc-cancel a second time → original title kept, localStorage
byte-identical → reload with same storage, still unchanged.

Distinct from PR #64 routine edit-cancel via close button and
PR #147 routine delete tap-outside cancel x2.

Finding (recorded as-is, same as items 79–83): Esc while the title
field is focused shows no discard warning (form stays, nothing
saved); blur+Esc is required to surface the warning.

Run: `python tests/qa-aries-routine-edit-esc-cancel/test_routine_edit_esc_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in
`evidence/results.txt`; screenshots kept locally / Drive QA證據.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
