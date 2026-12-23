# QA item 124: water delete outside/backdrop retry cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from item 78/PR #154 (water 180 mL, backdrop x2 in a single
open), PR #109 (cancel button), PR #126 (260 mL, Esc + single
backdrop) and PR #140 (500 mL, Esc x2). Scenario: create pet + water
record via UI (fake data, guest, `kind=water`, `status=less`,
240 mL) → health screen edit sheet → `data-action=observationDelete`
（撤回這筆紀錄） → confirmation modal
`form[data-form=observationDelete]` → click backdrop outside the
sheet twice in a row, recording honestly whether each click
dismisses the confirmation; Esc-close if still open, reopen the
confirmation and repeat the double outside click (retry round).
Record kept either way, `localStorage` byte-identical; reload same
storage, unchanged.

Run: `python tests/qa-aries-water-delete-outside-retry-cancel/test_water_delete_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud delete/save, real
device. Guest localStorage only.
