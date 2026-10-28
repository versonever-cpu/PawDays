# V2.6.1｜日常觀察與資料庫升級審核

日期：2026-10-28（Asia/Taipei）。接續遠端 `develop` 基準 `c4c3d41f2e3d690b74cb8ca5d2f4aab4aa4ec6e3`；只在 develop／草稿 PR #6 開發。這是完整推出清單的一批實作，不代表完整產品已驗收或可發行。

## 任務與行為

對應 PD-04-01、02、04～07、PD-05-01～08、PD-10-04、PD-20-04～06、08。所有項目仍須保留未完成的正式雲端／實機驗收。

- 六類：食慾、喝水、便便、尿尿、嘔吐、精神。食慾以吃完／剩一些／沒吃分開記錄，食物種類與實際吃下份量分欄；喝水可選填 mL；便便、尿尿、嘔吐可記次數。
- 不預選正常。未填報、未觀察、不確定、沒有發生與明確觀察分開。未知數量保存為 NULL；明確選「沒有排便／排尿／嘔吐」才保存 0 次。不由選項判斷疾病或提供用藥劑量。
- 首頁六張卡顯示今日與上次內容、日期、時間及已填單位；可帶入上次內容，保留這次日期與時間。原頁顯示儲存中／失敗回饋，失敗保留輸入；最新成功新增可真正撤回。
- 健康頁可依類型查歷史、編輯、補登及確認後撤回；回憶月曆與看診包共用同一份資料，撤回後一併更新。
- 看診包預設最近七天；健康日期篩選同時套用至觀察。逐類列出事件、填報天數、明確觀察天數與未填報日期；長於 31 天的範圍改列未填報天數，避免大量逐日文字。空白不補成正常。
- 事件保存 UTC 時間、原事件日期及分鐘偏移。旅行後顯示原時區日期／時間；編輯沿用原偏移，未修改日期時間時保留原秒數。拒絕未來時間與新建事件的夏令時間不存在時刻；同日可有多筆。

## 保存與衝突規則

- 訪客仍使用既有本機資料保存與失敗回滾；不自動把訪客記錄搬進登入帳號。
- 同一張新增表單持有固定 UUID。回覆中斷後用同一 ID 重試：若該 ID 已保存，讀回比對內容；相同才確認成功，不同則要求重新讀取，沒有 upsert 覆寫。這不是離線佇列，也不承諾關閉表單後的跨表單去重。
- 編輯、撤回與復原均比對帳號、毛孩、ID 與 revision。伺服器 trigger 逐次增加 revision，舊表單不能覆蓋或刪掉另一台裝置的新版本。
- 等待 client、保存或重新讀取期間檢查原帳號與毛孩；換帳號不把舊結果顯示在新帳號。資料已保存但刷新失敗時明示操作已完成，不自動重送。
- 雲端先完整讀取八張既有表，再分頁讀取觀察。明確缺少新表時保留舊功能並說明待開通；權限、超時、欄位不完整，以及曾成功開通後的新表消失，都會阻止同步／完整備份，避免把讀取失敗當成空白。

## ZIP 相容性

- 新備份為 `pawdays-v2-full-backup` version **2**，含 health_observations。舊 App 會拒絕不支援版本，避免默默丟掉觀察資料。
- 新 App 可讀 version 1：缺少觀察表時視為沒有舊觀察，不能推算或補正常。version 2 必須包含觀察表；未知資料表、無效類型／單位／日期／次數、跨毛孩關聯或夾帶雲端記錄者會拒絕。
- 已下載 ZIP 直接經檔案選擇器匯入空白訪客環境，跨時區重新開啟仍保留原內容。非空本機及雲端還原仍不支援。
- 沿用現有限制：文字 2 MB、照片總量 50 MB、訪客每表最多 5,000 筆／合計 10,000 筆／兩隻毛孩。匯出先檢查文字與可恢復筆數上限，避免生成超出目前還原能力的備份；超限可先匯出文字 JSON。未加密 ZIP、雲端還原與完整災難恢復仍待後續項目。

## 精確正式升級範圍（2026-10-28 已授權套用）

審核 SQL：[v261-observations-approval-required.sql](../supabase/patches/v261-observations-approval-required.sql)。Git blob SHA：`7ec7a29446799492a03e032b489147b5c226c4bd`。

本補丁只新增：

1. `public.health_observations`，17 個欄位、格式及數值限制、`(pet_id,owner_id)` 複合外鍵與查詢索引。
2. 新表四條 owner-only RLS 政策。authenticated 僅操作自己的記錄；anon／PUBLIC 無表權限。記錄者必須等於目前 owner。
3. `public.pawdays_observation_revision()` invoker 函式與新表更新 trigger；身分、毛孩、原建立時間不可移動，revision 由伺服器遞增。函式不使用 SECURITY DEFINER，也不開放為直接 RPC。
4. PostgREST schema reload 通知。

不改八張既有業務表、既有 RLS、Storage、Auth Provider、費用或真實資料，不建立帳號，不開通家庭共享。

