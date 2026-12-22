# V29｜完成紀錄封存長期庫與延後刪除（已套用正式庫；前端已接上，啟用待 v40）

狀態：**已套用正式庫**（2026-10-29，migration `pawdays_v29_record_archive`，持有人核准）。**雲端前端已接上**（2026-11-05 batch 7，`e7be7a4`），所有毛孩預設關閉。2026-11-06 更新（Claude）。

## 交付核對（2026-11-06，唯讀查正式庫）
- `supabase/checks/v29-production-parity.sql`（唯讀）在正式庫 8 列全部 `ok`：6 個函式的程式本體（去掉註解與空白）與 repo 草稿完全相同、皆為 security invoker、anon 不可呼叫；`record_archive` 與 `completed_record_retention` 都開啟 RLS。PGlite 也用同一支腳本比對（`tests/check_record_archive_pglite.mjs` 最後一項），之後若改 repo 的 v29 而沒有新的核准 migration，測試會失敗。
- 正式庫目前：保留設定 0 列、啟用 0 列、封存 0 列；v40 一致備份快照**未安裝**。
- 前端（`app.js` 的 `retentionCloud*`、`retentionRun`、`retentionAutoRun`、`retentionArchiveSheet`、`retentionRestore`）只呼叫正式庫既有的 4 個 RPC：`pawdays_retention_preview`、`pawdays_save_retention`、`pawdays_run_retention`、`pawdays_restore_archived`。測試 `tests/test_retention_cloud.py`（假 client、假資料，Chromium 與 WebKit CI）。
  - 可用：讀取狀態、預覽影響筆數（伺服器計算）、查看封存清單、勾選還原（衝突會列出）、關閉保留。
  - **啟用被刻意擋下**：要等 v40 一致備份快照套用後才能開啟，避免完整 ZIP 在封存進行中漏掉紀錄（見 `docs/CLAUDE_V39_V40_RUNBOOK.md`）。v40 是否套用由持有人決定。
  - 家人（v28 成員）只看得到唯讀說明；保留設定、執行、還原都只限擁有者（`pawdays_retention_assert_pet`）。
  - 本機試用維持原本只存待啟用設定的行為。
SQL：`supabase/patches/v29-record-archive-approval-required.sql`
驗證：`tests/check_record_archive_pglite.mjs`（已加入 `npm run test:database` 與 `tests/run_all_local.sh`）
取代：ChatGPT `709ac3c` 的 `completed-retention-review-only.sql`，該檔已刪除，repo 只保留這一套。

## 待持有人確認
| 項目 | 草案預設 | 說明 |
|---|---|---|
| 保留天數 | **180 天**（可設 30～3650） | Grok 轉達持有人傾向 180；前端後備值已同步改為 180 |
| 刪除緩衝 | **30 天**（可設 7～365） | 「刪除」先封存，緩衝期內可還原，過期後下次執行才永久清除 |
| 預設狀態 | 關閉 | 需預覽、勾選確認後才可啟用 |
| 時區 | Asia/Taipei | 每隻毛孩存一個時區，用來算「今天」與截止日 |

## 資料模型
- `completed_record_retention`：每隻毛孩一列設定（策略、天數、緩衝、種類、時區、revision、confirmation_id、最後執行時間與筆數）。
- `record_archive`：封存長期庫。主鍵為（來源表, 原 id），保存原始整列 `row_data` 快照、`purge_after`（只有刪除策略才有）、`restored_at`。
  - 封存＝從主表**搬走**，所以主畫面、雲端分頁、今日待辦都不用改查詢就看不到已封存紀錄。
  - 還原後只留下 id／owner／pet 的標記，不保留重複內容；這個標記讓下次自動執行**不會**把剛還原的舊紀錄再封存一次。
  - 檢查限制：`row_data` 的 id／owner_id／pet_id 必須和該列一致，大小 ≤ 20 KB。
- 兩表都啟用 RLS、4 條擁有者政策，anon 沒有任何權限；刪除毛孩時兩表一起 cascade 刪除。

## 處理範圍
| 會處理 | 永不處理 |
|---|---|
| 已吃藥紀錄 `medication_logs.status='taken'` | 「略過」的用藥紀錄 |
| 例行照護完成紀錄：備註以「例行照護｜」開頭，且無體重、回診時間、診所名稱或電話 | 體重、就醫、觀察、日記、照片、基金、散步 |
| | 仍被 `care_routines.completion_log` 引用、還能按綠色按鈕還原的照護憑據（預覽會回報為 protected） |
| | 截止日（含）之後的紀錄 |

