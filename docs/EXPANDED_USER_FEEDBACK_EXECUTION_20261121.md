# PawDays｜擴大競品社群研究與修正改良執行清單（2026-11-21）

**狀態：研究與待開發規格，非已實作。** 接續 docs/MARKET_FEEDBACK_AND_ENTITLEMENTS_20261121.md、docs/CLAUDE_COMPETITOR_COMMUNITY_20261109.md 與 docs/OWNER_BUG_REPORT_20261121.md；每輪先查重完整清單、AGENTS.md、OWNER_PREFERENCES.md、AGENT_WORKBOARD.md、Git HEAD/dirty tree/鎖；同功能只補缺口，不重算為新能力。禁止修改 main、正式 SQL/Auth、真資料、付費設定、合併 PR6 或啟動雲端工作。

## 站長最新強制執行順序（2026-11-21；優先於本文件 P0/P1/P2 排序）

**階段 1｜全站重新操作驗收（先做，不能跳過）：** 先核對工作板／Git HEAD／未提交變更與鎖，使用全新假毛孩及假紀錄，逐一實際操作**所有既有功能、按鈕、欄位**，包含正常／空白／錯誤／邊界輸入、新增／編輯／刪除／取消／完成／撤銷／儲存／重載、五頁切換、原幣別、繁中英文與使用者原文、Chromium/WebKit、20 主題、320/390/430px 深淺色。建立逐項測試矩陣與 Bug 清單；不以程式掃描取代操作。

**階段 2｜既有功能全面修正改良（全部完成才可進下一階段）：** 先修階段 1 發現的所有 Bug 與使用體驗缺陷，再將本文件 PF 候選及過往競品研究中**對應現有功能**的缺口查重後逐項改良（包括生理週期、提醒、餵食份量、照片、幣別、基金、待辦、願望清單／理賠分享等）。每修一項重測，最後全站完整回歸。不得以 P0/P1/P2 之名提早開發新功能；若無法驗證，列為阻礙，不能宣稱既有功能改良全數完成。

**階段 3｜新增功能開發（最後才開始）：** 僅在階段 1、2 所有適用項目完成並有實測證據後，依原 30 輪／追加 15 項佇列及工作鎖開發真正新能力。每項仍須假資料操作與雙瀏覽器回歸，已存在或已驗收能力不得重複計數。

**優先級解讀：** 下表 P0/P1/P2 只用於**同一階段內**安排順序，絕不跨越上述階段門檻。記錄來源 SHA、命令、通過／失敗／未驗證、阻礙；不動 main、PR6、正式 SQL/Auth/真實資料及付費設定。

## 來源與證據等級
- [U1] Google Play 實際使用者評論（高：直接評論；單人意見不能外推）：https://play.google.com/store/apps/details?id=com.invictus.pettracker ，MAFUYO 2026-03-16（疫苗不可編輯/刪除、幣別限制、提醒無通知）、El K 2025-12-26（照片/文件失效）、Will 2026-03-23（付費牆、背景干擾）。
- [U2] App Store 實際使用者評論（高：直接評論）：https://apps.apple.com/us/app/pet-care-medication-tracker/id6760020801 ，2026-07-31 評論要求體重紀錄及提醒；2026-09-23 稱讚 Widget 記藥與排泄；2026-10-07 稱讚家庭共享與複雜藥物排程。
- [U3] Reddit 使用者（中：個人需求、非代表性樣本）：https://www.reddit.com/r/VetTech/comments/1cdb9p7/ ，2024-04-26 獸醫技術學生提及多物種、餵食/用藥/洗澡/就醫排程、嘔吐/腹瀉/食慾紀錄、體重提醒及療程結束日期；亦提及某 App 偶爾緩慢。
- [D1] Reddit 開發者轉述，非獨立使用者原話（低）：https://www.reddit.com/r/SideProject/comments/1wivu2g/vetkeeper_rdogs_told_me_pet_records_are_two/ ，2026-09-17，病歷分散與寄宿疫苗一頁摘要。
- [D2] Reddit 開發者徵詢意見，非已驗證需求（低）：https://www.reddit.com/r/PetAdvice/comments/1qmd6ml/looking_for_feedback_from_pet_owners_on_a_free/ ，2026-01-25，減少記錄心智負擔。
- [P1] App Store 競品版本功能，**非使用者抱怨**：https://apps.apple.com/us/app/petmed-medication-tracker/id6761286407 ，用藥者身分、就診問題清單、疫苗附件、照護交接、提醒通知、登入後同步修復。
- [P2] App Store 競品版本功能，**非使用者抱怨**：https://apps.apple.com/tw/app/pet-health-vaccine-tracker/id6737129774 ，2026-10-10 更新：劑量時間窗、延後15分鐘、錯過標記、老年照護、年度回顧。
- [P3] Google Play 競品功能，**非使用者抱怨**：https://play.google.com/store/apps/details?id=com.aleet.pawroutine ，一次性/週期性不同圖示、日曆顯示待辦數、減少捲動。
- [P4] Google Play 競品功能，**非使用者抱怨**：https://play.google.com/store/apps/details?id=com.zeppelinapps.pawtrack ，文件與保險、護照/緊急卡、離線、搜尋篩選、備份。
- [P5] App Store 競品版本功能，**非使用者抱怨**：https://apps.apple.com/by/app/pet-care-tracker-dog-cat/id6760197595 ，餐次對應用藥、晚餵補登、保險續約提醒、過去藥物再次處方、照護週期依實際完成日計算。
- [P6] Google Play 競品功能，**非使用者抱怨**：https://play.google.com/store/apps/details?id=com.petdaytracker.app ，沒有當日活動時提醒；https://play.google.com/store/apps/details?id=com.petkeep.app ，就醫摘要複製/分享/PDF。

