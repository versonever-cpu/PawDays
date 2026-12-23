# QA 自訂追蹤刪除 Esc 二次取消（retry）

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Scope: lock 三檔（本 test、README、evidence/results.txt），不改產品碼，假資料 guest
- 內容：睡眠追蹤 `QA原始睡眠追蹤刪除Esc二次取消` 6.5 小時紀錄撤回確認，第一輪 Esc 取消、reload 後第二輪重開再 Esc 取消；紀錄保留未撤回
- 區隔：PR #134 同 session Esc×2（`QA睡眠追蹤` 7.5h）；本件兩輪間 reload、不同名稱/值
- 驗證：Chromium 390/320，storage byte-identical、無溢出、無 pageerror
- NOT_RUN：WebKit（binary 不可得）、雲端、真機

Run: `PATH=~/workspace/tools/bin:$PATH ~/workspace/tools/py-venv/bin/python tests/qa-aries-custom-tracker-delete-esc-retry-cancel/test_custom_tracker_delete_esc_retry_cancel.py`（repo root 需 baseline index.html/app.js/style.css）
