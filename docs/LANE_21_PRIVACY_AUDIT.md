# Lane 21｜前端隱私靜態稽核（PD-01-05、PD-08-08、PD-21-06、PD-21-07）

日期：2026-10-29。狀態：**內部證據，不是公開隱私政策，四個任務都未結案。**

對照文件：[隱私政策草案-待審核.md](隱私政策草案-待審核.md)。重跑指令：

```bash
node --check tests/audit_frontend_privacy.cjs
node tests/audit_frontend_privacy.cjs --self-test
node tests/audit_frontend_privacy.cjs
```

2026-10-29 上述三項皆通過。腳本只讀公開程式檔，不開啟瀏覽器，不連 Supabase、Google、esm.sh 或 Netlify，也不印出完整金鑰。它尚未寫進 `.github/workflows/ci.yml`，因此這份草稿 pull request 不會啟動整份瀏覽器 CI；若要把它變成合併門檻，之後再加一步即可。

## 範圍與沒有做的事
讀取並比對：`index.html`、`app.js`、`backup.js`、`sw.js`、`style.css`、`config.js`、`manifest.webmanifest`，以及草案、`docs/隱私與資料生命週期設計.md`。

沒有修改 `sw.js`、`docs/STATUS.md`、`docs/COMPLETE_LAUNCH_CHECKLIST.md`、`docs/COMPLETE_LAUNCH_CHECKLIST.json`、主題或介面文案。沒有改產品畫面。行事曆網址與五分鐘草稿的既有測試是 `tests/test_calendar_privacy.cjs`；這次稽核沒有改 Service Worker，也沒有重跑整份瀏覽器 CI。

沒有做：真實手機網路面板、iPhone 行事曆匯入、iCloud／Google 日曆同步、Supabase 後台的區域與寄信處理者、以及 `pawdays-ics` 是否仍部署。前端原始碼沒有呼叫 `pawdays-ics`，不能據此說該函式已刪除。

## 任務對照（都未結案）

| 任務 | 這次能說的 | 仍缺 |
|---|---|---|
| PD-01-05 零廣告與隱私預設 | 七個公開檔沒有廣告、插頁或分析 SDK 標記。草案已改成與目前網址一致 | 草案未公開、未經法律審核；發行前要重跑腳本 |
| PD-08-08 行事曆隱私 | 網址只有隨機 `key` 或 `probe=1`。藥名不在查詢字串。草稿 5 分鐘、關閉與換帳號會清 | 匯入後的 ICS **內文**含藥名與診所資料，可能進行事曆同步。真機未驗 |
| PD-21-06 公開隱私與服務條款 | 草案已寫入實際收集、雲端、備份、分享、行事曆與「尚未能刪除」 | 缺營運主體、聯絡方式、保存期限、刪除管道。App 沒有政策連結 |
| PD-21-07 依賴與祕密 | 前端沒有 `sb_secret_`、`service_role`、私鑰或 `GOCSPX-`。SDK 版本釘在 2.118.0。console 清單已凍結 | 5 處仍把 Error 物件交給開發者工具。沒有依賴更新流程。帳號後台祕密不在這次範圍 |

## 前端會打出的網路

允許的外部主機只有：

- `hxcupkvuadxtdhmfrhbh.supabase.co`
- `esm.sh`
- `accounts.google.com`（只有使用者按下 Google 登入才載入）

其餘是同一個網站上的相對路徑。腳本若看到別的 `https://` 主機就失敗。

