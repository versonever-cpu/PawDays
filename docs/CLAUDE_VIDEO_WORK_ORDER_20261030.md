# PawDays｜Claude 交接工作單：影片操作修正後

更新：2026-10-30（台灣時間）。本文件可轉交 Claude，尚未替持有人傳送。

## 先核對版本

- 本輪受測程式：`7b6b7a65bb7535c1185ef63fb46ec3184d50da93`。
- 整合基準：`14ddbeeb39c02a24ce90c520df8a863b6c1f2bf8`，包含 Claude 的 PD-17 文件／ZIP v7 提交 `63785fa8afc24005b4e411eb4aef1c1f9ddacd8b`。
- GitHub Actions：[40952711473](https://github.com/versonever-cpu/PawDays/actions/runs/40952711473)，`completed/success`，兩工作均成功，已讀回兩份日誌的影片／數字與交接回歸 PASS。後續只補文件時，請以此受測程式 SHA 對照資產，並自行讀取 develop 最新 HEAD。
- PR #6 保持草稿、main 不動；只用偽資料與隔離測試。正式資料庫、RLS、Auth、付費及刪除真實資料不在本工作單範圍。

## Codex 本輪已完成

所有數字欄位改成點選後使用系統數字／小數鍵盤，涵蓋體重、觀察、照護、用藥間隔、年齡、活動、體重軸與保留天數。保留基金原生輸入及精確到分的群組分攤。另修正雙保存按鈕在等待時的排版、表單可視高度、批次儲存列、固定標題上緣、分享長文捲動與逐字編輯不跳動、體重輸入中狀態、等待回饋、恢復編輯後舊警告及相同範本去重。

影片時間點、行為與限制見 [影片修正紀錄](VIDEO_NUMERIC_INPUT_REVIEW_20261030.md)。沒有刪掉舊範本或健康紀錄，也沒有啟用前端保留執行器、雲端離線佇列或資料清理。

## 檔案分工與共同修改規則

| 負責者 | 本輪範圍與檔案 |
| --- | --- |
| Codex | `app.js` 的數字輸入、modal／草稿／等待狀態、體重預覽、分享展開、批次觀察儲存列及範本去重；`style.css` 對應版面；`sw.js` 快取版本；`tests/test_daily_weight.py`、`tests/test_frontend_handoff.py`、`tests/test_fund_native_keyboard.py`、`tests/test_locale_numpad_theme.py`，新增 `tests/test_video_mobile_numeric.py`，以及 `tests/run_all_local.sh` 與 `.github/workflows/ci.yml`；本輪驗證／交接文件。 |
| Claude | 保留已交付的群組／文件／ZIP v7 與封存快照契約成果，包含 `backup.js`、`tests/test_pet_documents.py`、`tests/test_archive_backup.py`、`tests/check_archive_snapshot_pglite.mjs` 與 `docs/PET_DOCUMENTS.md`。既有備份一致性與文件的隔離覆核可持續；如果需要修改共用 `app.js`、`backup.js`、CI 或 STATUS，請以最新 develop 為基底提出最小 patch，由整合者比對後套用。 |
| Grok／其他分支 | 原分工保留；舊分支的整支 `app.js` 不能覆蓋 develop。既有草案的範圍與正式套用狀態另見各自文件，不能依版本號推定。 |

本輪相對最新基準只修改十個程式／測試路徑；其他 176 個既有 blob 已在候選 tree 逐項核對保留。文件更新另列。`backup.js`、PD-17 文件儲存邏輯、SQL、174 項清單 md／json 均未被本輪改寫。

## Claude 接續的具體驗收

1. 拉取 develop 最新 HEAD，再核對受測程式；開始及交回前都比較遠端新提交。共用檔以共同基底做差異合併，更新分支時加 expected SHA，不強制覆寫。
2. 繼續既有備份／文件隔離覆核時，保留 ZIP v1–v7、舊 Blob 與 byte-array 照片、完整快照、群組、文件資料的相容性。只用合成資料，測試須實際載入待測程式或草案；不能把已有測試重新命名後當新增驗收。
3. 若 patch 會動到共用前端，回歸：點體重與照護數字直接輸入；整數／小數提示正確；`3.` 與選取替換保留；kg/g 精確；Enter 不直接新增紀錄；鍵盤縮小時標題與保存可達；長文分享可整頁捲動；儲存等候不能重複寫入；失敗輸入保留；跨帳號／毛孩不能沿用舊工作階段。
4. 回報完整 SHA、改動路徑、實際執行指令與結果、失敗與修正過程，以及真機或正式服務仍未驗證的部分。只提交 develop；PR #6 草稿、不合 main，不啟用保留／離線執行或新增正式 SQL 操作。

## 已完成自測與仍待驗收

- 首候選 `7c6d5ee3f664e84c779cdd1502f6eafc163052d9` 的本機 96 項檢查通過；其中一次清單來源下載不完整，已依原 blob SHA 重取完整未修改來源，該項重驗通過。
- WebKit 依 CI 清單 57/57；最終長文穩定性與等待時雙保存排版增補後，在兩引擎各跑數字／影片、群組觀察及報表／私人分享測試通過，四項語法檢查通過。十個發佈資產白名單、174 個任務／證據路徑一致性通過。
- 最終 GitHub [Actions 40952711473](https://github.com/versonever-cpu/PawDays/actions/runs/40952711473) 兩工作全綠，新增影片回歸確實執行。對應預覽部署狀態 success；請以受測程式 SHA 對照後續文件提交，不把較舊版本或部署成功當作真機證據。
- 全片 7,793 幀已解碼，人工檢視每秒畫面及 143 個轉場峰值。原始錄影與實際資料不附在工作單。
- 真實 iPhone 鍵盤、第三方輸入法、系統分享／列印、正式登入與 Supabase API／Storage API 兩帳號驗收，不能由 headless WebKit 或隔離資料庫測試代替。此次沒有改變完整推出範圍，也沒有把 174 項任務打勾。
