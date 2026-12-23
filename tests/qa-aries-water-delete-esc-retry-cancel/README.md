# QA: water delete Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Water observation (kind=water, status=more, 350 mL, original note `QA原始備註飲水刪除Esc二次取消`): round 1 edit sheet → 撤回這筆紀錄 → withdraw confirmation (`form[data-form=observationDelete]`) → Esc; close sheet, reload with same storage; round 2 (retry) reopen edit → delete confirmation again → Esc again. Distinct from water delete-Esc-cancel (500 mL, Esc ×2 same session) and water delete-outside-retry (240 mL, backdrop ×2 per round).

Finding: Esc closes the withdraw confirmation in both rounds; record retained (`deleted_at` null), localStorage byte-identical, present after reload, no horizontal overflow/pageerror.

WebKit/cloud/real device: NOT_RUN. Overall PARTIAL.
