# 2026-11-07｜PD-20-02 離線佇列草案安全補強（GPT 工作階段）

## 工作銜接
從 develop `1a9db1292f48b62be1d7c64e6821b8ae0621204b` 開始；先讀 `docs/AGENT_WORKBOARD.md` 並領取未被鎖定的 `offline-queue.js`、`tests/test_offline_queue.py`。Claude batch 20 的 insights 功能及另一 GPT 工作階段的分享審閱均未觸碰。PR #6 保持草稿，main、Supabase、Netlify 及真實資料未動。

## 本輪修正

1. **中文與表情符號容量限制**：原先使用 `JSON.stringify(value).length`（UTF-16 code units），20 KB 限制對中文字會失準。現在透過 `TextEncoder().encode(json).byteLength` 精確以 UTF-8 位元組檢查 `row`／`base`，避免本地保存超限操作。
2. **無法序列化的輸入**：循環參照會收到明確錯誤，拒絕加入佇列。
3. **修改前快照格式**：非物件或陣列類型的 `base` 被拒絕。
4. **帳號預檢**：加入前先檢查 UUID，避免先產生操作 ID 或執行不必要步驟。

新增回歸測試：超過位元組上限的中文字 row、超過上限的 base、循環物件、錯誤 owner、合法中文字紀錄的寫入與明確捨棄，以及拒絕資料不殘留。

## 驗證與限制
GitHub 回讀確認 `offline-queue.js` 與 `tests/test_offline_queue.py` 均已提交；靜態確認新位元組檢查存在、舊長度檢查已移除，測試案例存在。**沒有取得可運行瀏覽器的工作環境，因此本輪沒有執行 Playwright／真實 IndexedDB，也不宣稱測試全綠。** GitHub 對草稿 PR 的自動 workflow 顯示 skipped；後續在整合測試環境執行 `python tests/test_offline_queue.py`，再用 `PAWDAYS_BROWSER=webkit python tests/test_offline_queue.py` 驗證。需檢查其他同步工作是否推送了衝突變更。

目前仍是**沒有接入 App 的未啟用草案**，v30 migration 沒有套用。登入帳號離線寫入維持 fail-closed，不能當成可用功能；使用者原本的實際紀錄不受本輪影響。
