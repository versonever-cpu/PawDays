# QA: walk edit Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Manual walk 40 min, note `QA原始備註散步編輯Esc二次取消`. Round 1: edit note via walk list 編輯 (`form[data-form=activityEdit]`), change note, Esc. Reopen — note restored to original (unsaved). Round 2: change to a different new note, Esc again.

Finding (recorded as-is): `activityEdit` is not in the `sheetHasUnsavedChanges` whitelist, so Esc closes the dirty edit sheet directly with no discard warning in both rounds; changes not saved. Distinct from PR #167 same-value Esc x2.

Run: `python3 test_walk_edit_esc_retry_cancel.py` (Playwright + sandboxed Chromium, proxy env unset). Results in `evidence/results.txt`, screenshots `evidence/walk-edit-esc-retry-cancel-{390,320}.png`.

Overall PARTIAL: WebKit / cloud / real device NOT_RUN.
