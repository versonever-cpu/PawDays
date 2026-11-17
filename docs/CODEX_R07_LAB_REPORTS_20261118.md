# PD30 R07｜主人手動抄錄檢驗報告

接續同一批 PD30-20261117；本輪新增 R07-F01～F15，不重算原100項、CC1～6、Claude已交的保險／用品／訓練／路線。這是本機訪客功能，入口在「健康 → 看診與整理 → 檢驗報告（手動抄錄）」。雲端保存未開放，沒有醫療解讀、診斷、數值轉換或自動辨識。

## 查重及來源

開工先讀 AGENTS、OWNER_PREFERENCES、共用工作板、最新CC2～6與Fable／Opus工作單；現有自訂追蹤可記數字、文件庫可存PDF，但沒有完整的檢驗報告／多項結果／原始比較符號／報告修訂資料結構。新功能沿用既有PDF庫，不另做上傳庫、不增加首頁工具箱。Claude已在工作板明示避開R07；最新合併基準0dff47b含ROUND25～28，並保留其所有來源和接線。

| 功能ID | 使用者能力及可見結果 | 輸入／拒絕條件與實測 |
|---|---|---|
| R07-F01 | 一份報告記錄多項結果，保留檢驗室和當地日期時間 | 一列開始、逐列新增；必填名稱／檢驗室／有效時間，原始時區保留 |
| R07-F02 | 連結同隻毛孩既有PDF並手動對照原檔 | 明確勾選已對照；不提供別隻PDF，缺失原檔明示且抄錄保留 |
| R07-F03 | 保留紙上數字與＜／≤／＝／≥／＞ | 零、負零、尾端小數及前置零精確保存；拒絕指數、逗號等非一般十進位 |
| R07-F04 | 記錄非數字的原文檢驗結果 | 使用者中文與特殊符號保持原樣；空白文字結果拒絕 |
| R07-F05 | 分別記「未測／未提供／無法取樣」 | 和數值0有不同資料狀態，不能帶隱藏舊值 |
| R07-F06 | 保存報告印出的單位與參考文字 | 自填原文、不推測、不換算、不標示正常異常 |
| R07-F07 | 建立、改名及停用自己的參數目錄 | 同一參數ID保留歷史版本；改名不重寫舊報告名稱 |
| R07-F08 | 用報告結構建立下一次的空白範本 | 不帶舊結果／日期／檢驗室／PDF／單位／參考文字；取目前閱覽修訂 |
| R07-F09 | 修正報告並保留不可改寫的舊修訂 | 有效／錯誤輸入、舊版本讀取、配額失敗回復及固定重試ID |
| R07-F10 | 明確建立取代舊報告的新報告 | 確認後空白開始，原件仍可讀；拒絕循環／分岔取代關係 |
| R07-F11 | 選兩份報告並排看同一參數 | 分開呈現不同單位／缺單位／有限定符號，不暗示等值或做差值 |
| R07-F12 | 按參數及日期看原始歷史並回到報告 | 日期範圍、三份報告跳轉，未測狀態與原值保留 |
| R07-F13 | 只分享自己勾選的結果和隱私區段 | 預設不帶附註及PDF資訊；改選即撤銷舊檔案連結 |
| R07-F14 | 真正下載保留原值的CSV／JSON | 實際下載並解析內容；文字公式防護；數字原值與符號分欄保存（兩格式只計一項） |
| R07-F15 | 依日期、檢驗室、參數、PDF來源及名稱找報告 | 組合篩選／重設／反向日期拒絕；不是另一個全域搜尋 |

資料存在每隻毛孩 profile_details.lab_reports v1，其他profile欄位原樣保留；沒有額外localStorage商業資料副本。保存走既有write，單次提交整份profile，失敗還原並保留草稿。導頁、帳號、毛孩、PDF來源或原資料改變時拒絕過期操作。

## 實作與測試來源

- features/lab-reports.js：純契約；lab-reports-ui.js：雙語介面；lab-reports-backup.js：既有ZIP還原前的嚴格檢查。
- scripts/sync_lab_reports.cjs：精確嵌入app.js的LAB_REPORTS區塊，位置在CLAUDE ROUND17之前；不改其他生成區塊或十檔公開資產名單。
- tests/fixtures/lab_reports_contract_cases.cjs、lab_reports_safety_cases.cjs：純契約152斷言與獨立非同步來源VM30斷言。
- tests/fixtures/lab_reports_cases.py：實際欄位／按鈕／PDF／下載／20主題／窄版。
- tests/fixtures/lab_reports_backup_cases.py：完整ZIP下載、空白訪客檔案選擇器還原、原PDF位元組與正式module頁面操作。
- 已接入原本 tests/test_custom_trackers_contract.cjs 及 tests/test_observation_photos.py，沒有增加CI工作或啟動雲端執行。

受測app SHA256：fea54523283eb92976743f47b59d3e56295f38230beefa5ac2e16558d9f56e9f。
純來源SHA：b26b09814e598e22ab578d8acd588eff676974fde992b75b3b05424bfd8d6311。
介面來源SHA：1708668cdc7edee2c4e25c1bb7761ac5a8f1a2819c70d5cca44671764b7b2891。

## 已執行的驗證

