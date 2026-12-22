## 2026-10-30 更新：影片修正後的交接

最新受測程式為 `7b6b7a65bb7535c1185ef63fb46ec3184d50da93`；先讀 [最新工作單](CLAUDE_VIDEO_WORK_ORDER_20261030.md) 及 [影片驗證](VIDEO_NUMERIC_INPUT_REVIEW_20261030.md)。下方保留原始分工背景；已交付的快照、群組與 PD-17／ZIP v7 不應重做或被舊版 app.js 覆蓋。本輪只改數字輸入與手機操作，未啟用正式資料處理。

# PawDays：交給 Claude 的本輪分工

日期：2026-10-30（台北）。這是一份可直接交給 Claude 的工作指令。狀態：待持有人轉交，沒有自動傳送，也不代表 Claude 已開工。

## 請先讀這段

我們正在共同維護 PawDays V2.6.2。請先取得最新 `develop`，閱讀 `AGENTS.md`、`docs/V262_HANDOFF_REVIEW.md`、`docs/V29_RECORD_ARCHIVE.md`、`docs/STATUS.md`，再開始。此次分工初始基準是 `b0ed7a94fee82d6c109a0ad57c823d2f6af88e76`；交到你手上時可能已新增提交，不能把此 SHA 當成永遠最新。 本輪已同步保留 Claude `0ee3876e4096d3c913c41b824455abcefc0c6e31` 的 15 個路徑（含 v32 寵物群組／v33 安全刪除草案及清單一致性檢查），三方合併共用的 CI／runner，沒有啟用那些前端或套正式 SQL；再保留 `7d900d81c1e0b2e60ed3ecd1b9ce6184b03c619d` 的 10 個後續路徑（安全稽核、v34 索引草案與兩項隔離檢查）。

持有人要求：自己先填偽資料、驗證、試錯、修正後，才報告結果。不要把未驗證內容交給持有人按 iPhone。所有成果留在 develop，PR #6 維持草稿；不合併 main、不正式部署、不啟用付費、不動正式使用者資料。本輪不開家庭共享、文件管理、離線佇列接入、AI、Widget／原生 App、Google 登入大改。競品追蹤／報表／範本等仍由 Grok 處理，不搶做。

## 同時工作的邊界

| 負責者 | 本輪工作 | 檔案邊界 |
| --- | --- | --- |
| Codex | 主題、深色對比、按鈕選中／按下／忙碌回饋、完成還原的焦點與提示、Chromium／WebKit 回歸；覆核採納 PR #17 的暖杏色待辦 | `app.js`、`style.css`、`sw.js`、`tests/test_visual_feedback.py`、`tests/test_pending_task_color.py`、`tests/run_all_local.sh`、`.github/workflows/ci.yml`、本輪前端驗證文件 |
| Claude | 既有封存 ZIP 備份的主表／封存資料一致快照設計與隔離驗證 | 僅新增下方三個檔案；如需其他檔案，先列出原因交還整合，不自行擴寫 |
| Grok／雲端代理 | 原先分配的觀察、報表按日加總、範本／複製、乾濕糧、排泄統計、備忘錄搜尋、日／小時瀏覽等 | 沿用原分工；不要合併其分支舊版 app.js 來覆蓋 develop |

**Claude 請勿直接修改 `app.js`、`backup.js`、`style.css`、`index.html`、既有 SQL／RLS、CI 或 STATUS 等共用文件。** 先以新檔及 patch 交付，讓 Codex 對齊最新 develop 後整合。若原本已有其他工作進行，先檢查檔案衝突並回報，勿平行改同檔。

## 更新：兩個 v30 的撞名與 cancelled

持有人轉述 Claude：重送 `pawdays_v30_offline_op_ledger` 後連接器回傳 cancelled，讀回正式庫 `client_operations` 與 `pawdays_apply_op` 仍不存在，業務資料未變。這是 Claude 的讀回回報，Codex 本輪沒有再次查詢正式庫；不要寫成已套用，也不能僅憑 cancelled 斷定是持有人按了取消。

