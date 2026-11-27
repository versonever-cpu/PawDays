# PawDays｜毛孩日子 — V2.6.2 開發版

> 更新：2026-10-29。這是**可操作的網頁開發原型**，不是 App Store 已上架的 App，也沒有任何正式付款功能。專案工作名稱未經商標查核。

## V2.6.2｜三組九項新增功能

首頁／健康頁待辦優先、完成收合、綠色再按可還原；新增照護每期多次、用藥跨天週期、活動中斷恢復、自訂體重界線、約略年齡、觀察趨勢、基金分類圖、分享欄位與可列印文件、深淺及主題色。[功能、交易與驗證紀錄](docs/MOBILE_FREQUENCY_NINE_FEATURES.md)。完整推出仍依24模組／174項清單，真實iPhone與正式登入端對端待驗收。

## V2.6.0 開發中｜完整推出範圍追蹤

持有人要求首次推出前完成全部納入功能；執行清單見 [完整推出清單](docs/COMPLETE_LAUNCH_CHECKLIST.md)。開發階段不代表可提前推出。

本批新增首頁逐時段用藥待辦、快速體重與同上次、kg／g 精度驗證、異常差距人工確認、自動日期座標趨勢與數值列表，以及可檢查原始內容的體重復原。底部整併為五個分頁，回憶包含日記、相簿與月曆，可查看既有健康、照片、活動、基金、回診安排及用藥紀錄。新增模組仍依清單持續開發；正式資料庫不需為本批修改。真實 iPhone 驗收未完成。

## V2.5.2｜iPhone 操作回饋修正

- 大頭照有「現拍照片」與「從照片選取」兩個入口。先完整顯示照片，再拖曳、雙指縮放或用縮放桿調整，按「使用這個位置」才保存；可取消。新照片會保留原比例版本和裁切大頭照，完整 ZIP 一併備份；相簿照片可重新裁切。舊版已裁掉的畫面無法憑裁切檔恢復，需要重選原照。
- 新增／編輯用藥提供「儲存並加入行事曆提醒」和「僅儲存用藥」。前者保存成功後直接嘗試開啟行程預覽，並保留手動開啟按鈕供瀏覽器未自動開啟時使用；仍須在 iPhone 系統確認加入。保存成功而重新讀取／行事曆準備失敗時會明確告知，避免重複新增。舊行事曆提醒仍須自行更新或取消。
- 首頁先顯示今天摘要，再放快速記錄：健康照護、活動紀錄、醫療基金、生活日記。
- 本機 37 組檢查通過，另測試雲端失敗重試及原照片上傳中的帳號切換。實際相機、iOS 行事曆 UI 和通知須以 iPhone 驗收；GitHub Chromium／WebKit 以本次 PR 最新程式提交的檢查結果為準。

## 2026-10-28 開發進度（V2.5.1）

已接續 Claude V2.5：毛孩大頭照、可自填的品種、照護資料、每日／隔日／每週／單次用藥、回診、活動紀錄、看診準備包與交接卡。新增每日各用藥時段獨立打卡、舊每日打卡保留，以及行事曆短效隨機連結；藥名與診所內容不再放進網址。完整 ZIP 保留品種、頭像、用藥排程與逐次打卡。

**正式 Supabase V2.5 擴充已於 2026-10-28 獲明確授權並套用。** 22 個新增欄位與限制／索引已讀回驗證；既有 24 筆紀錄和 35 條 RLS／照片政策保留。詳細執行與回退紀錄見 [V2.5 資料庫升級紀錄](docs/V25_DATABASE_UPGRADE.md)。前端重新讀取雲端時會自動開通新版表單，仍須 iPhone 真實寫入／讀回及行事曆驗收；本機試用資料不會自動搬到雲端。

Google 登入旗標已開啟；手動 Google 綁定和 Email 數字碼旗標仍關閉。先前真實手機驗收與本輪隔離自動測試分開記錄，詳見 [最新交接](docs/NEW_CHAT_HANDOFF.md)。iPhone 行事曆實際匯入及通知仍待驗收，不能用 WebKit 綠燈代替。

