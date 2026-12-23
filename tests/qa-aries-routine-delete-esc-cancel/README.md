# QA: routine delete Esc-cancel (nail trim, Esc x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #100 (dental routine Esc): nail-trim routine
`QA剪指甲例行` (`kind=nail`), next date 2027-01-10, Esc-cancel twice
(arm → Esc → re-arm → Esc).

Scenario: create nail routine via UI → routine edit sheet → tap
`刪除這個例行照護` (two-tap arm: `data-action=routineDelete`, armed
force-asserted `data-confirm=1`, `再按一次確認刪除「QA剪指甲例行」`,
`.pd-armed`, screenshot armed state) → Esc disarms, original label
restored → repeat once → record kept, localStorage byte-identical →
reload same storage, still present.

Run: `python tests/qa-aries-routine-delete-esc-cancel/test_routine_delete_esc_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in
`evidence/results.txt`; screenshots
`evidence/routine-delete-esc-cancel-390.png` / `-320.png` kept locally
(snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save/delete, real
device. Guest localStorage only.

Verifiers: Nero (main), Uni (second).
