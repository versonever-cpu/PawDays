# QA: pet profile edit Esc cancel x2 (item 92)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

The saved pet `QA原始寵物編輯Esc取消` is renamed to
`QA不應儲存的寵物名稱修改` in `form[data-form=petEdit]` `[name=name]`
(form in the `sheetHasUnsavedChanges` whitelist) and cancelled with
Escape twice (edit → rename → Esc → unsaved warning → Esc again,
warning kept → `discardDraft`; reopen and repeat). Discard-warning
behaviour (focused-field Esc vs blur+Esc, or direct close with no
warning) is recorded as-is in `evidence/results.txt`.

Distinct from PR #60 pet-profile edit-cancel via close button and
the pet-profile delete variants (PR #106/#125/#139/#153).

Run: Chromium 390/320, fake guest data, pet record and localStorage
byte-identical, original name kept on home, unchanged after
same-storage reload. WebKit / cloud / real device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/pet-profile-edit-esc-cancel-390.png` / `-320.png`.