| 時機 | 目標 | 送出什麼 | 不送什麼 |
|---|---|---|---|
| 已設定 `config.js` 時，每次開啟 | `esm.sh/@supabase/supabase-js@2.118.0` | 下載 SDK。對方看得到 IP、瀏覽器與來源網站 | 毛孩紀錄、金鑰本體不會放在這條模組網址 |
| 同上 | Supabase Auth 工作階段查詢 | 公開 publishable key；瀏覽器裡若已有工作階段會一併帶上 | 本機試用的 localStorage 紀錄 |
| 按下 Google 登入 | `accounts.google.com/gsi/client`，接著 Supabase `signInWithIdToken` | 公開 Client ID、一次性 nonce 的雜湊、Google ID token | OAuth client secret。token 不寫進 ZIP、日記或 console |
| 收合區的舊式登入信 | Supabase `signInWithOtp` | 使用者輸入的 Email，以及不含查詢字串的返回網址 | 六位數郵件。`emailOtpEnabled` 為 false |
| 貼上 Magic Link 或（開關打開時）六位數 | Supabase `verifyOtp` | 一次性憑證 | PawDays 不把該憑證寫進紀錄檔或 URL |
| 登入後的讀寫 | 十張表的 REST、`pawdays_routine_transaction`、bucket `pawdays-private` | 使用者已保存的毛孩、日記、健康、用藥、基金、活動、觀察、照護與照片 | 另一個帳號的資料（RLS 仍待雙帳號實測，這裡不宣稱已證明） |
| 顯示照片 | Storage Signed URL，程式要求 600 秒 | 簽章網址。拿到的人在到期前可讀該檔 | 網址不是永久公開目錄 |
| 準備行事曆 | 同源 `pawdays-calendar.ics?probe=1`，接著 `?key=<UUID>` | 隨機識別碼。Service Worker 在裝置記憶體組出 ICS | 藥名、診所、獸醫指示不在查詢字串，也不送到 Supabase |
| 靜態殼 | 網站自己的 HTML、JS、CSS、`config.js` | 公開程式與公開金鑰 | Service Worker 的允許清單不含 Auth 回應、簽章照片或帶查詢字串的私人回應 |

`index.html` 沒有外部指令稿。Google 指令稿是按下登入後才插入。

生命週期設計稿 2026-10-27 寫「沒有社群登入」已過時；該小節已改指向本檔。該稿仍寫 8 張表，前端現在也讀寫 `health_observations` 與 `care_routines`。

## 金鑰清單

| 檢查 | 結果 |
|---|---|
| `config.js` 的 `supabasePublishableKey` | 前綴 `sb_publishable_`，長度 46。會隨靜態網站下載。這是公開用戶端金鑰，不是管理金鑰 |
| `config.js` 的 `googleClientId` | 符合公開網頁 Client ID 形狀。`googleLoginEnabled` 為 true，`googleLinkEnabled` 為 false |
| `sb_secret_`、`service_role`、`GOCSPX-`、PEM 私鑰 | 七個公開檔都沒有。腳本會擋 |
| 形如 `eyJ...` 的三段 JWT | 公開檔沒有。舊式 anon JWT 若再放進 `config.js`，腳本會標成須人工確認；payload 含 `service_role` 則直接失敗 |
| 登入後的使用者 JWT | `createClient` 使用 `persistSession:true` 與 `detectSessionInUrl:true`。工作階段由 supabase-js 放在這個瀏覽器。本次沒有下載 SDK 套件逐行核對預設鍵名 |
| Magic Link | 貼上的連結只取目前專案的一次性 token，再呼叫 `verifyOtp`。程式註解要求不放進網址、儲存或日誌。驗證成功後的工作階段仍會留在瀏覽器 |
| 過度安全宣稱 | 公開檔沒有「照片絕對安全」「一定可完整復原」「立即永久刪除」「完全不會跨境」「無任何第三方」 |

公開金鑰與 Client ID 的完整值只留在 `config.js`，本文件不重抄。

## console 清單

遠端日誌 SDK：沒有。下面 5 則是 `app.js` 的全部 `console.*`。`backup.js`、`sw.js`、`config.js`、`index.html` 沒有。順序與字面值寫在 `tests/audit_frontend_privacy.cjs` 的 `CONSOLE_ALLOW`；多一則、少一則或改成 `console.log` 都會失敗。

| # | 呼叫 | 何時 | 開發者工具看得到 | 會不會送到伺服器 |
|---|---|---|---|---|
| 1 | `console.warn('Avatar links unavailable', error)` | 更新大頭照簽章網址失敗 | 固定英文句子加 Error 物件 | 不會。物件可能含 Storage 路徑或狀態 |
| 2 | `console.warn('Uploaded file cleanup could not complete; manual orphan review may be needed', cleanupError)` | 上傳後的清理失敗 | 同上 | 不會 |
| 3 | `console.error(e)` | 按鈕操作丟出例外 | 整個例外。登出失敗時，程式直接拋出 Supabase Auth 錯誤 | 不會。訊息可能是 API 細節，不是一份健康紀錄抄本 |
| 4 | `console.error(error)` | 表單儲存失敗且不是觀察或登入表單 | 整個例外 | 不會 |
| 5 | `console.warn('Offline app shell unavailable', error)` | Service Worker 註冊失敗 | 註冊錯誤 | 不會 |