## 這次真的做了什麼

- 六分頁（首頁、日記、健康、基金、散步、相簿）手機優先網頁介面。
- 本機試用：新建貓狗、相伴天數、文字日記＋照片、健康／用藥打卡、基金計算、散步前景計時。
- 本機資料：文字及表格紀錄存 localStorage，照片二進位儲存在 IndexedDB（**不保證永久**）；使用者可選擇純文字 JSON，或下載包含照片的 ZIP 備份（單次照片總量上限 50 MB；**只支援還原到空白本機試用環境，不支援正式雲端匯入**）。清除瀏覽器資料或換手機可能造成遺失，請勿當成正式健康資料備份。
- 雲端預備：`config.js` 設定自己的 Supabase URL 與**公開** publishable key 後，透過 Email magic link 登入；新增資料寫入 Supabase PostgreSQL，照片寫入私人 Supabase Storage bucket。切換裝置、在相同帳號登入後可重新載入已成功同步的資料。
- SQL schema：8 個業務表、帳號級 Row Level Security（RLS）、跨表相同擁有者的複合外鍵、私人圖片 bucket 和限制存取的 Storage policy。
- **截至 2026-10-27 實測：** 已有一位使用者完成 Supabase Email 驗證，iPhone 端登入診斷 10/10 通過，並成功從 iPhone 建立「PawDays測試」毛孩至雲端。只讀模擬飼主可讀 1 筆、其他帳號 0 筆；尚未完成兩個真實帳號、照片上傳下載、跨裝置及完整匯入還原實測。Email Magic Link 遇到 Supabase 預設 SMTP 每小時配額限制，不能宣稱寄信可靠性已達上線標準。

## V2.4 手機版發行候選

- 手機優先：16px 表單輸入避免 iOS 自動放大，增加六個分頁、編輯按鈕及底部表單的觸控區，保留安全區域。
- 備份：完整 ZIP 先準備，再由飼主真正點擊「儲存到檔案」或下載；提供 iPhone 系統檔案選擇器直接選取 ZIP 的**空白本機**還原。
- 離線：首次正常連線後，僅將公開 App 靜態程式快取於裝置；支援有限的離線本機試用。雲端帳號處於離線時會禁止寫入，**沒有衝突合併、背景上傳或可保證的離線同步**。
- 資料安全：本機儲存紀錄若損毀，不會自動清空或覆寫；提供下載原始資料救援檔供技術診斷。此救援檔不保證可自動還原。
- 相容性：新版 IndexedDB 以位元陣列保存照片，保留舊 Blob 照片讀取；需通過 Chromium 與 WebKit 測試後，才安排 iPhone Safari／Brave 實機驗收。
- 目前仍是 **GitHub develop / Netlify Deploy Preview**，正式 main 不合併、無付費服務變更、無正式 Supabase 資料修改。

## 手機或桌機先行試用（不需 Supabase）

在電腦上可透過本機伺服器打開，避免使用 `file://` 造成 JS module / IndexedDB 受限：

```bash
cd PawDays_V2
python3 -m http.server 8080
```

瀏覽 `http://localhost:8080`，或把整個資料夾部署到你控制的 **HTTPS** 靜態網站再從 iPhone Safari 開啟。`index.html` 不是可以直接安裝到 iOS 主畫面的原生 App。

