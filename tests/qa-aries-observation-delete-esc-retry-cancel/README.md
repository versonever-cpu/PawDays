# QA: observation delete Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Appetite observation (status=left, 罐頭, 60g, original note `QA原始備註食慾刪除Esc二次取消`): round 1 open edit sheet → 撤回這筆紀錄 → withdraw confirmation (`form[data-form=observationDelete]`) → Esc; close sheet, reload with same storage; round 2 (retry) reopen edit → delete confirmation again → Esc again. Distinct from PR #127 delete Esc ×2 in same session (finished/乾糧/80g).

Finding: Esc closes the withdraw confirmation in both rounds; record retained (`deleted_at` null), localStorage byte-identical, present after reload, no horizontal overflow/pageerror.

WebKit/cloud/real device: NOT_RUN. Overall PARTIAL.
