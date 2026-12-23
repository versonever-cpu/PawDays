# QA: grooming delete Esc-cancel x2 (item 60)

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #103 (洗澡 grooming, 5s auto-cancel + tap-elsewhere):
this item is 剪毛美容 Esc-cancel twice (arm → Esc → re-arm → Esc).
Baseline grooming options are only 洗澡/剪指甲/刷牙/梳毛 (no 剪毛 option),
so entry is `groomingMenu` → `groomingDiary` 梳毛, diary form note
`美容／護理｜梳毛 / QA剪毛美容Esc取消不刪除`, stored in `diary_entries`;
delete is two-tap arm (`data-action=diaryDelete` in diaryEdit sheet,
no confirm dialog).

Scenario: create pet → grooming menu → 梳毛 → date 2026-12-21 →
edit sheet → tap delete (armed, force-asserted `data-confirm=1` /
`.pd-armed` / 「再按一次確認刪除日記」) → Esc (disarmed, label restored)
→ re-arm (screenshot armed state) → Esc again → record kept,
localStorage byte-identical, reload still present. Chromium 390/320.

Run: `python3 test_grooming_delete_esc_cancel.py` (sandboxed Chromium,
Asia/Taipei, fixed clock). Screenshots in `evidence/`.

Unverified: WebKit NOT_RUN (no binary here), cloud save/delete NOT_RUN,
real device NOT_RUN (guest localStorage only).
