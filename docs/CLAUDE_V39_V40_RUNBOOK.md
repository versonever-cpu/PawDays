# v39／v40 套用・檢查・回滾手冊（Claude，2026-11-05）

> 狀態（2026-11-09 17:00 台灣時間）：**v39、v40 已套用到正式庫**（持有人 11/09 授權「v39 背景推播, v40 一致備份快照, v35 雲端文件, v33 安全刪除」）。
> 套用順序 v33 → v35 → v40 → v39 交易部分 → 部署 `push-dispatch`（verify_jwt=false，自行驗證）→ `pawdays_v39_push_schedule`（pg_cron 每 10 分鐘）。
> 套用後檢查：`v39-v40-verify.sql` 全部 ok=true；31 個 pawdays 函式去註解後的雜湊與 repo 檔案逐一相同；正式資料筆數與套用前相同；
> cron 呼叫 push-dispatch 回 200（`{"ok":true,"due":0}`），VAPID 金鑰已自動產生；錯誤密鑰回 401。
> 尚未驗證：iPhone 實機收到背景通知（需要使用者在 iPhone 主畫面 App 開通知）。
> 以下為原始手冊，保留供回滾參考。
> 所有 SQL 都已在 PGlite 以假資料測過；PGlite 不能證明多連線 MVCC 與 pg_cron 實際排程，正式套用後要再用下面的檢查確認。

| 版本 | 檔案 | 做什麼 | 回滾檔 |
|---|---|---|---|
| v39 背景推播 | `supabase/patches/v39-web-push-approval-required.sql` | 推播訂閱、提醒排程表、私有設定（排程密鑰、VAPID）、5 個 RPC、pg_cron 每分鐘呼叫 `push-dispatch` | `supabase/checks/v39-web-push-rollback.sql` |
| v40 一致備份快照 | `supabase/patches/v40-backup-snapshot-approval-required.sql` | `pawdays_backup_snapshot(uuid)`：以呼叫者身分、同一快照讀出完整 ZIP 備份需要的資料 | `supabase/checks/v40-backup-snapshot-rollback.sql` |

唯讀檢查：`supabase/checks/v39-v40-verify.sql`（不改資料、不輸出密鑰）。

## 套用前（兩者共同）

1. Supabase 後台 → Database → Backups，確認最近一次自動備份時間（免費方案每日備份；不購買任何付費項目）。
2. SQL Editor 執行 `v39-v40-verify.sql`，記下目前結果（未套用的版本會是 `ok = false`、detail「未安裝」，屬正常）。
3. v39 另外需要：Database → Extensions 已啟用 `pg_cron` 與 `pg_net`（免費方案可用）；Edge Function `push-dispatch` 已部署且 **Verify JWT 關閉**（排程用 `x-pawdays-cron` 密鑰驗證，測試通知用使用者 JWT 在函式內驗證）。

## 套用

1. SQL Editor 貼上整份 patch 執行。檔案可重複執行（第二次不會換掉排程密鑰或 VAPID 金鑰）。
2. 再執行 `v39-v40-verify.sql`，該版本每一列應為 `ok = true`。v39 的 `dispatch schedule (pg_cron)` 在正式庫也應為 true。
3. v39：第一次排程呼叫後，`push-dispatch` 會自動產生 VAPID 金鑰；App「背景通知」→「傳送測試通知」應收到通知。測試按鈕每台帳號 60 秒內只能用一次（伺服器回 429）。
4. v40：App 設定 →「完整 ZIP 備份」應能下載；開啟「完成紀錄保留」不再被擋。

## 回滾（只在持有人同意後）

1. 先執行回滾檔開頭註解中的唯讀查詢，看會影響多少裝置／排程（v39）或封存筆數（v40）。
2. 執行回滾檔。整段在單一交易內，失敗就全部不生效；可重複執行。
3. 再執行 `v39-v40-verify.sql`，該版本各列應變回 `ok = false`。

回滾影響：

- **v39**：刪除所有裝置訂閱與待發提醒、排程與私有設定。之後若重新套用，會產生新的密鑰與 VAPID 金鑰，**每台裝置都要在 App 重新開啟背景通知**。不碰寵物、紀錄、封存、v28 共享、v40。`pawdays_private` 只有在已經空了才移除。
- **v40**：只刪函式，資料不動。App 偵測不到快照時，若雲端已有封存紀錄，完整 ZIP 會停止（避免備份漏資料），也不能新開啟紀錄保留；已封存紀錄仍可在 App 內還原。

## 自動測試

- `tests/check_web_push_pglite.mjs`：v39 權限與隔離、檢查腳本全部通過 → 回滾後物件全部消失、其他表與寵物不變、檢查腳本全部 false 且不報錯 → 回滾可重跑、`pawdays_private` 還有其他物件時保留 → 再套用可重跑且可正常使用。
- `tests/check_archive_snapshot_pglite.mjs`：v40 依正式順序（v29→v28→v37→v38，無 v30）套用兩次、快照與獨立 oracle 完全一致、anon 被拒 → 回滾只刪函式、資料筆數不變 → 再套用後快照相同。
- `tests/test_webpush_crypto.mjs`：推播過期判斷、可見性（被移出家庭或寵物刪除就不送）、測試按鈕冷卻。

## 尚未驗證

- 正式 Supabase 上的 pg_cron／pg_net 實際排程與 Edge Function 呼叫（PGlite 沒有這兩個擴充）。
- v40 在真實 PostgreSQL 多連線下的快照一致性（PGlite 為單一連線）。
- iPhone 主畫面 App 實機收到背景通知（需 iOS 16.4 以上、加入主畫面）。
