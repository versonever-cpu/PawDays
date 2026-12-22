# QA: medication course edit-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create an active medication course via UI → open edit, rename it
and mark it ended (`active=no`) → close the modal and discard changes →
course stays active with original name, localStorage byte-identical →
reload with same storage, still active.

Run: `python tests/qa-aries-medication-edit-cancel/test_medication_edit_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in `evidence/results.txt`;
screenshots kept locally (snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