這 5 處是 PD-21-07 的殘餘，不是遠端監控。畫面上的「雲端連線診斷」另把 `error.message` 顯示給**目前登入的人**，不進 console、也不另送分析服務。

本機還有這些私人存放，都不由這 5 則 console 上傳：

- localStorage `pawdays-v2-guest`：本機試用的結構化紀錄。
- `pawdays-appearance:`、`pawdays-retention-plan:`、`pawdays-daily-reminder:`、`pawdays-weight-axis:`、`pawdays-anniversary:`、`pawdays-trackers:`、`pawdays-activity-draft:`：裝置偏好，鍵名含帳號或毛孩範圍。
- IndexedDB `pawdays-v2-photos`：本機照片。

## 行事曆匯出的隱私風險（PD-08-08）

已做到的部分：

- 連結是 `./pawdays-calendar.ics?key=` 加上 `crypto.randomUUID()`。準備檢查是 `?probe=1`。
- `sw.js` 不讀取 `d` 參數。舊的「把行程內容放進網址」設計若再出現，稽核腳本會失敗。
- 草稿在 Service Worker 記憶體，5 分鐘過期，`Cache-Control: no-store`，最多 20 份。來源頁面關閉、換帳號或呼叫 `calendar-clear` 會刪除。
- 同源的 Service Worker 若沒有攔截，靜態主機只可能在存取日誌看到隨機 key 或 `probe=1`，看不到 ICS 內文，因為伺服器上沒有這個檔。

還沒有解除的風險：

1. **加入系統行事曆之後，內容就離開 App。** 一般用藥的標題是「藥品圖示＋毛孩名字｜藥名＋份量」，說明可含獸醫指示（最多 1000 字）。週期用藥的標題有毛孩名字與藥名，說明改為固定句子，不含份量與指示。回診標題有毛孩名字與診所名，地點欄是診所名，說明可含電話。例行照護標題有毛孩名字與使用者填的標題。提醒的 `VALARM` 會再帶一次標題，鎖定畫面可能顯示藥名。
2. **同步副本。** 畫面已有一句「若行事曆使用 iCloud 等同步，加入的內容會依你的行事曆設定同步」。這句沒有說明同步出去的是藥名、份量、獸醫指示與診所電話。本次依指示不改介面；正式隱私說明必須寫清楚。PawDays 不能刪除 iCloud、Google 日曆或 Exchange 上的副本。App 裡停用用藥也不會刪除舊行程。
3. **誰能在 5 分鐘內拿檔。** 只要產生草稿的那個頁面還開著，任何能讓這個 Service Worker 看到該 UUID 的同源請求都能取回內文。UUID 不可猜，但它出現在按鈕連結上，`location.assign` 也會把它放進網址列。它不是藥名，卻是領取藥名檔案的短時鑰匙。
4. **每日觀察與紀念日相對收斂，但不是空白。** 標題不含毛孩名字與健康內文。紀念日日期仍是下一次生日或收編日。帳號 ID 與毛孩 ID 只進入行程 UID 裡的 32-bit FNV 指紋，沒有明文寫出；這不是加密，不能當成隱藏身分。用藥 UID 則含紀錄 ID。
5. **真機未驗。** 不能說 iPhone 一定匯入成功、通知一定準時，或使用者沒開 iCloud 就一定沒有副本。內建瀏覽器（LINE、Facebook、Instagram、微信）目前不提供加入按鈕；這只表示不產生連結，不是已測試過那些 App 的隱私行為。

## 草案已改正的落差
2026-10-29 之前的草案沒有寫：開啟即連線 esm.sh 與 Supabase、Google 登入、十張表與照護 RPC、console 的 Error 物件、以及行事曆**內文**會帶藥名與診所。這些已補進草案。草案仍然不能公開，也不能把四個任務打成完成。

## 建議的下一筆（本次沒做）
- 正式文案要在使用者按下「加入行事曆」前，用繁中明白列出會進入行事曆的欄位，以及停用後須自行刪除舊行程。
- 5 處 `console.error`／`console.warn` 改成只留固定句子與 `error.name`，不要把整個 Error 物件交出去。這會碰到 `app.js`，應與正在改介面的工作分開。
- 所有者核對 Supabase、Netlify、寄信與 Google 的實際區域和子處理者後，才能填草案裡的空白欄。