| 識別 | 檔案／分支 | 目前處理 |
| --- | --- | --- |
| 離線操作帳本 v30 | develop 的 `supabase/patches/v30-offline-op-ledger-approval-required.sql` | 未套用、未接入 App；本輪不自動重送、不開離線佇列 |
| 家庭 actor 草案（也叫 v30） | PR #13 的 `supabase/patches/v30-family-actor-approval-required.sql`，head `ac0d9c7f038e5ca9247f63ad715d6239bc09e2a3` | 與前者不同；Codex 已讀原 SQL，確認前置 v28、會新增 unconfirmed 等狀態。家庭共享仍暫緩，不套用、不合併 |

建議由原作者 Grok 把家庭草案改名為 v31，連同 SQL 標頭、錯誤訊息、測試檔與文件引用一起更新；目前只是建議，尚未改名。不要只改檔名就宣稱已完成相容性驗證。未來若獲准接入，需把 v28、離線帳本、家庭 actor 及 PR #14 的實際服藥欄位放在隔離環境檢查 schema／狀態／寫入契約衝突；不能只看版本號排序。

可回給 Claude 的指令：**「先不要重送 v30。離線帳本與家庭 actor 分開識別，v28＋家庭版繼續暫緩；先做本文件的備份一致性草案與偽資料自驗，不套正式庫。」** 這是建議轉交內容，不是已替持有人送出同意或取消。

## Claude 的具體任務：補上既有備份一致性缺口

目前 `exportPhotosAndRecords()` 先複製 `meta.state` 的主表資料，之後才呼叫 `readArchiveForBackup()` 讀雲端封存區。主表／封存區重疊會拒絕產生 ZIP，但兩次讀取之間的封存、還原、跨頁修改可能造成遺漏或重複。請先用資料移動時序核實各種情況，不能把所有情境籠統稱作同一個 bug，也不能只靠最後刪除重複列就宣稱沒有漏資料。

前端保留設定依然關閉，尚未接執行 API；本任務是這個既有功能的必要前置維護，不是啟用封存／自動刪除。倘若有人已在別的分支做了相同修正，先比較與補測，勿重寫。

僅新增：

1. `docs/CLAUDE_ARCHIVE_SNAPSHOT_PLAN_20261030.md`：現況重現、選案理由、完整 API 契約、錯誤碼／繁中錯誤訊息建議、限制及驗證結果。
2. `supabase/drafts/v29-backup-snapshot-review-only.sql`：**未套用草案**。只對齊現有 v29，提出在單一一致資料庫快照內回傳主表＋封存資料的最小方案；禁止修改正式庫、排程、既有 RLS 或替換 v29/v30。保留擁有者隔離，拒絕 anon；不要為了方便擴大權限或加入 service_role。
3. `tests/check_archive_snapshot_pglite.mjs`：隔離偽資料測試，使用既有 PGlite 依賴，不新增付費工具；不可連正式 Supabase。測試須實際載入待測草案，不只檢查 SQL 字串。

請先檢視現有封存 RPC 與權限模型，評估單一 SQL statement／STABLE invoker function 的快照語意，再定案。須說明呼叫者變更、分頁上限、總容量、超限拒絕、舊端點不存在時的降級／停止策略；不能把「一次 HTTP 請求」當成資料庫一致性的證明。不要讓回傳大 JSON 繞過既有 2 MB 文字及 50 MB ZIP 上限。照片物件與資料列快照不同步的剩餘限制也要寫明。

至少驗證：

