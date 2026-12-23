# QA: water delete outside/backdrop cancel (x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #109 (cancel button), PR #126 (260 mL, Esc + single
backdrop) and PR #140 (500 mL, Esc x2). Scenario: create pet + water
record via UI (fake data, guest, `kind=water`, `status=more`,
180 mL) → health screen edit sheet → `data-action=observationDelete`
（撤回這筆紀錄） → confirmation modal
`form[data-form=observationDelete]` → click backdrop outside the
sheet. Repeat a second time (reopen if dismissed). Dismissal recorded
as-is (`dismissed=[...]`); record kept either way, Esc closes if
backdrop does not. localStorage byte-identical; reload same storage,
unchanged.

Run: `python tests/qa-aries-water-delete-outside-cancel/test_water_delete_outside_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud delete/save, real device.
Guest localStorage only.
