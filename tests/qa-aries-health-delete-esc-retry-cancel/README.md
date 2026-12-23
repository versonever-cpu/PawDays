# QA: health delete Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Temperature test-kind health record (39.1°C): open edit, arm two-tap delete
(`recordDelete`/`health_records`, armed state force-asserted), press Esc to
cancel; close and reopen edit, arm again, Esc again (retry round). Record
retained, localStorage byte-identical, present after reload, no overflow,
no pageerror.

Distinct from `qa-aries-health-delete-esc-cancel` (Esc twice in one sheet).

WebKit / cloud / real device: NOT_RUN. Overall PARTIAL.