2026-10-28 唯讀核對：正式專案 `hxcupkvuadxtdhmfrhbh` 無此新表或同名函式；八張業務表 RLS 啟用，既有資料表政策共 32 條。安全顧問仍僅有既有 [洩露密碼保護提示](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection)，本批沒有更改該設定。這些查核不是正式雲端寫入或真實雙帳號端到端驗收。

### 套用前後程序

1. 取得持有人對本文件精確 SQL 的額外授權。既有 V2.5 單次授權不延伸至這個補丁；來源為 AGENTS.md Authorization registry：`production Supabase changes ... need additional explicit approval`。
2. 套用前重新核對 develop／SQL blob、同名物件不存在、既有列數／內容摘要／schema／RLS／Storage 政策基準；查核只回傳摘要，不把私密健康內容寫入日誌。
3. 以單一交易套用這份 SQL，再讀回 17 欄位、限制、索引、四條 RLS、GRANT、invoker／trigger；比對既有資料與政策摘要不變，並執行安全與效能顧問。
4. 可用無資料的模擬 SQL 身分做唯讀權限核對；不自行建立／刪除正式測試帳號或插入真實紀錄。正式 session 的新增／讀回與真實雙帳號測試仍須依既有授權界線安排。
5. 若安裝交易失敗，由交易回滾。若上線程式需回退，先保留新表及紀錄並回到前一個 App 版本；不為回退自動 DROP 新表或清空資料。已有新觀察時應先以可讀新格式的版本備份，後續清理另外審核。

## 驗證證據

- `tests/check_observations_pglite.mjs`：隔離 PostgreSQL/WASM 執行精確補丁及重跑，驗證既有列／政策保留、六類資料、NULL／0、日期／單位／精度、不可變身分、revision、兩個模擬帳號的讀寫刪除隔離。
- `tests/test_observations.py`：手機 UI、六類輸入、未觀察與 0、同日多筆、帶入上次、補登、編輯／撤回／取消、配額回滾、原始秒數、跨毛孩與夏令時間。
- `tests/test_observations_cloud.py`：舊 schema、讀取失敗、不能靜默降級、連點、寫入後回覆遺失、固定 ID 重試、衝突拒絕、刷新失敗與換帳號競態。全程 mock，沒有正式帳號或正式寫入。
- `tests/test_observations_backup.py`：真實 HTTP／localStorage、ZIP 下載及檔案選擇器還原、重新載入、跨時區、v1 相容、v2 缺欄位／惡意內容與過大備份拒絕。
- 本機最終候選 `tests/run_all_local.sh` **44/44 通過**。程式提交 `3990789695d70cdda91fa162cb32c7a3335511fb` 的 [GitHub Actions 40666406935](https://github.com/versonever-cpu/PawDays/actions/runs/40666406935) completed／success，Chromium 與 Safari-engine WebKit 工作均 success，新觀察三組流程皆通過；同 SHA 的 Netlify preview success。遠端 18 個提交檔案與本機 Git blob 一致，沒有額外刪檔。其後本次驗證文件提交不改 App 資產。
- 已實際用 Work 雲端瀏覽器開啟預覽，仍顯示 Netlify 私人站登入保護，未登入或修改保護；本批沒有部署端瀏覽器／真實雲端 session 或 iPhone 驗收。WebKit 引擎不等於真實 iPhone。

## 尚未閉合

正式資料庫額外授權與套用、正式 session 新增／重讀、真實雙帳號存取、iPhone 表單／檔案操作、VoiceOver、系統行事曆／通知等仍未驗收。174 項完整推出清單維持有效；本批不標記任何項目為已驗收完成。

## 2026-10-28 正式執行結果

持有人明確授權「套用 V2.6.1 日常觀察補丁與所有後續需要授權項目，繼續開發」。後續必要、符合既有目標的設定與非破壞性變更可沿用授權，不再反覆要求同意；不改 main、不清除真實資料、不購買付費服務的限制仍保留。依法規／平台要求必須當下確認的動作另遵守其規則。

精確 SQL blob `7ec7a29446799492a03e032b489147b5c226c4bd` 已套用為 `pawdays_v261_observations`。讀回確認 17 欄位、4 條 owner 政策、RLS、authenticated CRUD、anon 不可 SELECT、invoker 函式與一個更新 trigger；新表為空，沒有建立帳號或插入測試健康資料。八張既有業務表的 27 筆完整列內容摘要、欄位摘要及既有所有資料表／Storage 政策摘要均與套用前完全一致。

依後續授權另套用 `pawdays_v261_observations_fk_index`，新增 `(pet_id,owner_id)` 外鍵順序索引，對應 [外鍵索引顧問](https://supabase.com/docs/guides/database/database-linter?lint=0001_unindexed_foreign_keys) 指出的新表項目。原查詢索引保留，沒有為消除 [尚未使用索引提示](https://supabase.com/docs/guides/database/database-linter?lint=0005_unused_index) 而移除索引。安全顧問無新增問題，仍是既有洩露密碼保護提示。

authenticated 模擬無關身分可讀新欄位且可見零列。這不是實際 Google session、真實雙帳號寫入或 iPhone 驗收；使用者重新讀取雲端成功後，既有 capability probe 會開通觀察表單，無需改前端旗標。先前本文件內的「待授權」程序為審核歷史，已由本節執行結果取代。