首次使用：右上方「本機試用」→ 可看到雲端設定說明；首頁→建立毛孩→各分頁新增資料；可使用文字 JSON 匯出，或用「完整備份 ZIP」保存照片與各項紀錄；目前只支援將 PawDays 本機模式 ZIP 還原到**沒有任何紀錄的空白本機環境**，不能覆蓋已有資料，也不能匯入雲端。不要輸入真正需要醫療長期保存的資訊。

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
- 已完成單次 50 MB 圖片 ZIP 匯出；仍缺備份匯入還原、照片壓縮、容量監控、配額顯示及雲端檔案清理（刪除資料列不會自動刪除 Storage bytes）
- 安全的帳號刪除流程、寵物資料清除、雲端物件刪除、保留與復原政策
- 付費方案：站長 2026-11-28 決定不採終身制，改為「免費版」＋「訂閱版（月費／年費）」規劃中；**尚未實作付款、金額未定**，App 內舊的 `NT$490` 終身文案待移除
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
2. V2.2：已完成毛孩基本資料編輯及含照片的 ZIP 匯出；可靠離線同步、照片還原、刪帳流程及正式備份政策仍待後續版本。
3. V3：原生 iOS / TestFlight（Flutter 或 FlutterFlow 二選一）、原生用藥通知、Apple App Store 政策與 StoreKit。
4. V4：營利測試與分享優惠，但不要宣稱不曾真實販售的 `NT$1,980` 是原價。

## 參考官方文件

- Supabase RLS https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase Storage RLS https://supabase.com/docs/guides/storage/security/access-control
- Supabase JS OTP https://supabase.com/docs/reference/javascript/auth-signinwithotp
- Supabase 私有儲存 https://supabase.com/docs/guides/storage/serving/downloads

## 檔案

- `index.html`：V2.3 介面與可加到主畫面的 Web App 入口
- `style.css`：手機優先視覺設計
- `app.js`：頁面互動、本機與雲端資料實作
- `backup.js`：純瀏覽器 ZIP 建立器，不依賴第三方程式或外部備份網站
- `sw.js`：只快取公開 App 外殼與圖示，網路正常時先取最新版本；不快取 Supabase Auth、雲端 API、私人照片或日記
- `config.js`：填 Supabase **公開**專案設定
- `supabase/001_init.sql`：資料庫與 RLS / Storage 政策
- `tests/`：試用測試和結果說明；`docs/驗收清單.md`：雲端整合待測項目



### V2.3 最新自主開發內容（正式網站尚未發布）

- 日記、健康、醫療基金和用藥備忘可編輯；不提供批量刪除或覆寫正式帳號資料。
- 本機儲存失敗時會撤回此次資料修改，不再虛假顯示保存成功；照片記錄失敗會嘗試清理孤立照片。
- 雲端表格每 500 筆依 ID 分頁；錯誤時停止同步，不會悄悄匯出部分資料。同步採請求序號，避免舊登入者的延遲回應覆寫畫面。
- 私人照片限時連結改為打開相簿才補發，並在約八分鐘後刷新，最多四個請求同時進行。
- Email magic link 在寄送成功後設一分鐘的前端重發冷卻，遇到 HTTP 429 後冷卻十分鐘；**不保證**服務端 SMTP 額度立即恢復。
- 自動化測試涵蓋資料修改、備份、惡意 ZIP、真實 IndexedDB、存檔失敗、假雲端分頁與 WebKit 行動瀏覽器；最新驗收結果以 GitHub Actions 實際通過的 SHA 為準。
- 已有 Netlify 用量耗盡問題，繼續在 `develop` 分支開發，`main` 不會在未授權下變更。

## 手機優先｜備份下載與還原

iPhone / Android 使用者不需要手動解壓縮才能在 PawDays 還原。本機資料由「本機試用」→ **備份全部資料（含照片）** 打包成標準 ZIP。因為照片處理可能需要一些時間，App **先產生檔案，再顯示需要使用者親自點擊的儲存按鈕**：

- 有支援 Web Share API 的瀏覽器：可使用系統分享面板，選擇「儲存到檔案」或其他使用者信任的位置。此功能取決於瀏覽器及 iOS / Android 版本，並非所有裝置都有。
- 其他瀏覽器：點「下載完整備份 ZIP」；請使用 iPhone 內建「檔案」App 或瀏覽器下載清單確認 ZIP 真的已保存。
- 備份的 ZIP 含 `records.json` 與照片 JPG / PNG / WebP，未加密且可能含私人健康記錄；**不可公開分享或當成已驗證的雲端備份**。
- 本機還原：在沒有任何紀錄的本機試用模式，選擇 **從備份檔還原**，透過系統檔案選擇器直接開啟 ZIP，程式會驗證完整性並還原；不需要自己解壓縮。
- 目前不能將 ZIP 匯入既有本機紀錄、正式雲端帳號或不同平台的原生 App。備份完畢不等於還原流程已在每一部手機上實測。