新UI的Chromium280事件／92次click、WebKit274事件／92次click通過；152純契約、30非同步VM以及25支既有非資料庫檢查通過。20主題文字、44px、320／390／430px與200%文字檢查通過。兩引擎各兩隻毛孩、五頁、深淺色共有40張分頁截圖，加2張編輯畫面；已看過實際WebKit編輯畫面及五頁深淺色聯絡表。逐控制項紀錄與來源SHA在 /workspace/work/r07-evidence。

真正完整ZIP已在Chromium／WebKit下載，從空白訪客經檔案選擇器還原並重新載入；比較報告原值、原文、PDF位元組及另一隻毛孩無報告。預檢拒絕null、錯誤profile歸屬、另一隻PDF、把數字字串換成數字；舊版無區塊接受，真正刪除PDF保留歷史快照。預檢未寫資料。

正式module載入另以DOM入口新增假毛孩和報告、保存、重新載入；meta不在window上，沒有靠暴露全域變數讓測試假通過。完整健康入口在兩引擎都exit0，含既有觀察照片／CC2照片與新報告／ZIP／module操作。正式module頁面實際新增兩隻毛孩，從首頁管理按切換，逐隻走五頁，報告一隻有一隻沒有，來源與另一隻profile保持一致。

重跑環境：PYTHONPATH=/workspace/work/playwright164:/workspace/work/two-cycle-development-20261109/tests，PLAYWRIGHT_BROWSERS_PATH=/workspace/work/pw-browsers，PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1，PAWDAYS_BROWSER=chromium或webkit。執行 node tests/test_custom_trackers_contract.cjs 及 python tests/test_observation_photos.py；以PAWDAYS_EVIDENCE_DIR保存操作和截圖。

## 發現並修正

1. 沒有單位的兩個結果不能被當成同單位精確值：現在明確回報missing_units。
2. 範本失敗重試會換ID：每次保存意圖固定template ID和操作ID，成功後才清除。
3. 從舊修訂建立範本卻取最新版：現在明確傳入閱覽版本。
4. 已保存的自填參數重新編輯時誤當新參數：現在先查目錄，保留原名稱／版本選項；以真UI改名後編輯重現並驗證。

測試本身亦修正：重新渲染的篩選區要按summary再操作，不能點隱藏欄位；WebKit的同來源blob PDF要經本機route放行；沒有preferences的ZIP原本直接還原，不能一律要求偏好預覽。失敗嘗試保留於本機日誌，不當成產品缺陷或通過數。

## 競品及回饋（2026-11-18查閱）

| 公開來源 | 可確認的資訊 | 本輪選擇／限制 |
|---|---|---|
| [PetDesk官方檢驗結果說明](https://petdesk.zendesk.com/hc/en-us/articles/360052839533-Viewing-Lab-Results) | 可查看院所提供的檢驗名稱、值及可用範圍 | 結構化檢驗結果已有競品；PawDays先支援主人逐項抄錄和對照原檔，不假稱已有院所同步 |
| [PetDesk官方缺少紀錄說明](https://petdesk.zendesk.com/hc/en-us/articles/360052924194-What-If-I-Don-t-See-My-Pet-s-Reminder-Records) | 紀錄可見性與院所資料及電子郵件關聯有關 | 區分原檔缺失和手動抄錄，不把等待／未提供填成0 |
| [VetVault官方FAQ](https://www.vetvault.app/faq) | 公開描述照片／PDF檢驗讀取與歷史比較 | 比較結果並非獨家；本輪僅原文並排，排除醫療判讀與自動辨識 |
| [PetDesk App Store公開評論](https://apps.apple.com/us/app/petdesk/id631377773?platform=iphone&see-all=reviews) | 部分個別評論抱怨檢驗仍顯示等待、希望紀錄更容易取得 | 視為個人回饋，不代表整體用戶；保留可匯出原值與明確的缺失狀態 |

本次搜尋沒有取得可核實的Reddit對應討論，因此沒有宣稱已分析各大社群共識。「精確符號／未測三狀態／範本不帶舊值／分享選項」列為交Claude互審候選，公開資料未逐項證實他家是否提供，不能宣稱競品都沒有。持有者實際模型由Claude工作階段回報。

## 尚未驗證

真iPhone Safari PDF檢視、麥克風硬體、Google OAuth、兩真帳號RLS、背景推播及平台每日備份／還原都沒有新增實證。新檢驗功能僅本機訪客，雲端寫入明確未開放。全站最新版本不是所有156／92項已全綠；既有基金／預估／對比未閉環事項仍照共用工作板處理，不因本輪定向通過而勾掉。30輪和完成後追加15項仍未全數完成。

最後版入口已改成同組cl-tile方格，圖示在上、短標題與說明在下，保留既有格線與九格排版，不在工具框下另加獨立長按鈕。

## 最後驗證與提交

程式提交 b77a74d5a6512ffd852dd2ea8428e4c8ffd89ec6（先前WIP由2d1f8ec保存，沒有遺失未推程式）。最終app fea54523，完整健康入口兩引擎exit0；既有locale／native數字／主題入口兩引擎exit0。Claude ROUND28在同一最後app的WebKit66項通過，P1～P4已填回原文件。操作統計、來源SHA、命令與待真機項見[機器證據](evidence/R07_20261118.json)。

已推develop999a89c，GitHub回讀app blob b5c746e4925d2538f3078e3cca9952d55c8a3620與受測本機Git物件一致。收尾工作板968807c已解本端鎖，再依當下時間重排同一任務；平台獨立peek確認下一次台灣2026-11-18 11:44:46，單次、已啟用、沒有RRULE。沒有啟動Actions、部署或改正式資料。
