# QA item 36: walk timer delete-cancel

Isolated QA (no product code changes). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: create a pet → Activity tab, start the walk timer, advance the clock
65s and pause (`00:01:05`) → "取消本次計時" (`data-action=walkReset`) →
confirm modal "要取消這次計時嗎？" (danger `confirmWalkReset`, force-asserted)
→ cancel the deletion via "保留計時" (`[data-keep-walk]`) → timer seconds
and draft key (`pawdays-activity-draft:…`) kept, localStorage
byte-identical, no `walk_session` created → reload with same storage, the
unfinished-timer banner still shows `00:01:05` paused with a resume button.

Run: `python tests/qa-aries-walk-timer-delete-cancel/test_walk_timer_delete_cancel.py`
(Chromium, widths 390/320, Asia/Taipei). Results in `evidence/results.txt`;
screenshots uploaded to Drive `PawDays 團隊檔案/QA證據/` (snapshot push is
UTF-8 text only).

Not verified: WebKit (binary unavailable), cloud save, real device.
Guest localStorage only.
