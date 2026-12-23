# QA: food delete Esc-retry-cancel

Isolated QA (tests only, no product code change) for PawDays baseline
develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`.

Scenario: dry-food inventory item `QA原始乾糧刪除Esc二次取消`
(kind=food, 38 days, 5 spare packs, fake guest data). Round 1 opens the
supply edit sheet, arms the two-tap delete (`data-action=r21SupDel`,
force-assert `data-confirm=1` / 「再按一次確認刪除（補貨紀錄也會刪除）」 /
`pd-armed`), then presses Esc. The sheet is closed, edit reopened,
delete re-armed, and Esc pressed again (retry round). The item must be
kept, localStorage byte-identical, and present after reload with the
same storage.

Distinct from food delete-Esc-cancel (same sheet arm→Esc→re-arm→Esc)
and food delete-outside-retry-cancel (backdrop clicks).

Run (Chromium 390/320, sandboxed):

```sh
PATH="$HOME/workspace/tools/bin:$HOME/workspace/tools/node22/bin:$PATH" \
  ~/workspace/tools/py-venv/bin/python tests/qa-aries-food-delete-esc-retry-cancel/test_food_delete_esc_retry_cancel.py
```

Evidence: `evidence/results.txt`,
`evidence/food-delete-esc-retry-cancel-390.png`,
`evidence/food-delete-esc-retry-cancel-320.png`.
WebKit / cloud / real device: NOT_RUN.
