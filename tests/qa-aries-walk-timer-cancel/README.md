# QA: walk timer cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a pet → Activity tab, start the walk timer → "取消本次計時"
→ confirm "取消這次計時" → no activity record is created, localStorage gains
nothing (byte-identical), the timer draft key
(`pawdays-activity-draft:…`, present while running) is cleared → reload with
same storage, still no such record and no unfinished-timer banner.

Run: `python tests/qa-aries-walk-timer-cancel/test_walk_timer_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in `evidence/results.txt`;
screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` (snapshot push is
UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
