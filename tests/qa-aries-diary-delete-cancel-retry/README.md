# QA diary delete-cancel-retry（✕取消）

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`，app.js SHA-256 `922b9bbe7287dc8dd92356cbd6d1c092707021f15c43f2c32291959bd1fe3ad1`
- 範圍：活潑日記（假資料 guest，備註 `QA原始備註日記刪除關閉二次取消`）兩輪 arm 刪除確認後按 sheet 關閉鈕 ✕（`.modal-top [data-action=close]`，非 Esc、非 backdrop）取消；兩輪間重開編輯（刪除入口回復 disarmed）。
- Finding：刪除 armed 狀態下按 ✕，兩輪皆直接關閉 sheet、完全無未儲存／放棄警告，且不執行刪除，outcomes `[(False,0),(False,0)]`（390/320 皆然）。
- 結果：Chromium 390/320 PASS（紀錄保留、localStorage byte-identical、同 storage reload 不變、無水平溢出、無 pageerror）；整體 PARTIAL（WebKit／雲端／真機 NOT_RUN）。
- 區別：diary delete-Esc-retry（Esc 路線）、delete-outside-retry（backdrop 路線）。
- 檔案：`test_diary_delete_cancel_retry.py`、`README.md`、`evidence/results.txt`（截圖另附 evidence/）。
