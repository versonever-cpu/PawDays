# QA 自訂追蹤刪除 Esc 取消（第58件）

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Scope: lock 三檔（本 test、README、evidence/results.txt），不改產品碼，假資料 guest
- 區隔：PR #101 關閉 X；PR #120 Esc/backdrop 兩種確認；本件睡眠追蹤 `QA睡眠追蹤` 7.5 小時紀錄撤回確認 Esc 取消兩次
- 驗證：Chromium 390/320，紀錄保留、storage byte-identical、reload 不變
- NOT_RUN：WebKit（binary 不可得）、雲端、真機

Run: `PATH=~/workspace/tools/bin:$PATH ~/workspace/tools/py-venv/bin/python tests/qa-aries-custom-tracker-delete-esc-cancel/test_custom_tracker_delete_esc_cancel.py`（repo root 需 baseline index.html/app.js/style.css）
