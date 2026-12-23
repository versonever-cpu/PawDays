# QA: observation delete outside/backdrop cancel (vomit)

Item 65 (Aries isolated QA). Baseline develop
`14da2fd6f727c0d43f18afae537049c3e4371e3e`. Tests only, no product
code change. Fake data, guest localStorage only.

Distinct from PR #116 (stool observation, Esc + single backdrop),
PR #127 (appetite, Esc x2) and PR #74/PR #111 (cancel button):
this item uses a vomit observation (`kind=vomit`,
`status=happened`, note `QA嘔吐點外取消不刪除`) and clicks outside
the withdraw confirmation modal (`form[data-form=observationDelete]`,
entry `data-action=observationDelete` 撤回這筆紀錄) on the backdrop,
twice in a row, recording honestly whether each outside click
dismisses the confirmation. The record must be retained either way;
if the backdrop does not dismiss, Esc closes it and the finding is
recorded in `evidence/results.txt`.

Run (Chromium 390/320, sandboxed):

```sh
PATH="$HOME/workspace/tools/bin:$HOME/workspace/tools/node22/bin:$PATH" \
  ~/workspace/tools/py-venv/bin/python \
  tests/qa-aries-observation-delete-outside-cancel/test_observation_delete_outside_cancel.py
```

Asserts per width: confirmation force-asserted （確認撤回觀察／嘔吐／
確認撤回這一筆）, outside click x2, record retained
(`deleted_at` null), localStorage byte-identical, unchanged after
same-storage reload, no horizontal overflow, no pageerror.
Screenshot of the open confirmation per width in `evidence/`.

WebKit / cloud / real device: NOT_RUN.
