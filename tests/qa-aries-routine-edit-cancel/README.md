# QA: routine care edit-cancel does not save

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`

Scenario: create pet → add routine care (dental preset 刷牙， title `QA刷牙`, every 1 day) and save → edit routine, change title and frequency (every 7 weeks) → close modal → discard unsaved changes (discard dialog force-asserted) → routine list still shows original title/frequency, localStorage byte-identical → reload same storage → original routine still present.

Run: `python3 test_routine_edit_cancel.py` (Playwright + sandboxed Chromium, widths 390/320).

Evidence: `evidence/results.txt`; screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` per team rule (Chrome, per Verso 2026-12-22 instruction).

Not verified: WebKit NOT_RUN, cloud NOT_RUN, real device NOT_RUN (guest localStorage only).

Verifiers: Nero (main), Uni (second).
