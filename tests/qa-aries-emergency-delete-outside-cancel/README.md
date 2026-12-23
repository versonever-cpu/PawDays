# QA item 75 — emergency-contact delete outside-click cancel ×2

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
(app.js SHA-256 `922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1`).

Distinct from PR #104 (cancel via back-to-list), PR #123 (starred
contact, click elsewhere once + Esc) and PR #137 (non-starred second
contact, Esc ×2): a starred first contact plus a non-starred second
contact (`QA非星號點外取消`, 0912-333-333) is created via UI; the
second contact's inline delete confirmation (`[data-r17-confirm]` +
`r17ContactDelNow`, force-asserted with name + 確定刪除） is clicked
outside (sheet title) twice, recording whether each outside click
dismisses it, then Esc cleanup. Both contacts must be retained,
localStorage byte-identical, unchanged after reload with same storage.

Chromium (sandboxed) 390/320, fake guest data only.
WebKit / cloud / real device: NOT_RUN.

Run: `python test_emergency_delete_outside_cancel.py` from repo root
with Playwright + Chromium on PATH; writes `evidence/results.txt`
and `evidence/emergency-delete-outside-cancel-{390,320}.png`.
