# QA: walk edit Esc cancel x2 (item 91)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

A manual walk record (35 min, note `QA原始備註散步編輯Esc取消`,
stored in `walk_sessions`) is opened via walk list 編輯
(`activityEdit`) → `form[data-form=activityEdit]`. The note is changed
to `QA不應儲存的散步備註修改` and cancelled with Escape; the whole
edit → change note → Esc cycle is repeated twice.

Finding: `activityEdit` is not in the `sheetHasUnsavedChanges`
whitelist (`activityManual` is, `activityEdit` is not), so Esc while
the note field is focused closes the edit sheet directly with no
discard warning at all (no 「還有未儲存的修改」／繼續編輯／放棄修改）,
same class as item 88 supply form. The changed note is not saved.

Distinct from PR #105 walk delete-cancel, PR #124 walk
delete-confirm-cancel, PR #138 walk delete Esc-cancel x2 (long walk),
PR #152 walk delete outside-cancel x2 (short walk).

Run: Chromium 390/320, fake guest data, localStorage byte-identical
and unchanged after same-storage reload. WebKit / cloud / real
device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/walk-edit-esc-cancel-390.png` / `-320.png`.
