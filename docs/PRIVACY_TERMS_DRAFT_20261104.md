# PawDays 隱私與服務條款草案（PD-21-06，2026-11-04，待持有人審核，未生效、不得公開）

> 這份是依 2026-11-04 develop 程式實際行為整理的草稿，用來取代 [隱私政策草案-待審核.md](隱私政策草案-待審核.md) 中已過時的部分（舊版只寫 Email 登入，沒有 Google 登入、CSV、文件、本機空間檢查）。**不是法律意見，也未經律師審閱。**標「【持有人填寫】」的地方必須由你決定後才能定稿。

## 一、程式實際做的事（工程盤點，可直接驗證）

| 項目 | 現況 | 程式依據 |
|---|---|---|
| 本機試用資料 | 文字紀錄存在瀏覽器 localStorage；照片存在 IndexedDB `pawdays-v2-photos`；文件（PDF／圖片）存在 IndexedDB `pawdays-docs-v1`。不會自動上傳。 | app.js `STORE_KEY`、`photosTransaction`、`docPutMany` |
| 雲端帳號登入 | Email 一次性登入連結，或 Google 帳號（Google Identity Services 取得 ID token 後交給 Supabase Auth）。可把 Google 綁到既有 Email 帳號。 | app.js `signInWithOtp`、`signInWithIdToken`、`linkIdentity` |
| 雲端儲存 | Supabase（PostgreSQL + 私人 Storage），以 Row Level Security 限制只能讀寫自己的資料；照片用有效期限的簽名網址顯示。 | config.js、`createSignedUrl` |
| 第三方網路連線 | 只連 Supabase 專案網域、`accounts.google.com`（Google 登入）、`esm.sh`（載入 supabase-js 2.118.0 程式庫）。 | app.js、config.js |
| 不做的事 | 沒有廣告、沒有分析追蹤（無 Google Analytics 等）、沒有 AI 分析、不讀位置（網站標頭關閉 geolocation）、不讀相機麥克風權限以外的裝置資料、沒有背景推播。 | netlify.toml `Permissions-Policy`；全文搜尋無 gtag／analytics SDK |
| 匯出 | JSON（文字）、CSV（目前毛孩、可選類別）、ZIP 完整備份（含照片，單次 50 MB）。檔案未加密。 | backup.js、`csvExport` |
| 刪除 | 可刪單筆紀錄、刪除本機毛孩、本機空間檢查會在兩次確認後清掉沒有紀錄使用的照片／文件。**雲端帳號完整刪除尚未上線**（v33 SQL 仍是草稿）。 | `deleteGuestPetWithCustomData`、`cleanOrphans` |
| 共享 | 家庭共享尚未上線（v28 SQL 草稿未套用）。 | supabase/patches |
| 健康內容 | 使用者自行輸入；App 不提供診斷、劑量或疫苗療程建議，畫面會提醒依獸醫指示。 | AGENTS.md、`routinePresetChips` 提示 |

## 二、隱私政策草稿（給使用者看的文字）

**我們收集什麼**：你主動輸入的毛孩資料（名字、物種、生日、照片、日記、健康與用藥紀錄、基金收支、散步時長、文件）。使用雲端帳號時，另有你的 Email 或 Google 帳號的 Email 與名稱、登入時間。我們不收集位置、通訊錄，也不做廣告追蹤。

**存在哪裡**：沒登入時，資料只在你這台裝置的瀏覽器裡；清除瀏覽器資料就會消失，請定期下載備份。登入雲端後，資料存在我們使用的 Supabase 服務【持有人填寫：資料中心區域】。

**誰處理你的資料**：Supabase（資料庫、檔案、登入）、Google（只在你選擇 Google 登入時）、Netlify（網站託管，會有一般的連線紀錄）。【持有人填寫：營運者名稱、聯絡信箱】

**你可以做什麼**：隨時匯出 JSON／CSV／ZIP；刪除任何紀錄。雲端帳號刪除【尚未上線，上線前請寫明申請方式與處理天數】。

**保存多久**：【持有人填寫：帳號停用後保留多久、備份保留多久】

**健康資訊**：PawDays 是紀錄工具，不是獸醫服務，不提供診斷或用藥劑量建議。

**兒童**：【持有人填寫：最低使用年齡】

## 三、服務條款草稿重點

1. 目前是測試版，功能與資料格式可能變動；請自行保留備份。
2. 付費功能尚未開通；開通前不會向你收費。
3. 不得上傳違法或侵害他人權利的內容。
4. 健康、用藥內容僅供自己紀錄，請以獸醫指示為準。
5. 【持有人填寫：準據法、爭議處理、聯絡方式、條款修改通知方式】

## 四、不能寫進正式文字的宣稱

「照片絕對安全」、「備份一定可完整還原」、「刪帳後立即永久刪除」、「資料不會跨境」、「沒有任何第三方處理」——目前都沒有證據支撐。

## 五、要持有人決定的事

- 營運者身分、聯絡信箱、適用地區與最低年齡。
- Supabase 實際資料區域（後台 Project Settings 可看）與保存期限。
- 帳號刪除流程上線前，公開文字如何說明。
- 是否要請律師審閱後才公開。
