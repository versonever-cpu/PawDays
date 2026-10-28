# V2.5 資料庫升級紀錄（已授權並套用）

更新：2026-10-28。目標專案 `hxcupkvuadxtdhmfrhbh`。精確 SQL：[v25-features-approval-required.sql](../supabase/patches/v25-features-approval-required.sql)。使用者在本對話明確回覆「授權套用 V2.5 資料庫補丁」，本次授權已執行，不延伸為未來 DDL 的通行授權。

## 正式執行與驗證結果

- 已套用來源提交 `a91218b483fea54f5110a55f40ac2fa3ed602c16` 的精確 SQL；檔案 Git blob `e4fe1716cddd1747631ae15df5144510dfff06e7`。
- Supabase migration：`20261028022055_pawdays_v25_features`，工具回報成功，migration history 已讀回確認。
- 22 個新欄位存在，authenticated 的讀／新增／更新欄位權限保留；22 項新增限制皆 validated，逐次打卡唯一索引為 valid／unique／NULLS NOT DISTINCT；大頭照外鍵只在刪照片時清空 avatar_media_id。
- 8 張表共 24 筆既有紀錄，套用前後筆數及排除新欄位後的內容摘要完全一致；不將紀錄原文或摘要值放入原始碼。32 條資料表 RLS 與 3 條照片政策定義完全一致，8 張表 RLS 都保持啟用。
- 正式資料庫唯讀角色檢查：authenticated 可解析並查詢新欄位；隨機無關身分在 5 張擴充表各看見 0 筆。這是資料庫角色模擬，不是真實 Google Session 或兩個真實帳號端到端驗收。
- 真實 Data API 的 5 張表均拒絕匿名讀取（HTTP 401／42501）；故意查不存在欄位回 HTTP 400／42703。保留原權限，不為測試放寬 anon 存取。
- Security advisor 沒有新項目，仍只有既有 [洩露密碼保護提示](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection)。Performance advisor 仍有 9 個既有 [外鍵索引提示](https://supabase.com/docs/guides/database/database-linter?lint=0001_unindexed_foreign_keys)，另新增 1 個 [新索引尚未使用提示](https://supabase.com/docs/guides/database/database-linter?lint=0005_unused_index)；未為消除提示而刪除索引或改動授權外設定。
- 前端程式未改：`a91218b` 已經通過 [Chromium／WebKit CI](https://github.com/versonever-cpu/PawDays/actions/runs/40619832875)。重新讀取雲端資料時會完整探測新欄位並開放 V2.5 表單；真正 iPhone 寫入／讀回與行事曆仍待驗收。

## 修改及保留

| 資料表 | 擴充 | 舊資料處理 |
| --- | --- | --- |
| pets | 品種、性別、結紮、晶片、過敏、照護備註、大頭照關聯 | 預設空白或 NULL；大頭照必須屬於同一毛孩與擁有者 |
| health_records | 回診時間、診所名稱、電話 | 預設 NULL |
| medications | 份量、起訖日、頻率、星期、最多三個時間、提醒設定 | 舊用藥仍每日／間隔 1；原 reminder_time 保留 |
| medication_logs | dose_time；每藥／日期／時段唯一索引，NULL 也去重 | 不刪除舊每日打卡、不推測對應時段；替換原每日唯一限制 |
| walk_sessions | 散步／玩耍／其他、計時／補登、備註 | 舊紀錄透過預設值視為散步與計時 |

沒有 DML、清空、資料搬移或收費操作；沒有修改 Auth、RLS、Storage 政策或公開範圍。新增一個大頭照外鍵索引。現有資料仍須通過新限制，不通過時整筆交易回滾，不會為了升級刪資料。

## 本次採用的套用與驗證程序

1. 得到針對這份精確 SQL 的明確授權後，先以唯讀查詢記錄每表筆數、既有欄位／限制／索引和 RLS 狀態；不輸出真實紀錄或帳號內容。
2. 執行同一個 transaction；鎖定逾時 5 秒、statement 逾時 60 秒。任何失敗回滾，不關閉 RLS、不重跑一次性 001_init.sql。
3. 讀回所有新增欄位、唯一索引／外鍵／檢查限制，確認表筆數與 RLS 保留；重跑 security／performance advisors。既有九項外鍵效能提示需區分於新增問題，不代表本補丁已替它們建立索引。
4. 再依明確授權範圍，用專用測試帳號驗證新欄位寫入、重登入讀回、逐時段去重、私人頭像與雙帳號拒絕存取。不碰真實醫療資料。

PGlite 隔離測試會先插入舊版紀錄，再連續套用補丁兩次。28 項檢查含舊紀錄保留、兩時段並存、重複時段／每日紀錄拒絕、無效排程拒絕、大頭照關聯與兩模擬帳號 RLS；它不能代替正式庫或 iPhone 端到端驗收。

## 回退方式

- SQL 失敗：交易自動回滾，原結構保留。
- SQL 已成功而前端異常：先回退 develop 的前端至已驗證版本；資料庫保留新增欄位與既有資料，不 DROP COLUMN、不為恢復舊唯一限制刪掉逐次打卡。舊版欄位可繼續讀寫，新資料留待修復後恢復。
- 如要求完全撤銷資料庫擴充：須先取得包含新欄位與逐次打卡的安全備份、提出逐案計畫並重新授權。多次打卡上線後不能無損地直接換回「每藥每天一筆」限制。

## 實機與目前限制

Netlify 開發預覽受邀請帳號保護；GitHub 回報部署成功不等於 Work 瀏覽器已進入 App。iPhone 行事曆會否接受 SW 產生的檔案、保留提醒、準時通知，仍須真實裝置測試。iCloud 行事曆同步依使用者設定；PawDays 不會自動更新或取消已加入的舊行程。
