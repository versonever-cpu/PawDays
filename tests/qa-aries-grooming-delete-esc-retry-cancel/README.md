# QA: grooming delete Esc-retry-cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`,
app.js SHA-256 `922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1`.

Distinct from grooming delete-Esc-cancel (same sheet arm → Esc → re-arm → Esc):
this item is the retry round — round 1 arm → Esc, close the sheet,
reopen edit, round 2 arm → Esc again.

Grooming shares the diary form: `groomingMenu` → `groomingDiary` 洗澡,
diary form note `美容／護理｜洗澡 / QA原始備註美容刪除Esc二次取消`,
date 2026-12-22, stored in `diary_entries`; delete is two-tap arm
(`data-action=diaryDelete` in diaryEdit sheet, no confirm dialog).

Scenario: create pet → grooming menu → 洗澡 → edit sheet → tap delete
(armed, force-asserted `data-confirm=1` / `.pd-armed` /
「再按一次確認刪除日記（照片保留）」, screenshot) → Esc → close sheet →
reopen edit → arm again → Esc again → record kept,
localStorage byte-identical, reload still present. Chromium 390/320.

Run: `python3 test_grooming_delete_esc_retry_cancel.py` (sandboxed Chromium,
Asia/Taipei, fixed clock). Screenshots in `evidence/`.

Unverified: WebKit NOT_RUN (no binary here), cloud save/delete NOT_RUN,
real device NOT_RUN (guest localStorage only).
