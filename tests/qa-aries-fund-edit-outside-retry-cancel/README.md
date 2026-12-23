# QA item 128 — fund edit outside/backdrop retry cancel

Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
(app.js SHA-256 `922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1`).
Chromium (sandboxed) 390/320, Asia/Taipei, fake guest data only.
No product code changed.

## Scenario

Distinct from item 98 / PR #174 (fund edit outside x2, same amount
both rounds) and fund edit Esc-cancel:

1. Create fund deposit NT$3,000 (note `QA原始備註基金編輯點外二次取消`).
2. Open edit (`form[data-form=fundEdit]`), change amount to 3,500.
3. Click backdrop outside the sheet twice; record honestly whether
   each click closes the sheet or shows the discard warning.
4. Close the sheet (blur + Esc warning, then discardDraft).
5. Reopen edit — amount must be back to 3,000 (previous change
   unsaved) — change to 3,800, click backdrop twice again (retry).
6. Assert original record/balance kept, localStorage byte-identical,
   unchanged after reload, no horizontal overflow, no pageerror.

## Result

Body PASS at 390 and 320; overall PARTIAL.

Finding: all four backdrop clicks (both rounds, both widths) did
**not** close the dirty edit sheet and showed **no** discard
warning — outcomes `(closed,warning)=[[(False,0),(False,0)],[(False,0),(False,0)]]`.
Changed amounts were never saved; leaving required blur + Esc
warning then discardDraft.

WebKit: NOT_RUN (binary unavailable in this environment).
Cloud save / real device: NOT_RUN (guest localStorage only).

## Files

- `test_fund_edit_outside_retry_cancel.py`
- `README.md`
- `evidence/results.txt` (screenshots `fund-edit-outside-retry-cancel-390.png` / `-320.png` uploaded to Drive QA證據 separately)
