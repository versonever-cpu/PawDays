# QA: vaccine delete Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Vaccine health record (`kind=vaccine`, 2026-12-20, note
`QA原始備註疫苗刪除Esc二次取消`): open edit, arm two-tap delete
(`recordDelete`/`health_records`, armed state force-asserted), press Esc to
cancel; close and reopen edit, arm again, Esc again (retry round). Record
retained, localStorage byte-identical, present after reload, no overflow,
no pageerror.

Distinct from vaccine delete-Esc-cancel PR #131 (Esc twice in one sheet).

WebKit / cloud / real device: NOT_RUN. Overall PARTIAL.
