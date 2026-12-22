# QA: vaccine edit-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a vaccine health record (item `QA綜合疫苗`, date
2026-12-20) via UI → open edit, change item and date → close the modal
and discard changes (discard dialog force-asserted) → item/date/display
unchanged, localStorage byte-identical → reload with same storage,
still original.

Run: `python tests/qa-aries-vaccine-edit-cancel/test_vaccine_edit_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in `evidence/results.txt`;
screenshots `evidence/vaccine-edit-cancel-390.png` / `-320.png` kept
locally (snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
