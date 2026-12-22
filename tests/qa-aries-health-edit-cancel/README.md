# QA: health weight edit-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a weight record 4.50 kg via UI → open edit, change to
9.90 kg and edit the note → close the modal and discard changes →
weight/note/display unchanged, localStorage byte-identical → reload with
same storage, still 4.50 kg.

Run: `python tests/qa-aries-health-edit-cancel/test_health_edit_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in `evidence/results.txt`;
screenshots kept locally (snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
