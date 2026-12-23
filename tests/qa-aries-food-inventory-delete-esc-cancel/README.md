# QA: 濕糧庫存刪除 Esc 取消（兩次）

- Baseline: develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`，假資料 guest，不改產品碼。
- 與 PR #102 區隔：PR102 單次 Esc、乾糧 30 天／備品 3 包；本件濕糧 `QA濕糧庫存` 14 天／備品 6 包，arm→Esc→re-arm→Esc 取消兩次。
- 入口：用品編輯 sheet 兩段 arm（`data-action=r21SupDel`，「再按一次確認刪除（補貨紀錄也會刪除）」`data-confirm=1`、`.pd-armed` force-assert＋截圖 armed 狀態）。
- 驗證：Chromium 390/320 PASS；紀錄與庫存保留、localStorage byte-identical、同 storage reload 後不變、無水平溢出、無 pageerror。
- NOT_RUN：WebKit（binary 不可得）、雲端儲存／刪除、真機（guest localStorage only）。
- 執行：`python3 test_food_inventory_delete_esc_cancel.py`（需 Playwright + Chromium，repo 根目錄放 index.html/app.js/style.css）。
