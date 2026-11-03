# Claude 十項開發批次（2026-11-03）

範圍：只在 `develop`、只用假資料與隔離測試。沒有動 `main`、正式資料庫、付費牆，也沒有部署。
雲端相關的新欄位只寫成草稿 `supabase/patches/v36-dose-actual-time-approval-required.sql`，**未套用**。

## 完成的清單項目（狀態：已有部分實作／待完整驗收）

| 清單 | 做了什麼 | 自動測試 |
|---|---|---|
| PD-08-05 實際服藥時間與狀態 | 「用藥紀錄明細」：預定 vs 實際時間、已給／略過／未確認、記錄者、備註；只能改最近 14 天排定時段；擋未來時間與過期表單；備份檢查新欄位。雲端模式先維持原本打卡（等 v36）。 | `tests/test_dose_actual_status.py`、`tests/check_dose_actual_time_pglite.mjs` |
| PD-10-02 日記完整操作 | 編輯日記可後補照片、移出照片、二段確認刪除；刪日記不刪相簿原圖。 | `tests/test_diary_photo_management.py` |
| PD-10-03 照片管理 | 相簿刪除（大頭照受保護、二段確認、空間不足自動回滾）、縮圖失敗時「重新載入」。雲端照片刪除顯示「尚未開通」。 | 同上（真實 IndexedDB） |
| PD-02-02／02-03 最少首次建立 | 只填名字＋貓狗即可進主畫面；略過的欄位只在毛孩資料頁列出，不強迫補。 | `tests/test_first_run_minimal.py` |
| PD-22-01 完整空狀態 | 各頁空白時有說明與主要按鈕。 | `tests/test_empty_states.py` |
| PD-22-03 大字與輔助使用 | 錯誤訊息與欄位連結（aria）、裝飾圖示隱藏、200% 縮放不橫向捲動、減少動態。修正：散步計時字太大溢出、表單 fieldset 溢出。 | `tests/test_accessibility_basics.py` |
| PD-23-06 長期與邊界資料 | 閏日／月底／跨年、每 N 天用藥跨 2 月、三個時區的午夜、最大長度、emoji 與 HTML 跳脫、5,000 筆資料、損壞備份。**修正：日記與健康清單一次全畫（3,000 筆 → 兩萬多個節點），改為每次 100 筆＋「顯示更多」。** | `tests/test_boundary_data.py` |
| PD-21-07 依賴與祕密管理 | 新增 `scripts/check_secrets_and_deps.cjs`：離線掃描所有追蹤檔的金鑰／權杖／私鑰、發布檔不得出現伺服器名稱、套件必須固定版本且與 lockfile 一致、不得有安裝腳本。已加入 CI 與本機總測。 | 腳本內建 `--self-test` |
| PD-01-04／01-05／24-02 禁止項守門 | 無劑量／診斷／治療建議字樣；無廣告與追蹤 SDK、beacon、cookie；外部主機只限固定版 Supabase 與 Google 登入；頁面不出現 undefined／NaN／原始 ID 等技術字樣。 | `tests/test_content_guards.py` |
| PD-22-08／20-10 資料權利與恢復演練 | 達免費 2 隻上限時，匯出、CSV、完整備份、檢查、還原、刪除都不會被方案頁擋住；完整 ZIP → 空白裝置 → 還原，每張表與照片位元組完全相同。 | `tests/test_backup_ungated_drill.py` |
| PD-12-05 精簡設定入口 | 「帳號與資料安全」分成 5 類（顯示與偏好、資料備份與匯出、登入與帳號、離線與安裝、方案說明），按鈕全部保留；登出移到「登入與帳號」。 | `tests/test_settings_entry.py` |

## 給 Codex 的交接注意
- 用藥紀錄新增 `given_at`（實際給藥時間）與 `note`（≤200 字），本機已寫入、ZIP 會帶出；**CSV 匯出尚未加這兩欄**（CSV 是 Codex 區域，未動）。
- v36 SQL 草稿只在 PGlite 測過；雲端模式在套用前不顯示實際時間欄位。
- 新共用小工具 `pagedList(key, items, render)`／動作 `listMore`：目前只用在日記與健康時間軸；基金清單（Codex 區域）未改。
- 設定頁分類標題用 `[data-settings-group]`；新增設定按鈕請放在對應分類下，`tests/test_settings_entry.py` 會擋「沒有分類的按鈕」與超過 8 類。
- `sw.js` 快取名稱已更新為 `pawdays-app-shell-v2.6.2-dev-claude-ten-20261103`。

## 尚未驗證
- iPhone 真機（Safari／主畫面 App、VoiceOver、檔案 App 選 ZIP 還原、實際計時）。
- 雲端模式的實際給藥時間與照片刪除（需要持有人核准 v36 與 Storage 刪除設計）。
- 依賴升級的人工審查流程（掃描只保證「固定且一致」）。
