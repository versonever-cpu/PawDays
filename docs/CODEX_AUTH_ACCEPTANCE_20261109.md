# Claude 11項與正式環境驗收追蹤（2026-11-09）

站長本輪明確同意開啟「外洩密碼防護」及「手動帳號綁定」，並要求核對Claude進度、補Safari引擎、修正新功能。此授權沒有被解讀成可升級付費、刪除正式資料或把模擬測試當真機驗收。

## 已讀回的事實

- 專案hxcupkvuadxtdhmfrhbh（PAWS Project）為ACTIVE_HEALTHY，組織PAWS為Free；Postgres 17.11。安全顧問仍回報Leaked Password Protection Disabled。
- 官方[密碼安全說明](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection)明載HIBP外洩密碼防護限Pro以上。沒有升級、沒有收費，也沒有宣稱已開啟。
- Supabase連接器目前沒有Auth設定寫入／讀回API，環境也未提供桌面控制工具；因此manual linking尚未由GPT變更或機器回讀。不得用SQL更新Auth內部表冒充管理設定，也不索取或讀出管理token。
- 已唯讀核對pets、pet_documents、medication_logs、pet_members、push_subscriptions的RLS皆開啟。這不等於兩個真實Auth session的端對端隔離驗收。
- cron只讀回pawdays-push-dispatch，排程每10分鐘、active=true；Google identities有2筆、email有3筆（未讀email或個人資料）。這不等於本輪真正Google綁定或iPhone背景送達。
- Claude回報run42615153570／5d33af4兩個job成功，獨立檢查亦相符；但當時test_record_delete尚未掛claude_market_care_cases.py，所以不能據此宣稱11項已獨立WebKit驗收。GPT正在補總入口與產生區塊檢查。

## 管理設定的具體待辦

1. **持有人已回報開啟並保存Manual linking**（本輪新回覆）；工具未讀回設定、真Google綁定仍待驗。原操作位置：[本專案Auth設定](https://supabase.com/dashboard/project/hxcupkvuadxtdhmfrhbh/auth/providers)登入管理帳號，開啟Manual linking，保存後重新進入該頁確認仍為開。官方[Identity Linking](https://supabase.com/docs/guides/auth/auth-identity-linking)要求先有登入session，再由使用者明確呼叫linkIdentity；不同email不能由App自行視為同一人。
2. HIBP列為「方案阻擋、尚未開啟」。若持有人另行決定升級，必須先確認當時價格與收費授權；目前維持Free，不把已授權開功能當作已授權購買方案。
3. App的Google綁定開關及真正OAuth流程仍需依伺服器設定與可登入預覽環境驗收；本輪依持有人已保存的回覆，只將既有googleLinkEnabled開啟，不能把前端flag當作設定讀回或OAuth成功，也沒有把Google登入按鈕當作綁定按鈕。

## 正式驗收矩陣

| 項目 | 可執行的驗收 | 本輪狀態 |
|---|---|---|
| 11項專屬測試 | 將claude_market_care_cases掛進兩引擎都執行的record_delete，核對產生區塊，逐欄逐鈕用假資料操作 | 接線／新版本重跑中；本機過與CI過分開記 |
| 正式雲端PDF | 授權測試帳號A、明確標示的假毛孩、有效單頁合成PDF；保存成功、重新登入讀回、原檔位元組／頁面比對 | 缺可用測試Auth session，尚未上傳；不讀真實醫療檔 |
| iPhone Safari開文件 | 真機由App點開限時連結、實際顯示PDF第一頁、Files存檔後離線讀回 | 無真機證據，待持有人執行 |
| Google手動綁定 | 已登入A→Link Google→Google同意→回站後user ID仍為A、identities新增Google；取消／衝突保留原帳號 | 持有人已完成管理設定；App入口已開，真OAuth待驗 |
| 背景推播 | 真iPhone安裝Home Screen PWA、授權通知、建立假提醒、關閉App、觀察系統實際送達及點通知目標 | cron／函式存在不算送達，待真機 |
| 兩個真帳號隔離 | A建立假資料；獨立瀏覽器session B無法列出／修改A資料，也不能用B權限索取A私密原檔連結；撤權／切帳號後不顯示舊結果 | 已做RLS metadata與本機模擬，不冒稱真session通過 |
| Supabase每日備份 | 在[Backups管理頁](https://supabase.com/dashboard/project/hxcupkvuadxtdhmfrhbh/database/backups/scheduled)讀最近成功時間、還原點與保留期；另備Storage原檔，於獨立已授權環境演練還原 | 工具無備份目錄讀取能力，尚無最近成功／還原證據 |
| iPhone麥克風 | HTTPS／本站microphone=(self)，實際同意／拒絕、錄音／停止／下載／保存、切背景釋放tracks | 既有Chromium合成裝置與雙引擎檔案測試證據仍有效；真硬體待驗 |

限時signed URL本身是持有者可用的憑證，不能以「把A的有效連結交給B後仍能開」單獨判斷RLS失效；要驗證B無法以自己的session索取A連結，以及App沒有在切換身分後顯示A的晚到結果。不要把連結放進公開issue／日誌。

官方[備份文件](https://supabase.com/docs/guides/platform/backups)說明資料庫備份不包含Storage物件原檔；App的ZIP、v40封存快照、push cron及平台每日備份是不同機制。cron沒有backup job也不能證明平台沒有備份，必須讀平台實際紀錄。

## 整合BUG追蹤

Claude舊0ee撤銷確認的來源漂移已用本機假資料重現；最新版改為僅家人記錄開確認，家人路徑仍需專用重測。新版文件signed URL／上傳的帳號、毛孩與視窗晚到防護，已交回Claude依原維護範圍修正，詳見[獨立QA審查](CODEX_CLAUDE_QA_20261109.md)。GPT依已釋放的範圍在工作板領取來源競態修正；失敗與未驗項目保留，不把已結束的測試誤記通過。

## 有效假PDF

[單頁合成驗收PDF](../tests/fixtures/pawdays-synthetic-acceptance.pdf)：754 bytes、PDF1.4、A4一頁，pdfinfo與pdftotext已確認可讀、無JavaScript、未加密。它不是正式雲端上傳的證據；待有測試session才以同檔實際上傳並讀回。

## 正式網站麥克風標頭讀取

本輪唯讀HEAD請求正式網址`https://cosmic-fairy-b02808.netlify.app/`回HTTP401，沒有取得受保護App的Permissions-Policy，所以未驗證正式站麥克風設定。develop的netlify.toml仍明確為`camera=(), microphone=(self), geolocation=()`；沒有改main或部署。錄音測試使用隔離localhost，實際HTTPS／iPhone權限另驗。
