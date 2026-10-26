# PawDays｜毛孩日子 — V2.1 技術測試版

> 更新：2026-10-26。這是**可操作的網頁開發原型**，不是 App Store 已上架的 App，也沒有任何正式付款功能。專案工作名稱未經商標查核。

## 這次真的做了什麼

- 六分頁（首頁、日記、健康、基金、散步、相簿）手機優先網頁介面。
- 本機試用：新建貓狗、相伴天數、文字日記＋照片、健康／用藥打卡、基金計算、散步前景計時。
- 本機資料：文字及表格紀錄存 localStorage，照片二進位儲存在 IndexedDB（**不保證永久**）；使用者可匯出 JSON **但不包含照片**。清除瀏覽器資料或換手機可能造成遺失，請勿當成正式健康資料備份。
- 雲端預備：`config.js` 設定自己的 Supabase URL 與**公開** publishable key 後，透過 Email magic link 登入；新增資料寫入 Supabase PostgreSQL，照片寫入私人 Supabase Storage bucket。切換裝置、在相同帳號登入後可重新載入已成功同步的資料。
- SQL schema：8 個業務表、帳號級 Row Level Security（RLS）、跨表相同擁有者的複合外鍵、私人圖片 bucket 和限制存取的 Storage policy。
- **重要：尚未有真正雲端帳戶測試結果。** ZIP 已提供公開連線設定；本次唯讀連線檢查遭雲端環境代理 403 阻擋，且未進行真人 Email 登入或正式資料寫入，因此未驗證 Email 收信、雲端實際寫入和跨裝置同步。這些屬於「已寫好連接程式碼、待部署整合測試」，不是正式服務已可用。

## 手機或桌機先行試用（不需 Supabase）

在電腦上可透過本機伺服器打開，避免使用 `file://` 造成 JS module / IndexedDB 受限：

```bash
cd PawDays
python3 -m http.server 8080
```

瀏覽 `http://localhost:8080`，或把整個資料夾部署到你控制的 **HTTPS** 靜態網站再從 iPhone Safari 開啟。`index.html` 不是可以直接安裝到 iOS 主畫面的原生 App。

首次使用：右上方「本機試用」→ 可看到雲端設定說明；首頁→建立毛孩→各分頁新增資料；匯出 JSON 為文字記錄備份，不是照片備份。不要輸入真正需要醫療長期保存的資訊。

> 如果你目前只有 iPhone，可以透過適合的靜態網站代管方式部署，例如 GitHub Pages / Cloudflare Pages；不要在公開儲存庫上傳個人醫療資料、使用者 Email、secret keys 或測試照片。此處不代表已代你建立站點。

## 開通雲端帳號（需自己建立 Supabase 專案）

1. 在 https://supabase.com/dashboard 建立私人專案，妥善保管管理者帳號。Supabase 有免費用量，但雲端儲存、Email 和專案使用均可能依方案收費。
2. 開啟 **SQL Editor**，執行 `supabase/001_init.sql`。只在全新、由你控制的專案執行。沒有驗證過對既有資料庫的升級相容性，請勿對正式已有資料的專案直接執行。
3. 到 **Authentication → Providers → Email** 啟用 Email 登入；檢查寄信配額與模板。到 **Authentication → URL Configuration** 設定你的網站 HTTPS Site URL 與 Redirect URLs。公開網站還應完善 Email 送達、限流和防濫用機制。
4. 到 **Project Settings** 找到 Project URL 及 `sb_publishable_...`；只將這兩個**可公開的設定**填入 `config.js`。舊版 `anon` public key（JWT 格式）也可使用；**不要填 `service_role`、`sb_secret_...` 或資料庫密碼**。
5. 將完整資料夾部署到 HTTPS 網址。從 App 中開啟「我的帳號」，輸入 Email，透過信箱內登入連結返回頁面。沒有設定 redirect 時可能連不到正確網址。
6. 登入後建立**測試**毛孩，寫入一篇日記與圖片，重新整理、登入第二個裝置確認資料同步。最好額外用不同 Email 測試無法讀取前一個帳號的資料（跨帳號權限測試）。

**重要隔離：** 本機試用資料不會自動帶到雲端，避免意外覆寫。開始登入前先匯出本機 JSON 留存；V2 尚無 JSON 匯入工具。

