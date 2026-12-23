# QA: vaccine delete cancel retry (✕ close)

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Vaccine health record (`kind=vaccine`, 2026-12-21, note
`QA原始備註疫苗刪除關閉取消二次`): open edit, arm two-tap delete
(`recordDelete`/`health_records`, armed state force-asserted), press sheet
close ✕ (`.modal-top [data-action=close]`, not Esc, not backdrop) to cancel;
reopen edit (delete entry disarmed again), arm again, ✕ again (retry round).

Finding: ✕ while delete is armed closes the sheet directly with no discard
warning and does not execute the delete, both rounds (390/320). Record
retained, localStorage byte-identical, present after reload, no overflow,
no pageerror.

Distinct from vaccine delete-Esc-retry-cancel (Esc route) and
delete-outside-retry (backdrop route).

WebKit / cloud / real device: NOT_RUN. Overall PARTIAL.
