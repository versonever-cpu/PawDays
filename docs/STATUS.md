## 2026-12-11｜Claude 接手核對（H25 與預覽版本）

- 這份 STATUS 停在 11 月底；12 月的最新進度請看 [工作看板](AGENT_WORKBOARD.md)。本輪核對結果在 [Claude 接手核對 12/11](CLAUDE_TAKEOVER_REVIEW_20261211.md)。
- PR #32 預覽分支以 develop `2bdc6aa`（11/30）為底，不含 H25 修復 `bbcf9c6`；在預覽站驗 H25 會看到舊行為。
- develop 上 H25 仍有一處漏網：「整理報告」會算進已撤回的觀察（假資料重現 2 筆，預期 1 筆）。建議併入 Fluffy 的 H25 修復包。
- 只改文件。沒有改程式、沒有套用 SQL、沒有部署、沒有碰 #32。

## 2026-10-31｜Codex 接手自訂追蹤、原生輸入與 ZIP v9

- 持有人通知 Claude 本週用量上限，Codex 接手 C1–C10 並完成本機 UI、不可變版本、歷史／撤回／摘要、JSON／CSV 與 ZIP v9。沒有等待 Claude UI patch。
- 實際抓到 WebKit 兩分頁 localStorage 覆寫漏寫，已改同一 IndexedDB 交易保存資料、CAS 與完成回條；原本 4 筆只剩 3 筆的案例，現在 100 筆壓測與重新載入均保留。另保存刪除／還原代次，舊分頁不能重建已刪毛孩或在同 ID 還原後寫入。
- 新版備份獨立保存追蹤版本／原單位／時區與已撤回歷史，保留 ZIP v1–v8。IDB、偏好、一般資料與附件失敗有補償；新值不覆蓋。數值與上下限可直接切換正負號，單一儲存列於縮小視窗可達。
- 本機完整 Chromium 103/103、WebKit 62/62；純契約 97 個驗證點；兩分頁 50 組共 100 筆逐次核對與重新載入。最後的正負號與單一固定儲存列另經兩引擎通過。 受測程式 `040af812b79655915dc1d42c5b328bef76a5275d`；[Actions 41185585985](https://github.com/versonever-cpu/PawDays/actions/runs/41185585985) completed/success，Chromium 與 WebKit 兩工作全綠，兩份日誌均確認新契約、操作、備份與 100 筆並行案例實際通過。
- 174 固定 ID 不變：100 部分實作／69 待開發驗收／5 待規格／0 已驗收。只有 PD-12-03／04 改為部分實作；正式雲端與真機未勾選。
- [功能與儲存契約](CUSTOM_TRACKERS_20261031.md)；[Claude 復工交接](CLAUDE_HANDOFF_20261031.md)。僅 develop、PR #6 草稿，main、正式庫、真實資料與付費不動。

## 2026-10-31｜ZIP v8 偏好備份、還原預覽與回滾（Codex）

- 有已設定偏好的 ZIP 會升 v8，保存分類（含停用）、觀察範本、卡片順序／顯示、體重軸、外觀／語言及 App 內提醒。還原先預覽且預設不套用偏好；舊版 v1–v7、照片／文件／群組與空白訪客限制保留。
- 配額不足、同 ID 殘留文件、預覽／讀取期間設定變動或切換帳號時停止，補償本輪寫入並保留其他操作的新值；不攜帶憑證、待確認操作、計時或刪除執行同意。
- 受測程式 `fbc2ce6ddf7952b6634ef94658cf88b6b5bd77d6`；完整本機 Chromium 98/98、WebKit 59/59；最終顯示修正雙引擎另驗與 Chromium 整組複驗通過。[Actions 41150502930](https://github.com/versonever-cpu/PawDays/actions/runs/41150502930) completed/success，Chromium 與 WebKit 兩工作成功；兩份工作日誌已確認本輪格式與實際恢復測試均 PASS。
- 174 項 ID 不變，依既有證據校正六項落後狀態：98 部分實作／71 待開發驗收／5 待定規格／0 已驗收。Claude 本輪負責 PD-12-03/04 自訂追蹤，10 項／限定檔案見 [最新工作單](CLAUDE_HANDOFF_20261031.md)。
- [功能／資料契約／驗證](BACKUP_PREFERENCES_V8_20261031.md)。僅 develop、PR #6 草稿，未改 main、正式庫、真實資料或付費。真實 iPhone、系統分享與正式登入 API 仍須驗收。

## 2026-10-30｜全站數字輸入與影片操作修正（Codex）

- 受測程式 `7b6b7a65bb7535c1185ef63fb46ec3184d50da93`：數字欄位統一使用原生鍵盤，補齊體重／照護／觀察／用藥間隔等；另修正儲存列、標題穿透、分享捲動、等待與草稿回饋、體重中間輸入狀態及範本去重。
- 本機 96 項與 WebKit 57 支均通過；最終微調雙引擎另驗。GitHub [Actions 40952711473](https://github.com/versonever-cpu/PawDays/actions/runs/40952711473) completed/success，兩工作全綠，兩份日誌已確認新增案例 PASS。對應預覽部署狀態 success。清單來源以原始 blob SHA 核對完整，174 項狀態未改。
- [修正與驗證紀錄](VIDEO_NUMERIC_INPUT_REVIEW_20261030.md)；[可轉交 Claude 的工作單](CLAUDE_VIDEO_WORK_ORDER_20261030.md)。保留 Claude PD-17／ZIP v7 與其他協作者更新。僅 develop，PR #6 草稿，main、正式庫及真實資料不動。

## 2026-10-30｜正式資料庫雙帳號 RLS 實測通過；pawdays-ics 已刪除（Claude）

- 持有人同意後，經持有人的 Chrome（Claude in Chrome）在 SQL Editor 執行 `supabase/checks/rls-two-account-rollback.sql`。結果 `failures: []`，A 帳號在 12 張表都只看得到自己的 1 筆；跨帳號讀取、修改、刪除（含不帶條件的刪除）、偽造擁有者、寫進別人的毛孩、登記或上傳到別人的 Storage 路徑都被擋下；匿名讀不到任何表。整段已回滾，讀回測試帳號 0、測試毛孩 0、業務資料無殘留。
- 範圍限制：這次驗的是資料庫層（身分用 JWT 設定模擬）；真實登入經 Supabase API／Storage API 的端對端仍待 iPhone 驗收，PD-21-02 不勾選。
- 持有人已在 Dashboard 刪除 `pawdays-ics`，讀回專案沒有任何 Edge Function。PD-21-08 補證據。
- CI 依持有人決定維持手動觸發。

## 2026-10-30｜唯讀資安盤點、RLS 回滾腳本、v34 索引草案（Claude）

- 詳見 [SECURITY_AUDIT_2026-10-30.md](SECURITY_AUDIT_2026-10-30.md)。正式庫與正式服務全程唯讀，沒有任何寫入。
- ⚠️ `pawdays-ics` Edge Function 仍 ACTIVE 且免登入，App 已不使用。本檔先前「已由持有人處理」的紀錄與實況不符，建議持有人在 Dashboard 刪除。
- 祕密掃描：develop 全部 379 個 commit 與根目錄 ZIP 都沒有外洩，前端只有公開金鑰。
- 雙帳號 RLS：正式庫回滾測試被確認視窗取消，沒有執行；那段臨時 SQL 本身有錯，修正後存成 `supabase/checks/rls-two-account-rollback.sql`，PGlite 演練含外洩 SELECT／DELETE 政策反向測試，待核准後執行。
- Advisor：12 個「未索引外鍵」中 11 個為誤報（EXPLAIN 證實有用到既有索引）；真正缺的 `media_assets.diary_id` 寫成 `v34-media-diary-index-approval-required.sql`（只加索引），未套用。
- 新測試加入 test:database；清單 PD-21-02／07／08 補證據（md＋json），未勾選。

## 2026-10-30｜待辦還原與主題操作回饋（Codex）

- 完整清單完成吃藥後綠鍵可能一直 disabled；已在 b0ed7a9 原碼重現並修正視窗重繪後的鎖定狀態，補上首頁／完整清單吃藥與梳毛完成→收合→展開→還原。
- 覆核採納 PR #17 的暖杏色待辦按鈕；保留完成鮮淺綠、提醒暖黃及原列邊界對比，不合併舊版 app.js。精修五主題漸層、柔和深色、分頁及選中按鈕；操作成功、還原、重讀警告與失敗有清楚回饋與焦點。
- 本機原基準完整 73/73、WebKit 41/41 通過；新測試沒有跳過。整合前同步並保留 Claude 0ee3876 的 15 個路徑，CI／runner 三方合併無衝突，新增 v32／v33／清單檢查另跑通過。整合後完整 76/76，之後再保留 7d900d8 的 10 個安全稽核／索引草案與檢查路徑；兩項新增 PGlite 與更新清單另驗通過。候選 `16dee8e723ae8a3e54e8e8fffdebde921789a2f0` 的 [Actions 40914944163](https://github.com/versonever-cpu/PawDays/actions/runs/40914944163) completed/success，兩引擎與本輪新增測試實際通過，PR #6 持續草稿。後續僅補文件，程式與此受測 SHA 一致。
- 分工可直接交給 Claude：[CLAUDE_WORK_ORDER_20261030.md](CLAUDE_WORK_ORDER_20261030.md)；本輪細節與試錯：[V262_VISUAL_FEEDBACK.md](V262_VISUAL_FEEDBACK.md)。僅既有封存備份一致性草案與隔離測試，不接新模組、不套正式庫。
- 以下 v30 決策歸屬文字已更正：取消回應不等於能判定誰按了取消；家庭版 v31 是建議命名，尚未實際改名。本輪未查正式庫、未重送 SQL。PR #6 持續草稿、main 不變。

## 2026-10-30｜清單一致性自動檢查（Claude）

- 新增 `tests/check_checklist_consistency.py`，已加入 CI 與 `run_all_local.sh`：檢查清單 md／json 的 174 項 id、標題、狀態一致；狀態必須是 `status_values` 其中之一；只有「已驗收完成」才能打勾；`task_count` 正確；證據引用的檔案路徑存在；docs 內所有相對連結都能開啟。
- 第一次執行就抓到我自己在 PD-20-02 寫的非標準狀態「草案已有本機驗證／尚未接上 App」，已改回「已有部分實作／待完整驗收」（md＋json）。其餘 0 錯誤；目前 35 個證據路徑全部存在，docs 相對連結 0 個斷鏈。

## 2026-10-30｜PD-21-03／04 安全刪除與照片清理佇列草案 v33（Claude）

- 程式碼確認：刪日記會連帶刪除照片列，但 Storage 檔案留下成為孤兒；雲端也沒有刪毛孩、刪帳號入口。
- `supabase/patches/v33-safe-deletion-approval-required.sql`：`storage_cleanup_queue`，media 刪除時由觸發器排入照片路徑，App 依佇列用 Storage API 刪檔。刪毛孩要預覽、輸入毛孩名字、帶指紋；刪全部資料要預覽、輸入「刪除全部資料」、帶指紋。Auth 帳號刪除需要管理端 Edge Function，待授權。
- `check_safe_deletion_pglite.mjs`（疊上 v25～v32 驗證預覽涵蓋所有表）加入 test:database；反向測試 3 種都抓得到。清單 PD-21-03／04 補證據（md＋json），未勾選。未套用正式庫，前端未做。設計見 [SAFE_DELETION_V33.md](SAFE_DELETION_V33.md)。

## 2026-10-30｜v30 套用被取消；寵物群組 v32 草案；GPT 前端回歸檢查（Claude）

- **v30 仍未套用**：持有人下令後重送 `pawdays_v30_offline_op_ledger`，Supabase 連接器回傳 cancelled（單憑此回應不能判定持有人是否實際按了取消）。讀回確認 `client_operations`、`pawdays_apply_op` 都不存在，業務資料筆數不變。等持有人再確認後重送。
- **命名撞車**：PR #13 另有 `v30-family-actor-approval-required.sql`（家庭共享增補，前置 v28）。和本專案的離線佇列 v30 是不同檔案。未套用 v28 和家庭版；依先前分工，v28 與正式套用仍暫緩。Codex 2026-10-30 已讀 PR #13 原 SQL，建議離線 v30 先維持未套用、家庭版由原作者改名 v31 並更新引用；這是 Codex 的建議，**不是持有人另一次正式套用決定，也不代表檔案已改名**。寵物群組草案已使用 **v32**。
- **寵物群組（PD-24-01）**：新增 [LANE_24_PET_GROUPS.md](LANE_24_PET_GROUPS.md) 與 `supabase/patches/v32-pet-groups-approval-required.sql`：群組、成員、`pawdays_group_record`（一起記錄全有或全無、batch 冪等、支出平均分攤或整筆歸第一隻、用藥排除）。`check_pet_groups_pglite.mjs` 40 項，加入 test:database；反向測試 3 種都抓得到。未套用正式庫、前端未做。
- **GPT 前端檢查**：在最新 develop `b0ed7a9`（含 GPT `c71150e`）跑 `tests/run_all_local.sh`：71/71 通過。

## 2026-10-29｜正式庫套用 v29（封存）；v30 待確認重試（Claude）

- 持有人於對話中核准套用 v29＋v30。**v29 已套用**：migration `pawdays_v29_record_archive`（版本 20261029140913），來源檔 sha256 `112ad94a…`，只移除 begin/commit 外框，另加 `notify pgrst`。
- 套用前修正一個風險：Supabase 預設會把新表 ALL（含 TRUNCATE、UPDATE）授予 anon/authenticated。v29、v30 改為先 `revoke all … from authenticated` 再明確授權；PGlite 測試已模擬 Supabase 預設權限，並驗證舊寫法會被測試抓到。
- 套用後讀回：兩張新表都啟用 RLS、新增 8 條擁有者政策；原有 43 條政策 md5 不變（`39e8ad42…`）。authenticated 對封存表沒有 TRUNCATE，對設定表沒有 DELETE；anon 沒有任何權限。6 個 RPC 都是 invoker，anon 不可執行。
- Smoke（不寫入任何資料，整段 rollback）：隨機身分呼叫 preview／run／restore／save 都回 42501，看得到的毛孩、封存、設定都是 0 筆；anon 呼叫 RPC 和讀取封存表都被拒。10 張業務表筆數與套用前相同（pets 3、diary 6、health 9、meds 7、logs 4、fund 8、walks 6、media 8、observations 31、care 4）。Security advisor 只有既有的洩露密碼保護提示；Performance 只有 INFO（新表的複合 FK 無獨立索引，和既有表相同）。
- **v30 尚未套用**：Supabase 連接器套用時要求確認（函式內含 delete 語句），等待逾時未獲回答，該 migration 沒有執行；讀回確認 `client_operations` 與 `pawdays_apply_op` 都不存在。需持有人再次下令後重試。
- 未套用 v28 家人共享。回退方式：兩檔檔尾都有註解形式的回退 SQL；v29 目前封存表為 0 筆，可安全回退。

## 2026-10-29｜V2.6.2 暫代前端覆核與自驗（Codex）

- 同步 develop d9d7b9a，先確認 f5749fb 的 Chromium／WebKit CI 全綠，再採納 PR #10 的語言／鍵盤／外觀差異，保留 v29 封存 ZIP 與其他協作者內容。
- 修正關閉再開仍回 90 天、體重換單位取整、鍵盤選取／游標、隱藏欄位與儲存中操作；精簡手機體重表單及完成輸入。保留設定僅待啟用，對齊 v29 的 30 天緩衝說明。
- 20 組外觀完成／還原、六語×三手機尺寸及原紀錄不變自驗；66 個核心文案逐句校對，仍明示部分翻譯，沒有真人母語者簽核或全站完成宣稱。
- 本機整組 71/71，追加新語言損壞設定與最新權限測試複驗；最終程式 c71150e 的 [Actions 40893470403](https://github.com/versonever-cpu/PawDays/actions/runs/40893470403) Chromium／WebKit 全綠，交接／六語／維護／保留測試確實執行成功。僅 develop、PR #6 草稿，未改 SQL／RLS、main、正式資料或付費；沒有要求持有人真機操作。詳見 [本輪覆核與證據](V262_HANDOFF_REVIEW.md)。

## 2026-10-29｜PD-20-02 登入帳號離線佇列草案（Claude）

- `supabase/patches/v30-offline-op-ledger-approval-required.sql`：`client_operations` 帳本＋`pawdays_apply_op`。同一 op_id 只套用一次，重送回傳相同結果。修改和刪除要附上 base，雲端內容已變時回 conflict，不覆寫。同一用藥時段衝突也會回報。只開放 6 張簡單表。**未套用正式庫。**
- `offline-queue.js`：每個帳號一個 IndexedDB，固定 op_id，依序送出，網路錯誤停在原處，衝突只擋同一筆紀錄，不會自動丟資料。**尚未接到 app.js、index.html、sw.js**，畫面不變。
- 測試：`check_offline_ops_pglite.mjs` 36 項（加入 test:database，反向測試 3 種都抓得到）；`test_offline_queue.py` 用真實 IndexedDB，本機 Chromium 通過，WebKit 交給 CI。清單 PD-20-02 狀態與證據已更新（md＋json），未勾選完成。接線步驟見 [OFFLINE_QUEUE_V30.md](OFFLINE_QUEUE_V30.md)。

## 2026-10-29｜PR #8 覆核與競品六項驗收標準（Claude）

- 新增 [PR8_ACCEPTANCE_REVIEW.md](PR8_ACCEPTANCE_REVIEW.md)：日／小時瀏覽、報表維度與按日加總、快速記錄、乾濕糧、備忘搜尋、排泄統計六項的可勾選驗收標準。
- PR #8 合進目前 develop 時 `style.css`、`STATUS.md` 有衝突，兩邊保留即可解決；解決後相關 8 支測試本機通過。
- 探測可重現的 bug：「全部觀察」依日加總會把 mL 和 g、不同項目的次數加在一起（建議合併前修）；快速再記連點會新增兩筆。缺漏：乾濕糧分類和品牌名稱共用一欄，改字後分類就消失。
- 未修改 PR #8 的程式；未併 main。

## 2026-10-29｜完整 ZIP 備份納入 v29 封存區（Claude）

- 雲端「備份全部資料」會以 500 筆為一頁讀取 `record_archive`，寫入 `records.json` 的 `archive`。有封存紀錄時格式升為 v5，舊版 App 遇到 v5 會拒絕，而不是靜默丟掉封存資料。沒有封存紀錄時維持 v3／v4，舊檔照常可讀。
- 正式庫目前還沒裝 v29，備份會標示 `not_installed`，完成畫面也會說明。其他讀取錯誤、格式錯誤、跨毛孩的列，或主表與封存區重疊（代表畫面資料過舊）都會停止備份，不產生有缺漏的 ZIP。
- 本機還原遇到含封存紀錄的 ZIP 會直接拒絕，並提示保留檔案。雲端 ZIP 匯入仍未開通。
- 新增 `tests/test_archive_backup.py`，已加入 CI（Chromium／WebKit）與 `run_all_local.sh`。本機 Chromium 通過；WebKit 本機未安裝，交給 CI 驗證。既有備份測試 8 支本機重跑通過。清單 PD-20-04／05 已補證據（md＋json），未勾選完成。只推 develop，未併 main，未碰正式庫。

## 2026-10-29｜v29 完成紀錄封存長期庫 SQL 草案、保留預設 180 天（Claude）

- 新增 `supabase/patches/v29-record-archive-approval-required.sql`，取代並刪除 ChatGPT 的 `completed-retention-review-only.sql`，repo 只保留一套。**未套用正式庫**，需持有人明確同意。
- 模型：每隻毛孩一列保留設定；封存＝整列搬到 `record_archive`，主畫面不必改查詢；刪除＝先封存，30 天緩衝內可還原，過期才清除。只處理已吃藥與例行照護完成紀錄；仍可還原的照護憑據、體重、就醫等永不處理。
- RPC：預覽、儲存（指紋＋確認、confirmation_id 重試、revision 衝突保護）、執行（每批 250 筆、run_id 回放、has_more）、還原（逐筆回報 conflict／missing）。全部 invoker、anon 不可呼叫。
- `app.js` 保留設定後備值 90 → 180；`tests/test_retention_frontend.py` 預設截止日期望值改為 2026-05-02（只改測試預期，不改 UI）。
- 驗證：`tests/check_record_archive_pglite.mjs` 68 項通過，並加入 `npm run test:database`（CI 會跑）；全部 PGlite 套件、`test_retention_frontend`、`test_v262_maintenance`、`test_v252_mobile_flows` 本機通過。反向測試確認檢查有效。
- 啟用前阻擋條件：ZIP 備份需一併包含封存庫；沒有伺服器排程；invoker 權限取捨。詳見 [V29_RECORD_ARCHIVE.md](V29_RECORD_ARCHIVE.md)。只更新 develop，未併 main，未部署。

## 2026-10-29｜V2.6.2 前端維護與分工校正（Codex）

- 本輪僅既有 V2.6.2 自驗修 bug、深色調亮與保留／封存前端設定；SQL／RLS 停止，由 Claude 接手，競品方向由 Grok 實作。
- 六個已重現 bug 已修：跨午夜用藥／照護舊按鈕、跨毛孩收合狀態、遠期單次療程、未恢復活動被覆蓋、深色基金字色。深色背景／卡片／欄位與小字對比調整，完成綠／提醒黃維持。
- 保留前端預設關，非關閉需檢視及勾選確認，只保存 `enabled:false` 的待啟用設定；不呼叫封存／刪除 API，不處理任何紀錄。後端未接通與需再確認均明示。
- 本機 65/65，新測試涵蓋錯誤／重試／日期與帳號隔離、18 組手機主題版面。WebKit 初輪抓到自訂天數離焦事件清除確認區，已修正並補重現案例，最終 CI 待補；私人預覽受 Netlify Team protection 阻擋，來源顯示 V2.6.2，部署畫面未確認。沒有要求持有人真機操作。
- `supabase/patches/completed-retention-review-only.sql` 保留為未驗證草案，未套用、未繼續修改（後已由 Claude v29 取代並刪除，見 [V29_RECORD_ARCHIVE.md](V29_RECORD_ARCHIVE.md)）。僅 develop，PR #6 全程草稿，main／正式資料維持。詳見 [維護與交接證據](V262_FRONTEND_MAINTENANCE.md)。

## 2026-10-29｜V2.6.2 三組九項功能、完成收合與可逆操作（Codex）

- 首頁前三項只列未完成，健康頁待吃藥／待照護優先，已完成預設收合。綠色再按可還原，提醒暖黃；梳毛一鍵完成、鉛筆編輯保留。
- 九項新增：照護每期多次、用藥跨天時段、活動中斷恢復、自訂體重界線、約略年齡、六類觀察趨勢、基金期間分類圖、分享欄位／可列印文件、深淺／系統及主題色。每三項驗證；後續整組63/63通過，補驗主題間完成／提醒顏色及單次完成不變淡。
- 延伸原子invoker RPC與持久完成憑據；授權套用 pawdays_frequency_and_reversible_care，3欄位讀回，7用藥／3照護／7健康紀錄原欄位及43政策摘要一致，未用真實資料測試修改。固定ID重試、快照衝突、舊紀錄保留、跨帳號阻擋維持。
- 修正連按取消又完成、跨天次數change重設時間、計時重試換帳號與重複事件註冊；擴充手機儲存列、小字及深色對比。ZIP新頻率使用v4，舊v1–v3相容；雲端恢復／離線佇列未開通。
- 24模組／174固定ID及原驗收條件保留，20項補部分實作證據，不勾完整推出完成。最終 `4e95cf2338aba298b19f1e91898bb61351a86a0c` 的 [Actions 40856678326](https://github.com/versonever-cpu/PawDays/actions/runs/40856678326) Chromium／WebKit completed/success，三組新測試兩引擎實際通過；同SHA Netlify預覽success。詳見 [實作與驗證](MOBILE_FREQUENCY_NINE_FEATURES.md)；只更新develop、PR #6草稿、不合併main、不公開發行。真實iPhone／正式session端對端仍待驗收。

## 2026-10-29｜逐幀錄影回饋：首頁前三項與照護直接完成（Codex）

- 全片 42.833 秒／1,285 幀完整解碼比對，依序檢視操作前後；首頁顯示前三項待辦名稱、日期／時段與直接打卡，只有超過三項才有完整清單。移除重複首頁清單，保留提醒、未有藥物時的新增入口與舊版用藥核對提示。
- 用藥統一「待吃藥」→「已吃藥 ✅」淺綠；照護按一次記錄今天完成，免再次填日期／確認。同日完成不能重按；復原入口保留。全清單打卡留在清單並保留捲動位置。
- 照護名稱旁鉛筆可編輯或更換項目，補記日期／備註改為選用操作。更換類型不沿用舊類型完成日，已存歷史保留。保存結果立即反映，失敗與原 ID 重試可見。
- 新增 tests/test_inline_tasks.py，保留原子交易、CAS、ZIP、帳號隔離及日曆測試；本機最終整組 60/60 與基金錯誤等待補測通過；清單一致與十資產發布檢查通過。最終 `d3207ead2484e0ad356192460c55df2471493fb1` 的 [Actions 40751758101](https://github.com/versonever-cpu/PawDays/actions/runs/40751758101) completed/success（Chromium／WebKit，新操作測試確實執行）；同 SHA Netlify deploy-preview success。
- 舊 WebKit 基金錯誤測試改為等待本次持續錯誤／可見提示，補驗輸入與原摘要保留；正式程式沒有為測試放寬驗證。PR #6 回草稿、main 不變；真實 iPhone／部署端畫面／正式登入端對端仍待驗收。
- 無資料庫或正式資料修改；24 模組／174 ID 保留，補九項部分實作證據；詳見 [影片發現、實作與驗證](VIDEO_DIRECT_TASKS.md)。

## 2026-10-29｜梳毛、固定日期照護、提醒選項與活動統計（Codex）

- 例行照護新增「梳毛」每日預設，可調頻率、保存、完成／復原及備份。
- 月底與閏日固定排程保留原日期：1/31 → 2/28 → 3/31；月曆與表單預覽同源。月／年行事曆以明確日期匯出，最多未來 12 次／5 年，匯入前顯示範圍。
- 日常提醒可勾選項目，今日待辦跟隨；支援儲存當前設定後再準備行事曆。背景推播仍未開通。
- 活動期間統計有日期／類型篩選、次數、總時間、活動天數與明細分頁，串接看診準備包；修正最近七天邊界與逐筆進位造成的顯示差異。跨午夜以開始的本機日期歸屬。
- 改善手機儲存列、一次性頻率選項、持續錯誤提示、舊浮動訊息清除，以及已保存／日曆準備失敗的正確回饋。
- 授權範圍內部署 `pawdays_brushing_and_fixed_care_anchor`；既有健康紀錄、照護原欄位與 43 條政策摘要保持一致。invoker RPC 與匿名禁用維持；正式環境沒有新增測試帳號／紀錄。
- 本機 59/59。最終測試 SHA `b774239a881ff2cb2db1d1abb92431241b24a88a` 的 [GitHub Actions 40745053547](https://github.com/versonever-cpu/PawDays/actions/runs/40745053547) completed/success（Chromium/WebKit）。首輪 WebKit 提示可見時機問題已以真實等待檢查修正，原寫入及去重檢查保留。
- 同 SHA Netlify deploy-preview success，部署端畫面／真實 iPhone／正式登入端對端仍待驗收。PR #6 回草稿，main 不變；後續只更新文件。
- 清單本輪補上 14 項部分實作證據，24 模組／174 項及原驗收範圍不變；未宣稱整份清單完成。詳見 [實作、資料驗證與限制](BRUSHING_REMINDERS_ACTIVITY.md)。

## 2026-10-29｜今日待辦、手機操作與照護交易安全（Codex）

- 接續 Claude `19a75a1`，保留一次多項觀察、用藥提醒、例行照護與基金分類。
- 新增首頁今日待辦進度／清單，以當前毛孩的藥物時段、照護排程及啟用的六類觀察計算；未知／未觀察／略過不算完成，回診沒有完成狀態而獨立顯示。
- 常用表單補上 44px 觸控範圍、標籤、焦點、儲存中關閉保護及未儲存離開提示；唯讀 ZIP 檢查可直接關閉。最大長度英文毛孩名字／品種在卡片內換行，不裁切。
- 照護完成及復原改為本機雙表一次保存、雲端單筆 PostgreSQL 交易。部署 invoker RPC `pawdays_routine_transaction`；重試固定 ID、快照衝突保護，anon 不可呼叫。既有 4 筆健康紀錄、0 筆照護排程與 43 條政策摘要保持一致，未用真實紀錄測試完成／刪除。
- 清單補上 25 項部分實作證據，仍為 24 模組／174 項；原驗收條件及推出前範圍保留。仍無完整真機驗收，未勾選全部完成。
- 本機 57/57，後續手機邊界檢查通過；最終程式 `0e4984cc72c219b4d7c8e3839210a9fbd4578637` 的 [GitHub Actions 40733369631](https://github.com/versonever-cpu/PawDays/actions/runs/40733369631) success（Chromium/WebKit）。同 SHA Netlify deploy-preview success，Work 瀏覽器受 Netlify 私人站保護，部署端畫面未驗證。
- PR #6 恢復草稿；main 不變、不公開發布、不購買服務。後續提交僅更新驗證文件。
- 詳見 [實作、資料驗證與限制](TODAY_TASKS_AND_MOBILE_AUDIT.md)。

## 2026-10-29 00:40｜例行照護正式資料庫已套用；操作與版面整理（Claude）

- **正式資料庫**：持有人於對話中同意「例行照護資料套用到正式資料庫」。以 migration `pawdays_v27_care_routines`（版本 20261028162844）套用 `supabase/patches/v27-care-routines-approval-required.sql`（將 `drop trigger if exists` 改為「不存在才建立」，避免破壞性語句；PGlite 重新驗證通過）。套用後讀回：RLS 啟用、4 條擁有者政策、1 個 trigger、anon 無權限、authenticated 可新增；其他資料表筆數不變（pets 3、diary 6、fund 8、observations 21、health 4、media 7、logs 3、meds 7、walks 4）；public 政策 36→40、storage 政策 3 不變；隨機身分可見 0 筆；Security advisor 仍只有既有的洩露密碼保護提示。家人共享依持有人指示暫緩、未套用。舊 Edge Function `pawdays-ics` 已由持有人處理。
- 用藥停用顯示「✔ 療程已結束」，按鈕「✔ 結束療程」。
- 首頁：移除與下方重複的「今天的用藥」摘要卡與基金卡；用藥清單標題改為「💊 今天的用藥 已吃 x / y ⏰ 提醒」；「快速記錄」改為 4 個直接記錄格（體重、日記、散步／玩耍、支出，各顯示上次）。
- 健康頁回診卡不再重複「看診準備包」；回診提醒按鈕統一「⏰ 提醒」。
- 回憶頁：「＋記錄今天的故事」移到最上，紀念日預設顯示倒數，2/29 說明只在相關時顯示。
- 不再強制輸入：日記內容（空白依心情帶入，例如「今天很開心」，有照片則「📷 照片回憶」）、日記與健康紀錄的編輯。照片選擇改為按鈕並顯示已選檔名。
- 活動補登加「10／20／30／45／60 分」快速選擇；活動歷史時間不顯示秒數；說明文字精簡。
- 表單開啟時提示訊息移到畫面上方，不再擋住欄位與儲存鍵。
- 本機 54/54。

## 2026-10-29｜基金支出分類與本月統計、表單文字精簡（Claude）

- 基金「記錄支出」新增分類（醫療、飼料零食、用品、美容、保險、寄宿保母、其他，預設醫療）；基金頁新增「本月支出」總額、比上月多／少、各分類長條。分類以備註第一行「分類：醫療」保存，不需改資料庫；畫面、搜尋、回憶月曆都只顯示「醫療 · 備註」。存入不帶分類。編輯可改分類。
- 單項觀察表單移除「跨時區…」「數量留空代表未知…」說明（只在時區真的不同時顯示）；「帶入上次」不再覆蓋已選的食物種類；提示訊息依長度顯示 1.8–3.3 秒。
- 新測試 tests/test_fund_categories.py；本機 54/54。

## 2026-10-29 00:10｜iPhone 回饋：吃藥按鈕、結束日期、「今天不用吃」改為有用的按鈕（Claude）

- 吃藥按鈕文字：未吃「吃藥 ☑️」（白底綠框），已吃「已吃藥 ✅」（綠底），首頁與健康頁一致。
- 用藥表單「最後一天」改為「結束日期（可留白＝長期使用）」。修正 iPhone 上日期／時間欄位超出卡片、三個時間欄互相重疊（重設 iOS 原生外觀寬度）。
- 今天不用吃的用藥不再顯示無作用文字：
  - 還有下次（每週、隔天等）：「⏰ 提醒」＋「下次 10/31 · 調整」（打開可編輯的用藥單）。
  - 療程已結束（一次性已過、或過了結束日期）：最近 14 天有漏記時「補記 10/28 吃藥」（選時段補記），以及「✓ 療程結束，收起來」（按兩次確認，改為停用，紀錄保留）。
- 新測試 tests/test_med_not_today.py（本機＋CI 兩引擎）；本機 53/53。

## 2026-10-28 23:50｜iPhone 回饋：提醒視窗可編輯、提醒圖示統一、吃藥勾選、嘔吐｜異常、美容護理、紀念日移到回憶（Claude）

- 首頁「今天的用藥 ⏰ 提醒」直接開用藥編輯單（名稱、時間、多久吃一次、手機提醒），按「⏰ 儲存並設定提醒」存完即開行事曆；多種藥先列清單再選。
- 提醒圖示統一為 ⏰（取代 🔔／🔕／📅）；紀念日按鈕「⏰ 提醒」／「⏰ 提醒已開」。
- 吃藥按鈕：未吃＝白底空圈「吃好了」；已吃＝綠底白勾「已吃藥」（aria-pressed）。清單狀態「還沒吃／已吃」。
- 日常觀察第三格改名「嘔吐｜異常」，一張單含嘔吐＋精神；第四格改為「✂️ 美容護理」（洗澡、剪指甲、刷牙、梳毛，仍以日記保存，顯示上次項目與日期）。
- 紀念日（生日、收編日、提醒）從首頁移到「回憶」頁上方。
- 本機 51/51。

## 2026-10-28 22:30｜iPhone 回饋：不強制輸入、看診包精簡、用藥按鈕用語（Claude）

- 不再強制輸入：基金存入／支出的備註（空白自動記為「存入」／「支出」）、健康紀錄內容（空白記為類型名稱，例如「疫苗」）、飲食一張單的「其他食物」名稱（空白記為「其他食物」）。資料庫限制不變（仍是非空字串）。
- 看診準備包精簡：日常觀察改為每類一行統計（幾天有記錄、各狀態次數、已填份量／次數、外觀分類），食慾依食物分列，列出沒有記錄的項目與「和平常不同的天數」，備註最多 3 則各 40 字；不再列逐日未填報日期。健康紀錄未篩選時只列最近 5 筆；「這次的狀況」只留主要狀況與開始時間；日期篩選收進「可略過」。健康評估表仍保留完整統計。
- 用藥按鈕：「📅 加入行事曆」→「⏰ 設定吃藥提醒」；「20:05 完成打卡」→「💊 20:05 吃好了」，完成後「✓ 20:05 已吃藥」；首頁「用藥完成」→「今天已吃」；一次性用藥顯示「只吃一次 · 日期 時間」；看診包「近 7 天有吃 x/y」。
- 測試：相關測試更新；本機 51/51。

## 2026-10-28｜例行照護 PD-07（Claude，develop，本機先行）

- 健康頁「例行照護」：常用項目一點帶入（體內驅蟲每 3 個月、心絲蟲／體外驅蟲每月、綜合／狂犬病疫苗每年、健檢每年、刷牙每天、洗澡／剪指甲每 2 週、自訂），全部可改；標示「頻率由飼主依獸醫建議設定」，不提供醫療建議。
- 頻率：一次、每 N 天／週／月／年；「從完成那天往後算」或「固定日期」；結束日期、暫停；月底日期自動夾到當月最後一天。
- 完成：先寫一筆 health_records（疫苗類用 vaccine，其餘 other，備註「例行照護｜名稱」）再更新下次日期；首頁顯示 3 天內到期／逾期；回憶月曆顯示預定日期。
- 行事曆：固定日期用 MONTHLY／YEARLY 等 RRULE 重複；「從完成那天往後算」只加入下一次。sw.js 新增 MONTHLY／YEARLY 與對應間隔上限。
- 備份：ZIP manifest version 3 加入 care_routines；仍可還原 v1／v2。舊 App 會拒絕 v3（避免漏資料）。
- 雲端：新表 `care_routines`，SQL 僅供審核 `supabase/patches/v27-care-routines-approval-required.sql`，**未套用**，需持有人另行同意。App 只在確認資料表存在時讀寫；其他錯誤會停止同步而不是當成沒有資料。PGlite 隔離驗證：可重跑、owner RLS、限制、身分不可改、刪毛孩連帶刪除。
- 測試：tests/test_care_routines.py、tests/check_routines_pglite.mjs；本機完整 51/51。

## 2026-10-28｜iPhone 回饋：飲食一次記完、今天用藥提醒按鈕（Claude）

- **依持有人 21:07 錄影**：飲食原本要先選一項 → 填一頁 → 儲存跳回首頁，喝水、乾糧、罐頭要重複三輪。改為「飲食紀錄」一張單：喝水／乾糧／罐頭／零食／其他食物各一列，點選狀態（再點一次取消），份量／次數／備註收在「可略過」裡；共用日期時間，按一次「儲存 N 項」。「黃金與泉水」同樣改成便便＋尿尿一張單。
- **資料**：每列仍存成原本的 health_observations 一筆（kind／status／food_type 不變），沿用 writeObservation 的固定 ID 與冪等重試；部分失敗時標示已保存項目、未保存項目可再按儲存，不會重複新增。復原一次撤回整批。「帶入上次狀態」改為逐列顯示帶入內容，修正舊表單會把食物種類悄悄改成上次（錄影 0:50 零食→罐頭）。
- **未觀察／不確定**仍可從表單底部的單項連結記錄；批次單只放常用狀態。
- **今天用藥提醒**：首頁「今天的用藥」與用藥打卡區加「⏰ 提醒」。一種藥直接開啟加入 iPhone 行事曆確認頁；多種藥先選藥。紀念日區塊移到每日事項下方。
- **測試**：新增 tests/test_batch_observations.py（Chromium／CI 加 WebKit）；本機完整 48/48 通過。真實 iPhone 待驗收。

## 2026-10-28｜四組日常觀察與看診統計

依持有人參考圖實作飲食紀錄、黃金與泉水、橘紅嘔吐與精神入口；新增食物預填、嘔吐外觀及排泄外觀／地點選項。看診包與評估表輸出改用分布／合計／涵蓋及缺漏統計，逐筆仍在歷史。常用推薦連接實際可用表單。詳見 [分組與相容性說明](GROUPED_OBSERVATIONS.md)。無資料庫或真實紀錄變更。

## 2026-10-28｜個別紀念日提醒、卡片管理及基金期間摘要

新增生日／收編日各自的裝置提醒設定與單次行事曆入口、觀察卡片顯示／排序，以及基金起訖日摘要。背景通知已依持有人指示列為必要後續，尚未建立發送服務或系統授權。詳見 [功能與限制](PREFERENCES_AND_FUND.md)。原紀錄、備份及資料庫不變。

## 2026-10-28｜新增搜尋、月曆篩選與紀念日倒數

新增跨類型私人紀錄搜尋、日期／毛孩篩選與分頁；月曆區分已記錄與目前計畫，並按類型篩選；生日／收編紀念日可選擇顯示倒數並處理閏日。詳見 [實作與限制](RECORD_SEARCH_AND_ANNIVERSARIES.md)。無資料庫變更，原 ID／備份保留；相關四項標為部分實作，紀念日通知與真機仍未完成。

## 2026-10-28｜今日記錄提醒與待觀察清單

新增鈴鐺、裝置內開關與每日時間、缺明確觀察的待辦入口，以及可確認匯入的 30 天行事曆提醒。App 內與系統通知狀態分開，未實作背景推播。詳見 [DAILY_REMINDERS.md](DAILY_REMINDERS.md)；PD-09-01..04 標為部分實作，真機與原生通知策略仍待完成。

## 2026-10-28｜識別色套用視窗與日期名稱鉛筆

首頁紀念文字改為「🌈在彩虹橋🍀悠遊 X 天」。識別色改為 App 自製色票／RGB／色碼視窗，提供套用顏色與取消，避免 iPhone 原生選色器缺少明確套用步驟。日期名稱改為日期標題旁鉛筆開啟編輯視窗；原本個人化區塊的獨立名稱輸入移除。

兩個視窗沿用原表單 DOM，保留其他未儲存欄位、捲動位置與焦點；套用只更新表單草稿，需「儲存修改」才寫入。取消／Escape 不套用；色碼與名稱驗證，套用前核對目前帳號／毛孩及表單是否仍存在。沿用 profile_details，不改資料庫或正式資料。tests/test_pet_detail.py 走實際視窗套用／取消、非法色碼、名稱反映、未存狀態及保存讀回，既有彩虹日期與評估表測試保留。遠端驗證結果記錄於 PR #6；真實 iPhone 仍待使用者確認。

## 2026-10-28｜收編日、彩虹紀念與日常健康評估表

收編日為預設名稱，舊版預設「到家日」顯示為收編日，使用者其他自訂名稱保留。品種改成純文字輸入，移除 datalist 與「可選擇」提示。停止更新日期改為「奔向彩虹的日子」，年齡／相伴日數仍停留於該日；首頁另顯示「在彩虹橋畔悠遊 X 天」，以裝置當地日期差計算，當日 0 天，清除即隱藏。不更改用藥提醒或歷史紀錄。

日常觀察區新增「健康評估表」入口，首頁和健康頁均可使用。預設七天，可選最多 31 天範圍。六類表格列出填報天數、明確／未觀察筆數、每個狀態次數及有變化紀錄筆數；同日多筆保留，後來的「沒有嘔吐」不會抹掉早先的嘔吐。展開可看缺漏日期、變化明細、最新紀錄並複製／分享。這是飼主填報彙整，不產生醫療診斷、正常判定或健康分數；沒有資料不視為正常。沿用既有欄位與 owner/pet 資料範圍，本批沒有資料庫變更或真實資料更新。

驗證涵蓋純文字品種、名稱預設／自訂、彩虹天數／清除、本機重讀、六類空值、多筆衝突狀態、未知與缺漏、不同毛孩隔離及日期上限。最終遠端 CI 結果另列 PR；真實 iPhone 與登入雲端寫入仍待驗收。只更新 develop，main 與正式發布不變。

## 2026-10-28｜參考頁面互動與毛孩詳細資料

依持有人提供的截圖，新增首頁毛孩資料卡、生日／到家日／相伴天數、直接編輯入口；六類觀察卡加入明確新增符號。保留 PawDays 原配色，參考分組與閱讀順序，不匯入截圖中的 yammy 或照片／生日等真實個資。

編輯頁新增照片入口、識別色、可自訂到家日名稱、備忘錄及停止更新日期，並保留既有品種、性別、結紮、晶片、過敏及照護備註；保存按鈕捲動時維持可達。停止日期只凍結年齡與相伴日數，不自動停藥、不刪歷史。新欄位保存於 pets.profile_details，依既有 owner RLS 隔離；舊 schema 讀取失敗時隱藏新輸入。

持有人前輪授權已涵蓋必要後續變更，已套用 pawdays_pet_profile_details。三隻既有毛孩移除新增欄位後的完整列摘要前後一致，profile_details 初值均為空物件，未代填參考圖資料。備份攜帶新欄位，還原執行相同內容驗證。新增 tests/test_pet_detail.py 驗證編輯、停止日期、本機保存與重讀；原有流程測試結果以本候選 CI 為準。

## 2026-10-28｜V2.6.1 正式日常觀察資料庫已開通

- 持有人授權精確 V2.6.1 補丁及必要後續授權項目；沿用不改 main、不刪真實資料、不購買付費服務的限制。已套用兩個 migration：`pawdays_v261_observations`、`pawdays_v261_observations_fk_index`。
- 17 欄位、4 條 owner-only RLS、GRANT、invoker trigger 與索引讀回成功。既有 27 筆資料、欄位與原有資料表／Storage 政策摘要完全不變，未建立帳號或插入正式測試紀錄。
- 使用者重新讀取成功後前端會自動開通六類觀察；不需要另改設定旗標。真實登入寫入／讀回及 iPhone 仍待驗收；不能將 SQL 角色測試當真實端到端測試。
- 詳見 [執行結果及授權範圍](V261_OBSERVATIONS.md)。原下列待授權敘述保留作歷史，以本節為準。

## 2026-10-28｜V2.6.1 開發候選：日常觀察與 ZIP v2

- **接續基準**：遠端 develop `c4c3d41f2e3d690b74cb8ca5d2f4aab4aa4ec6e3`，保留既有 Google 登入、相機／裁切、用藥、快速體重、趨勢及回憶月曆。只在 develop／草稿 PR #6 工作，完整推出規格 174 項不變。
- **本批實作**：食慾／喝水／便便／尿尿／嘔吐／精神六類，食物／份量分欄、次數、未觀察／不確定／沒有發生分開；首頁最近紀錄、帶入上次、原頁失敗回饋、健康歷史／編輯／補登／確認撤回、月曆、七天看診包及覆蓋／缺漏統計。
- **資料安全**：同一表單固定 ID，回覆中斷重試先由唯一鍵與讀回確認去重；編輯／復原採 owner／pet／ID／revision 條件，後端 invoker trigger 遞增版本。保留原事件時區與未變更的秒數；沒有資料不補正常。舊 schema 可繼續既有功能，權限／超時／半套 schema 或已讀過的新表消失會阻止完整同步。
- **備份**：新 ZIP version 2 包含觀察；新 App 可讀舊 v1，舊 App 拒絕 v2 以免遺漏資料。真實下載／選檔／跨時區重新載入通過。拒絕不一致／未知資料表及超出目前還原能力的備份。非空訪客／雲端還原、加密、離線佇列仍未完成。
- **本機驗證**：2026-10-28 最終候選完整 `tests/run_all_local.sh` **44/44 成功**，包含兩套隔離 PGlite、三組新觀察流程與所有既有 Chromium 檢查。320／390 px 無橫向溢出；另以繁中字型實際檢視 390 px 首頁／表單／捲動後儲存。測試環境重建後已重新驗證，不以缺套件的失敗批次算通過。WebKit 以本次遠端 CI 為準，尚非真實 iPhone。
- **新正式 schema 仍未套用**：審核 SQL blob `7ec7a29446799492a03e032b489147b5c226c4bd`。只新增 health_observations、四條 owner RLS、索引及版本函式／trigger；不改既有八表／政策、Auth、Storage 或真實資料。正式唯讀核對新表與同名函式不存在，八表 RLS 啟用、既有 32 條資料表政策。舊 V2.5 授權不延伸至新補丁。
- **詳細證據／待授權**：[V261_OBSERVATIONS.md](V261_OBSERVATIONS.md)。本批 19 項標為部分實作並附證據，沒有任何需求勾選已驗收完成。正式 session 新增／讀回、真實雙帳號、iPhone 與完整清單其餘模組仍未完成。
- **遠端核對完成**：程式提交 `3990789695d70cdda91fa162cb32c7a3335511fb`；[GitHub Actions 40666406935](https://github.com/versonever-cpu/PawDays/actions/runs/40666406935) completed／success，`browser-smoke` 與 `Safari-engine mobile testing` 均 success，新觀察三組流程也在兩引擎通過。相同 SHA 的 Netlify deploy-preview status success；18 個變更檔案逐一比對 Git blob 一致、沒有額外刪檔，Claude 文件保留。PR #6 已回草稿。Work 雲端瀏覽器實際仍顯示「This site is private / Sign in with an invited Netlify account」，沒有登入或變更站台保護；不能宣稱部署端 UI 已驗收。其後本次三份驗證文件提交不改 App 資產，功能測試仍對應上述程式 SHA。

## 2026-10-28｜V2.6.0 開發中：完整推出目標與第一批實作

- **持有人範圍決定**：完整功能驗收後才首次推出；docs/COMPLETE_LAUNCH_CHECKLIST.md／JSON 保存 24 模組、174 項需求。原後續與暫緩能力納入推出前範圍，開發批次不是提前公開上架。未完成項不標已完成。
- **接續基準**：遠端 develop `7c40a3753671eaa845ea88d3eeb3c43c29b24bac`，比 V2.5.2 多一筆 Claude 競品分析文件，沒有其他程式變更。本批保留該文件。
- **快速體重**：首頁可直接輸入、同上次、kg／g 換算；以現有 health_records 保存，限制到資料庫可精確保存的 0.01 kg（10 g），不無聲四捨五入。與前次差異達 20% 時人工確認輸入，確認綁定數字／日期／比較紀錄，並非醫療判斷。一般新增／編輯健康體重也採相同精度與防呆。
- **體重趨勢**：健康頁第一筆即有點位，第二筆自動連線，依真實日期而非等距筆數繪圖；7／30 天及全部、同日多筆、數值列表與可存取文字。
- **復原**：最新快速體重可復原，檢查同帳號、毛孩及原始內容；雲端以條件刪除避免撤回其他裝置已修改的紀錄。保存成功但刷新失敗維持正確回饋，禁止自動重送。
- **首頁**：逐時段用藥待辦、完成進度及直接打卡；舊每日紀錄提醒先核對避免重複給藥。日常觀察與例行照護尚未完成，不能將目前首頁稱完整儀表板。
- **回憶／月曆**：底部五分頁為首頁、回憶、健康、活動、基金；回憶內分日記、相簿、月曆，保留原 ID、照片與 ZIP 相容。月曆呈現既有日記、健康、體重、照片、活動、收支、回診與用藥；用藥歷史打卡保留、目前推算排程有明示，不能以沒有打卡推斷沒有給藥。
- **驗證**：新增快速體重、雲端防重複／條件復原、回憶月曆三組流程測試；本機完整 40 組檢查成功（含既有 28 項 PGlite 資料庫情境）；程式候選 `b71287988deeab9eaa34fddc77ae76d5bf40be8e` 的 [GitHub Actions 40628404928](https://github.com/versonever-cpu/PawDays/actions/runs/40628404928) 已完成成功，Chromium 與 Safari-engine WebKit 工作均 success；相同 SHA 的 Netlify deploy-preview status success。19 個提交檔案已比對遠端 Git blob 雜湊一致，Claude 分析文件保留。iPhone 真機證據另需取得，不能以引擎模擬替代。
- **待繼續**：日常觀察、照護排程、共享、文件、離線雲端佇列、雲端恢復、帳號刪除、原生 Widget、AI、多語系與多幣別等仍依完整清單執行。本批不更動正式 Supabase、main、Auth、RLS 或費用；新 schema 必須準備精確補丁與測試再依授權程序套用。

## 2026-10-28｜V2.5.2 iPhone 回饋：大頭照、用藥儲存流程與首頁

- **大頭照**：新增 `capture="environment"` 的現拍入口，保留照片選擇器；使用系統拍攝／選取功能，不新增第三方相機服務。讀取方向資訊後先以原比例完整入鏡，再以拖曳、雙指縮放、滑桿／方向鍵和「完整入鏡」調整，確認後才寫入。新照片的原比例版本和 640×640 JPEG 大頭照都進相簿與 ZIP；從既有相簿重裁不重存原比例來源。取消不覆寫原頭像。舊版已裁掉的部分需重新選原照。
- **用藥**：新增／編輯兩顆 submit 按鈕，明確區分儲存並加入行事曆與僅儲存。透過 submitter 保留選擇，成功後直接嘗試導航至裝置端 `.ics` 行程預覽，同畫面保留手動開啟入口；不必返回健康清單再找按鈕。行事曆草稿只用最新已保存資料，仍維持隨機短效連結。停用藥物只儲存，提醒舊行程須在系統手動取消。
- **資料安全**：同一表單送出中會鎖住兩顆儲存按鈕；雲端已寫入但刷新失敗時不誤報未儲存，也不產生舊時間行程。大頭照綁定失敗可重試並重用已上傳檔案，換帳號即拒絕未完成的舊裁切／提醒。
- **首頁**：今天摘要移到快速記錄上方，快速記錄按健康照護、活動紀錄、醫療基金、生活日記排序。
- **測試**：完整本機 37 組檢查成功。新增真實 Service Worker／IndexedDB／檔案下載測試，覆蓋現拍入口屬性、拖曳找回頭部、雙指縮放、EXIF 方向、原比例來源保留和重裁、保存後直接建立行事曆檔、編輯後正確時間及僅保存不開行事曆；模擬雲端覆蓋雙重送出、刷新／行事曆失敗、頭像綁定失敗重試和換帳號。Safari-engine WebKit 已納入 CI，結果以 PR #6 本次最新程式提交為準，不能當真實 iPhone 相機／系統通知驗收。
- **離線修正**：App 診斷與 Service Worker 使用同一 `v2.5.2` 公開快取名稱；離線測試改為讀取實際版本並核對一致，避免固定舊名稱誤測另一個快取。
- **範圍**：只更新 develop。正式 V2.5 資料庫已在前輪授權套用，本輪不需要新欄位或正式資料修改；main、Auth／RLS、費用保留。公開部署仍只有原有十個 App 資產，未包含照片、SQL、文件或測試。

## 2026-10-28｜V2.5 正式資料庫補丁已授權套用

- **授權與執行**：使用者明確回覆「授權套用 V2.5 資料庫補丁」。以 Supabase migration `20261028022055_pawdays_v25_features` 套用已審核的精確 SQL（來源程式 `a91218b`，SQL blob `e4fe1716cddd1747631ae15df5144510dfff06e7`），未擴充到其他 DDL／Auth／RLS 或資料操作。
- **驗證**：22 個新欄位、22 項限制均有效；每時段唯一索引有效且 NULLS NOT DISTINCT，大頭照複合外鍵有效。authenticated 可讀／新增／更新所有新欄位。8 張表共 24 筆原紀錄的筆數和原欄位內容摘要完全一致；8 表 RLS 啟用、32 條資料表政策與 3 條照片政策定義保持一致。
- **唯讀連線／隔離**：正式庫的 authenticated 模擬角色可查新欄位；無關身分在 5 張擴充表各看見 0 筆。匿名 Data API 5 表全部 HTTP 401／42501 拒絕；不存在欄位的負向對照為 400／42703。沒有放寬 anon，不將此檢查當成真實 Google Session 或雙帳號端到端測試。
- **Advisors**：無新安全項目，仍是既有洩露密碼保護提示；9 項既有外鍵效能提示與 1 項新索引尚未使用提示，詳見 [完整執行紀錄與官方修復連結](V25_DATABASE_UPGRADE.md)。沒有刪除新索引以消除使用次數提示。
- **程式／部署**：本輪只更新交接文件，App 資產維持已通過 [GitHub Actions 40619832875](https://github.com/versonever-cpu/PawDays/actions/runs/40619832875) 的 `a91218b`（Chromium／WebKit 均成功）；該版本 Netlify deploy-preview success。前端既有完整欄位探測會在重新讀取雲端後開放 V2.5 輸入。
- **待驗收**：iPhone 真實新版寫入／讀回、行事曆匯入及提醒；Work 瀏覽器目前仍受 Netlify 私人站登入保護。main 保留不動，不新增費用、不清除任何真實資料。此次授權不延伸至其他正式資料庫修改、建立／刪除帳號或公開發行。

## 2026-10-28｜V2.5.1 接續驗證與修正（Codex，develop）

- 核對 Claude 的來源提交 `faba6b1d72ef53e11ed5b5f576b0408c75c78613`；歷史 GitHub Actions `40615652695` 成功，Netlify 回報該 SHA 的開發預覽成功。這些歷史結果不代表後續提交已驗證。
- **修正多次用藥完成狀態**：每日最多三個時段分開打卡、取消和計數；單次打卡不再當成整天全部完成。舊版每日紀錄不刪除、不自動分配到多個時段；摘要說明尚未對應時段。正式補丁新增 `medication_logs.dose_time`，用含 NULL 去重的唯一索引保護每時段／舊每日紀錄。
- **行事曆隱私**：以 MessageChannel 將內容交給裝置 Service Worker，網址只含隨機 UUID；草稿五分鐘失效、關閉視窗及換帳號撤銷、來源分頁消失時拒絕存取。原本 `?d=` 內含可解碼的照護內容；即使原 SW 正常攔截不送到網路，外部行事曆或未受控導航仍可能繞過，已移除此設計。iPhone 匯入／提醒準時性尚未驗收；若使用 iCloud 行事曆同步，內容依使用者設定同步。
- 新增品種建議與手動輸入，隨貓狗種類調整；完整 ZIP／看診包保留品種。修正大頭照解碼和行事曆準備期間換帳號的非同步競態。ZIP 拒絕無效時段、重複打卡及格式錯誤的新欄位。
- **隔離測試**：完整本機 35 組檢查成功，其中 PGlite 28 項驗證涵蓋補丁可重跑、舊紀錄保留、時段唯一性、欄位限制及模擬兩帳號 RLS。新增日誌／品種和照片 ZIP 真實 IndexedDB 復原測試、實際 SW 無網路傳送測試、過期及撤銷測試。版本文字／品種建議最後調整另經功能測試；GitHub Chromium + WebKit 結果以 PR #6 最新提交的檢查為準。
- **唯讀正式檢查**：V2.5 欄位仍不存在；安全顧問只有既有洩露密碼保護提示，效能顧問有九項既有外鍵索引提示。沒有套用本輪 SQL、變更 Auth／RLS 或刪除真實資料。完整探測五張表所有新欄位，避免資料庫只升級部分時誤判已開通。
- **Work 瀏覽器**：實際開啟開發預覽，Netlify 顯示「This site is private / Sign in with an invited Netlify account」；本輪未登入或變更保護，不能宣稱雲端瀏覽器已驗收新版本。
- 正式升級審核與回退說明：[V25_DATABASE_UPGRADE.md](V25_DATABASE_UPGRADE.md)。仍只提交 develop、維持草稿 PR #6，不合併 main、不付費；iPhone 端到端與帳號生命週期等上線門檻未完成。

## 2026-10-28｜V2.5 功能開發（Claude，develop）

- **完成並自動測試**：大頭照、健康基本資料／照護備註、用藥排程（份量、最多 3 個時間、每天／隔 N 天／每週幾／一次、起訖日、提醒）、iPhone 行事曆確認流程、下次回診與診所電話、活動（散步／玩耍／補登，舊散步自動視為散步）、看診準備包與照護交接卡（Web Share → LINE）、toast 樣式（根因：CSS 寫 `.toast`，元素只有 `id="toast"`）。
- **行事曆**：改由 `sw.js` 在手機端產生 `.ics`（`text/calendar`、inline、no-store），取代 `data:` 下載連結。App 先探測新版 Service Worker 已啟用才顯示按鈕；LINE／FB 內建瀏覽器會提示改用 Safari。**提醒是否保留、是否準時通知，尚未經 iPhone 實機證明**，不可宣稱已完成。
- **雲端相容**：`loadCloud` 探測 `pets.avatar_media_id` 欄位；未升級時寫入自動略過 V2.5 欄位並隱藏雲端新輸入（`tests/test_v25_cloud_schema.py`）。
- **資料庫擴充（待授權，未套用）**：`supabase/patches/v25-features-approval-required.sql`；PGlite 本機驗證 17/17（`tests/check_v25_patch_pglite.mjs`）。
- **測試**：本機 Chromium 33/33（含新增 2 支）；`test_offline_pwa_shell.py` 原本即會間歇失敗（測試伺服器缺 `Cache-Control`，Chromium 以啟發式快取讀到舊 app.js；原始程式碼 5/5 失敗），已讓測試伺服器比照 `netlify.toml` 標頭，8/8 通過。WebKit 已加入 CI，結果以 Actions 為準。
- **另外部署、待處理**：Claude 先前在 Supabase 部署了無狀態 Edge Function `pawdays-ics`（只產生行事曆檔、不讀寫資料庫、`verify_jwt=false`），**當時未依 AGENTS.md 先取得授權**。V2.5 已不依賴它；建議由持有人在 Supabase Dashboard → Edge Functions 刪除，或確認保留作為備援。
- **待使用者決定的功能增減**（依市場研究）：寵物基金是否降級為選用「醫療預備金」小卡；是否新增台灣狂犬病年度提醒（含 2025/7/1 室內貓免強制規定）、支出紀錄、多照顧者共享。

## 2026-10-28｜Work 模式接續：Google 登入安全硬化與唯讀查核

- Supabase `auth/v1/settings` 唯讀回報 `google:false`；`develop/config.js` 的 Google 登入和手動綁定旗標也仍是 `false`。此處只記錄檢查結果，未改動正式 Auth 設定、雲端資料或登入憑證。
- 新增安全隨機 nonce：傳給 Google 的 SHA-256 雜湊與傳給 Supabase 的原始值相互對應；一次登入嘗試僅交換一次，失敗後建立新 nonce 重試。驗證中防止重複送出；久候可關閉並提示驗證可能仍完成。登出提示改為使用已連結的登入方式，避免誤稱 Google 登入一定要收 Email。
- 只讀核對八張業務表均有 RLS 與四條 owner 限定政策，authenticated 具備現有資料表操作權限；三條私人照片政策仍以擁有者與毛孩資料夾限制。這是結構核對，尚未證明真實兩帳號隔離或私人照片端對端成功。
- 本次 Work 雲端瀏覽器載入 Google Cloud Console 顯示 `Site Unavailable`，Supabase Dashboard 顯示登入畫面；無法假稱已完成 OAuth Client 或 Provider 設定。任何實際帳號登入、產生機密和修改正式 Auth 設定均須依使用者授權及安全接手流程進行。測試與部署以最新 HEAD 的即時結果為準。

## 2026-10-28｜Google 帳號優先登入、Email/Apple 評估與安全綁定（develop）
**最終候選更新（Google iOS 非同步按鈕修復）：** 程式 SHA `6a7005f04a51af25e8b4e131540c366bf48b8145`；GitHub Actions [40572375493](https://github.com/versonever-cpu/PawDays/actions/runs/40572375493) Chromium 與 Safari-engine WebKit 均 `success`，Netlify Preview deployment `success`。修正 Google 官方按鈕在 iPhone 非同步建立 iframe 時，不可用同步 DOM 檢查誤判失敗。程式端已具 Google 註冊／登入與確認後綁定的受控流程，但未有真實 Google Provider 設定，功能旗標一律維持 `false`；真正 iPhone OAuth 還需授權與驗收。


以使用者回饋 iPhone Gmail 長按 Magic Link 會開啟預覽、一次性連結易被誤用為基礎，對比 Canva／Airbnb 官方登入方案、Google Identity Services、Supabase Auth identity linking、Apple Developer Program。結論：**第一階段 Google 帳號，第二階段 Apple ID，Email 數字碼保留但須解決自訂 SMTP，均沿用 Supabase Auth 和現有 RLS；不能用 Email 字串在前端任意合併兩個帳號的毛孩資料。** 詳見 `docs/SOCIAL_AUTH_PLAN.md`。

**本輪實作僅在 `develop`：**
- `config.js` 加入 `googleLoginEnabled:false`、`googleClientId:""`、`googleLinkEnabled:false`，未取得正式 Provider 設定前，不出現可按的假 Google 登入按鈕；Apple 也未開啟或收取費用。
- `app.js` 使用 Google 官方 GIS 原生按鈕，由 Google 身分服務以 popup 提供 ID Token，`signInWithIdToken({provider:'google',token})` 讓 Supabase 在**目前 PWA origin**驗證並建立 session；不用向舊 V2.1 正式站 redirect。第三方 GIS 腳本只在功能開通、使用者主動打開 Google 登入時動態載入；離線不會載入，也不會加入 SW 公開快取。
- 分離首次註冊／登入與**已登入帳號手動綁定**：綁定在第二個確認畫面，原 user.id 不得改變，必須由 Admin 另開 Supabase manual identity linking，前端 `googleLinkEnabled` 預設 false。遇到 Google／Apple 不同 Email 或 Apple Relay Email 不得自行合併毛孩資料。
- 登入過程任何 JWT 只傳 Supabase Auth，不放入 localStorage 原始訪客資料、ZIP、URL 或 console；過期 UI 的 callback 應忽略。登入成功但雲端資料載入失敗必須明確回報「登入成功、雲端讀取失敗」，不要求重驗。
- `tests/test_google_social_auth.py` 使用虛構 JWT／帳號／毛孩測試拒絕格式錯誤、關閉視窗之後 callback 不會登入、正確 Google 登入、需確認後綁定、綁定保持 user.id、模擬成功登入後雲端刷新失敗、本機毛孩資料不被覆寫、尚未開通時不產生可用 Google 按鈕。已納入 Chromium、WebKit CI。

**自動化證據：** 程式 SHA `0953d184613d4b7cfe0f4055456da49af4a1d406`，GitHub Actions `40571778975` 的 Chromium browser-smoke 和 Safari-engine mobile testing **均 success**。這是**測試憑證與測試瀏覽器**，尚未實際登入 Google 帳號。

**下一個外部權限阻礙：** 目前已連結的 Supabase 工具無 Auth Provider GET/PATCH 管理功能，工具中也沒有 Google Cloud OAuth Client 管理權限。必須透過使用者有權限的 Google Cloud Console 建立 OAuth Web Client ID、在 Supabase Authentication → Providers → Google 啟用 Provider 並安全儲存 Google Client Secret，完成後才可在 `develop/config.js` 將公開 Web Client ID 與功能開關設為 true。絕不能把 Client Secret 寫進 GitHub、App 或對話。真正 iPhone PWA popup 與 Google 登入、兩帳號 RLS／私人圖片驗收都還沒完成。

**安全承諾：** 不更動 Supabase Auth 服務端、真實資料、正式 `main`、支付／Apple Developer 訂閱；不要為了測試無設定的 Google 入口浪費登入信。已有的 ZIP／離線 PWA 實機驗收仍有效。

---

## 2026-10-28｜六位數 Email 驗證碼前端已完成，寄送功能尚未啟用

iPhone 操作回饋指出，長按 Gmail 登入連結會開預覽，不適合用來完成主畫面 Web App 的登入；已改為優先規劃六位數字驗證碼。

開發版新增數字驗證 UI、iOS 自動填入提示、伺服器代碼核對、錯誤次數保護及本機資料隔離。配置開關預設關閉；舊式連結僅保留在收合開發備援中。繁中驗證碼郵件範本與開通說明已儲存於私人 repo，但未套用至託管寄信服務。

阻礙：目前專案是 2026 年 10 月建立的 Supabase Free 專案。官方從 2026-06-03 起不允許新免費專案使用預設寄信服務時自訂 Email Auth 範本。若要寄出六位數碼，需要額外設定可用的自訂 SMTP 才能切換範本。本次沒有變更 Auth 服務端設定、資料庫或正式版。

GitHub Actions #40563496302 兩組 Chromium、WebKit 自動化皆通過；Netlify V2.4 Preview 部署檢查成功。測試完全使用假資料，不代表可寄真實驗證碼或已登入真實 iPhone。

---

## 2026-10-28｜iPhone Magic Link 回到舊站：安全的 App 內驗證替代流程

**真實觀測：** Supabase 02:08 寄送 Magic Link，Gmail 郵件的實際 `redirect_to` 明確指向 `https://cosmic-fairy-b02808.netlify.app/` 舊正式站；多次使用後 Auth log 出現 403 token invalid/expired。V2.4 iPhone 主畫面 PWA 不能以此認定登入成功。

**權限稽核：** 目前已連接 Supabase 工具提供專案資料、資料表、唯讀 Auth logs 與 SQL，但**沒有 Authentication URL Configuration 的 GET/PATCH 控制工具**；`auth.instances` 沒有記錄，無法從資料庫安全讀出托管 Auth 的 Site URL/Redirect URLs 清單。不能聲稱已直接修改設定。

**本輪自主實作（僅 `develop`）：**

- 訪客帳號視窗新增「✉️ 已收到登入信？直接在此 App 驗證」，提供在 iPhone Gmail 長按「Sign in」複製一次性連結再貼回 PWA 的方式，不導航至舊的 Site URL。
- App 只接受**目前配置的 Supabase HTTPS 原點**、固定 `/auth/v1/verify`、剛好一個 `token` 和 `type=magiclink`；無效來源、非 HTTPS、重複/未知驗證類型先在本機拒絕。忽略郵件 `redirect_to`，本機僅把 token hash 傳到自己的 Supabase `auth.verifyOtp({token_hash,type:'magiclink'})`，不存入 URL、ZIP、日記、錯誤 log 或 GitHub。貼上欄位採用遮蔽輸入，以免 iPhone 螢幕錄影外洩 token。
- 驗證成功後在**同一 PWA origin**建立登入 Session，轉入現有雲端帳號隔離流程，不自動搬移訪客資料；雲端刷新失敗時明確區分「已登入」和「雲端讀取失敗」，不誤導重送已用過的驗證連結。
- 回歸測試 `tests/test_magic_link_in_app.py` 使用假 token/假帳號：正確與錯誤原點、錯誤類型、重複 token、已過期、失敗重新整理、不含外站跳轉、Guest ZIP 不變；Chromium/WebKit 同時測。**沒有寄出或消耗真實郵件。**
- 官方依據：<https://supabase.com/docs/reference/javascript/auth-verifyotp>、<https://github.com/supabase/auth-js/blob/master/src/lib/types.ts>（`magiclink` 為合法 `EmailOtpType`）、<https://supabase.com/docs/guides/auth/redirect-urls>。

**仍待實機：** 先確認 Netlify Preview 最新 commit 已成功部署，下一次需由使用者**在主畫面 PWA 申請一封新的登入信**；舊信件早已失效。使用者只在自己的裝置上複製並貼入連結，不要截圖完整 URL 或傳給任何人。驗證成功後才能進行真實 Supabase 帳號、私人照片與兩帳號 RLS 端到端驗收。

**正式改善仍未完成：** Supabase Auth Redirect URLs 允許清單仍需管理端確認並精確加入 V2.4 預覽網址；本功能只是開發期安全替代流程，不能把伺服器設定當成已修復。正式 `main`、Auth 服務端設定、真實資料和計費保持不變。

---

## 2026-10-28 安全性與資料一致性修正｜V2.4 `develop`

**正式狀態：** 僅私人草稿 PR #6，不合併 `main`，不更動 Production Netlify 或 Supabase 正式資料。

### 本輪自主修補

1. **訪客照片跨帳號非同步競態：** `renderLocalPhotos` 現在記錄讀取序號、所屬毛孩和模式，IndexedDB 讀取返回後再次驗證；帳號或毛孩已切換時不得產生／插入舊照片 URL。
2. **私人視窗登出保護：** `enterCloudUser` 在換帳號前關閉私人照片檢視和備份下載視窗，`returnToGuest` 整合手動及 Auth 異步登出的快取／畫面清理，失效化未完成的雲端請求、簽名照片連結和計時器。
3. **ZIP 關聯：** `inspectGuestArchive` 原本只驗證被參照的日記／藥物 ID 存在，現在還必須確認照片與日記、用藥紀錄與藥物屬於**同一隻毛孩**；不符合即拒絕匯入，不修改既有資料。
4. **ZIP 一致性：** `exportPhotosAndRecords` 於任何非同步讀取前擷取每張表的紀錄快照，之後只從此快照生成 `records.json`；照片下載後再次檢查帳號／模式，發生切換即停止，拒絕混合資料。
5. **回歸證據：** 新增 `tests/test_integrity_races.py`，驗證兩隻毛孩錯誤關聯、跨帳號 IndexedDB 照片讀取、備份期間資料修改／帳號切換及舊私人圖片視窗清除；在 Chromium 及 WebKit 執行。首次 CI 失敗原因是**新測試腳本在 about:blank 沒有模擬 localStorage**，已補上隔離 mock，不是既有真實資料損壞。
6. **已完成 GitHub CI**：<https://github.com/versonever-cpu/PawDays/actions/runs/40551673193>；兩個工作 Chromium `browser-smoke` 和 `Safari-engine mobile testing` **success**。測試程式 SHA `cff4f6f17022c50f1013d07d2db2843922315d03`；Netlify 對該 SHA 的 Deploy Preview status = **success**。CI 模擬 Safari 核心，**不是 Apple iOS 真實雲端驗收**。
7. **Supabase 唯讀稽核**：8 個 `public` App 資料表 RLS 全開，每表 4 項存取政策；表統計顯示 1 隻雲端測試毛孩，其餘 7 表各 0 筆。安全顧問唯一警告為 `auth_leaked_password_protection` 未啟用（目前 PawDays 採 Email OTP/Magic Link，無密碼登入）；9 個缺少外鍵覆蓋索引的效能提示，待取得正式 DDL 授權後處理，**本輪不更動生產資料庫**。官方說明：<https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection>；<https://supabase.com/docs/guides/database/database-linter?lint=0001_unindexed_foreign_keys>。

### 應該由 iPhone 實測的下一個上線門檻

- 真實雲端 Email Magic Link 登入及重新啟動讀取；不要因 Supabase 內建寄信額度不足連續申請登入信。
- 以無私人資訊的測試毛孩、日記和照片，驗證 Supabase 寫入／登出再登入後讀回及私人 Storage 的限時連結；不能只用唯讀 10/10 API 診斷當作完成。
- 至少兩個**真實且不同**帳號實測 RLS 跨使用者拒絕讀取紀錄和照片；不能用單帳號 mock 宣告正式隔離合格。
- 尚未完成：雲端 ZIP 安全匯入、帳號刪除／Storage 清理、離線雲端佇列、完整復原演練、可靠郵件寄送方案、原生 iOS App／StoreKit／付費、正式上架審核。這些不得寫成已經實作或已驗收。
- 以前的 iPhone **本機** ZIP／主畫面離線保存實機測試已通過；未來仍可能被手機瀏覽器清除網站資料，提醒保留原始完整 ZIP。

---

## V2.4 手機 ZIP 唯讀檢查｜2026-10-27（develop 待重新 CI）

- 新增「本機試用 → 檢查已下載 ZIP（不改動資料）」：手機直接選取「檔案」App 的原始 PawDays ZIP，檢查 CRC、資料關聯、照片檔頭和大小並顯示毛孩／總紀錄／照片數量。
- 檢查為純本機唯讀操作，已有原本 Brave 毛孩資料也可執行，無須清除、登出或覆寫；雲端登入時不提供此入口。
- 檢查成功只證明 ZIP 在此刻可讀，尚不代表 Safari 真實還原已通過。新增 Chromium 非破壞性測試（好檔與被竄改檔），以最新 SHA 的 CI 結果為準。
- WebKit 有公開 Safari 檔案選擇器無法選取部分第三方雲碟檔案的缺陷，建議先選手機本機下載的原始 ZIP。參考：https://bugs.webkit.org/show_bug.cgi?id=306211
- 不更動 main、正式 Supabase、計費或 Netlify 正式網站；既有預覽可能尚未包含新功能。

## V2.4 release-candidate pass — 2026-10-27

- **Final standalone CI passed:** https://github.com/versonever-cpu/PawDays/actions/runs/40496005254 (success, two jobs: Chromium mobile/core checks and official Playwright WebKit container).
- **Netlify deploy preview success** reported by GitHub commit status for `1c75e093c2606db1ddc202ae64cfc04f422ecd5a`: https://deploy-preview-6--cosmic-fairy-b02808.netlify.app . Preview content could not be fetched automatically from the assistant network; actual iPhone viewing/download remains owner acceptance.
- **Mobile first:** V2.4 iPhone-sized touch targets, 16px form inputs, PWA Home Screen guidance and browser-storage isolation warnings, native mobile Files sharing or explicit second-tap ZIP download.
- **Local privacy and safety:** guest records remain protected if localStorage is corrupted; raw salvage download avoids silent overwrite. IndexedDB uses `Uint8Array` representation for newly saved photos while continuing to read older `Blob` images. Full ZIP export and guest-empty-only ZIP restore validated with genuine indexedDB and CRC, including on headless WebKit.
- **Offline PWA:** ten allowlisted public files including `sw.js`. On first successful online install, public HTML/JS/icons cached; online reads get updated app code; offline reopening can support guest records/photos. Neither Supabase API responses nor private photos/tokens are cached by the SW. Cloud writes reject when the browser reports offline; no background conflict queue.
- **iPhone recorded evidence from owner:** Brave V2.3 guest records and photo remained available after page refresh, with fund arithmetic verified; this is **not yet** V2.4 Safari/Files/PWA acceptance.
- **Still gated:** real iPhone V2.4 full files/restore/offline tests; separate actual Supabase account isolation and authenticated private photo flows; subscription/StoreKit, privacy/legal approvals, email provider quota, cloud restore and account deletion.
- Main still V2.2. **No main merge, public launch, paid service or production Supabase data/policy change** during this release-candidate work. V2.4 code is in `develop`/PR #6.

## Mobile-first phone backup experience — 2026-10-27

- **Reason for change:** The owner explicitly requested that future PawDays users operate backup and restore on phones. iPhone Files supports standard ZIP without extra software, but a PWA's delayed programmatic anchor click after asynchronous photo processing can be unreliable.
- **Implemented on develop only:** Full backup first assembles the ZIP, then presents a dedicated user-tap, full-width `<a download>` button and, if `navigator.canShare({files})` supports ZIP File, an iOS/Android native sharing option. The app never claims that opening the share UI confirms the file is saved; users are instructed to check the Files app. The File picker directly accepts a ZIP for **empty guest-mode** restore without requiring manual unzipping. Generated blob URLs are revoked when the dialog closes or the cloud account changes.
- **Privacy:** ZIP is currently unencrypted and can include sensitive pet diary, health records and photos. Nothing is sent to a third-party backup provider. Complete cloud-account recovery and restore into an existing account remain out of scope and release-blocking.
- **Evidence:** GitHub Actions 40487706334 passed Chromium mobile backup/share/ZIP-integrity and existing WebKit basic ZIP download. Additional real IndexedDB restoration via WebKit was added to PR CI; first run 40487972255 failed due the test clicking outside an unfinished photo-save modal. Test now waits for the modal to finish; rerun 40488411417 must complete before claiming full WebKit restore pass.
- **Netlify:** No main branch merge or production deployment; Netlify deploy-preview status must be independently checked for current SHA.
- **Final mobile acceptance pending:** Actual iPhone Safari/Brave and future native app Save to Files; ZIP import via iOS document chooser; larger archive sizes and low-storage scenarios.

## V2.3 release-candidate verification — 2026-10-27

- GitHub Actions PR CI **all green**: https://github.com/versonever-cpu/PawDays/actions/runs/40472667649, including Chromium, WebKit/Safari-engine smoke, Magic Link cooldown, in-flight photo account-switch race, delayed cloud reads, and real guest ZIP / IndexedDB round trip.
- GitHub-reported Netlify `deploy-preview` status: **success** for source SHA `828a13edd2326dad19179681e73b3c128b35057c`. Preview URL: https://deploy-preview-6--cosmic-fairy-b02808.netlify.app . This does **not** establish genuine iPhone performance, successful email Redirect URL authorization, or a production deploy. The external assistant environment was unable to fetch the preview page directly.
- Source changes on develop after this SHA include documentation only; the functioning code that underwent release CI remains unchanged.
- Sole production Supabase data, checked read-only: one test pet, zero private Storage objects; 32 public-table RLS policies, three photo Storage policies. Security advisor: one warning for optional leaked-password protection; password auth is not currently offered by PawDays.
- **Release gate still closed:** no merge to `main`, no upgrade, no approved production database changes, no authentic two-account or signed-in iPhone acceptance. Final iPhone checklist remains in `docs/驗收清單.md`.

## V2.3 safety hardening — 2026-10-27

- Work is entirely in GitHub `develop` (draft PR #6); `main`, the published production Netlify site, and production Supabase rows / Auth settings / RLS policies have **not** been modified.
- Non-destructive edit forms for diary entries, health records, medication reminders including disable/re-enable, and fund transactions. Current pet ownership must match when editing. Funds recompute balance, including negative currency formatting.
- Supabase cloud reads now paginate per table by ID (500 rows/page). Fail-closed on network error or over 10,000 rows/table rather than silently truncating exports; incremental read sequence checks prevent an older request overwriting a newer user/session. Private gallery signed URLs refresh on demand and after roughly eight minutes, with four concurrent requests maximum.
- Before persisting: date, mood, amount, memo and medicine metadata validation. JPG/PNG/WebP uploads verify file signature bytes in addition to MIME and size.
- Local `localStorage` capacity failures trigger rollback of guest record writes. Failed photo index persistence triggers a best-effort deletion of newly created IndexedDB file. IndexedDB connections now close after each operation.
- A successful cloud mutation followed by a failed screen refresh **does not** claim the mutation failed. This reduces accidental duplicate records.
- Magic Link client cooldown: 60 seconds after accepted request, 10 minutes after an HTTP 429; server rate-limit remains authoritative.
- Additional Chromium and WebKit tests include edit flows, invalid inputs, storage-failure rollback, simulated cloud pagination + expired private-photo links, phone-sized layout, full backup / corrupted-ZIP refusal, real IndexedDB restore/reload, and magic-link anti-spam checks.
- **Release note:** GitHub's Netlify commit status for PR #6 reported `deploy-preview` success with URL `https://deploy-preview-6--cosmic-fairy-b02808.netlify.app` (commit prior to last hardening changes); direct content fetch was not possible in the assistant's network environment. Exact latest preview build and OAuth Redirect URL eligibility still need validation. Official Netlify Production Deploys remain paused after the team's 300 credits were exhausted.
- Final signed-in iPhone / Safari cloud tests, two genuinely separate Supabase Auth accounts, authenticated photo Storage access, public privacy policy, safe account deletion, cloud restore and native StoreKit/payments remain **unverified and not publicly releasable**. Some require additional owner approval.
- **CI for all latest changes must be checked again before declaring V2.3 release-candidate validated.**

## V2.3 develop acceptance — 2026-10-27

- **GitHub Actions CI passed:** https://github.com/versonever-cpu/PawDays/actions/runs/40396831481 — all workflow steps succeeded (at SHA 94a8fceb96983e0b4cec62503ba636a46b21a32e).
- Validated: static JavaScript and Netlify publish whitelist, storage policy patch static inspection, guest UI, pet editing, complete private photo ZIP download, malicious/truncated/CRC-broken ZIP rejection, guest-only empty-state restore, two-step logout, and **actual browser IndexedDB persistence of restored PNG across page reload** (isolated test HTTP origin, no Supabase credentials).
- The development branch UI label was updated to V2.3 after the passing CI run. This label-only change was not separately CI-tested; no production release is authorized.
- Production Netlify deploys are paused because monthly credits were exhausted. Current deployed website is **not** V2.3.
- Still requires later: real iPhone/Safari acceptance, two genuine accounts and private Storage cross-user upload/download tests, cloud-safe restore, reliable offline queue, App Store and payments. No production database or Supabase Auth changes in this round.
- Workflow now avoids duplicate CI for draft PRs, and prefers preinstalled Chrome to reduce GitHub Actions minutes; source changes only on `develop`. Draft PR: https://github.com/versonever-cpu/PawDays/pull/6.

# PawDays engineering status — 2026-10-27

## V2.2 development — 2026-10-27
- Editable pet profiles: name, cat/dog, joined-on date and birthday; preserves IDs and linked health/diary/fund rows.
- Complete photo ZIP backups: `backup.js` is a standalone, zero-third-party ZIP writer. The browser downloads `records.json` and each privately held JPEG/PNG/WebP image via authenticated Storage or guest IndexedDB. Per-export photo total is limited to 50 MB. The JSON-only export remains available.
- **No ZIP restore/import feature yet.** Instruct users to store the private ZIP securely; do not claim it is a tested disaster recovery process.
- Test evidence: isolated Chromium regression successfully edited pet details, loaded a guest photo, opened its preview, and inspected ZIP CRC and exact photo bytes. The new `tests/test_profile_backup.py` is included in GitHub CI.
- The V2.2 Netlify manifest now publishes only nine whitelisted client assets. Deployment and remote CI checks for the **latest** GitHub SHA have not been independently confirmed; do not claim the iPhone is running V2.2 until verified.
- Production Supabase tables, authentication configuration and Storage policies were **not changed** during this feature release.

## Completed and verified
- Private repository `versonever-cpu/PawDays` contains extracted, editable source files (not just the original ZIP).
- Local Chromium smoke tests passed for pet creation, diary, health, medication, fund totals, guest persistence, account modal, and walk cancellation.
- Cross-pet walk timer confusion is guarded against in `app.js`.
- When moving from guest to a cloud account, or switching cloud users, in-memory records/photos are cleared before any network load; stale asynchronous table and signed-photo responses are ignored.
- GitHub Actions workflows are installed: `ci.yml` performs syntax/browser tests and verifies the deployment output whitelist; import workflow successfully unpacked source.
- `netlify.toml` builds only eight approved browser files into `dist/`; SQL, ZIP, docs and tests are excluded from public hosting.
- `AGENTS.md` documents guardrails and autonomous development rules for Codex.

## Not yet verified / do not claim complete
- GitHub Actions CI result for the latest commit: workflow is configured, but green run status not independently obtained.
- Netlify site `cosmic-fairy-b02808` is now linked to GitHub `main`. The owner supplied screenshots showing a Published deployment for commit `9c4a751` at 02:50 Asia/Taipei. Later commits must still be verified on Netlify.
- Supabase live Email magic-link login, cross-device persistence, two-account RLS, private photo access, and Storage cleanup. The owner reports the Netlify Site URL is configured in Supabase Auth.
- iOS native notifications, TestFlight, paid plans (owner 2026-11-28: no lifetime plan; free tier + monthly/yearly subscription planned, prices undecided, payment not implemented), Apple purchases and subscriptions.

## iPhone signed-in cloud diagnostic — 2026-10-27
- The owner confirmed the mobile in-app cloud connection diagnostic returned **10/10** checks passed (identity, eight Data API tables, private Storage bucket). This validates reachability of these endpoints, **not** end-to-end data writes or cross-account isolation.
- Read-only Supabase check after diagnostic: 1 confirmed auth account and 0 pet, diary, media, and private-object records. Await creation of one disposable pet via the signed-in mobile UI for a real write/readback check.
- Security advisor reports one informational authentication warning: "Leaked Password Protection Disabled". Current PawDays uses Email OTP/magic link, not user passwords; reassess before offering password-based sign-in. Documentation: https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection

## Email sign-in throttling — 2026-10-27
- After the iPhone test user signed out, Supabase Auth rejected subsequent magic-link requests with HTTP 429 `over_email_send_rate_limit`, independently confirmed in backend Auth logs. Last observed denied request was at 2026-10-26 19:39 UTC.
- The built-in Supabase email provider has a low, shared per-project hourly email limit. Do not try to override this with insecure bypasses or by disabling email verification. Future public beta needs a securely configured transactional email provider (custom SMTP / Send Email hook), subject to owner review of costs and provider/domain settings.
- `app.js` now explains the 429 rate limit in Traditional Chinese instead of a generic API exception. No Auth credentials or tables were modified.
- Stored test pet remains in the database. Retry one login request only after the provider's hourly capacity replenishes, and run a signed-in readback test. Previously issued one-time links may already be consumed/expired.

## Deployment state
GitHub integration has been authorized for the existing Netlify project. Do not confuse a screenshot of a successful earlier deployment with live verification of the latest commit. The Netlify project is still in private/test mode. CI and external deployed behavior must be independently verified before production usage.

## Storage policy defect — awaiting owner approval
- Read-only inspection of the connected Supabase project `hxcupkvuadxtdhmfrhbh` confirmed RLS enabled on all 8 app tables and no security advisor findings. No existing application records were shown by table summaries.
- PostgreSQL resolves `storage.foldername(name)` inside the `exists(select ... from public.pets p ...)` subquery as `storage.foldername(p.name)`, not the outer Storage object path. For ordinary pet names this yields no folder segment [2], incorrectly denying all private-photo operations.
- Prepared the narrowly scoped transactional SQL patch `supabase/patches/fix-private-photo-policies-approval-required.sql` and static regression test. **Applied to Supabase on 2026-10-27 with explicit owner approval.** Read-back of all three policies confirms `storage.foldername(objects.name)` rather than `storage.foldername(p.name)`. Security advisors report no findings. Counts before/after: 0 pets, 0 media rows and 0 private Storage objects. Real user/photo end-to-end tests remain outstanding.
- The browser Supabase SDK is pinned to verified stable `@supabase/supabase-js@2.118.0`, not floating `@2`.

## Security notes
- Supabase publishable key in `config.js` is designed for public clients. Never add service_role, `sb_secret_`, database credentials, or API bearer tokens to this repository.
- All live end-to-end acceptance tests must use disposable test pets and records. No real vet reports until backups, exports, deletion and RLS are validated.
- Public website users should be treated as beta testers, not production healthcare-record customers.

## Recommended next tasks
1. Confirm the latest Netlify site deploy corresponds to the current GitHub SHA, with the account dialog and updated privacy guards.
2. Confirm Auth callback on the owner's test email and deploy version; inspect Supabase Auth URL Configuration if the redirect fails.
3. Validate the applied private-photo Storage RLS patch using a throwaway authenticated test pet/photo; do not use production user medical data.
4. Verify two distinct users cannot read each other's rows or images.
5. Improve photo backup/restore and account/data deletion before wider beta access.