### 上線前仍必須完成

- 雲端與 iOS Safari 的端到端真實測試（帳號、上傳、復原、不同帳號隔離、RLS）
- 可靠的離線佇列／重新連線自動補傳與衝突合併（V2 還沒有：離線雲端寫入會失敗，不會默默保存）
- 圖片備份匯出、照片壓縮、容量限制與配額顯示；雲端檔案清理（刪除資料列不會自動刪除 Storage bytes）
- 安全的帳號刪除流程、寵物資料清除、雲端物件刪除、保留與復原政策
- 付費授權服務、驗證 Apple 非消耗型內購與退款／恢復購買；目前 `NT$490` 純顯示、**不能真的付費**
- 系統級用藥通知（現只有手動打卡，沒有任何背景通知）
- 家庭分享、GPS 地圖、上傳醫療 PDF、雲端用量監控、隱私政策、客服管道、資料留存策略

## 資料模型

| Table | 主要資料 | 是否只允許擁有者 |
|---|---|---|
| `pets` | 貓狗、姓名、加入日、生日、基金目標 | 是 |
| `diary_entries` | 日期、心情、文字 | 是 |
| `health_records` | 就醫、體重、疫苗、檢查 | 是 |
| `medications` | 用藥備忘與時間 | 是 |
| `medication_logs` | 今日打卡狀態 | 是 |
| `fund_transactions` | 存入、支出、金額 | 是 |
| `walk_sessions` | 開始、結束與秒數 | 是 |
| `media_assets` | 寵物照片私有儲存鍵 | 是 |

所有子資料表除了自己的 `owner_id`，還與 `pets(id,owner_id)` 建立複合外鍵，禁止將資料錯誤指向另一人的毛孩。Storage 檔名規則是 `user_uuid/pet_uuid/random_uuid.ext`，SQL 政策要求前兩段與登入者及其毛孩一致。**應在部署後以真正的 A、B 兩個帳號驗證。**

## 目前未來要做的里程碑

1. V2.1：你建立自己的 Supabase 專案→實際雙帳號與雙裝置測試→調整 Schema/RLS 錯誤。
2. V2.2：可靠離線同步、客戶照片匯出、刪帳流程、正式備份政策。
3. V3：原生 iOS / TestFlight（Flutter 或 FlutterFlow 二選一）、原生用藥通知、Apple App Store 政策與 StoreKit。
4. V4：營利測試與分享優惠，但不要宣稱不曾真實販售的 `NT$1,980` 是原價。

## 參考官方文件

- Supabase RLS https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase Storage RLS https://supabase.com/docs/guides/storage/security/access-control
- Supabase JS OTP https://supabase.com/docs/reference/javascript/auth-signinwithotp
- Supabase 私有儲存 https://supabase.com/docs/guides/storage/serving/downloads

## 檔案

- `index.html`：V2.1 介面與可加到主畫面的 Web App 入口
- `style.css`：手機優先視覺設計
- `app.js`：頁面互動、本機與雲端資料實作
- `config.js`：填 Supabase **公開**專案設定
- `supabase/001_init.sql`：資料庫與 RLS / Storage 政策
- `tests/`：試用測試和結果說明；`docs/驗收清單.md`：雲端整合待測項目


## V2.1 新增（2026-10-26）
- iPhone 主畫面圖示、Web App Manifest（**不是離線 App**；需要網路與網址）。
- 雲端讀取失敗會顯示顯眼警告，阻止在未成功讀取時意外覆寫／新增重要雲端資料。
- 帳號頁新增「立即重新讀取雲端紀錄」與「雲端連線診斷」，檢查登入、八張資料表和私有相簿存取。診斷不能取代 RLS 跨帳號檢測。
- `config.example.js`：公開金鑰示範，**只修改 `config.js`**，勿使用任何機密金鑰。

