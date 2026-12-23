# QA: allergy edit Esc cancel x2 (item 94)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Saved allergy text `QA原始過敏雞肉編輯Esc取消` (free-text
`[name=allergies]` in `form[data-form=petEdit]`, form in the
`sheetHasUnsavedChanges` whitelist; no separate severity field) is
edited to `QA不應儲存的過敏文字修改` and cancelled with Escape twice
(edit → change → Esc → unsaved warning → Esc again, warning kept →
`discardDraft`; reopen and repeat). Discard-warning behaviour
(focused-field Esc vs blur+Esc, or direct close with no warning) is
recorded as-is in `evidence/results.txt`.

Distinct from PR #69 allergy edit-cancel via close button and
PR #108 allergy delete-cancel.

Run: Chromium 390/320, fake guest data, pet record and localStorage
byte-identical, original allergy text kept, unchanged after
same-storage reload. WebKit / cloud / real device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/allergy-edit-esc-cancel-390.png` / `-320.png`.
