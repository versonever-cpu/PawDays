# QA: observation delete-cancel-retry (✕ cancels withdraw confirmation, twice)

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Browser: Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T07:35+08:00
- Setup (fake data, guest): single appetite observation, status=left（剩一些）, food_type=濕食, amount=45g, note=`QA原始備註食慾刪除關閉取消二次`
- Route: health → edit observation → 撤回這筆紀錄 → 確認撤回觀察 confirmation → sheet close button ✕ (`.modal-top [data-action=close]`, not Esc, not backdrop) → close sheet, reload with same storage → reopen edit → delete confirmation again → ✕ again (retry)
- Distinct from observation delete Esc-retry (Esc route) and delete-outside-retry (backdrop route).
- Assertions: confirmation form force-asserted each round; after each ✕ the confirmation is gone, record retained (`deleted_at` null), localStorage byte-identical, record present after same-storage reload; no horizontal overflow, no pageerror at either width.
- Finding: ✕ closes the withdraw confirmation both rounds without deleting; record retained.
- Result: body PASS (Chromium 390/320); overall PARTIAL — WebKit NOT_RUN (binary unavailable here), cloud save/delete and real device NOT_RUN (guest localStorage only).

Run: `~/workspace/tools/py-venv/bin/python tests/qa-aries-observation-delete-cancel-retry/test_observation_delete_cancel_retry.py` (with proxy env unset and `~/workspace/tools/bin` on PATH for sandboxed Chromium; app files index.html/app.js/style.css at repo root).
