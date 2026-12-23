# QA: diary edit Esc retry cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from diary edit-Esc-cancel x2 (same new value both rounds):
here round 1 edits the note to a first new value, Esc-cancels
(focused-Esc no warning; blur+Esc shows 還有未儲存的修改 warning;
second Esc keeps warning; `discardDraft` closes), then reopens
(note back to original, proving unsaved), edits to a different
second new value, and Esc-cancels again the same way. Neither
change saved; entry/localStorage byte-identical; reload unchanged.

Run: `python tests/qa-aries-diary-edit-esc-retry-cancel/test_diary_edit_esc_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
