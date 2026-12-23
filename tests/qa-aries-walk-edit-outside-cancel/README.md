# QA: walk edit outside/backdrop cancel x2 (item 107)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

A manual walk record (25 min, note `QA原始備註散步編輯點外取消`,
stored in `walk_sessions`) is opened via walk list 編輯
(`activityEdit`) → `form[data-form=activityEdit]`. The note is
changed to `QA不應儲存的散步點外備註修改`, then the backdrop
outside the sheet is clicked twice; the whole round is repeated
twice. Each outside click's outcome (sheet closed? discard warning
shown?) is recorded honestly in `evidence/results.txt`.

`activityEdit` is not in the `sheetHasUnsavedChanges` whitelist
(`activityManual` is; item 91/PR #167 found Esc closes the dirty
sheet with no discard warning, same class as item 88 supply). This
test records whether backdrop clicks behave the same. The changed
note must never be saved either way.

Distinct from PR #167 walk edit Esc-cancel (35 min), PR #105 walk
delete-cancel, PR #124 walk delete-confirm-cancel, PR #138 walk
delete Esc-cancel x2 (long walk), PR #152 walk delete
outside-cancel x2 (short walk), PR #171–#182 edit backdrop x2
series.

Run: Chromium 390/320, fake guest data, localStorage byte-identical
and unchanged after same-storage reload. WebKit / cloud / real
device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/walk-edit-outside-cancel-390.png` / `-320.png`.
