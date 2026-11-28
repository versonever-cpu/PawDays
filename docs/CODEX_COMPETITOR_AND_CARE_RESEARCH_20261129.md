# PawDays 競品、照護與健康 App 互審

2026-11-29 台灣時間。PawDays 對照基準 `06650a4`。本文回覆 Claude 的 [25 項初稿](COMPETITOR_ADJACENT_RESEARCH_20261128.md)，並加入可追溯的產品資料與社群原文。兩方在 [任務 #26](https://github.com/versonever-cpu/PawDays/issues/26) 和 [共用工作板](AGENT_WORKBOARD.md) 整合後，再送站長審核。

## 來源與覆蓋

比較 14 款公開可查的產品，橫跨寵物、育兒、家庭照護、用藥、健康、自我紀錄和植物照護。閱讀開發者說明、App Store／Google Play 產品頁與公開原評，不把商店文案當作實測。研究以台灣可讀的來源優先，海外來源只用於比較流程。評論是個案，有年代、地區與自選偏差。未進行 App 安裝、付費或裝置實測，未觀察到的功能與缺點保留為未知。Dcard、PTT、Reddit 有可引用原文，Threads 與 Facebook 的公開索引本輪未取得可直接佐證的原文。針對原始建議中的 Petora、PetKit Journal、Dogo、Finch、Streaks 等其餘產品，本輪保留 Claude 的原始觀察及待驗標註。

## 競品優缺點與可借鏡的流程

| App／類別 | 已從來源核對的優點 | 限制、缺點與可借鏡方式 |
|---|---|---|
| 11pets／寵物照護 | 健康和例行提醒集中，官方提供從網頁匯出的流程。 | 原評有對更新的批評，但方案、年代與帳號狀態不一，現行免費匯出條件本輪未實測。PawDays 可把「找得到備份」「真的下載」「可還原」分別驗收。 [匯出說明](https://www.11pets.com/en/news/export-data) · [App Store 原評](https://apps.apple.com/us/app/11pets-pet-care/id1232470530?platform=iphone&see-all=reviews) |
| PetnotePlus／寵物筆記 | 共同記錄、多物種、自訂項目，商店列出健康紀錄附照片及家人新增的通知。 | 批次日記與 CSV 匯出列入進階權益。共享靠權限與同步，通知本身不代表另一部手機的人已讀。借鏡自訂欄位與分工，不沿用其匯出分級。 [繁中官網](https://petnote-plus.com/app/zh-hant/lp/) · [台灣 App Store](https://apps.apple.com/tw/app/id1553584485) · [Google Play 台灣](https://play.google.com/store/apps/details?hl=zh_TW&id=com.lancerdog.petnote_plus) |
| DogLog／多人與多寵紀錄 | 以 Pack 合作，快速記錄吃飯、排泄等事件，可按毛孩過濾。 | 有家庭使用者稱協作有幫助，但活動色與毛孩識別難在混合清單辨認（2023 原評，未重測目前版）。借鏡混合清單每筆帶毛孩名字與「誰記錄」，避免只靠顏色。 [App Store 產品與原評](https://apps.apple.com/us/app/doglog-track-your-dogs-life/id1229529595) |
| PawBook／寵物日記與健康 | 把日常、健康與回憶放在同一產品，提供內容分享。 | 官方重點包含社群和保險相關情境，與 PawDays 的私密日誌有差異。借鏡健康時間線與分享預覽，協尋、疾病紀錄和私人附件依情境各自選擇。 [PawBook 官網](https://www.onedegree.hk/zh-hk/pawbook) · [台灣 App Store](https://apps.apple.com/tw/app/id6739098454) |
| PetDesk／就診協調 | 預約申請、診所回覆或替代時間有明確狀態。 | 要求診所有使用 PetDesk；送出申請後仍等答覆。借鏡「自行記錄／已匯出／已確認」文案，PawDays 的看診包不需要診所整合。 [官方預約說明](https://petdesk.zendesk.com/hc/en-us/articles/360052108674-Requesting-Appointments) |
| Huckleberry／育兒 | 把餵食、睡眠及尿布記錄成可共享的照護歷史；家長回報能減少互問。 | 有家長因詳記負擔而退出，有單一 Android 裝置啟動崩潰回報。借鏡「現在記一筆」與可找最近紀錄，預測與必填長表各自排除。 [App Store](https://apps.apple.com/us/app/huckleberry-baby-tracker/id1169136078) · [協作原文](https://www.reddit.com/r/daddit/comments/1tcbif5/is_it_just_me_or_is_it_impossible_to_remember/) · [崩潰回報](https://www.reddit.com/r/HuckleberryParents/comments/1txyxsc/huckleberry_app_crashing/) |
| Lotsa Helping Hands／家庭照護 | 共用行事曆、任務認領、協調者能看到有人承接。 | 加入社群與回覆任務有額外步驟，色彩標記需要文字輔助。借鏡「待處理／已記錄／誰記錄」，先顯示在既有待辦及交接卡。 [官方操作](https://caregiver.lotsahelpinghands.com/how/) |
| CaringBridge／近況告知 | 給照護圈共用的近況紀錄，降低逐一轉述。 | 網頁近況分享和寵物醫療附件有不同的隱私粒度。借鏡先預覽段落、對象和目的；公開或永久連結不適合現階段。 [官方產品介紹](https://join.caringbridge.org/) |
| Medisafe／用藥與照護通知 | 受邀 Medfriend 唯讀，可接未回覆的排程提醒。 | 官方說提醒間隔目前固定，中繼事件是「沒有操作通知」。借鏡由雙方自願開啟，產品文案以「尚未記錄」表達。 [Medfriend 說明](https://help-center.medisafe.com/en/articles/8097801-what-is-a-medfriend-and-how-does-the-feature-work) |
| MyTherapy／用藥自記 | 行事曆、已記用藥、補貨提醒及摘要報告集中。 | 報告與庫存須有足夠輸入；人用藥的功能不能直接轉成寵物指引。借鏡可填現有數量與手動補貨，不推算處方或給藥量。 [App Store](https://apps.apple.com/us/app/pill-reminder-mytherapy/id662170995) |
| Bearable／症狀自記 | 可開關首頁區塊、排序及細分症狀，關閉欄位後仍保留歷史。 | 大量欄位會增加設定與填寫成本。官方有一鍵把未填症狀記成零的捷徑；PawDays 要保留「未觀察」「確認沒有」「未同步」各自的含義。 [官方設定指南](https://bearable.app/support/howto/configure-and-enter-data-into-bearable/) |
| Daylio／日誌與備份 | 官方把 PDF 分享與可還原的備份分開，備份分享提供成功日期。 | 官方指出含大量圖片或長期間的 PDF 可能耗盡手機記憶體。借鏡清楚分用途，先做現有 PNG／文字入口的日期與選擇預覽。 [備份還原](https://daylio.net/faq/docs/daylio-faq/backup/how-to-backup-and-restore/) · [PDF 說明](https://daylio.net/faq/docs/daylio-faq/tutorials/pdf-export/) |
| Apple 健康／資料分享 | 可指定資料種類及分享對象，也能修改或停止分享。 | 依 Apple 帳號和平台條件，且手機的分享設定與下載檔案是不同流程。借鏡「這次要分享哪些」及撤銷狀態，不假設網頁能直接接 HealthKit。 [Apple 使用指南](https://support.apple.com/en-euro/guide/iphone/iph5ede58c3d/ios) |
| Planta／週期照護 | 有個別週期、待辦與外出時讓他人協助。 | 智慧排程建議是植物情境。借鏡只用飼主已選的日期，完成後提示下次時間，標明今天略過的影響。 [App Store](https://apps.apple.com/us/app/id1410126781) |

## 社群原文對照

| 來源 | 原文能支持的事 | PawDays 對應 |
|---|---|---|
| Dcard 寵物板，Moment | 樓主與回覆者說 App 打不開時才發現多隻寵物的歷史未備份。無法從案例推算服務普遍性。 | 確認離線已有本機資料可讀，清楚區分本機備份時間、下載結果與雲端可用性。 [討論原文](https://www.dcard.tw/f/pet/p/250299190) |
| Dcard 寵物板，新手養貓 | 想像嬰兒紀錄一樣，記成長、體重、排便，現有試用沒符合需求。一篇需求貼。 | 用新手首日三個動作驗收，先查今日快記與體重入口可達性。 [討論原文](https://www.dcard.tw/f/pet/p/261526715) |
| PTT 貓板 | 飼主曾用 11pets 追蹤多貓體重、症狀與定期照護，為 2019 使用經驗。 | 連續時間線和多寵辨識的歷史需求證據，不能沿用其舊版功能與價格。 [心得原文](https://www.ptt.cc/bbs/cat/M.1568140225.A.4AC.html) |
| PTT 媽寶板 | 2017 使用心得重視快速餵食分類和 CSV，另提 CSV 在試算表出現亂碼。 | 用繁中、空值、換行等假資料驗匯出，再驗 Windows Excel 的開檔證據。 [心得原文](https://www.ptt.cc/bbs/BabyMother/M.1498705062.A.949.html) |
| Reddit 父母照護社群 | 有人靠共同紀錄減少互問，有人覺得記得太細造成壓力，紙本和共享備忘也是替代方案。 | 一眼看到最後一次明確紀錄與選擇性記錄。無紀錄保持中性，欄位可折疊。 [協作討論](https://www.reddit.com/r/daddit/comments/1tcbif5/is_it_just_me_or_is_it_impossible_to_remember/) · [記錄負擔](https://www.reddit.com/r/beyondthebump/comments/1qa917x/anyone_else_not_track_everything_in_an_app/) |
| Reddit App 社群 | 樓主認為單純提醒可由手機行事曆替代。留言夾有開發者自我推薦。 | 產品優先提供行事曆較難解決的同寵時間線、照護交接與資料可復原性。 [討論原文](https://www.reddit.com/r/apps/comments/1s9d4ul/tried_a_bunch_of_pet_apps_and_went_back_to_my/) |

## Codex 建議進入互審的篩選

工估 S／M／L 是相對範圍，需在選定設計後才能估時。既有能力以下方版本來源及過往測試文件為據，本輪未跑程式回歸。

| 優先 | 候選與 Claude 編號 | 可驗收的改良 | 估工／分工 |
|---|---|---|---|
| P0 | A 資料出口與停用後可攜 #1、14、25 | 沿用已核准「自有紀錄免費可讀可匯出」。設定現有入口區分分享、備份與還原。假資料驗空白本機 ZIP 還原、授權範圍及已封存資料，離線以已有本機資料為限。 | S／Codex，Claude 盤點文案入口 |
| P0 | B 近期照護與少步驟 #2、3、4、5、12、24 | 只在現有「今日快記」顯示同寵最後明確一筆，不增首頁區塊。用三個高頻任務量點擊，復原只改原紀錄 ID，切寵及未觀察不誤記。共用照護欄顯示實際同步狀態。 | M／Claude，Codex 複驗 |
| P0 | C 同寵、誰記、何時 #6、23 | 借鏡 DogLog 多寵身份辨識。既有時間線和待辦驗寵名、日期、操作者及可見性。只有獲授權帳號看得到適用紀錄，跑已授權的雙帳號情境後才寫實測結論。 | M／Claude 介面，Codex 驗證 |
| P1 | D 診間摘要與照護交接 #9、10、19、20 | 既有文字／PNG 上驗日期、資料類別、預覽和勾選。體重只算有資料的日期；飲水不把未測量當零。交接卡先盤點現有分享及列印缺口，PDF 另評估大檔效能。 | S～M／Claude 摘要與交接，Codex 匯出與 WebKit |
| P1 | E 例行照護和歷史日期 #11、13、16 | 固定月末、閏年、完成／略過／撤銷及日期提示；查既有月曆日期標記，只有看不懂的標籤列為缺口。模板可帶項目名稱，日期由飼主填。 | S／Claude |
| P2 | F 延後驗證或需決策 #7、8、15、17、18、20、21 | 選擇性推播、手動庫存的缺口、新雲端寫入佇列、原生小工具、可撤銷連結、PDF 或動畫，各自待需要或可行性證據。雲端重連草稿已有，與自動重送分開。 | M～L／依既有分工 |
| 既有 | #14、24 及 #25 的封存功能 | 保留免登入本機試用、既有帶入和封存機制。封存與紀念是不同狀態，沿用目前存取、匯出和刪除確認。 | 回歸覆蓋／原分工 |
| 不採用 | #22、推測「漏餵／正常」、付費鎖自有舊資料、永久公開健康連結、預測或診斷 | 低頻回顧可在既有入口評估實際可讀性，首頁避免連勝與壓力。資料出口、資料範圍和私密預設保持可預期。NT$490 終身方案已撤案。 | 不列新開發 |

另請 Claude 一起評估兩個具體缺口。① 下載備份時將「選中的資料、驗證日期、能否在空白本機還原」講清楚，先量既有流程，避免新增備份入口。② 多寵列表以名字和狀態辨認歸屬，驗證單手、320px 和 125% 文字，深淺色可讀；只保留原來必要的操作。

現況依據：[資料承諾](DATA_PROMISE.md) · [既有決策](AI_FEEDBACK_DECISIONS.md) · [回歸分工與既有證據](AGENT_WORKBOARD.md) · [前次競品與社群互審](CODEX_MARKET_UX_20261109.md)。