## 執行清單：ID、來源、優先序、驗收

| ID | 優先 | 需求與改良（先查重） | 證據 | 免費/付費 | 假資料驗收 |
|---|---|---|---|---|---|
| PF-01 | P0 | 修生理週期紀錄無反應；成功、失敗均有回饋 | 站長實機回報 | 免費 | 兩假毛孩新增/編輯/儲存/重載/切換/錯誤輸入 |
| PF-02 | P0 | 疫苗及所有紀錄編輯/安全刪除/日期時間修改 | U1 | 免費 | 新增→改值→重載→二次刪除確認 |
| PF-03 | P0 | 提醒實際通知與權限/失敗狀態；不同週期、療程截止、重複次數 | U1,U3 | 免費 | 每日/每週/間隔/跨月/過期/拒絕權限/兩毛孩 |
| PF-04 | P0 | 照片與文件長期可讀、無效引用清楚提示 | U1 | 免費 | 上傳→重開→重載→切換→備份還原（未驗要明記） |
| PF-05 | P0 | 餵食份量、單位、餐次可修改；自填食物、複製上次、簡化流程 | U3,P5,既有研究 | 免費 | g/ml/小數/空白/負數/錯誤單位/舊紀錄 |
| PF-06 | P0 | 幣別原幣歸屬與可修改設定，不能悄悄換算 | U1 | 免費 | TWD/USD/小數/兩毛孩切換/原幣匯出 |
| PF-07 | P0 | 版本升級舊紀錄可見、免費備份匯出、權益不鎖舊資料 | 既有研究 | 免費 | 舊快照→升級→查看/匯出/還原 |
| PF-08 | P1 | 首頁今日待辦按毛孩、狀態、一次性/週期性辨識，避免過多捲動 | P3,D2 | 免費 | 今日/逾期/完成/撤銷/切換毛孩 |
| PF-09 | P1 | 用藥已給/漏給/延後，保留時間戳；不自動補給或給藥建議 | U2,P2 | 免費基本 | 定時/延後/漏給/重複按/取消 |
| PF-10 | P1 | 看診前問題清單與單頁就醫摘要，含症狀、體重、用藥、疫苗 | D1,P1,P6 | 免費基本，進階版型付費 | 選擇欄位→複製/分享/PDF→隱私遮蔽 |
| PF-11 | P1 | 疫苗證明、保單、收據文件集中分類與搜尋 | D1,P4 | 免費基本 | 同名/跨年/跨毛孩/失效附件 |
| PF-12 | P1 | 用藥與餵食紀錄連結、餐前/餐後時間標註；不自動更改劑量 | P5 | 免費 | 餐次延遲/補登/取消/重載 |
| PF-13 | P1 | 體重、呼吸等客觀觀察紀錄及自訂量測提醒 | U2,U3 | 免費基本 | 單位/日期/範圍/圖表/異常值不診斷 |
| PF-14 | P1 | 願望清單、保險理賠新增後複製/系統分享 | 站長實機回報 | 免費 | 兩毛孩/幣別/分享取消/未支援時降級複製 |
| PF-15 | P1 | 長期紀錄搜尋、篩選、歷史可發現性，入口歸五頁 | D1,P4 | 免費基本 | 關鍵字/日期/無結果/不同毛孩 |
| PF-16 | P2 | 年度回顧、照片故事、可分享精美回憶冊 | P2 | 免費基本，精美版型終身 | 有/無照片、長文、繁英、PDF |
| PF-17 | P2 | 進階健康/財務跨年度與跨毛孩圖表 | 已採納商業規劃 | 終身 | 缺資料、跨幣別、日期邊界、兩毛孩 |
| PF-18 | P2 | 進階家庭照護完成者與防重複給藥 | U2,P1 | 終身候選；安全驗收後 | 假帳號角色/衝突/權限拒絕；真帳號未驗 |
| PF-19 | P2 | 提醒桌面 Widget、App 圖示待辦數等原生功能可行性 | U2,P2 | 待商業審核 | iOS 原生構建與真機驗收，現階段不得稱完成 |
| PF-20 | P2 | 保單到期與續保提醒、理賠年度整理 | P5 | 基本免費，進階統計終身 | 到期/跨月/理賠金額/多幣別 |

