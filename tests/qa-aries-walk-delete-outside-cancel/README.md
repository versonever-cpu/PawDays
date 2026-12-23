# QA item 76: short walk delete outside-cancel twice keeps the record

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → walk tab → 補登一筆 (manual walk, 15 min, fake
note `QA短散步15分點外取消不刪除`) → list row 編輯
(`data-action=activityEdit`; list exposes no direct delete) → edit sheet
刪除這筆紀錄 (`data-action=recordDelete`, `walk_sessions`) → tap
elsewhere (modal title) twice (arm → tap elsewhere → re-arm → tap
elsewhere; armed state `再按一次確認刪除，無法復原`, `data-confirm=1`,
`.pd-armed` force-asserted) → record still listed, localStorage
byte-identical → reload same storage → record still present.

Distinct from PR #105 (25-min walk, single Esc), PR #124 (5-second
auto-cancel + tap-elsewhere once) and PR #138 (180-min long walk,
Esc twice).

Run: `python3 test_walk_delete_outside_cancel.py` (Playwright +
sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots
`evidence/walk-delete-outside-cancel-{390,320}.png` (armed state; upload
to Drive `PawDays 團隊檔案/QA證據/` per team rule).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest
localStorage only).

Verifiers: Nero (main), Uni (second).