## RPC（全部 security invoker、`search_path=''`、anon 不可呼叫）
| 函式 | 作用 | 重試／衝突 |
|---|---|---|
| `pawdays_retention_preview(pet, days, kinds, zone)` | 只讀：筆數、最舊日期、protected 數、候選清單指紋 | 不改資料 |
| `pawdays_save_retention(...)` | 儲存設定；啟用必須 `ack=true` 且指紋與當下預覽相符 | 同一 confirmation_id 重送回傳原結果，內容不同則拒絕；revision 不符就拒絕。改回封存或關閉時取消尚未到期的刪除 |
| `pawdays_run_retention(pet, revision, run_id)` | 一次最多 250 筆，搬到封存庫；刪除策略會清掉已過期的封存列 | 同一 run_id 重送只回放結果；`has_more=true` 時前端用新的 run_id 再呼叫（不再有 ChatGPT 草稿「一天一次」的限制） |
| `pawdays_restore_archived(pet, items)` | 一次最多 250 筆搬回主表，內容與封存時逐位元組相同 | 逐筆回報 `restored`／`already_restored`／`conflict`／`missing`；同時段已有新紀錄或藥物已刪除時回報 conflict，封存資料保持原樣，整批不中斷 |

## 與 ChatGPT 草稿的差異
- 預設 90 → **180** 天。
- 刪除改為「先封存＋緩衝期」，草稿是直接 `delete`。
- 封存改為搬到另一張表，草稿是在原表加 `archived_at`，那樣所有前端查詢都得另外過濾，否則已封存紀錄還會顯示。
- 預覽只回傳筆數和指紋，草稿是回傳最多 10000 筆完整列，回應過大。
- 加入還原 RPC，以及「還原後不會再被封存」的保護。

## 已知限制與風險（誠實列出）
1. **invoker 權限的取捨**：專案慣例是 invoker RPC，所以使用者對自己的設定表和封存表也有直接寫入權限，理論上可以繞過 RPC 改自己的設定。RLS 保證只影響自己的毛孩，其他帳號無法被波及。若要完全封死，需要改用 security definer，屬於另一個設計決定。
2. **沒有伺服器排程**：只有前端呼叫時才會執行，過期的刪除也是在下次執行時才清除。Supabase 的 pg_cron 可以改成定時執行，但需另外核准。
3. **ZIP 備份已包含封存庫**（2026-10-29 補上）：雲端完整 ZIP 會分頁讀取 `record_archive`，寫入 `records.json` 的 `archive` 欄位；有封存紀錄時 manifest 升為 v5，舊版 App 會拒絕 v5，不會靜默丟掉封存資料。
   - 正式庫還沒裝 v29（表不存在）時，標示為 `not_installed`，備份完成畫面也會寫明「此帳號的雲端尚未啟用封存功能」。
   - 其他讀取錯誤、格式錯誤、跨毛孩的列，或主表與封存區重疊（代表畫面資料是舊的）都會停止備份，不產生有缺漏的 ZIP。
   - 本機試用沒有封存區：還原含封存紀錄的 ZIP 時會直接拒絕，並提示保留檔案，不會靜默丟掉。**雲端 ZIP 匯入（含封存還原）仍未開通**，與既有限制相同。
   - 已知限制：主表來自上次讀取雲端的快照，封存區則是備份當下才讀取。如果兩者之間剛好有自動封存在跑，可能有紀錄兩邊都沒有。這種情形偵測不到，只能偵測到「兩邊都有」。目前沒有伺服器排程，封存只會由同一個 App 觸發，所以風險低。
   - 測試：`tests/test_archive_backup.py`（Chromium 本機通過；WebKit 已加入 CI）。
4. **家人共享（v28 已套用）**：封存庫只有擁有者能看到與還原，家人在 App 內只看到唯讀說明。若要讓照顧者也能看封存紀錄，需另外設計並核准新的 SQL。
5. **照片**：本草案不處理任何 Storage 物件，照片孤兒清理仍依 `隱私與資料生命週期設計.md` 另行設計。
6. SQL 只在 PGlite 跑過完整情境；正式庫只做了唯讀的一致性檢查，尚未用真實兩個帳號實際啟用、封存、還原（目前也無法啟用，見上方 v40）。

## 本機驗證結果（2026-10-29）
`node tests/check_record_archive_pglite.mjs`：68 項通過；`npm run test:database` 全部通過。
涵蓋項目：可重複執行、既有資料與政策不變、RLS／anon／invoker、預設值（180／30／關閉）、預覽不改資料、參數防呆、確認與指紋、revision 衝突、跨帳號拒絕（預覽、執行、讀取、還原、偽造封存列）、封存範圍、run_id 重試、還原後內容一致、還原不會再被封存、時段衝突逐筆回報、刪除緩衝與到期清除、切回封存會取消刪除、停用後不能執行、刪除毛孩時 cascade。
反向測試：把預設值改成 90、拿掉 protected 排除、拿掉衝突處理，三種改法都會讓測試失敗，表示這些檢查確實有效。

## 套用前需要的核准
持有人在對話中明確同意「v29 封存套用正式庫」之後，才以 migration 套用，並讀回 RLS、政策數量與各表筆數。
