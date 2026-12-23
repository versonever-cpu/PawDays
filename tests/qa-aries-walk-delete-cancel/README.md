# QA item 29: walk/activity delete-cancel keeps the record

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → walk tab → 補登一筆 (manual walk, 25 min, fake note)
→ list row 編輯 (`data-action=activityEdit`; list exposes no direct delete)
→ edit sheet 刪除這筆紀錄 (`data-action=recordDelete`, `walk_sessions`)
→ first tap arms two-tap confirm (再按一次確認刪除，無法復原，
`data-confirm=1`, `.pd-armed`) → Esc cancels/disarm → record still listed,
localStorage byte-identical → reload same storage → record still present.

Run: `python3 test_walk_delete_cancel.py` (Playwright + sandboxed
Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots
`evidence/walk-delete-cancel-{390,320}.png` (upload to Drive
`PawDays 團隊檔案/QA證據/` per team rule).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest
localStorage only). Tap-elsewhere / 5s auto-cancel not exercised.

Verifiers: Nero (main), Uni (second).
