# QA routine delete-cancel-retry（✕取消）

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`，app.js SHA-256 `922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1`
- 範圍：剪指甲例行 `QA剪指甲例行刪除關閉取消二次`（kind=nail、2027-01-24，假資料 guest）兩輪 arm 刪除後按 sheet 關閉鈕 ✕（`.modal-top [data-action=close]`，非 Esc、非 backdrop）取消；兩輪間重開（刪除入口回復 disarmed）。
- Finding：刪除 armed 狀態下按 ✕，兩輪皆直接關閉 sheet、完全無未儲存警告，且不執行刪除，outcomes `[(False,0),(False,0)]`（390/320 皆然）。
- 結果：Chromium 390/320 PASS（紀錄保留、localStorage byte-identical、reload 不變、無溢出、無 pageerror）；整體 PARTIAL（WebKit／雲端／真機 NOT_RUN）。
- 區別：routine delete-Esc-retry、delete-outside-retry。
- 檔案：`test_routine_delete_cancel_retry.py`、`README.md`、`evidence/results.txt`（截圖另附 evidence/）。
