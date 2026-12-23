# QA: deworm delete Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Deworming routine (`kind=deworm`, due 2027-01-22, title
`QA驅蟲例行刪除Esc二次取消`): open edit, arm two-tap delete
(`routineDelete`, armed state force-asserted), press Esc to cancel;
close and reopen edit, arm again, Esc again (retry round). Record
retained, localStorage byte-identical, present after reload, no overflow,
no pageerror.

Distinct from deworm delete-Esc-cancel (Esc twice in one sheet) and
deworm edit-Esc-retry-cancel.

WebKit / cloud / real device: NOT_RUN. Overall PARTIAL.
