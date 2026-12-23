# Walk delete-esc-retry-cancel QA

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Case: 95-minute walk, note `QA原始備註散步刪除Esc二次取消`. Round 1: walk list `activityEdit` sheet, `recordDelete` two-tap arm (force-asserted `data-confirm=1`, 「再按一次確認刪除」, `pd-armed`), then Esc. Close sheet, reopen edit (retry round), arm again, Esc again.

Asserts: record retained both rounds, localStorage byte-identical, present after same-storage reload, no horizontal overflow, no pageerror. Screenshot of round-2 armed state per width in `evidence/`.

Distinct from walk delete-esc-cancel (same sheet Esc ×2 without reopening).

Overall PARTIAL: WebKit / cloud save / real device NOT_RUN.
