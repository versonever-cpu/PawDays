# QA: walk edit outside/backdrop cancel x2, close/reopen retry (item 137)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

A manual walk record (30 min, note `QA原始備註散步編輯點外二次取消`,
stored in `walk_sessions`) is opened via walk list 編輯
(`activityEdit`) → `form[data-form=activityEdit]`. The note is
changed, then the backdrop outside the sheet is clicked twice; the
sheet is explicitly closed, edit reopened (note restored to
original, proving unsaved), changed to a different note, and the
backdrop clicked twice again (retry round). Each outside click's
outcome (sheet closed? discard warning shown?) is recorded honestly
in `evidence/results.txt`.

`activityEdit` is not in the `sheetHasUnsavedChanges` whitelist
(item 91/PR #167 found Esc closes the dirty sheet with no discard
warning). Distinct from item 107/PR #183 walk edit outside x2
(25 min, same note both rounds) and PR #167 walk edit Esc-cancel.
Changed notes must never be saved either way.

Run: Chromium 390/320, fake guest data, localStorage byte-identical
and unchanged after same-storage reload. WebKit / cloud / real
device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/walk-edit-outside-retry-cancel-390.png` / `-320.png`.
