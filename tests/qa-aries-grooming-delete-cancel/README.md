# QA: grooming delete-cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Shared form note: grooming/bath has no dedicated record type — `groomingMenu`
→ `groomingDiary` opens the diary form (`form[data-form=diary]`) with note
prefix `美容／護理｜洗澡`, stored in `diary_entries`; edit uses
`form[data-form=diaryEdit]`, delete is two-tap arm
(`data-action=diaryDelete`, no confirm dialog).

Scenario: create pet → grooming menu → 洗澡 → date 2026-12-20, note
`美容／護理｜洗澡 / QA原始洗澡不刪除` → edit sheet → tap delete once
(armed, force-asserted `data-confirm=1` / `.pd-armed` / 「再按一次確認刪除日記」)
→ Esc cancel (disarmed, original label restored) → record kept,
localStorage byte-identical, reload still present.

Run: `python3 test_grooming_delete_cancel.py` (Chromium 390/320, sandboxed,
Asia/Taipei, fixed clock). Screenshots in `evidence/`.

Unverified: WebKit NOT_RUN (no binary here), cloud save NOT_RUN, real device
NOT_RUN (guest localStorage only). Tap-elsewhere / 5s auto-cancel not exercised.
