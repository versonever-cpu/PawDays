## 2026-10-31 最新：Claude 用量暫停，Codex 已接手自訂追蹤

受測程式 `040af812b79655915dc1d42c5b328bef76a5275d`；[Actions 41185585985](https://github.com/versonever-cpu/PawDays/actions/runs/41185585985) completed/success，Chromium 與 WebKit 兩工作全綠，兩份日誌均確認新契約、操作、備份與 100 筆並行案例實際通過。

本機完整 Chromium 103/103、WebKit 62/62；純契約 97 個驗證點；兩分頁 50 組共 100 筆逐次核對與重新載入。最後的正負號與單一固定儲存列另經兩引擎通過。

本輪由 Codex 獨立接手原分配的 C1–C10，連同共用前端與 ZIP v9 已實作。先讀 [自訂追蹤契約／限制／驗證](CUSTOM_TRACKERS_20261031.md) 及 [最新復工交接](CLAUDE_HANDOFF_20261031.md)。不要依舊分工重做自訂模組或覆蓋 app.js。

追蹤資料正式來源是 IndexedDB，不能改回 Web Lock 加 localStorage；該做法已被 Safari 並行測試證明會漏資料。固定回條、刪除防護與資料代次由交易保存；備份不攜帶待確認操作或執行同意。

完整清單 174 項：100 部分實作／69 待開發驗收／5 待規格／0 已驗收。保留全功能完成後才首發的要求。僅 develop、PR #6 草稿，main／正式庫／真實資料／付費不動。真實 iPhone 與正式 API 仍需各自驗收。

## 2026-10-31 最新：本機偏好備份已交付；Claude 自訂追蹤分工

本輪受測程式：`fbc2ce6ddf7952b6634ef94658cf88b6b5bd77d6`；[GitHub Actions 41150502930](https://github.com/versonever-cpu/PawDays/actions/runs/41150502930) completed/success，Chromium 與 WebKit 兩工作成功；兩份工作日誌已確認本輪格式與實際恢復測試均 PASS。

PR #6 保持草稿，僅 develop；main 固定在 `bc9a1deb6a887c5035c5e396243a0d47fd0c1ef1`。開始與提交前仍須讀即時 develop，這份 SHA 不代表未來一直沒有別人的更新。

本輪完整本機 Chromium 98/98、WebKit 59/59 通過。最終紀錄數顯示修正另經兩引擎真實恢復測試及 Chromium 98/98 複驗。合成資料、真正下載／檔案選擇器、真實 IndexedDB 照片／PDF，沒有使用正式資料。

先讀 [最新 Claude 工作單](CLAUDE_HANDOFF_20261031.md) 與 [ZIP v8 驗證](BACKUP_PREFERENCES_V8_20261031.md)。本輪先給持有人 174 項剩餘清單與 Claude 十項分工，再完成 Codex 十項偏好備份。Claude 只改獨立新模組／測試／文件與 UI patch；共用前端由 Codex 整合，不要覆寫其他協作者新提交。

清單校正為 98 部分實作／71 待開發驗收／5 待規格／0 已驗收，174 ID 不變。舊分工的 92／76／6 為開始時快照。此次沒有正式 SQL、Auth、真實資料、main 或付費變更；勿依下方歷史段落重做已交付內容或重新要求已給的例行開發授權。

## 2026-10-30 最新：完整手機影片與全站數字輸入

受測程式 `7b6b7a65bb7535c1185ef63fb46ec3184d50da93`，承接 `14ddbeeb39c02a24ce90c520df8a863b6c1f2bf8`，保留 Claude PD-17／ZIP v7。所有數字輸入均可點欄位使用原生鍵盤；另修儲存列、固定標題、分享長文、等待及草稿警告。完整本機 96 項、WebKit 57 支通過；最終微調已雙引擎另驗，GitHub [Actions 40952711473](https://github.com/versonever-cpu/PawDays/actions/runs/40952711473) completed/success，兩工作全綠，兩份日誌已確認新增案例 PASS。對應預覽部署狀態 success。

先讀 [本輪驗證](VIDEO_NUMERIC_INPUT_REVIEW_20261030.md) 及 [最新 Claude 交接](CLAUDE_VIDEO_WORK_ORDER_20261030.md)，再查 develop 即時 HEAD 與 Actions。僅 develop、PR #6 草稿，不改 main／正式庫／真實資料。真機驗收一次一個步驟，不能以自動化測試代替。

## 2026-10-29 最新：V2.6.2 九項功能

最新持有人要求已執行：未完成往前、完成收合與綠色再次還原，首頁／健康頁一致；照護一天兩次／三天四次，用藥可明確跨天排程。完成三組九項新功能及每組驗證，63組本機回歸通過。具體九項、授權資料庫補丁、原資料／43政策不變、測試與最終CI SHA見 [V2.6.2紀錄](MOBILE_FREQUENCY_NINE_FEATURES.md)。不要依下方歷史段落重新要求已給過的後續必要授權，也不要恢復不可重按的完成鍵。

最終程式 `4e95cf2338aba298b19f1e91898bb61351a86a0c` 的 [Actions 40856678326](https://github.com/versonever-cpu/PawDays/actions/runs/40856678326) Chromium／WebKit成功，含三組新測試；同SHA Netlify預覽成功。29路徑讀回一致，瀏覽器資產只十檔；後續只更新驗證文件。

後續只在develop、維持PR #6草稿，main及付費設定不動。174項清單尚未全部完成；目前功能仍需iPhone／正式session驗收。真機操作一次一個步驟，不清除既有裝置資料。

## 2026-10-28 最新授權與執行結果

持有人已明確授權 V2.6.1 及所有後續必要授權項目，繼續開發，不應再重複要求同意同一範圍。仍不改 main、不刪真實資料、不買付費服務。正式補丁與外鍵順序索引已套用；17 欄位、4 條 RLS 及權限成功讀回，既有 27 筆資料、欄位及既有政策摘要不變。重新讀取雲端即會由前端探測開通觀察；真實 session 寫入與 iPhone 待驗收。舊交接的「下一步需資料庫授權」已由本節取代，請按完整清單繼續開發，必要真機操作一次一個步驟。

## 2026-10-28 最新持有人指示與開發進度

完整推出才上架；完整規格為 COMPLETE_LAUNCH_CHECKLIST.md／JSON（174 個固定 ID）。目前 V2.6.1 開發候選接續遠端 `c4c3d41`，新增六類日常觀察、歷史編輯／撤回／補登、七天看診摘要、月曆及 ZIP v2。最終候選本機完整 44/44 檢查成功，19 項需求補上部分實作與證據，未有任務標成已驗收完成。程式提交 `3990789695d70cdda91fa162cb32c7a3335511fb` 的 GitHub Actions `40666406935` 已 success，Chromium／WebKit 工作均成功，包含三組新觀察流程；Netlify 同 SHA 預覽 success，18 檔案比對一致、沒有額外刪檔，PR #6 已回草稿。Work 雲端瀏覽器仍被 Netlify 私人站登入保護擋住，未修改保護或登入。其後本次驗證文件提交不改 App 資產；前輪 b712879 只屬歷史。

正式觀察資料表尚未開通。已準備審核 SQL blob `7ec7a29446799492a03e032b489147b5c226c4bd`，範圍、隔離測試、讀回程序與保留資料回退見 V261_OBSERVATIONS.md。下一個必要關卡是持有人對這份精確補丁的額外授權，V2.5 單次授權不可延伸。沒有修改正式 schema／Auth／Storage／真實資料或 main。登入後未開通時如實說明，不能將訪客或 mock 成功稱作真實雲端驗收。

# PawDays｜目前開發交接

更新：2026-10-28（Asia/Taipei）。先讀本檔、AGENTS.md、docs/STATUS.md，再核對 develop 真實 HEAD、PR #6 最新 CI 與 Netlify 對應提交；歷史快照不能當即時證據。

## 專案與授權

- 私人 GitHub `versonever-cpu/PawDays`，僅在 `develop` 開發；[PR #6](https://github.com/versonever-cpu/PawDays/pull/6) 維持草稿，不能自行合併或修改 `main`。
- 使用者要求繁體中文、手機操作優先、持續完成可自主執行的修正及隔離測試；需要正式帳號授權、機密、費用、正式資料庫或真實 iPhone 時，完成其他工作後一次給一個明確步驟。
- Supabase ref `hxcupkvuadxtdhmfrhbh`。現有連接器可做唯讀查核。使用者已單次明確授權並套用 V2.5 補丁（migration `20261028022055_pawdays_v25_features`）；這不授權其他正式改動，也不能延用先前 Storage RLS 授權。[議題 #4](https://github.com/versonever-cpu/PawDays/issues/4) 是授權界線，勾選不是未來任意 DDL 授權。
- 正式 Netlify `cosmic-fairy-b02808.netlify.app` 保持 main；開發預覽 `https://deploy-preview-6--cosmic-fairy-b02808.netlify.app/`。曾有免費 credits 用盡的紀錄，勿自行升級或建立付費服務。2026-10-28 Work 雲端瀏覽器實際顯示 Netlify 私人站登入保護；尚未通過該瀏覽器的部署端功能驗收。

## 歷史基準：V2.5.2 手機操作修正

使用者已確認 V2.5.1 iPhone 雲端帳號仍保持登入，並回饋大頭照置中自動裁切會切掉頭、需要現拍和手動調整；用藥應在儲存時選擇加入行事曆；首頁摘要優先。

V2.5.2 已實作：現拍／照片選取、原比例預覽、拖曳／雙指／滑桿手動裁切、確認後保存、原比例來源保留供重裁；用藥新增／編輯的「儲存並加入行事曆提醒」直接嘗試開啟 `.ics` 預覽，以及「僅儲存用藥」；首頁摘要優先，快速記錄依健康、活動、基金、日記排序。舊版被裁掉的內容需重新選原照。相機實際開啟、iOS 行事曆原生預覽／通知都仍需實機；一次只給使用者一個明確操作步驟。

本機完整 37 組檢查通過，另補充失敗重試測試；GitHub Chromium／WebKit 以 PR #6 本次最新程式提交為準。照片原比例版及裁切版均列入既有完整 ZIP，取消裁切不保存新照片。新增程式不需要修改已授權的正式 V2.5 schema。

## 已接續的程式

Claude V2.5 基底為 `faba6b1d72ef53e11ed5b5f576b0408c75c78613`：大頭照、健康基本資料／照護備註、用藥排程、裝置端行事曆、回診、活動、看診包和交接卡。

本輪 V2.5.1 增加與修正：

- 每個用藥時段獨立打卡及完成計數；舊版每日打卡保留，未對應時段時不冒充多次用藥完成。
- 行事曆內容透過 MessageChannel 交給 SW，只在網址放五分鐘有效的隨機 UUID；關閉／換帳號時撤銷，不再把藥名／診所內容編碼進網址。提醒仍由使用者自行匯入行事曆並確認；修改／停藥不會自動更新舊行程。
- 貓狗品種建議及自填、ZIP 保留品種與逐次打卡；拒絕錯誤欄位和重複時段。大頭照處理及行事曆準備中換帳號時拒絕舊操作。
- 雲端是否升級：完整探測五張表的新欄位，部分升級時不開通寫入。正式資料庫的 22 個 V2.5 欄位已於 2026-10-28 授權套用並驗證，既有 24 筆紀錄和 35 條政策保留；重新讀取雲端後會開通表單。[精確補丁與執行紀錄](V25_DATABASE_UPGRADE.md)。
- `config.js` Google 登入已 true；手動 Google 綁定 false；Email OTP false。不要重做已啟用的 Google 登入，或把不同 user.id 依 Email 自行合併。先前交接記錄有 iPhone Google 登入、刷新、日記／相簿、雙帳號切換成功；本輪沒有重新使用真實帳號驗證，不能宣稱新功能雲端已完成。

## 測試與目前下一步

- 本機完整 `bash tests/run_all_local.sh`：35 組檢查成功，包含 PGlite 的 28 項資料庫驗證。照片採真實 IndexedDB，行事曆使用實際 Service Worker；全部為隔離假資料，無正式登入憑證。
- GitHub Actions 的 Chromium 和 Safari-engine WebKit 必須對應最新程式提交。此輪只標記一次 release candidate 執行完整驗證，之後回草稿，不合併 main。即時結果見 PR #6 checks。
- 發佈仍只含 netlify.toml 十個公開 App 資產；SQL、套件、測試和交接文件不可部署到公開網站。前端不得放 service_role、secret 或任何登入 token。
- V2.5 SQL 補丁已依本對話明確授權完成。下一項需真實 iPhone：先重新整理開發預覽、保持原雲端帳號與紀錄，再驗收新版用藥／回診／頭像及行事曆。一次只請使用者操作一個步驟，不能清除資料。
- 正式 SQL 角色唯讀測試與匿名 Data API 拒絕測試已通過；仍需雲端新版實際寫入／重登入讀回、兩真實帳號隔離及 iPhone 行事曆匯入／提醒驗收。不能用 mock、SQL 結構或 WebKit 當成真實 iPhone 成功。已存在的 Brave／Safari／主畫面資料各自保存，不能清除以方便測試。

## 仍未完成的發行範圍

雲端安全還原、帳號刪除和 Storage 清理、可靠離線佇列、正式備援／隱私政策、穩定 Email 供應商、原生 iOS／TestFlight／StoreKit／收費，都不能說已完成。免費測試版最多兩隻毛孩；基金只是手動帳本，不保管資金。

Claude 曾部署不再使用的 `pawdays-ics` Edge Function，原交接自述未先取得授權；本輪不得逕自刪除或重新部署，先唯讀核對再交持有人處理。本機 ZIP 仍未加密，只能還原至完全空白訪客環境，絕不可覆蓋真實雲端資料。
