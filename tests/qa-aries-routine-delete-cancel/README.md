# QA: routine delete-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a routine care item (`kind=dental`, title `QA刷牙`,
every 1 day) via UI → open the routine edit sheet → tap
`刪除這個例行照護` (two-tap arm: `data-action=routineDelete`, armed
state force-asserted: `data-confirm=1`, `再按一次確認刪除「QA刷牙」`,
`.pd-armed`) → cancel with Esc (disarmed, original label restored) →
record kept, display unchanged, localStorage byte-identical → reload
with same storage, still present. Tap-elsewhere / 5 s auto-cancel also
exist but are not exercised here.

Run: `python tests/qa-aries-routine-delete-cancel/test.py`
(Chromium, widths 390/320, Asia/Taipei). Results in
`evidence/results.txt`; screenshots
`evidence/routine-delete-cancel-390.png` / `-320.png` kept locally
(snapshot push is UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.

Verifiers: Nero (main), Uni (second).