## 2026-11-22｜已上架競品對照與雙平台首發驗收

狀態：待查重、排入執行清單；本次僅更新規格。首發目標為台灣 App Store、Google Play 正式發布，兩端先封閉測試與實機驗收。沿用上方三階段門檻：階段 1 先拿下列情境操作既有功能；階段 2 修正已存在的流程；完整缺少的能力進階段 3，沿用原佇列與鎖，不重算舊功能。沿用既有資料匯出承諾與權益方案。

| 對應 | 值得學習及公開證據 | PAWDAYS 交付與驗收 |
|---|---|---|
| PF-18、PF-09｜共同照護 | [寵寵欲動](https://apps.apple.com/tw/app/id6833570274) 提供照護完成者、防重複提示與臨時權限；[DogLog](https://play.google.com/store/apps/details?id=com.mobikode.dog) 提供多人記錄與活動通知。 | 為同一寵物同一排程實例記錄完成者與時間；測真 iPhone＋Android 同時送出時只有一筆有效完成、重送不重複、過期保母不能存取。兩端離線時明示狀態未確認；重連後檢查衝突、資料歸屬及錯誤回復。軟體僅記錄使用者行為，不能判定實際給藥或提供劑量建議。 |
| PF-04、PF-10、PF-11｜就醫資料 | [PetPal](https://apps.apple.com/tw/app/id6835049340) 有健康與疫苗報告；[PetDocs](https://apps.apple.com/tw/app/id6757140711) 標榜離線優先及就診摘要；[PetnotePlus](https://play.google.com/store/apps/details?id=com.lancerdog.petnote_plus) 曾有評論反映上傳附件後無法在診間直接預覽。 | 從寵物檔案直達就醫摘要，查看近期症狀、用藥、體重和檢驗附件；已明確下載的檔案須能離線預覽，尚未下載或失效時有清楚提示。測試日期範圍、欄位選擇、PDF、取消分享及跨寵物／帳號隔離。私人附件不得進公開 app-shell 快取。 |
| PF-03、PF-07、PF-09｜提醒和資料可取回 | [11pets](https://apps.apple.com/us/app/11pets-pet-care/id1232470530?platform=iphone&see-all=reviews) 有健康記錄但曾有評論反映指定用途的報告難產出；[PetDesk](https://apps.apple.com/us/app/petdesk/id631377773) 有預約、補藥與提醒，曾有評論反映舊提醒持續出現。 | 驗證完成、延後、取消後各裝置不再發出過期通知；驗證 App 升級、換機與訂閱到期後，舊資料仍可查看並免費匯出。雲端寫入離線佇列、雲端還原及真機通知均須各自取得實證，現階段不視為已具備。 |
| PF-08｜首次使用與回訪 | 以已上架競品的快速紀錄、今日照護和共享流程作對照。 | 首次建立毛孩到完成首筆照護以兩分鐘為驗收目標；封閉測試記錄首筆紀錄完成率、家庭邀請接受率與七日回訪。指標是驗證項，不能算作已交付的新功能。 |

以上以商店公開功能描述與個別評論為依據；評論屬測試線索，問題可能已在新版修正。本輪沒有安裝競品做實機測試，也不宣稱任何功能為獨家。

### 可開發區｜地圖（暫緩）

**地圖移出近期開發及雙平台首發承諾。** [PetView](https://play.google.com/store/apps/details?id=com.aetherasio.petview) 與 [Momo Fam](https://apps.apple.com/tw/app/id6799287971) 保留為日後參考。動物醫院／夜間急診、寵物友善場所、篩選與導航均列為候選。重啟前另估資料來源與授權、更新與人工查核工時、地圖服務成本、雙平台定位權限與實機測試；列明資料來源與最後核對日期的維護方式。近期不認領、不實作、不計入 15 項開發配額。

## 全站共同驗收
新建假毛孩與假紀錄；所有按鈕、欄位的有效/錯誤/空白輸入；新增、編輯、刪除、取消、完成/撤銷、重新整理、五頁切換、原幣別歸屬；Chromium+WebKit、20主題、320/390/430px、深淺色、繁中/英文且不翻譯使用者原文。每項記錄 SHA、命令、操作矩陣、通過/失敗/未驗。真 iPhone、Google OAuth、兩真帳號隔離、平台備份還原保留待實證。先修現有 Bug，功能 ID 與既有 30 輪清單逐項去重；不得把瀏覽器、測試或按鈕數充作新功能。

## 調研限制
本輪搜尋涵蓋 Reddit、App Store、Google Play；未取得足以直接引用的 Dcard/PTT 新原文，故不宣稱完成這兩站的全面查核。部分 Reddit 文章為開發者描述/徵詢，不是飼主直接回饋。所有功能候選不代表競品獨家或 PawDays 尚未具備，須程式對照後才能確認缺口。

## 2026-11-24｜競品公開畫面與 PawDays 版面設計

本輪核對專案四份既有競品文件能直接定位的 27 個 App Store／Google Play 刊登頁，逐組檢視 178 張公開畫面。DogLog 與 11pets 各列兩個平台。商店畫面包含廠商挑選的操作截圖與宣傳圖。登入後流程、實際點按步驟、離線、通知及付費分支仍需實機操作。PetnotePlus 的歷史 iPhone 操作證據另參考既有 [錄影逐點核對](REFERENCE_PRODUCT_REVIEW.md)。競品總覽中僅列名稱、未定位到本輪商店頁的產品（如 Muzzly、Pawza、PokiPaw、Remewdy 與部分餵食工具）留在後續查核範圍。

### 優先落地的頁面節奏

| 頁面 | 首屏應看得到 | 點按後的行為 |
|---|---|---|
| 首頁 | 毛孩名稱、日期、最近的三個待辦。次要資訊用小字和留白分段 | 直接完成這一筆。儲存中維持待確認語意，確認完成後更新狀態並提供撤銷 |
| 回憶 | 日期分段與飼主原照。日記內容保留自然閱讀寬度 | 縮圖進原照，返回保留原日期和捲動位置 |
| 健康 | 今日用藥、近期看診與原始文件各有清楚區別 | 預設帶入目前毛孩。附件列顯示日期、類型及可讀狀態，遺失或未下載時提供明確提示 |
| 活動 | 活動類型、計時和所屬毛孩 | 開始／暫停／恢復有明確文字。另保留補記入口，同一段活動不需要在多處重填 |
| 基金 | 目前毛孩與幣別、餘額、等寬的存入與支出 | 保留原幣別及正負號。交易列清楚可編輯，週／月分析在流水帳之後 |

用字級、留白和細分隔線表達資訊層級，每個區塊留一層容器。毛孩照片、真實紀錄與可辨識的情境文案提供個性。日常操作以暖中性色作底，強調色留給目前動作或真實狀態。少用整頁滿版彩色卡片、裝飾徽章、疊加陰影和通用插畫。各頁可用同一套字級與按鈕語意，依任務各自編排。

驗收用同一組兩隻假毛孩，於 320／390／430px 分別檢查淺深色與繁中／英文。逐一操作新增、返回、儲存、取消、錯誤更正及切換毛孩，確認按鈕觸控區至少 44px、重要文字與狀態不靠顏色辨識、沒有橫向溢出。先請 Claude 用首頁與基金頁提供前後對照。合併候選由站長依任務目的、資料範圍、步數及是否需要保留快捷決定。

### 本輪逐組畫面索引

- **Pet Care Tracker: Dog & Cat（Android）**（14 張）。毛孩、體重、照片、疫苗、飲食、開支與備份有不同構圖。避免把所有入口都做成等量彩色磚。 [公開商店頁](https://play.google.com/store/apps/details?id=com.invictus.pettracker&hl=en_US)
- **Pet Care & Medication Tracker**（6 張）。用藥、健康、家人、餵食與就診用日期與清單分層。照護列先顯示時間與狀態。 [公開商店頁](https://apps.apple.com/us/app/pet-care-medication-tracker/id6760020801)
- **PetMed**（6 張）。下一次用藥卡、毛孩檔案、照護分享、疫苗與藥品列表各有焦點。 [公開商店頁](https://apps.apple.com/us/app/petmed-medication-tracker/id6761286407)
- **Pet Health & Vaccine Tracker**（5 張）。疫苗摘要、掃描後欄位、每日待辦與提醒預覽。證明與輸入保留清楚脈絡。 [公開商店頁](https://apps.apple.com/tw/app/pet-health-vaccine-tracker/id6737129774)
- **PawRoutine**（5 張）。同日待辦、到期與接下來分段，另有月曆與歷史。用段落分出時間優先順序。 [公開商店頁](https://play.google.com/store/apps/details?id=com.aleet.pawroutine&hl=en_US)
- **PawTrack**（4 張）。待辦、例行照護、提醒與多寵畫面重複使用同一類狀態列。維持跨頁一致性。 [公開商店頁](https://play.google.com/store/apps/details?id=com.zeppelinapps.pawtrack&hl=en_US)
- **PawLife**（5 張）。深色個人畫面、餵食摘要和聊天分區。只參考摘要與明細的層級。 [公開商店頁](https://apps.apple.com/by/app/pet-care-tracker-dog-cat/id6760197595)
- **Pet Day Tracker**（6 張）。深淺首頁、用藥、文件、趨勢與月曆分開。深色沿用資訊層級。 [公開商店頁](https://play.google.com/store/apps/details?id=com.petdaytracker.app&hl=en_US)
- **PetKeep**（8 張）。顯示用藥、看診摘要、時間軸、快速入口和分類表單。表單依紀錄種類呈現。 [公開商店頁](https://play.google.com/store/apps/details?id=com.petkeep.app&hl=en_US)
- **寵寵欲動**（6 張）。今日照護列、重複動作提示、月曆與照護履歷同時可見。已做與待做用文字分辨。 [公開商店頁](https://apps.apple.com/tw/app/id6833570274)
- **DogLog（Android）**（7 張）。同一日的事件按時間列，常用動作在獨立的紀錄選擇頁。 [公開商店頁](https://play.google.com/store/apps/details?id=com.mobikode.dog&hl=en_US)
- **PetPal 寵物日記**（6 張）。用米白與暖色強調今日、健康趨勢、照護與費用。首頁只讓一個區塊主導。 [公開商店頁](https://apps.apple.com/tw/app/id6835049340)
- **PetDocs**（6 張）。以安靜留白排照護、就診、文件、體重與日常紀錄。圖表旁保留原始量測。 [公開商店頁](https://apps.apple.com/tw/app/id6757140711)
- **PetnotePlus**（8 張）。相片日記、日期、支出與月曆依內容改變編排。日期親近內容，照片保留尺寸。 [公開商店頁](https://play.google.com/store/apps/details?id=com.lancerdog.petnote_plus&hl=en_US)
- **11pets（iOS）**（6 張）。新增項目分類、毛孩切換、邀請與清單預覽。選擇視窗只做一件事。 [公開商店頁](https://apps.apple.com/us/app/11pets-pet-care/id1232470530)
- **PetDesk**（4 張）。預約、待辦與診所紀錄各有入口。醫療原始資料適合保留來源。 [公開商店頁](https://apps.apple.com/us/app/petdesk/id631377773)
- **PetView**（7 張）。地圖與社群屬獨立探索流程。地圖仍依既定順序暫緩。 [公開商店頁](https://play.google.com/store/apps/details?id=com.aetherasio.petview&hl=en_US)
- **Momo Fam**（6 張）。地圖搭配篩選與可拉起的結果列。保留日後研究，地圖暫緩。 [公開商店頁](https://apps.apple.com/tw/app/id6799287971)
- **AllTails Care**（14 張）。用藥、自訂提醒、症狀類別、照片、家庭角色和多寵。插畫集中在需要辨識的區域。 [公開商店頁](https://play.google.com/store/apps/details?id=com.valykhan.alltailscare&hl=en_US)
- **PetNoter**（6 張）。個人檔案、用藥、費用、文件以分頁列表呈現。文件列應呈現類型及日期。 [公開商店頁](https://apps.apple.com/us/app/dog-cat-tracker-pet-care/id1580581463)
- **11pets（Android）**（10 張）。和 iOS 同樣展示寵物、待辦與記錄，另有體重圖及備份宣傳畫面。 [公開商店頁](https://play.google.com/store/apps/details?id=com.m11pets.elevenpets&hl=en_US)
- **DogCat 寵物記錄**（6 張）。補記、提醒、體重與相簿各具節奏。相簿優先保留照片而非多重框線。 [公開商店頁](https://apps.apple.com/us/app/%E5%AE%A0%E7%89%A9%E8%AE%B0%E5%BD%95-%E5%AE%A0%E7%89%A9%E5%85%BD%E5%8C%BB-%E5%AE%A0%E7%89%A9%E5%81%A5%E5%BA%B7-dog-cat-%E7%AC%94%E8%AE%B0-app/id1551003273)
- **寵物公園**（6 張）。商城與會員首頁著重活動、點數和促銷。研究範圍內將它列為不同的任務場景。 [公開商店頁](https://apps.apple.com/tw/app/%E5%AF%B5%E7%89%A9%E5%85%AC%E5%9C%92/id6448940325)
- **ペットノート（日區）**（4 張）。日區四張橫幅示範快速輸入、圖表、圖文日記與分類支出。 [公開商店頁](https://apps.apple.com/jp/app/id1502371877)
- **GreatPetCare**（5 張）。能看到毛孩清單、醫療紀錄、提醒與原始文件預覽。文件與摘要可分開閱讀。 [公開商店頁](https://apps.apple.com/ca/app/great-pet-care/id934948619)
- **Pet Pill Reminder & Tracker**（6 張）。排程、已給藥阻擋、完成者歷史與報表。重複動作提示要清楚交代狀態。 [公開商店頁](https://apps.apple.com/ca/app/pet-pill-reminder-tracker/id6755349743)
- **DogLog（iOS）**（6 張）。與 Android 同樣呈現新增事件、時間軸、提醒和趨勢。以日期分段降低掃讀成本。 [公開商店頁](https://apps.apple.com/us/app/doglog-track-your-dogs-life/id1229529595)

## 2026-11-24｜社群原文回饋與操作驗收

### 已讀原文及可測情境

- **PF-07｜停服與資料取回。** Dcard 的 Moment 使用者在 2023 年描述無法開啟 App，部分留言表示沒來得及備份。較新的 Reddit 開發者帖下，也有留言希望停止使用後仍有可用的匯出。驗收時以舊訪客資料、已達寵物上限和新安裝三種狀態測免費匯出與還原。另測已裝置快取但伺服器不可用、需要重新登入、只有雲端原檔三種狀態，確認畫面清楚說明當下能拿回什麼。使用者陳述反映個案，未獨立驗證 Moment 停運原因或影響範圍。[Dcard 原帖與回覆](https://www.dcard.tw/f/pet/p/250299190) · [Reddit 匯出需求留言](https://www.reddit.com/r/SideProject/comments/1uixmy3/)
- **PF-05／06／08／13｜記一筆要省力，幾個月後仍找得到。** Dcard 飼主希望一起記體重、排便、飲食與費用。有人稱讚 PetnotePlus 簡單，也有人說長期逐筆抄在記事本後放棄，改用記帳類別與行事曆。假資料任務從首頁新增一次體重及餵食、把上一餐改成不同份量、再由基金找到上一筆同類支出。記錄入口到儲存的步數，核對切換毛孩後的預帶值、單位和原幣。質感用真實照片與當天紀錄呈現，先讓常用操作可掃讀。[Dcard 成長追蹤討論](https://www.dcard.tw/f/pet/p/261526715) · [Dcard 長期紀錄討論](https://www.dcard.tw/f/pet/p/253326679)
- **PF-04／10／11｜看診需要找到原件，也需要控制分享範圍。** Reddit 有人習慣從診所入口看資料，也有人以紙本資料夾或手機行事曆管理。FamilyPet+ 貼文下有留言要求附處方照片，VetVitae 貼文下則有讀者問能否只分享單隻毛孩或單次就診。先重用現有文件列表及分享預覽驗收。兩隻同名假毛孩各有同名附件，分享 A 最近一次摘要時核對選中欄位、附件來源、B 的資料隔離、返回後的原篩選及無效連結提示。新連結類型及期限留在原清單評估。[Reddit 診所入口與紙本做法](https://www.reddit.com/r/Pets/comments/1nlc4zm/how_do_you_all_keep_track_of_your_pets_vaccines/) · [Reddit 處方附件留言](https://www.reddit.com/r/SideProject/comments/1uixmy3/) · [Reddit 分享範圍提問](https://www.reddit.com/r/iosapps/comments/1xs5spr/)
- **PF-03／09／18｜照護提醒要能和完成狀態接起來。** VetVitae 貼文下有使用者擔心同時段收到太多提醒，也有人詢問分享的精細度。PawDays 先測兩隻假毛孩同時段的任務：顯示正確毛孩、時間和目前狀態，模擬一人完成、另一裝置晚到，確保顯示原有完成紀錄且不重複寫入。區分同步待確認與待給藥，提醒的實機送達、權限及跨裝置排程另驗。[Reddit 同時段提醒與分享提問](https://www.reddit.com/r/iosapps/comments/1xs5spr/)
- **相鄰產品｜餵食記錄的來源與單位。** Mobile01 的餵食器編輯試用展示手動按鍵與 App 操作都可留下時間和份數。可借鏡的是紀錄顯示其來源與單位。PawDays 先以現行手填／補登流程驗 PF-05 和 PF-12，不新增硬體整合，也不把設備出料當作毛孩實際吃完。[Mobile01 餵食器實測](https://www.mobile01.com/topicdetail.php?f=290&t=6227266)

這些是公開討論中的個案與操作線索。研究先區分飼主原話、開發者宣傳和編輯試用，再對照 PawDays 已有功能。PTT 原帖本輪回應 403。Threads 與 Facebook 公開搜尋未取得足以核對原文的相關回饋，暫無這三站的新增結論。

### 本輪定向自驗

凍結最新版獨立工作樹 `061ed40`，同一組假資料測試在 Chromium 與 Playwright 1.64.1 WebKit 均通過。

| 測試命令（兩引擎分別執行） | 實測結果 |
|---|---|
| `python tests/test_backup_ungated_drill.py`、`python tests/test_real_indexeddb_restore.py` | 寵物達上限仍可開匯出及還原。匯出後清理隔離測試資料，ZIP 還原的資料表及照片 bytes 一致。真 IndexedDB 重載後仍可讀 |
| `python tests/test_dose_conflict_sync.py`、`python tests/test_family_sharing_ui.py` | 模擬另一裝置已完成時保留單一紀錄。過期或離線雲端資料顯示未同步。邀請、移交、撤權及備份範圍的模擬流程通過 |
| `python tests/test_frontend_handoff.py` | 單位換算、數字游標與限制、主題及六語系定向驗證通過 |

以上共十次瀏覽器測試通過。正式帳號、服務中斷後雲端原檔取得、通知真機送達及最新全站整合仍待單獨驗收。程式沿用 `061ed40`，本輪只提交文件。
