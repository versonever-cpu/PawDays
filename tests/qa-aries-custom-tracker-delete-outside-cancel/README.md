# QA 自訂追蹤刪除點外取消（第72件）

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`
- Scope: lock 三檔（本 test、README、evidence/results.txt），不改產品碼，假資料 guest
- 區隔：PR #101 關閉 X；PR #120 Esc/backdrop 兩種確認各一次；PR #134 睡眠追蹤 Esc×2；本件體重追蹤 `QA體重追蹤` 5.2 公斤紀錄撤回確認點 backdrop 兩次
- Finding（如實記錄）：兩次點外皆未關閉確認（`dismissed=[False, False]`），紀錄保留，其後 Esc 關閉；與既有 backdrop no-op finding 一致
- 驗證：Chromium 390/320，紀錄保留、storage byte-identical、reload 不變
- NOT_RUN：WebKit（binary 不可得）、雲端、真機

Run: `PATH=~/workspace/tools/bin:$PATH ~/workspace/tools/py-venv/bin/python tests/qa-aries-custom-tracker-delete-outside-cancel/test_custom_tracker_delete_outside_cancel.py`（repo root 需 baseline index.html/app.js/style.css）
