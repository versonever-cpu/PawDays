# PawDays｜Claude 暫停期間由 Codex 接手

更新：2026-10-31（Asia/Taipei）。持有人通知 Claude 本週用量達上限，重置前由 Codex 繼續執行。本文件供之後復工參考，沒有代為傳送訊息。

原定 C1–C10 自訂追蹤工作已由 Codex 接手，連同共用前端、歷史與 JSON／CSV、ZIP v9 一起整合。不要依初始 WORK_SPLIT 的舊分配重做或覆寫 app.js。功能與限制見 [本輪資料契約及驗證](CUSTOM_TRACKERS_20261031.md)。

本輪起點 develop `86fbec4e6f7202d95dcfad1af53d48aca8a6c8f9`。本機完整檢查、最終程式 SHA 與 GitHub 結果待提交後更新；開始工作時仍須先讀即時 develop 與 AGENTS.md。

- `features/custom-trackers.js` 是純資料契約；同步腳本將精確副本嵌入 app.js，仍維持十個公開資產。共用前端已由 Codex 接入，不再等待 UI patch。
- 自訂追蹤資料與重試回條由同一 IndexedDB 交易保存，Web Lock 協調整份恢復／刪除；localStorage 不是追蹤資料來源。已有測試曾重現並修正 Safari 跨分頁漏寫。
- ZIP v9 的 `custom_trackers` 與 v8 偏好分開，歷史是紀錄，偏好才需要勾選套用。保留 v1–v8；雲端恢復仍關閉。
- 若有尚未提交的 Claude 分支，先比對共同基底與這輪實作，只交差異／測試證據，不整支覆蓋新檔案。復工可先覆核不可變版本、回滾與不利輸入；下一段開發分配以最新清單為準。
- 目前 174 項：100 部分實作、69 待開發／驗收、5 待規格、0 已驗收。僅 develop、PR #6 草稿；main、真實資料、正式庫與付費限制保留。WebKit 自動測試不代表 iPhone／原生分享／正式 API 驗收。
