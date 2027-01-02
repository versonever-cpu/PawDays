# Claude 第 17 批：基金提醒視窗、雲端雙帳號實測、使用體驗改良（2026-11-06）

範圍：只動 `features/claude-insights.js`（同步進 `app.js` 尾段）、`tests/fixtures/`、`tests/manual/`、本文件與截圖。全部使用假資料。

## 1. 基金超支提醒改成小視窗
- 支出讓餘額由 ≥0 變成 <0 時，畫面下方跳出黃色小視窗：「⚠️ 支出已超過基金餘額」。
- 兩顆按鈕（高度 44px）：「＋ 補存入」直接開存入表單；「✕ 關閉」手動關掉。
- 3 秒後自動關閉；按 Esc 也可以關（沒有開啟其他視窗時）。
- 截圖：`docs/screenshots/quick_amount_overspend.png`。
- 測試：`tests/fixtures/claude_quick_input_cases.py`。

## 2. 雲端雙帳號實測（真實 Supabase 專案，假資料）
帳號：`pawdays-e2e-a@example.invalid`、`pawdays-e2e-b@example.invalid`，只有 email/密碼登入（測試用）。密碼不放在 repo，只存在執行者本機的帳號檔。

| 腳本 | 內容 | 結果 |
|---|---|---|
| `tests/manual/cloud_two_account_e2e.py` | API 層：資料互不可見、匿名讀不到、照片不能猜路徑、邀請碼（不能自己接受、不能重用、假碼被拒）、唯讀成員、權限授予、成員寫日記（recorded_by）、成員照片、同一劑量兩人同時打卡（只留一筆）、移除成員、成員離開、轉讓毛孩 | 76 項通過，0 失敗 |
| `tests/manual/cloud_app_two_account_e2e.py` | 真的 App 介面（Chromium）：登入、建立毛孩、日記、快捷鈕記 300 元支出、超支視窗、資料進雲端、重新整理後仍在；A 邀請 → B 打開連結加入 → B 看到共享毛孩 → A 移除 B → B 看不到 | 16 項通過，0 失敗 |

執行方式（不在 CI 跑）：
```
PAWDAYS_E2E_ACCOUNTS=/path/to/accounts.json python3 tests/manual/cloud_two_account_e2e.py
PAWDAYS_E2E_ACCOUNTS=/path/to/accounts.json python3 tests/manual/cloud_app_two_account_e2e.py
```
`accounts.json` 格式：`{"a":{"email":"…","password":"…"},"b":{"email":"…","password":"…"}}`。腳本結束時會刪掉它建立的毛孩與檔案。

### 已知限制：照片的 CDN 快取
被移除的家人，若之前已經打開過某張照片，Supabase 的 CDN 可能還會讓**同一個帳號**再看到那張照片幾分鐘（實測至少 3 分鐘）。
- 從來不是成員的帳號、未登入的人都拿不到（400）。
- 繞過快取的請求會正確被拒（400）。
- 已發出的簽名網址本來就有 10 分鐘有效期。

這不是跨帳號外洩，但「移除後立刻完全看不到舊照片」目前做不到。

### 雲端載入速度
登入後讀取雲端資料原本是一張一張表依序讀（約 20 個請求），空帳號要 8–12 秒。改成先同時送出核心資料表的請求，實測 3.7–4.3 秒。上面的 App 實測在改動後重跑，16 項仍全數通過。

### 測試帳號保留（站長 11/06 決定）
兩個測試帳號保留，供以後重跑上面兩個腳本。帳號底下平時沒有資料，腳本每次跑完會自己清掉。
- 密碼只存在建立它們的雲端工作階段暫存區，該工作階段結束後就拿不到。
- 以後要重跑時，由當次的代理在 Supabase 後台 Authentication → Users 替這兩個帳號重設新密碼（只限這兩個 `@example.invalid` 測試帳號），新密碼同樣只放在本機帳號檔，不進 repo。

### 如何刪除測試帳號
在 Supabase 後台 Authentication → Users 搜尋 `pawdays-e2e-` 刪除這兩個帳號即可（帳號下已經沒有測試資料）。

## 3. 使用體驗改良
- **主要功能放最上面**：先前加的「花費洞察 / 活動節奏 / 距離上次 / 首頁工具」面板原本擋在每頁最上方，現在改到主要功能之後：
  - 基金頁：餘額與「存入 / 支出」按鈕在第一個畫面。
  - 活動頁：計時器與「開始計時」在第一個畫面，不用往下捲。
  - 健康頁：「＋ 健康紀錄 / ＋ 用藥」等按鈕在最上方。
  - 首頁：毛孩卡片在最上方。
  - 截圖：`docs/screenshots/ux_fund_main_first.png`。
- **用藥時間不再被截斷**：在 390px 寬的手機上，三個時間欄位原本顯示成「08:00 P」，現在完整顯示「08:00 PM」。
- 測試：`tests/fixtures/claude_ux_order_cases.py`（在 CI 的 Chromium 與 WebKit 執行）。

## 未驗證
- 真實 iPhone Safari 的實機操作（只用 Chromium，並在 CI 用 WebKit 測試）。
- Google 登入流程（測試帳號用 email/密碼）。
