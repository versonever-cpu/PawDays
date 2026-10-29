# 2026-10-30 v30／v33 獨立安全審查與驗收條件

範圍：PR #6 / develop；2026-10-30 原始 SQL 與既有測試靜態檢閱。**非正式環境驗證、非漏洞實測宣告。** 原始安全發現同步於 PR #6 評論 #6503691299。

## HIGH — v30 操作帳本完整性

位置：`supabase/patches/v30-offline-op-ledger-approval-required.sql`

目前 authenticated 可以直接 INSERT/DELETE 自己的 `public.client_operations`；而 `pawdays_apply_op` 用同表作冪等核對。因此，客戶端可自行偽造已處理操作的 payload_md5/result，或移除先前操作的重播保護。

**修正驗收條件**
- 已登入客戶端不可直接 INSERT、UPDATE、DELETE、TRUNCATE ledger；跨帳號操作仍必須拒絕。
- RPC 正常業務操作、紀錄 ledger 與重播功能保持交易原子性；不得僅移除 GRANT 造成 SECURITY INVOKER 函式無法執行。
- 同一 owner/op_id 相同 payload 回傳相同結果；變更 payload 報錯；不同 owner 相同 op_id 不洩漏。
- 模擬兩個連線同時送入同一 op_id：最多單次業務寫入，另一個請求得到可理解的重播／重試結果。
- 測試直接偽造 applied、直接刪除已記錄操作，兩者皆要被拒絕。
- 30 天清理的權限與操作過期後的重送語義要明確制定，避免舊 op_id 被重放。

## HIGH — v33 安全刪除確認指紋

位置：`supabase/patches/v33-safe-deletion-approval-required.sql`

寵物刪除預覽指紋僅包含名稱／每表筆數；全帳號資料刪除僅包含寵物數量／照片數量／照片 bytes。同筆數內容變動時指紋可能保持不變。

**修正驗收條件**
- 預覽與正式刪除之間更新既有日記內容、觀察內容或其他被刪資料：先前指紋必須失效。
- 刪除後重建等筆數紀錄、同大小媒體替換：先前指紋必須失效。
- 修正時涵蓋併發寫入與資料表級一致性：驗證與刪除之間不能產生未計入的更動。
- 失敗時保留資料，不執行部分清除；其他帳號資料不得計入或誤刪。
- 刪除照片需區分 DB 記錄刪除與 Storage 物件實際清理完成，不可用「已排入佇列」冒充完整刪除。

## HIGH — v33 清理佇列消費確認不可由客戶端自行銷帳

位置：`supabase/patches/v33-safe-deletion-approval-required.sql`

目前 `storage_cleanup_queue` 對 authenticated 開放 `DELETE`，依 RLS 可刪自己的待處理列。若實體 Storage 物件尚在，App 因錯誤或順序顛倒先刪佇列列，將永久失去待清理路徑；惡意客戶端也能直接做同樣操作。此問題不涉及跨帳號刪除，但會破壞「清除帳號資料包含照片」的完整性保證。

**修正驗收條件**
- 客戶端不能在 Storage 物件未清除時直接銷帳。
- 清理採可信執行者，並在成功刪除或可信確認物件不存在後才標記完成；原始路徑保留到該時點。
- Storage API 超時、失敗、App 關閉與重試均不丟失路徑；同一路徑重試可冪等完成。
- 使用者自行刪除 Auth 帳號後，仍有授權後端能處理殘留佇列；不能將「排入佇列」說成「Storage 已清乾淨」。
- 新增 authenticated 直接 DELETE 及未刪 Storage 即銷帳的負向測試，應拒絕。
- 詳見 PR #6 補充審查評論 #6504248846。本項是尚待修復的靜態風險，不是實機或正式資料庫重現。

## 分工邊界與上線閘門

- Claude SQL lane：v30、v33 SQL 修補與 PGlite 負向／並發測試；先以獨立變更送審，不直接操作正式庫。
- GPT reviewer：只做獨立差異審查與驗收判斷，不與 Claude 同時修改上述 SQL／既有測試。
- PR #6 繼續 Draft；不合併 main、不刪正式資料、不套資料庫修補、不暴露憑證。
- 本檔是待驗收安全事項，不得計入「功能已完成」。
