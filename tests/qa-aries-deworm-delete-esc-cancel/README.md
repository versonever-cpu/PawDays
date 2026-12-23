# QA: deworm delete Esc-cancel (external, Esc x2)

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Distinct from PR #99 (single Esc, `QA原始驅蟲藥`): external deworm
`QA體外驅蟲滴劑`, next date 2027-04-15, Esc-cancel twice
(arm → Esc → re-arm → Esc).

Scenario: create deworm routine (`kind=deworm`) via UI → routine edit
sheet → tap `刪除這個例行照護` (two-tap arm: `data-action=routineDelete`,
armed force-asserted `data-confirm=1`,
`再按一次確認刪除「QA體外驅蟲滴劑」`, `.pd-armed`, screenshot armed state)
→ Esc disarms, original label restored → repeat once → record kept,
localStorage byte-identical → reload same storage, still present.

Note: deworm shares routine-care form (`form[data-form=routine]`);
external/internal is not a separate field — title carries 體外.
Distinct kind `deworm` asserted on create and edit.

Run: `python tests/qa-aries-deworm-delete-esc-cancel/test_deworm_delete_esc_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in
`evidence/results.txt`; screenshots
`evidence/deworm-delete-esc-cancel-390.png` / `-320.png` kept locally
(snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save/delete, real
device. Guest localStorage only.

Verifiers: Nero (main), Uni (second).
