# PawDays｜Claude 分工工作單：寵物群組後續與資料安全（2026-10-30）

**狀態**：供持有人轉交 Claude，非自動派工。**基準**：`develop` commit `4112328d0f0ce3e09c174eb99aef32e1d0fe3fd3`，PR #6 Draft；執行前務必重新讀取最新 develop（本 SHA 會變）。
規範：`AGENTS.md`、`docs/COMPLETE_LAUNCH_CHECKLIST.md`、`docs/LANE_24_PET_GROUPS.md`、`docs/SECURITY_REVIEW_ACTIONS_20261030.md`。所有偽資料留本機或 CI；只推 develop；不動 main、真實資料、不套未授權正式 SQL、不花錢、不自動發布。

## 2026-10-30 整合驗證節點（後續開發請先讀）

- 截至程式提交 `20309b4ef560c93ecda101e07da3ef18e5a7b615`，GitHub Actions [40939992636](https://github.com/versonever-cpu/PawDays/actions/runs/40939992636) 的 **browser-smoke** 與 **Safari-engine mobile testing** 均回報 `success`。是模擬瀏覽器與本機／隔離 schema 檢查，**不是實機 iPhone 或正式 Supabase RLS 的實測**。
- Claude 已提交群組 ZIP v6、共同活動／觀察、首頁群組摘要、群組共同支出備註不截斷，及 v30/v32/v33 的受審 SQL 草案與負向測試。這些項目應以最新程式碼回歸為主，勿重複開發已完成的部分；正式 v30/v32/v33 **尚未套用**。
- GPT/Codex 已提交 CSV 額外可攜欄位（基金分類／純備註、飲食品牌／純備註）、觀察趨勢未知與零值區分、PWA 快取同步更新；基金原生數字鍵盤／整數檢查也已納入此 CI 驗證節點。
- 後續上線仍需可信 Storage 殘留物件清理者、正式 RLS／跨帳號驗證、OAuth 帳號綁定安全與 iPhone 真機流程。PR #6 保持 Draft；main、不含測試的正式資料及付費服務均不可更改。
- 這份文件是協作交接，不會自動將工作派送至另一個 Claude 會話。持有人可提供同一 GitHub 文件連結。

## Claude 獨立負責（依依賴順序，不因「看過測試」就宣稱功能完成）

1. **PD-24 群組 ZIP**：將群組與成員寫入完整 guest ZIP，明確版本與 manifest；ZIP 還原先校驗所有群組中的 pet_id 均屬於備份，超限／重複名稱／破損／不完整 ZIP 全部拒絕且整批不覆寫。不可影響 v1–v4 舊備份、照片或已存在個別紀錄。不要把冪等批次 ledger 寫進 ZIP。
2. **共同散步**：一個群組操作為每隻成員建立獨立散步紀錄；明確開始／暫停／結束、時間來源，防重新整理或跨帳號／毛孩誤歸屬；與既有單隻散步計時器共存。
3. **共同觀察**：類型、食量／飲水、排泄、嘔吐等對每隻成員分別落筆；依現有記錄 schema 驗證，保留未知單位不填零；醫療／用藥不得群組一鍵打卡。
4. **首頁群組切換**：明確顯示對幾隻毛孩執行，完成中的已存紀錄歸屬清楚；今日待辦／提醒只能聚合展示，不能重複建立群組提醒。
5. **群組身份與競態**：本機 guest key、切換帳號清理、刪寵後成員引用、連續點擊同 batch、開表單後成員改變、寫入失敗回滾、重新登入不混帳號。所有流程需 Chromium 與 WebKit 負向測試。
6. **雲端 v32 規格與串接預備**：SQL 草案、RLS、同主人群組／成員驗證與全有或全無 RPC 繼續隔離測試；正式庫未獲操作確認前不得套用 v32，也不可把 guest 資料默默搬到帳號。用清楚文字呈現雲端尚未開通。
7. **v30 ledger 安全**：`supabase/patches/v30-offline-op-ledger-approval-required.sql` 目前「client_operations 可由 authenticated 直接 INSERT/DELETE」是待修風險；修補須維持 RPC 的可用性、冪等與雙連線競態，新增直接假造／刪除 ledger 必須失敗的測試。僅在草案及 PGlite，不套正式庫。
8. **v33 安全刪除風險**：`supabase/patches/v33-safe-deletion-approval-required.sql` 同筆數內容變更使預覽指紋不失效、`storage_cleanup_queue` 由 authenticated 直接 DELETE 的風險；建立內容／媒體版本競態測試與可信清理執行者設計，不能把排入 queue 當已刪 Storage。僅隔離環境。
9. **v29 封存一致快照收尾**：現有 `docs/CLAUDE_ARCHIVE_SNAPSHOT_PLAN_20261030.md`、`supabase/drafts/v29-backup-snapshot-review-only.sql`、`tests/check_archive_snapshot_pglite.mjs` 已存在，先對照現況做差異及反向測試，不要重新產生重複草案；正式跨連線 MVCC 待核實。
10. **回歸與交接**：實際跑完整 `tests/run_all_local.sh`，包含新群組、備份、同步、舊資料、照片，並取得新提交對應 GitHub Chromium／Safari WebKit 的通過證據。提交 README/文件紀錄 SHA、幾項測試、哪些未做；直到 iPhone 必要驗收才把手機步驟交持有人。

## 補充靜態檢視發現（請 Claude 在群組工作內自驗）

- `app.js` 的 `fundNote()` 目前對含「分類：」的整段備註使用 `.slice(0,300)`。群組共同支出又在備註前加群組名稱／總額；長備註有被**靜默截斷**的潛在路徑。請測試接近 300 字的群組支出，不得只儲存部分文字；若超過上限，儲存前清楚拒絕並保留表單輸入。共有 helper 若需改動，先與 GPT 的基金區段協調，不要以整支舊版 app.js 覆蓋。
- 群組 ZIP 還原應額外盤點目前只存 localStorage 的自訂基金分類及常用觀察範本：歷史紀錄雖在 ZIP，其管理偏好未必完整復原。先提交可驗證的缺口／資料契約，避免擅自把不同帳號裝置偏好導入別人帳號。

## 與 GPT/Codex 的不可重疊邊界

- **Claude 占用**：寵物群組 UI/資料行為（`app.js` 中 `petGroup`／`group` 專屬區段）、`backup.js`、群組相關測試與文件、v29/v30/v32/v33 SQL 草案及 PGlite 安全測試。必要時新增獨立模組。若修改共用 `app.js`，先拉最新 develop 並只動群組功能，不整支替換舊版。
- **GPT/Codex 占用**：十項既有功能：觀察日期／小時、每日／品牌統計、快速範本及再記／撤回、基金分頁與分類、CSV 安全匯出；相關 `tests/test_observation_history_browse.py`、`tests/test_diet_brand.py`、`tests/test_quick_observation_templates.py`、`tests/test_fund_pagination.py`、`tests/test_custom_fund_categories.py`、`tests/test_csv_export.py`、`tests/test_csv_export_guardrails.py` 和前端 UI 對應區段。
- **共用檔保護**：每次改動前比對最新 develop／commit SHA；不同 commit 只提交自己需要的 hunk。不能以較早的 `app.js`、`tests/run_all_local.sh`、CI、`docs/STATUS.md` 覆蓋新版本；可先交新測試及單獨 patch 再整合。保留 PR #6 Draft，不做強制推送／合 main。
- **測試口徑**：最新 `4112328` 已有成功 GitHub Actions，但不能當作未來修改或真實 iPhone／雲端 RLS 的驗收證據。群組 guest 已做共同日記、共同支出；不要重做已完成項目，應以負向測試補洞。

## 2026-10-30 iPhone 金額鍵盤追加要求

持有人提供真實 Safari 截圖：基金支出點擊畫面上方金額欄時，原自製數字鍵盤被附加在表單最下方，必須向下滑才可輸入。GPT 已在一般基金的新增／編輯／存入／目標欄位修正為原生 `type=number`＋`inputmode=numeric`，透過 `data-native-keypad=1` 讓 `ensureNumpad()` 排除這類欄位；另補純整數輸入檢查。**Claude 在處理共同支出表單 `petGroupFund` 時，也請採同一體驗與對應測試**，勿重新帶入底部自製鍵盤；只能修改群組專屬欄位與測試，先 rebase 最新 develop。請勿觸碰 GPT 的一般基金邏輯或改動正式資料。

## 交付物格式

請回覆：「新的 develop SHA／修改檔案與 commit／逐項結果及失敗重現／Chromium、WebKit、PGlite 實際測試結果／未通過及未獲批准事項」。切勿宣稱已替持有人核准正式資料庫修改、已實測 iPhone，或已派送這份文件給其他 AI。
