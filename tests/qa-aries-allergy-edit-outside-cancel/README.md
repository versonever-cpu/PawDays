# QA: allergy edit outside/backdrop cancel x2 (item 110)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Saved allergy text `QA原始過敏雞肉編輯點外取消` (free-text
`[name=allergies]` in `form[data-form=petEdit]`, form in the
`sheetHasUnsavedChanges` whitelist) is edited to
`QA不應儲存的過敏點外文字修改`, then the backdrop outside the sheet is
clicked twice in a row; the round is repeated a second time. Whether
each outside click closes the sheet or shows the unsaved-changes
discard warning is recorded honestly in `evidence/results.txt`
(outcomes `(closed,warning)` per click). Changed text must never be
saved.

Distinct from PR #170 allergy edit Esc-cancel, PR #171–#185 edit
backdrop x2 series, PR #69 allergy edit-cancel via close button and
PR #108 allergy delete-cancel.

Run: Chromium 390/320, fake guest data, pet record and localStorage
byte-identical, original allergy text kept, unchanged after
same-storage reload. WebKit / cloud / real device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/allergy-edit-outside-cancel-390.png` / `-320.png`.
