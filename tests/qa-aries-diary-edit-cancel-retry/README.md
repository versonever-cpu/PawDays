# QA: diary edit cancel retry (close button)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #59 diary edit-cancel (single round), the diary
edit-Esc-retry batch (Escape route) and diary edit-outside-retry
(backdrop route): here the cancel route is the modal close button
(`.modal-top [data-action=close]`, aria-label 關閉） only — no Escape,
no backdrop tap. Round 1 edits the calm-mood diary note to a first new
value, presses ✕ (dirty `diaryEdit` form is whitelisted, so the
還有未儲存的修改 warning appears; `discardDraft` 放棄修改 closes), then
reopens (note back to original, proving unsaved), edits to a different
second new value, and close-cancels again the same way. Neither change
saved; entry/localStorage byte-identical; reload unchanged.

Run: `python tests/qa-aries-diary-edit-cancel-retry/test_diary_edit_cancel_retry.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
