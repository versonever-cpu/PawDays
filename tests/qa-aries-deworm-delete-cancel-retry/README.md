# QA: deworm delete-cancel-retry (✕ close)

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, guest fake data.

Deworming routine (`kind=deworm`, due 2027-01-22, title `QA驅蟲例行刪除關閉取消二次`) two rounds:
edit → arm two-tap delete (`routineDelete`, armed force-asserted) → press sheet close ✕
(`.modal-top [data-action=close]`, not Esc, not backdrop) → reopen (disarmed) → arm → ✕ again.

Finding: ✕ in armed state closes the sheet directly both rounds with no unsaved/discard
warning and does not execute the delete; record kept, localStorage byte-identical, present
after reload, no horizontal overflow, no pageerror.

Distinct from deworm delete-Esc-retry (Esc route) and delete-outside-retry (backdrop route).

Overall PARTIAL: WebKit / cloud / real device NOT_RUN.

Run: `python3 test_deworm_delete_cancel_retry.py` (Playwright + sandboxed Chromium on PATH).
Evidence: `evidence/results.txt`, `evidence/deworm-delete-cancel-retry-{390,320}.png`.
