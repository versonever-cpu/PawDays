# Codex 接手 Claude 批次（2026-11-04）

基底：`1a2e03a805a36929de702aacd4ed615c0720ff76`。已核對 GitHub Actions `41652470546` 成功、PR #6 草稿。

本輪只接續前端；v36 SQL 草稿未套用，正式資料庫、main、付費服務未更動。

## 修改
- 用藥 CSV 保留既有欄位次序，在尾端新增 `given_at`（實際給藥時間）及 `created_at`（紀錄建立時間）。原本已有 `note`，保留，不重複加欄。舊紀錄缺少實際時間時輸出空白，不從建立時間推算。
- 保留原始 ISO 時戳與時區偏移；已給／略過原值保留。未確認若沒有資料列，不憑空補成已給或略過。
- CSV 預覽、下載、分享及本流程錯誤改為中英文；切換英文不翻譯使用者中文名字、備註、狀態值或欄位名稱。
- 待吃藥首頁小按鈕圓角由 22px 統一為與例行照護相同的 11px；保留待辦杏色、完成淺綠與既有切換交易。
- 新增 `tests/test_dose_csv_followup.py`，接入 Chromium/WebKit CI 與本機 runner：跨午夜實際時間、建立時間、舊資料空白、略過、CSV 注入防護、另一隻毛孩隔離、實際時間／備註變更後舊預覽失效、320/390/430 寬度、語言切換與按鈕圓角。

## 驗證與限制
- 本地 JavaScript 語法、祕密／固定依賴掃描、生成契約一致性及 174 項清單一致性通過。
- 本次工作環境未保留上一輪瀏覽器；重新下載瀏覽器回傳非 ZIP，無法跑本地瀏覽器測試。本輪瀏覽器結果須以新提交的 GitHub CI 為準，不能沿用 Claude 的成功結果。
- 全英文介面仍未完成：本輪只補 CSV 流程與用藥狀態按鈕，其餘硬編碼中文需逐頁翻譯及驗證。尚未宣稱全部欄位／按鈕人工巡檢完成。
- iPhone 實機、VoiceOver、原生鍵盤及 Files 還原仍未驗收。

## 後續責任
Codex：完成其餘英文介面，檢查表單空白／數字邊界與保存流程；保留 Claude 新增日記、明細與設定分組。Claude 後續若接手請先比對 develop，避免覆蓋此 CSV 新欄位及翻譯。

## 本輪實際驗證結果
- 程式提交：`5b17d0ae63bf49930363eee0d1a310f78f8fd45a`（接續 Claude 原始提交）。
- GitHub Actions [41829314501](https://github.com/versonever-cpu/PawDays/actions/runs/41829314501)：Chrome/browser-smoke 與 Safari-engine mobile testing 兩組成功；兩份日誌都包含本輪 `PASS dose CSV actual/creation timestamps`。
- PR #6 保持草稿，已移除本輪測試標記；main 仍為 `bc9a1deb6a887c5035c5e396243a0d47fd0c1ef1`。
