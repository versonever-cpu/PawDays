# 資安與正式環境唯讀盤點（Claude，2026-10-30）

範圍：PD-21-02、PD-21-07、PD-21-08 與 Supabase Advisor。**全程沒有修改正式庫或正式服務**，只做唯讀查詢；需要寫入的檢查，都設計成一定會回滾的腳本，等持有人核准後再執行。

## 1. 舊 Edge Function `pawdays-ics`（PD-21-08）✅ 已刪除

> **更新 2026-10-30 00:54**：持有人已在 Dashboard 刪除。`list_edge_functions` 讀回為空清單，專案目前沒有任何 Edge Function。以下是刪除前的盤點紀錄。
- **發現**：`list_edge_functions` 顯示 `pawdays-ics` 狀態為 **ACTIVE**，`verify_jwt=false`，也就是任何人不用登入都能呼叫。`docs/STATUS.md` 寫它「已由持有人處理」，和正式環境的實況不符。
- **內容**：讀取原始碼確認，這是一支無狀態的 .ics 行事曆產生器。它不讀寫資料庫，也沒有使用任何祕密。
- **App 有沒有在用**：在 `app.js`、`index.html`、`sw.js`、`config.js` 都找不到呼叫它的地方，所以停用不會影響功能。
- **風險**：不算高，但屬於不必要的對外介面。
  - 任何人都能用專案的 `supabase.co` 網域，產生帶任意標題、說明、https 連結的行事曆邀請，可能被拿來做釣魚。
  - 被大量呼叫時，會消耗免費方案每月的 Edge Function 呼叫額度。
- **建議**：請持有人到 Supabase Dashboard → Edge Functions，刪除 `pawdays-ics`。連接器沒有刪除 Edge Function 的工具，而且依規定正式服務不能擅自刪除。刪除後我會再唯讀確認一次。

## 2. 祕密與金鑰（PD-21-07）✅
- `config.js` 只有 `sb_publishable_…` 公開金鑰。
- 掃描 develop 全部 379 個 commit 的完整歷史：沒有 `sb_secret_`、Google OAuth 用戶端密鑰（`GOCSPX-`）、私鑰，也沒有任何 JWT 形式的金鑰。
- repo 根目錄的 `PawDays_V2_1_…zip` 解開檢查過：裡面也只有公開金鑰。出現 `service_role` 的地方都是「不要使用」的說明文字。
- 前端已發布檔的祕密掃描由 Grok 的 PR #11（`tests/audit_frontend_privacy.cjs`）負責，這裡不重複做。

## 3. 雙帳號 RLS 實測（PD-21-02）✅ 已在正式資料庫執行，0 越權

> **結果 2026-10-30 00:56**：持有人同意後，經持有人的 Chrome（Claude in Chrome）在 Supabase SQL Editor 執行回滾腳本。回報 `failures: []`；A 帳號在 12 張表都只看得到自己的 1 筆。事後讀回：測試帳號 0 個、測試毛孩 0 隻，業務資料筆數和執行前一致（medications 由 7 變 8，是執行期間持有人自己 App 上的新增，不是測試留下的；測試藥物名稱是 `a`／`b`，已確認不存在）。
> **這次驗證的範圍**：資料庫層的 RLS、外鍵與 storage.objects 政策；身分用 `request.jwt.claims` 模擬。**還沒驗證**：真實登入後經過 Supabase API（PostgREST）和 Storage API 的請求，這部分仍需 iPhone 兩個真實帳號端對端驗收。
> SQL Editor 會自動把這段腳本存成一筆私人查詢「Untitled query」，可以留著重跑，也可以自行刪除，不影響資料。
- 我嘗試在正式庫執行一段一定會回滾的雙帳號測試，連接器跳出確認後被取消，**所以沒有執行**。
- 回頭檢查發現，那段臨時 SQL 本身就有錯誤：觀察紀錄的日期和時間戳記對不上，會違反 `observations_origin_date` 限制而中途失敗。幸好沒有執行。
- 修正後的版本存成 `supabase/checks/rls-two-account-rollback.sql`，並用 `tests/check_rls_rollback_script_pglite.mjs` 先在 PGlite 演練過：
  - 腳本能從頭跑到尾，正確的政策下回報 0 個越權。
  - 跑完不留下任何資料。
  - 故意加上一條外洩的 SELECT 政策，能抓到。
  - 故意加上一條外洩的 DELETE 政策，也能抓到。這種漏洞要用「不帶條件的刪除」才測得出來（只會經過 DELETE 政策，不經過 SELECT 政策），一般測法會漏掉，所以腳本特別加了這一步。
- **執行方式**：
  - 持有人同意後，由我透過連接器執行，確認視窗跳出時請按同意；或者持有人直接把腳本貼到 SQL Editor 執行。
  - 執行一定會以 `RLS_REPORT {...}` 錯誤結束，這是刻意的，代表整段回滾、不留任何東西。
  - 判讀結果時看 `failures` 是否為 `[]`。

## 4. Supabase Advisor
- **Security**：只有「Leaked password protection disabled」一項。PawDays 使用 Email 驗證碼和 Google 登入，沒有密碼登入，所以這項不影響目前的功能。如果日後開放密碼登入，再評估要不要開啟（依 Supabase 方案，這項可能需要付費方案，屆時再確認）。
- **Performance**：列出 12 個「未建索引的外鍵」。我逐一比對了索引並看了 EXPLAIN：
  - **11 個是誤報**。外鍵欄位是 (pet_id, owner_id)，既有索引是 (owner_id, pet_id, 日期)，欄位順序不同，Advisor 判斷不出來。實際查詢計畫是 `Index Only Scan using diary_pet_date_idx`，兩欄都有用到索引。
  - **1 個是真的缺**：`media_assets` 的 diary_id 外鍵沒有索引。刪除日記時，資料庫要找出連帶的照片列，目前只能整表掃描，照片越多越慢。已寫成 `supabase/patches/v34-media-diary-index-approval-required.sql`，只新增一個索引；PGlite 驗證過查詢會用到這個新索引。未套用正式庫。

## 5. CI 觸發條件
`f775a07` 到 `0ee3876` 這四次推送，CI 都是 skipped，不是通過。原因是草稿 PR #6 需要 PR 說明裡有特定標記才會執行，而這個標記已被移除。
- 我改用手動觸發，在 develop `0ee3876` 上跑完整 CI：[run 40912156415](https://github.com/versonever-cpu/PawDays/actions/runs/40912156415) 兩個引擎都通過。
- 我沒有改 CI 設定：私人 repo 的 Actions 分鐘數有限，要不要改成每次推送 develop 都跑，需要持有人決定。
