# QA: deworm edit cancel retry (close button)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from the deworm edit-Esc-retry batch (Escape route) and
deworm edit-outside-retry (backdrop route): here the cancel route is
the modal close button (`.modal-top [data-action=close]`, aria-label
關閉) only — no Escape, no backdrop tap. Round 1 edits the deworming
routine (kind=deworm) title to a first new value, presses ✕ (dirty
`routine` form is whitelisted, so the 還有未儲存的修改 warning
appears; `discardDraft` 放棄修改 closes), then reopens (title back to
original, proving unsaved), edits to a different second new value, and
close-cancels again the same way. Neither change saved;
record/localStorage byte-identical; reload unchanged.

Run: `python tests/qa-aries-deworm-edit-cancel-retry/test_deworm_edit_cancel_retry.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
