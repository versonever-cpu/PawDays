# Claude 接手核對｜2026-12-11（H25 資料生命週期與預覽版本一致性）

> 範圍：只讀程式碼、SQL 草案與分支，加上一支用假資料跑的 Node 小檢查。**沒有改 `app.js` 等共用程式檔、沒有套用任何 SQL、沒有部署、沒有碰 PR #32。**
> 基準：`develop` = `ac5f834`（2026-12-10 H25 驗證紀錄），H25 修復提交 `bbcf9c6`。
> 背景：12/11 督導派工寫「Claude 保留令（專責 Maruia），本波不派」，16 項修復包在 Fluffy。Boss 12/11 指示 Claude 接 PawDays、照常繼續，所以本輪只做 Claude 固定職責（資料生命週期／SQL／RLS 審查、交接一致性），不搶 Fluffy 的 UI 修復檔。

## 一、先講結論

1. **預覽站看不到 H25 修復，原因很可能是版本不同，不是 develop 沒修。** PR #32 預覽分支 `review/pawdays-unified`（head `40256eb`，12/09）是從 develop `2bdc6aa`（11/30）分出來的，**不含 `bbcf9c6`**。develop 比預覽多 49 個提交，預覽另有 8 個 develop 沒有的提交（含 4 個 `fix(preview)`）。所以在預覽站驗 H25，會一直看到舊行為。「H25 第六次確認未修復」若是在預覽站驗的，這就是原因。
2. **develop 上的 H25 有一處漏網：「整理報告」仍會算進已撤回的觀察。** 其他地方（今日摘要、月曆、看診包、搜尋、週回顧、紀念頁統計、CSV 匯出、照護工作台、看診議程）都已改用 `activeRecords()` 排除已撤回列。
3. **SQL 草案與 RLS 沒看到問題。** 草案只新增一個可為空的欄位，重複套用安全；既有修訂觸發器會照常加版本號；家人共享的 RLS 只准成員改自己記的列。仍是待核准草案，未套用正式資料庫。

## 二、H25 漏網：整理報告（Record review）

- 位置：`features/record-review.js` 的 `snapshot()`（同步進 `app.js` 第 9776 行起的 `PawDaysRecordReview`）。它直接讀 `meta.state[table]`，沒有排除 `withdrawn_at` 不為空的觀察。
- 重現（假資料，Node，`develop` `ac5f834`）：同一隻毛孩放 2 筆觀察，其中 1 筆 `withdrawn_at` 有值。`PawDaysRecordReview.snapshot()` 的觀察列數 = **2**（預期 1）。已撤回那筆因此也會進整理報告的畫面、CSV 與 JSON 匯出。
- 建議修法（交給目前持有 H25 修復包的 Fluffy，或 Boss 指定的人）：在 `snapshot()` 的來源迴圈，`type==='observations'` 時跳過 `raw.withdrawn_at!=null` 的列（或改讀 `activeRecords(table)`），再跑 `scripts/sync_record_review.cjs` 同步到 `app.js`，補一條測試：撤回 → 整理報告少 1 筆 → 還原 → 回到原數。
- 這處和撤回確認視窗的說法（「從今日摘要、月曆與看診包移除」）沒有直接矛盾，但使用者會預期撤回的紀錄不再出現在任何報告。驗收 H25 時建議把「整理報告」列入逐項對照。

## 三、H25 其他核對結果

| 項目 | 結果 |
|---|---|
| 撤回寫法 | 不再刪除列，改為更新 `withdrawn_at`；照片連結保留（`observationPhotos` 不過濾）。 |
| 還原 | 「健康 → 觀察歷史 → 已撤回的觀察」，把 `withdrawn_at` 設回空值；封存毛孩、舊雲端結構、共享成員非本人紀錄都不顯示還原鈕。 |
| 舊雲端結構 | 讀取時遇到 `withdrawn_at` 欄位不存在（42703／PGRST204）會退回舊欄位，並擋下撤回，原紀錄保留。 |
| 版本衝突 | 本機模式比對 `revision` 與 `withdrawn_at`；雲端由觸發器加版本號，回寫時只接受不舊於本機的版本。 |
| 完整備份／還原 | 完整備份帶 `meta.state` 全部列，含已撤回列與 `withdrawn_at`；本機還原以 `validateObservation` 檢查時間格式。CSV 匯出只含未撤回列。 |
| 刪除毛孩／刪帳號的筆數 | 含已撤回列（會一起刪，算進去是對的）。 |
| SQL 草案 | `add column if not exists withdrawn_at timestamptz` 加註解與 schema reload，重複套用安全。沒有限制「封存毛孩不可撤回」或「時間不可在未來」，這兩點目前只靠前端擋。是否要在資料庫加約束由 Boss 決定，不急。 |
| RLS | v28：成員只能更新自己記錄（`recorded_by = auth.uid()`）且開了「觀察」權限的列；撤回與還原都走同一條更新政策。 |

## 四、其他一致性發現

- `docs/STATUS.md` 最後更新在 11/27，`docs/NEW_CHAT_HANDOFF.md` 在 11/24，都沒有 12 月的 V2.6.2、C200 第 49～58 批、H25 與 Netlify 額度凍結後的做法。新 AI 開新對話若只讀這兩份，會拿到舊狀態。本輪只在 STATUS 頂端加一段指向這份核對與工作看板，沒有重寫整份。
- PR #33（`codex/fix-r251-r255`，R251～R255 修正）比 develop 多 3 個提交，尚未合進 develop。

## 五、需要 Boss 或決策中心決定

1. 要不要把 develop 的 H25 修復（`bbcf9c6` 與其後提交）帶進 PR #32 預覽，或改用 develop 的預覽來驗 H25。這會動到 #32 與 Netlify 額度，本輪沒有碰。
2. 整理報告的漏網由誰修：Fluffy 的 16 項修復包裡 H25 為必修優先，建議併進去；若要 Claude 修，需要先在工作看板鎖 `features/record-review.js` 與 `app.js`。
3. H25 SQL 草案何時套用正式 Supabase（仍是待核准草案）。

## 六、沒驗的部分

- 沒有跑瀏覽器測試與 `npm run test:database`：容器沒有裝 Playwright 與專案的 npm 相依套件；安裝專案清單上的套件需要 Boss 同意。
- 沒有在真 iPhone、真雲端帳號或預覽站驗。
