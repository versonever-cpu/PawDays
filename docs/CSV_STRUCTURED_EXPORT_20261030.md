# PawDays｜CSV 可攜欄位補強（2026-10-30）

此變更僅在 `develop`，不修改正式資料庫、既有歷史資料、ZIP 格式或真實帳號。

## 本輪新增欄位

- `fund_transactions` CSV 保留 `note` 原文，新增 `category`（分類名稱）與 `memo`（去除既有分類標頭後的備註）。
- `health_observations` CSV 保留 `note` 原文，新增 `food_brand`（飲食品牌）及 `note_text`（去除品牌及既有觀察屬性標頭後的備註）。
- 舊資料沒有可辨識的結構化標頭時，衍生欄位按既有解析規則留白／保留原備註，**不改寫** `food_type`、過往金額或任何日常觀察。
- 既有 UTF-8 BOM、RFC 4180 式雙引號／換行跳脫、試算表公式字元保護、單毛孩隔離、2 MB 上限、下載前快照重新驗證維持。
- 衍生欄位僅為 CSV 閱讀與分析；CSV 不支援完整還原，應使用私人 ZIP 備份。

## 自動測試

`tests/test_csv_export_guardrails.py` 擴充：偽造兩隻毛孩及基金／飲食資料，確認表格新增欄位、原 note 原封不動、公式型備註在輸出時加上安全前綴、另一隻毛孩不可被匯出。原有跨帳號／毛孩及預覽失效測試持續執行。

## 未驗收

要以最新提交對應 GitHub Actions Chromium / WebKit 通過作為自動測試證據；實機 iPhone「檔案」下載、系統分享、正式雲端帳號一致性仍需分開驗證。本輪不變更主程式以外的資料庫 schema 或權限。
