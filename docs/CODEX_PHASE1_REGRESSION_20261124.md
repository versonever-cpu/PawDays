# 11/24｜階段一既有流程回歸

- 凍結測試提交 `8071c5f`，與 Claude 鎖定前的 `a8c0ed5` 只有看板差異；app.js SHA-256 `c062c91355c89ca33975719830915c7a8321a2453ebda26a00ade3d62587c158`。
- 原工作區停在舊 V2.2，以分離工作區取用最新 develop。舊工作區未提交的差異原樣保留，未整批套入；以 develop 已有實作與證據為準。
- 本輪先操作既有功能。Claude 的生理週期、提示、照片分享與移除拍攝地點等工作及鎖定沿用。無共用程式檔鎖。

## PF-04／07／11｜定向驗收

| 操作 | Chromium | WebKit |
|---|---|---|
| 以公用 App 入口在空白設定檔建立兩隻假毛孩，在健康頁各新增疫苗、保單測試附件 | 通過 | 通過 |
| 重開 App 後切換毛孩，確認各自文件可見、另一隻文件不出現；開啟實際圖片、確認圖片解碼且內容與原始 bytes 相同 | 通過，Playwright 模擬離線 | 來源伺服器關閉重載通過。Playwright 1.62 的模擬離線重載曾回報引擎內部錯誤，待以 CI 版本比對 |
| Cache Storage 未出現文件 Blob／測試原檔或 Storage 路徑 | 通過 | 通過 |
| 原有完整附件、舊 Blob 相容、舊紀錄與真 IndexedDB 還原、免費備份測試 | 整套執行中 | 已通過 `test_pet_documents`、`test_legacy_blob_photos`、`test_legacy_lossless`、`test_real_indexeddb_restore`、`test_backup_ungated_drill` |

執行範圍為本機測試資料。實體手機 Files、Android／iPhone 跨裝置、正式帳號附件與過期權限，以及完整全站欄位驗收仍待實證。既有三階段門檻維持。
