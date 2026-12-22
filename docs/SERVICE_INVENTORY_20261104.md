# PawDays 服務與舊資產盤點（PD-21-08，2026-11-04，唯讀盤點）

這次只讀不改：沒有停用、刪除任何服務、分支或工作流程。下列建議都需要持有人同意才執行。

## 已確認

| 項目 | 狀態 | 證據 |
|---|---|---|
| Supabase 專案 `hxcupkvuadxtdhmfrhbh`（PAWS Project） | Edge Functions 清單為空；舊的 `pawdays-ics` 已於 2026-10-30 由持有人刪除，這次讀回仍為空。 | Supabase MCP `list_edge_functions` |
| App 對外連線 | 只連 Supabase 專案網域、`accounts.google.com`、`esm.sh`（supabase-js 2.118.0）。 | app.js、config.js 全文搜尋 |
| 網站發布內容 | netlify.toml 只發布 `dist` 白名單 10 個檔案，不含 ZIP、SQL、測試、文件。 | `scripts/check_release_consistency.cjs` |

## 建議清理（需持有人同意）

1. **`.github/workflows/import-pawdays.yml`**：一次性的舊 ZIP 匯入流程，權限 `contents: write`，目前仍啟用；根目錄的 `PawDays_V2_1_*.zip` 也還在。建議停用這個工作流程（GitHub → Actions → 該流程 → Disable workflow），ZIP 是否保留由你決定。這是寫入權限的閒置入口，關掉可降低風險。
2. **16 條舊分支**（2026-10-26～10-29 建立）：`claude/*`、`cursor/*`、`codex-oss-readiness`、`fix/pawdays-source-and-tests`，以及 `origin/pr8`。看起來是早期實驗分支，但我沒有逐一比對是否已併入 develop；建議你確認後再刪，我不會自行刪。
3. **SQL 草稿**：正式資料庫最新一筆 migration 是 `pawdays_v29_record_archive`（2026-10-29）。v28、v30、v32～v36 都還沒套用，維持草稿即可；v36、v30 依你先前指示不套用。

## 沒有驗證到

- Netlify 網站設定、部署紀錄、Deploy hooks、環境變數：目前的連線方式無法讀取，需要你在 Netlify 後台看一下有沒有不再使用的站台或 hook。
- Google Cloud OAuth Client：這次沒有盤點 Google Cloud 專案內的憑證與其他 OAuth Client。