- A、B 兩個偽造擁有者互相看不到快照；未登入與偽造 pet_id 被拒絕。
- 空資料、正常資料、主表／封存移動、還原 tombstone、刪除緩衝狀態、分頁邊界與超限。
- 用已知的來源 ID 集合檢查不漏、不重複、不可混入他人或別隻毛孩資料；不能只比較總筆數。
- 舊 v1–v4 ZIP 契約、v5 封存欄位、guest 拒絕含封存資料及雲端匯入未開通的現況都保留。
- 擴充草案可重複載入；既有資料、原 v29／v30 函式與政策不被改寫。預設保留 180 天、緩衝 30 天、enabled=false 均不變。
- 反向測試：故意漏掉某來源或移除 owner 篩選，至少一項測試必須失敗。

PGlite 無法代表真實 PostgreSQL 多連線競爭；若無法測試 MVCC 併發，請明寫「本機只驗證資料契約，真實多連線隔離仍待驗證」，並提供可在現有免費本機 PostgreSQL 執行的時序／指令。不要開付費分支、不要假裝已在正式庫證明。

若你所在的 Claude 環境沒有倉庫或終端執行能力，請明說無法自行跑測試，提供設計及可檢查草案即可；不要宣稱已驗證。既有 v31／v32／v33／v34 命名已有用途，本任務只對齊 v29 的 review-only 草案，未取得正式遷移版號。

## 交付格式

提供三個新檔、`node tests/check_archive_snapshot_pglite.mjs` 的實際結果、偽資料與負向案例說明、尚未驗證的限制，以及從哪個 develop SHA 開始。若遇到現有模型不足，先交可重現測試與設計，不要硬接入 App。

程式先保留在本機 develop 的 patch；由 Codex 核對最新遠端後整合。任何整合都使用最新 SHA 作保護，不能 force push、不能推舊快照覆蓋別人的提交，不能合併 PR #6 或 main。不要自行套用 SQL；正式套用是另一個明確動作，不能把舊 v29／v30 授權推定涵蓋本草案。

請用繁中簡短回報：做了什麼、證據、還卡什麼、交給 Codex 的前端接入建議。不要請持有人當下驗收手機。

## Codex 本輪收尾狀態

Codex 本輪程式 `16dee8e723ae8a3e54e8e8fffdebde921789a2f0` 已更新 develop，PR #6 仍是草稿；之後僅補驗證文件。

- 修好完整今日待辦完成吃藥後綠色還原鍵可能永遠停用；首頁／清單內吃藥與梳毛完成、收合、展開、還原皆有偽資料測試。
- 精修柔和深色、五主題、全黑／暖夜活動卡、分頁、日期範圍／活動選中、忙碌及成功／還原／警告／失敗回饋；覆核採納 PR #17 的暖杏色待辦，鮮淺綠完成與暖黃提醒保留。
- 本機完整 76/76，後續兩項 Claude 新 PGlite 檢查與清單一致性另驗通過；WebKit CI 對應的 41 支瀏覽器腳本全數通過。
- [Actions 40914944163](https://github.com/versonever-cpu/PawDays/actions/runs/40914944163) completed/success；browser-smoke／Safari-engine 兩工作全綠，日誌確認新增完整清單還原與視覺測試實際執行，沒有跳過。
- 本輪沒有新增／修改正式 SQL、沒有套用正式庫、沒有啟用離線／家庭／封存自動處理。main 仍為 `bc9a1deb6a887c5035c5e396243a0d47fd0c1ef1`。
- Deploy Preview 狀態 success，但實際瀏覽仍顯示 Netlify Team protection／This site is private，遠端 App 畫面未驗；真實 iPhone／分享／列印、正式兩帳號與照片仍有原先限制，不要求持有人現在按按鈕。

往後每一輪 Codex 背景開發也須附同類可轉交 Claude 的工作單；已寫進 AGENTS.md。收到此文件時再拉最新 develop，核對是否有後續提交；程式實際證據見 `docs/V262_VISUAL_FEEDBACK.md`，以遠端來源及可重現證據為準，不以對話摘要取代原始碼。
