# QA: grooming edit Esc cancel x2 (item 89)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Grooming is diary-backed (`groomingMenu` → `groomingDiary` 刷牙,
note prefix `美容／護理｜刷牙`, stored in `diary_entries`). Editing
uses `form[data-form=diaryEdit]` (in `sheetHasUnsavedChanges`
whitelist). The note is changed to `QA不應儲存的美容備註修改` and
cancelled with Escape twice (edit → change → Esc → unsaved warning →
Esc again, warning kept → `discardDraft`; reopen and repeat).

Finding: Esc while the note field is focused shows no discard warning
(form stays, nothing saved); blur+Esc shows 「還有未儲存的修改」
(繼續編輯／放棄修改）. Same as items 79–87.

Distinct from PR #70 grooming edit-cancel via close, PR #136 grooming
delete Esc x2 (combing), PR #150 grooming delete outside-cancel
(nail trim).

Run: Chromium 390/320, fake guest data, localStorage byte-identical
and unchanged after same-storage reload. WebKit / cloud / real
device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/grooming-edit-esc-cancel-390.png` / `-320.png`.
