# QA: emergency contact edit Esc cancel x2 (item 90)

Isolated QA, tests only, no product-code change. Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Emergency contact name/phone are edited in the pet profile emergency
fields (`em_contact_name` / `em_contact_phone` in
`form[data-form=petEdit]`, in the `sheetHasUnsavedChanges` whitelist).
The saved contact `QA原始緊急聯絡人編輯Esc取消` / `0912-345-678` is
renamed to `QA不應儲存的緊急聯絡人修改` and cancelled with Escape
twice (edit → change name → Esc → unsaved warning → Esc again,
warning kept → `discardDraft`; reopen and repeat). Discard-warning
behaviour (focused-field Esc vs blur+Esc) is recorded as-is in
`evidence/results.txt`.

Distinct from PR #62 emergency edit-cancel via close button and the
emergency delete variants (PR #104/#123/#137/#151).

Run: Chromium 390/320, fake guest data, pet record and localStorage
byte-identical, emergency card keeps original contact, unchanged
after same-storage reload. WebKit / cloud / real device: NOT_RUN.

Evidence: `evidence/results.txt`, screenshots
`evidence/emergency-edit-esc-cancel-390.png` / `-320.png`.
