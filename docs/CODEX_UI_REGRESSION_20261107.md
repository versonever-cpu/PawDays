# PawDays 主題、控制元件與表單回歸接線｜2026-11-07

## 完成範圍
- 以 develop `55eaf5541` 為起點，依工作看板領取沒有被其他代理鎖住的獨立稽核 fixture 與測試檔。
- `tests/fixtures/control_accessibility_audit.js`：補足現代 CSS `rgb(… / 50%)` alpha，避免錯誤計算半透明對比；重複動作只列出**同一表單或彈窗、同一 data-action、同一標籤**的候選，不再把不同紀錄列表的相同按鈕當成需要刪掉。
- `tests/test_control_accessibility_audit.cjs`：補百分比 alpha 雙案例。
- `tests/test_accessibility_basics.py`：把稽核掛到原本 Chromium CI 測試；以 20 種外觀（light × 5 accents；dark × 3 surfaces × 5 accents）×（首頁、回憶、健康、活動、基金及新增日記、健康、支出、寵物檔案四表單）= **180 個掃描情境**。保留原本的表單錯誤、焦點、鍵盤、200% 檢查；使用假資料。
- `tests/test_webkit_smoke.py`：同樣的 180 個掃描情境加入既有 WebKit CI 冒煙測試，保留原來的日記修改、基金、ZIP 真下載驗證。
- **目前僅報告候選問題數，不自動刪按鈕、不讓未確認的辨識假陽性讓 CI 紅燈。** 嚴格比值：一般字 4.5:1、大字 3:1、非文字控制 3:1，44px 是 PawDays 的自訂操作尺寸標準。

## 兩次 CI 實際結果與修正

- **第一輪 `42275596859`：failed。** Chromium `Every test file runs in CI` 檢查指出新 `tests/test_control_accessibility_audit.cjs` 未被登記；WebKit 冒煙測試在讀 `meta` 時得到 `ReferenceError: Can't find variable: meta`。均已依原始日誌定位，屬測試接線錯誤，不能宣稱通過。
- 修正：`tests/run_all_local.sh` 加入 Node 測試、`tests/test_accessibility_basics.py` 的既有 CI 入口執行 Node 契約；WebKit 改成點擊實際 `.tabbar [data-tab]` 導覽，不直接讀測試作用域無法存取的 `meta`。
- **第二輪 `42276075964`：對應 `c427d28` 已啟動，最後查看兩個 job 仍是 in_progress。** 此輪待驗證 20 組配色 × 五頁 × 四表單，兩引擎各 180 個掃描情境。不要把執行中寫成綠燈。
- 先前 **batch20 原版 `42273824460`：最終成功**，Chromium 與 Safari-engine 的原有檢查皆通過；但此 run 不含本輪 180 情境新稽核。
- 第二輪啟動後已移除 PR #6 暫時的 CI marker，PR 始終維持 draft，不合併。

## 驗收進度
- 本輪 GitHub 寫入的程式：`545255c`（解析／重複候選）、`cc47166`（單元案例）、`09aee9a`＋`f632cf4`（Chromium 180 scans）、`961d79d`＋`1c6200b`（WebKit 180 scans）。
- 已依專案 .github/workflows/ci.yml 的 PR #6 marker 機制，讓 `1c6200b` 的草稿 PR 自動 CI 啟動；確認 run **42275596859** 已進入 `in_progress` 後把 marker 從 PR 本文移除，PR 仍是 draft，未合併。
- 舊的 batch20 CI `42273824460` 已確認 WebKit job 成功；當時 Chromium job 尚在執行。不能推論新 commit `1c6200b` 的測試結果。
- 本輪未讀任何正式使用者資料，也沒有正式 Supabase 帳號登入；Claude 過往的兩帳號測試紀錄不等於本輪已重新驗收。
- 本輪**未完成至少 15 個新的使用者可見功能**，目前是稽核與驗證強化。不得寫成「開發清單新增 15 項」。

## 仍需處理
1. 讀取 CI `42275596859` 的 Chromium、WebKit 兩個 job 最終狀態與稽核 issue 數量；實際失敗時先辨識環境問題或產品問題，再修正。
2. 針對報告中重複動作人工檢查 action、pet_id／record_id、表單 scope；僅刪真正重複、用途一致的入口。
3. 非文字 3:1 的結果需排除陰影、漸層、圖示、非必要視覺邊界的誤報；若確定未達規範，向工作看板領取 app.js/style.css 後才修真正的介面。
4. 確認分享審閱工作階段實際推送、接線及雙引擎測試；等待交接解除 app.js 鎖後才能做整合重測。
5. iPhone Safari 實機、VoiceOver、Files、Google OAuth、正式帳號 RLS 仍未獲本輪重新驗證。

全程僅 develop；main、正式資料、部署、付費及 PR #6 合併狀態不變。


## 基金空白快捷與最新整合 CI 修正

- `bd77e9a` 新快捷觸控斷言進入 CI `42277897798` 後，**WebKit 冒煙測試失敗**，原因是原 `[data-action=fundDeposit]` 定位到頁首與空白提示兩顆按鈕，Playwright strict locator 拒絕模糊選取。此問題是新快捷造成的真實程式／測試契約衝突。
- 修正 `fbf6b2d`：空白提示改為專案共用 `data-action=emptyAdd data-id=fundDeposit`，並只將 `fundDeposit` 加入現有 `emptyAdd` 允許清單。頁首 `data-action=fundDeposit` **恢復唯一**，空白快捷仍能開啟相同存入表單。未新增資料寫入路徑。
- 測試 `37e1c01`、`61a38c0`：精準測空白快捷、至少 44px、原頁首主按鈕只有一顆、取消後資料仍空、保存後快捷消失。以 GitHub 回讀 app.js 靜態檢查：JS 可解析，原主動作只一處，白名單含 fundDeposit，測試定位同步。
- GitHub 最新候選 run **[42278457208](https://github.com/versonever-cpu/PawDays/actions/runs/42278457208)** 由 `61a38c0` 觸發（當時 queued）；PR #6 的短暫 CI marker 隨後移除，PR 維持草稿。**沒有把未完成的候選說成測試全綠。**

## 基金空白狀態便捷入口（獨立 UI 增量）

在最新 `develop` 的 `fund()` 發現「基金流水帳」為空時只有文字 `尚無收支紀錄`，與日記、健康、活動的空白狀態不一致。已在 `app.js` 的基金空白狀態新增 **「＋ 存入第一筆基金」**，直接走既有 `fundDeposit` 表單，無新資料庫欄位或新寫入路徑；英語介面顯示 **“+ Add your first deposit”**。產生第一筆收支後，空白狀態與便捷鈕一起消失，原頁首存入／支出選擇保留。新增 `tests/test_fund_categories.py` 假資料測試：空白時有一顆上下文快捷、點開既有存入表單、關閉不產生資料、存入／支出紀錄後隱藏空白快捷。此段已提交，仍需新 commit 的 CI／WebKit 驗證。

靜態核對可能誤判重複的其他入口：
- `addDiary` 在回憶日記、照片相簿及單日空白月曆中出現，位於不同使用情境；不宜只憑 action 同名刪除。
- `addHealth` 出現在健康主頁及「用藥／醫療」選擇視窗，使用情境不同。
- 各空白頁的便捷鈕只在清單為空時出現；不應將它當成所有狀態下的重複按鈕。

本輪未動正式帳號、未刪除任何已保存資料，也未改 `main`。