### 在 iPhone 啟用真實雲端的最短步驟
1. 使用電腦或 iPhone 瀏覽器進入 Supabase Dashboard，建立新專案（**不需分享任何帳密給聊天機器人**）。
2. SQL Editor：把 `supabase/001_init.sql` 全部貼上並執行；只在全新測試專案執行。
3. Authentication → URL Configuration：先記住 HTTPS 部署網址，Site URL/Redirect URLs 要與實際網址相符。
4. 將 `config.js` 中的 URL 和公開 `sb_publishable_...` key 更換成自己的設定。**絕不要填 service_role / secret key。**
5. 在 GitHub Pages 或任何靜態 HTTPS 主機部署專案根目錄，開啟 `index.html`。Pages 若使用公開 Repo，所有程式與 `config.js` 都會公開，這只能放公開金鑰；不要把測試者個資或照片寫入專案檔案。
6. 登入同一 Email 後，帳號選單執行「雲端連線診斷」，再建立**假資料**、關閉 Safari、重新開啟，確認仍可讀取。
7. 換另一個 Email 重複測試，確認完全讀不到第一個帳號的資料及照片；未通過這項權限測試前，不要開放真實飼主資料。
8. Safari「分享」→「加入主畫面」；這只建立網站捷徑，不表示已有原生 iOS app 或背景推播。

### 重要注意事項
- 前端資料顯示目前 `select` 最多取得每張表 5000 筆，並非真正分頁；大量資料需實作游標分頁。
- 使用 Supabase 預設寄信服務可能受流量和對象限制，公開上線前需檢查寄信可用性／配額。
- V2.1 尚未由本開發環境登入真實 Supabase 專案；**不能聲稱真實跨裝置同步測試通過**。
- 雲端仍沒有可靠離線提交佇列、雲端照片全量匯出、帳號刪除與定期備份；不應儲存不可取代的醫療資料。
- 提供 `docs/驗收清單.md`，逐項登錄實測結果；未實測項目均維持「待驗證」。

官方參考：
- Supabase Magic Links: https://supabase.com/docs/guides/auth/auth-email-passwordless
- Supabase Redirect URLs: https://supabase.com/docs/guides/auth/redirect-urls
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site


## 原始碼接手與驗證（2026-10-27）

已從儲存庫原始 ZIP 解出根目錄網站，保留六分頁介面、圖片、SQL 與文件，原始 ZIP 也保留。
此網站使用原生 JavaScript/CSS，不需要 npm 安裝或建置；以 HTTP 靜態伺服器即可執行。
`config.js` 保留 ZIP 提供的 Supabase HTTPS URL 與可公開的 `sb_publishable_` key；它不是管理員秘密金鑰。
連線會動態載入 `https://esm.sh/@supabase/supabase-js@2`，需要允許 esm.sh 與設定的 Supabase 網域。
禁止填入 `sb_secret_`、`service_role`、資料庫密碼或私人 token。程式會拒絕 privileged key，JWT 僅接受 anon 角色。

修正內容：登入或切換帳號時先隔離本機資料；雲端讀取失敗時維持禁止寫入；登出或新請求後忽略舊讀取結果；散步尚未完成時阻止切換毛孩；登出時重設計時；拒絕空白名稱與紀錄、超過 24 小時散步。
本機 localStorage 與 IndexedDB 的既有儲存名稱保持原樣，不移除使用者資料。

### 可重現測試

需要 Python 3.10+、Playwright 與 Chromium；若系統已有 `chromium` 便直接使用，否則安裝 Playwright 管理的瀏覽器。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m unittest discover -s tests -p test_browser.py
.venv/bin/python tests/test_local_ui.py
node --check app.js
```

`test_browser.py` 透過真實本機 HTTP 網站測試，攔截 Supabase SDK 並使用模擬服務，涵蓋登入按鈕／redirect、登入錯誤可重試、雲端載入與登出、讀取失敗保護、登出後舊請求隔離、本機資料保留、空白驗證、散步毛孩隔離、IndexedDB 照片重載。
`test_local_ui.py` 驗證毛孩、日記、健康、用藥打卡、基金及本機紀錄持續保存；截圖寫入忽略的 `test-results/`，不覆寫原始預覽圖。

所有測試只使用隔離瀏覽器與假資料，沒有對正式 Supabase 寫入、執行 SQL 或修改 Netlify。
正式寄信、Magic Link 回跳、RLS 與跨裝置同步仍待授權測試環境驗證；模擬通過不代表正式服務驗證通過。
不要直接在正式資料庫執行 `supabase/001_init.sql`。不要將分支自動部署結果視為獲准修改正式網站；合併前應確認 Netlify 的正式部署觸發設定。
