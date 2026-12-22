# PawDays 2026-10-30｜十項前端增量實作與驗證交接

## 邊界與判斷

基準：`develop`、PR #6（Draft）。持有人要求最終版具完整功能；此輪 **僅表示十個前端增量已寫入程式及測試，不等於十個完整模組皆通過上架驗收**。沒有修改 `main`、正式 Supabase、SQL/RLS、真實使用者資料、付費服務。v30/v33 SQL 仍未部署，兩項安全風險及測試條件見 `SECURITY_REVIEW_ACTIONS_20261030.md`；該 SQL lane 交給 Claude，不在這輪碰撞。

### 功能對照（都仍待 Chromium／WebKit 與 iPhone 實測）

| # | 實作增量 | 代碼實際行為 | 主要偽資料測試 |
| --- | --- | --- | --- |
| 1 | 觀察日瀏覽 | 日期選擇、限定原事件日期、可編輯原紀錄 | `tests/test_observation_history_browse.py` |
| 2 | 觀察小時瀏覽 | 依事件當時 UTC offset 轉回原時段，支援小時篩選 | 同上 |
| 3 | 日份量與次數小計 | 依觀察 kind、食物、品牌、單位分組，未知不補零 | 同上及隔離 JS 函式實測 |
| 4 | 食物分類＋品牌 | 單項表單分離兩欄；品牌記於既有 note 控制標頭，不寫 SQL；舊字串不改寫 | `tests/test_diet_brand.py` |
| 5 | 飲食品牌分組報表 | 同類不同品牌分開已知份量與未知紀錄 | `tests/test_observation_history_browse.py` 加上隔離 JS 實測 |
| 6 | 常用觀察範本 | 依本機帳號／毛孩作用域存／移除；不上傳、不改舊紀錄 | `tests/test_quick_observation_templates.py` |
| 7 | 快速再記與復原 | 當前時間建立新 ID、寫入重試保留同 ID、成功可使用現有撤回 | 同上 |
| 8 | 基金流水帳分頁 | 首頁 20 筆逐批載入；總餘額與統計使用全部；跨毛孩重置 | `tests/test_fund_pagination.py` |
| 9 | 自訂基金分類 | 新增、改名以停用舊名保留歷史、開／停用；本機作用域 | `tests/test_custom_fund_categories.py` |
| 10 | CSV 匯出／分享 | 選類別、預覽、同毛孩快照確認、UTF-8 BOM、引號換行與公式注入防護、手機分享 | `tests/test_csv_export.py` |

另外：`sw.js` 離線 shell 快取版本已更新，重新載入時能觸發新版 PWA 快取更新。

## 本輪已實際完成的核查（不能冒稱瀏覽器 E2E）

- 從最新 GitHub `develop` 讀回 `app.js`，以 V8 JavaScript parser 直接解析整份程式：成功（僅語法）。
- 直接執行新 `observationDailyTotals` 函式（合成 150+50 mL、30 g 乾糧、70 g 罐頭、2 次排尿、未知）：項目／單位互不混算；HTML 使用者字串有跳脫。
- 直接執行 `observationSummaryLines` 合成不同品牌：乾糧 A 70 g、乾糧 B 未知、罐頭 C 35 g，未知不補零。
- 直接執行 `csvSafeCell` 與 `csvGenerate`：檢查 = / + / 前置空白後 - / tab 後 @、雙引號、換行、BOM、CRLF、2 MB 限制；全部條件成立。執行環境使用簡單 ByteLength stub，**不是**瀏覽器實際檔案下載證據。
- 直接執行 `fundCategory` 的本機作用域與新增／改名流程：舊 note 保持原樣、跨毛孩及不同帳號取得空設定。
- 從 GitHub 讀回確認六支新 Playwright 測試存在，均加入 `tests/run_all_local.sh`、Chromium／WebKit GitHub CI 命令。這表示測試**已接線，尚無本輪 CI 執行成功證據**。

## 上架前必須繼續完成

1. 在具網路連線及 Playwright 瀏覽器的 CI/本機環境實際執行新六支測試、原有完整 suite、Chromium 與 WebKit；修正所有失敗，不得為求通過而跳過。此對話的程式容器無法 DNS 連接 GitHub，因此無法從此環境抓取原始倉庫運行 Playwright；GitHub 連接器只支援讀寫檔案，不等同測試執行。
2. 需要審查 CSV 部分欄位跨版本相容、舊 food_type 的歷史語義、自訂分類的跨裝置同步缺口；現有自訂分類明確告知只存本機。
3. 正式雲端帳號／兩帳號隔離、Google OAuth 真實 provider、Storage 分享與同步、iPhone PWA 更新、系統分享／下載等仍需要獨立驗收，不能用 guest 模擬取代。
4. PR #6 繼續 Draft，不合併 main；v30/v33 的高優先 SQL 風險在正式部署前須修正、PGlite 負向測試及安全重審；正式資料庫變更需持有人明確授權。
5. 174 項完整上架清單仍維持原待驗收狀態。不要擅自把尚未 E2E 通過的項目改成「已驗收完成」。

## Claude 分工

Claude 繼續 `docs/CLAUDE_WORK_ORDER_20261030.md` 的封存快照契約、review-only SQL、PGlite 偽資料驗證，加上本輪 PR #6 評論的 v30 直接寫入帳本風險／v33 等筆數刪除指紋風險。此次 GPT 主要改 `app.js`、`sw.js`、前端測試與 CI，Claude 在並行前應讀最新 head，避免覆寫上述檔案。不得聲稱未看見 GitHub commit 就代表 Claude 沒有工作。
