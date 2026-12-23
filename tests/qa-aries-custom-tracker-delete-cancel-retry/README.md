# QA: custom-tracker delete-cancel-retry (✕ cancels withdraw confirmation, twice)

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Browser: Chromium (sandboxed), widths 390/320, Asia/Taipei, fixed clock 2026-12-24T07:44+08:00
- Setup (fake data, guest): sleep custom tracker `QA原始睡眠追蹤刪除關閉取消二次` (unit 小時), one record 6.5
- Route: custom manager → history → withdraw ask → 撤回這筆紀錄 confirmation (`form[data-form=customState]`) → sheet close button ✕ (`.modal-top [data-action=close]`, not Esc, not backdrop) → reload (new page, same context/storage) → reopen withdraw confirmation → ✕ again (retry)
- Distinct from custom-tracker delete Esc-retry (Esc route) and delete-outside-retry (backdrop route).
- Assertions: confirmation form force-asserted each round; after each ✕ the confirmation is gone, record retained (not withdrawn, no `· 已撤回` in history), localStorage + custom-tracker snapshot byte-identical, record present after reload; no horizontal overflow, no pageerror at either width.
- Finding: ✕ closes the withdraw confirmation both rounds without deleting/withdrawing; record retained.
- Result: body PASS (Chromium 390/320); overall PARTIAL — WebKit NOT_RUN (binary unavailable here), cloud save and real device NOT_RUN (guest local only; custom trackers local IndexedDB).

Run: `~/workspace/tools/py-venv/bin/python tests/qa-aries-custom-tracker-delete-cancel-retry/test_custom_tracker_delete_cancel_retry.py` (with proxy env unset and `~/workspace/tools/bin` on PATH for sandboxed Chromium; app files index.html/app.js/style.css at repo root).
