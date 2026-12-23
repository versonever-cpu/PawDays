# QA item 121 — emergency-contact delete outside/backdrop retry cancel

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
(app.js SHA-256 `922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1`).

Distinct from item 75 emergency delete-outside (sheet-title click ×2,
reopen only if dismissed, Esc cleanup), emergency delete
confirm-cancel / Esc-cancel, and items 111–120 delete-outside-retry:
a starred first contact plus a non-starred second contact
(`QA非星號點外二次取消`, 0912-333-333) is created via UI; the second
contact's inline delete confirmation (`[data-r17-confirm]` +
`r17ContactDelNow`, force-asserted with name + 確定刪除） receives two
backdrop/outside clicks in a row per round; the sheet is then closed,
contacts and confirmation reopened, and the double backdrop click
repeated (retry round). Each click's effect (confirm open?, sheet
open?) is recorded honestly in `evidence/results.txt`. Both contacts
must be retained, localStorage byte-identical, unchanged after reload
with same storage.

Chromium (sandboxed) 390/320, fake guest data only.
WebKit / cloud / real device: NOT_RUN.

Run: `python test_emergency_delete_outside_retry_cancel.py` from repo
root with Playwright + Chromium on PATH; writes `evidence/results.txt`
and `evidence/emergency-delete-outside-retry-cancel-{390,320}.png`.
