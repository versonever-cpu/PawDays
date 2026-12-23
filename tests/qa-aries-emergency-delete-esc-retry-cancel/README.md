# QA: emergency delete Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Starred first contact plus non-starred second contact
(`QA第二聯絡人Esc二次取消`, 0912-444-444): open the second contact's
inline delete confirmation (`[data-r17-confirm]` + `r17ContactDelNow`,
force-asserted), press Esc to cancel; reload with the same storage,
reopen contacts and confirmation, Esc again (retry round). Both
contacts retained, localStorage byte-identical, present after final
reload, no overflow, no pageerror.

Distinct from `qa-aries-emergency-delete-esc-cancel` (Esc twice in one
session) and `qa-aries-emergency-delete-outside-retry-cancel`
(backdrop clicks).

WebKit / cloud / real device: NOT_RUN. Overall PARTIAL.
