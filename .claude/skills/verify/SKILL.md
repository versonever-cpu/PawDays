---
name: verify
description: PawDays 隔離驗證：本機啟動 App，390/320 雙寬實跑、主動 try-break、附證據回報。驗證任何 PR/修復/新功能前使用；作者不得自驗計票。
---

# PawDays Verify Skill

基準：`develop`（寫入時 `14da2fd6`）。本 skill 只驗證，不修產品碼、不 merge、不 deploy、不碰正式 DB。

## 硬邊界（違反即停，標 NOT_RUN）

- 只用假資料／訪客模式／隔離帳號；禁止正式 Supabase、正式站、真人個資、金鑰/secrets。
- 驗證者 ≠ 作者。作者自跑只能標「自行健檢，非獨立驗證」，不計獨立票。
- 同版原則：記錄被驗 head SHA（全碼）、base、tree；head 變動即舊票失效、重跑。
- 送驗前四檢：GitHub head 一致、Drive 唯一正規交件夾可讀、SHA256 與白名單/工作板吻合、環境與依賴就緒；缺一退回。
- 交付前跑 gate manifest 並附 PASS 輸出；無輸出視同未交付。

## 啟動

1. 取得被驗版本原始碼（依 head SHA，不用舊快照冒充）。
2. 本機靜態啟動（任一）：`python3 -m http.server 8000` 後開 `http://localhost:8000/`；或 Playwright `set_content` + 注入 script/style（sandbox 無法連 localhost 時，須在報告揭露 harness 方式與任何 override，如 `navigator.onLine`，且不得改原始檔）。
3. 記錄：引擎（Chromium/WebKit+版本）、viewport、語言（zh/en）、資料種子、啟動指令。

## 必跑矩陣

| 維度 | 要求 |
|---|---|
| 寬度 | 390px 與 320px 皆實跑（手機優先，桌面僅相容檢查） |
| 語言 | 中文 + English（英文介面不得殘留中文 UI 字串） |
| 版面 | 無橫向溢出/遮擋/硬斷字；觸控目標 ≥44px；焦點可見；底部導覽/FAB 不擋內容與按鈕 |
| 資料 | 假毛孩＋假彩虹毛孩各一；儲存後 reload 資料一致；localStorage 前後 byte 比對（取消類流程須不變） |

## Try-break（主動弄壞，逐項記錄擋下/未擋）

- 取消路徑：刪除/編輯的 ✕、Esc、點 backdrop、外點、再試一次（retry）——髒表單須警告未儲存（已知缺口：`supply`/`activityEdit` 非白名單表單直接關閉無警告；backdrop 常不關閉確認框；欄位 focus 中按 Esc 無警告）。
- 邊界輸入：空值、超長字串、特殊字元/`---`、過去/未來日期、負數/0、重複送出、連點。
- 權限/家人共享：非成員存取、邀請重放（單次邀請用後失效）、移除/退出後再存取、移交回應遺失時先確認再回報（#96）。
- 離線/復原：離線新增後上線同步、舊備份還原、還原含異常內容（不得 throw 弄丟資料）。
- 舊版反例：同一測試在修復前版本須 FAIL（擋下證明），修復後 PASS；只報 PASS 無反例不算完整。

## 回報格式（缺項標 NOT_RUN，不借票）

```
結論: PASS(本體) / PARTIAL / FAIL / NOT_RUN
head/base/tree: <全碼>
矩陣: 390 zh/en、320 zh/en 各 PASS/FAIL/NOT_RUN + 引擎版本
try-break: 逐項 擋下/未擋 + 重現步驟
反例: 舊版 exit/結果 vs 新版
證據: log/截圖路徑 + SHA256；gate manifest PASS 輸出
NOT_RUN: WebKit/真機/CI/正式 Supabase/完整回歸（未跑逐項列）
```

整體結論規則：任一必跑維度 NOT_RUN → 整體 PARTIAL，不得宣稱可 merge/可上架。PARTIAL 不 merge、不 deploy；merge/deploy/正式 DB 一律 Verso 親核。
