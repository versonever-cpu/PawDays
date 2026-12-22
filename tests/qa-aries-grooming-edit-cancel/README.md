# QA: grooming edit-cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Shared form note: grooming/bath has no dedicated record type — `groomingMenu`
→ `groomingDiary` opens the diary form (`form[data-form=diary]`) with note
prefix `美容／護理｜洗澡`, stored in `diary_entries`; edit uses
`form[data-form=diaryEdit]`.

Scenario: create pet → grooming menu → 洗澡 → date 2026-12-20, note
`美容／護理｜洗澡 / QA原始洗澡紀錄` → edit date to 2026-12-21 and item note to
剪指甲 → close → discard confirmation (force-asserted, 「未儲存」) → discard →
record unchanged, localStorage byte-identical, reload still original.

Run: `python3 test_grooming_edit_cancel.py` (Chromium 390/320, sandboxed,
Asia/Taipei, fixed clock). Screenshots in `evidence/`.

Unverified: WebKit NOT_RUN (no binary here), cloud save NOT_RUN, real device
NOT_RUN (guest localStorage only).
