# QA item 62: long-distance walk delete Esc-cancel twice keeps the record

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → walk tab → 補登一筆 (manual walk, 180 min, fake
note `QA長距離散步8公里Esc取消不刪除`; manual activity form has no
distance field, so 8 km is carried in the note) → list row 編輯
(`data-action=activityEdit`; list exposes no direct delete) → edit sheet
刪除這筆紀錄 (`data-action=recordDelete`, `walk_sessions`) → Esc cancel
twice (arm → Esc → re-arm → Esc; armed state `再按一次確認刪除，無法復原`,
`data-confirm=1`, `.pd-armed` force-asserted) → record still listed,
localStorage byte-identical → reload same storage → record still present.

Distinct from PR #105 (25-min walk, single Esc) and PR #124 (5-second
auto-cancel + tap-elsewhere).

Run: `python3 test_walk_delete_esc_cancel.py` (Playwright + sandboxed
Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots
`evidence/walk-delete-esc-cancel-{390,320}.png` (armed state; upload to
Drive `PawDays 團隊檔案/QA證據/` per team rule).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest
localStorage only).

Verifiers: Nero (main), Uni (second).
