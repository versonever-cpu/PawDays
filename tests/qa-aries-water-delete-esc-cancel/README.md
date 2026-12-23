# QA water delete Esc cancel (item 64)

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data only, no product code change.

Water record (kind=water, status=more, 500 mL) → edit sheet 「撤回這筆紀錄」 (`data-action=observationDelete`) → confirm modal (`form[data-form=observationDelete]`). Esc cancels twice (reopen confirm, Esc again); distinct from PR #109 cancel button and PR #126 Esc/backdrop 260 mL. Record kept, localStorage byte-identical, present after same-storage reload, no horizontal overflow, no pageerror.

WebKit / cloud / real device: NOT_RUN.