**這是 PWA / 瀏覽器測試版本，不是已提交 App Store 的原生 iOS App。** 未來若改成原生 App，可在 UI 層改用 Apple 文件選擇器和分享表單，但不能把現有 Web App 的行為直接視為原生實機驗證。

## V2.3 開發中｜安全本機備份還原

PawDays 現在在 `develop` 分支加入「從 ZIP 還原到空白本機」功能。此功能**僅適用本機試用模式的 ZIP 備份**；雲端帳號資料及雲端 ZIP 備份暫時不能直接匯入。

保護措施：只在本機 8 張表均沒有任何紀錄時開放匯入；對 ZIP 成員路徑、CRC、容量、照片 MIME／檔頭、紀錄 ID 及外鍵關聯執行檢查；照片轉為標準位元陣列後以一筆 IndexedDB transaction 寫入；仍可讀取既有以 Blob 儲存的照片。若失敗，禁止啟用部分文字紀錄，也會嘗試回滾照片。請務必保留原始 ZIP；本機試用並不是正式醫療紀錄保管方案。

**登出保護：** 為避免誤觸後重複消耗 Supabase Email Magic Link 限額，登出需再次確認；取消不會清除目前雲端登入狀態。

**發布狀態：** Netlify 帳號 2026-10-27 已用盡當期 300 Credits，Production Deploy 暫停。開發集中在 GitHub `develop` 分支及草稿 PR，**不等於正式網址已更新**。請不要為了測試而自行購買 Netlify 額度。

## V2.1 新增（2026-10-26）
- iPhone 主畫面圖示、Web App Manifest、公開 App 外殼 Service Worker 快取。首次連線快取完成後，部分瀏覽器可離線開啟**本機試用**並新增日記／照片；快取和本機資料可能被瀏覽器清理，**雲端資料離線時不會自動儲存或補傳**。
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
- 雲端讀取已改為每 500 筆分頁；為避免超過安全上限時悄悄遺漏資料，單表超過 10,000 筆會停止同步並提示錯誤，而不是匯出不完整備份。後續仍需更大規模的持續分頁機制。
- 使用 Supabase 預設寄信服務可能受流量和對象限制，公開上線前需檢查寄信可用性／配額。
- 已驗證一位 iPhone 使用者的登入、雲端診斷與建立毛孩。**仍不能宣稱雙帳號隔離、雲端圖片完整流程及跨裝置同步測試通過**。
- V2.3 提供手動 ZIP 備份及僅限空白本機的安全還原；仍沒有雲端還原、可靠離線提交佇列、帳號刪除與自動定期備份，不應儲存不可取代的醫療資料。
- 提供 `docs/驗收清單.md`，逐項登錄實測結果；未實測項目均維持「待驗證」。

官方參考：
- Supabase Magic Links: https://supabase.com/docs/guides/auth/auth-email-passwordless
- Supabase Redirect URLs: https://supabase.com/docs/guides/auth/redirect-urls
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site

### 手機 ZIP 唯讀檢查（develop 增補；待驗證預覽部署）

在「本機試用 → 檢查已下載 ZIP（不改動資料）」可用 iPhone「檔案」選取原始 ZIP，檢查 CRC、毛孩與照片關聯、照片檔頭及大小。即使當前 Brave 已保存其他毛孩資料，也不會修改或清空它。僅支援本機試用模式產生的完整 ZIP，不能驗證雲端帳號的 ZIP，也不提供雲端匯入；檢查通過不等於實際還原成功，仍須在空白 Safari 本機試用環境驗收。正式環境仍保留舊版，CI 與部署狀態以最近提交為準。

