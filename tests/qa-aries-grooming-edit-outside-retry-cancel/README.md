# QA: grooming edit outside/backdrop retry cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Grooming is diary-backed (`groomingMenu` → `groomingDiary` 梳毛 →
`form[data-form=diary]`, note prefix `美容／護理｜梳毛`; editing uses
`form[data-form=diaryEdit]`, in the `sheetHasUnsavedChanges`
whitelist). Distinct from item 105/PR #181 (bath grooming edit
outside x2, same new note both rounds), grooming edit Esc-cancel
(toothbrushing) and PR #70 (grooming edit-cancel via close).
Scenario: create pet + brushing grooming entry via UI (fake data,
guest, original note `QA原始備註美容編輯點外二次取消`) → edit note →
click backdrop outside the sheet twice → explicitly close and reopen
the edit sheet (note must have reverted, proving nothing saved) →
change to a different note → click backdrop twice again (retry
round). Finding is recorded honestly in `evidence/results.txt`.
Changed notes never saved; original entry and localStorage
byte-identical; reload same storage, unchanged.

Run: `python tests/qa-aries-grooming-edit-outside-retry-cancel/test_grooming_edit_outside_retry_cancel.py`
(Chromium 390/320, Asia/Taipei). Results `evidence/results.txt`.

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
