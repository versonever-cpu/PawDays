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
