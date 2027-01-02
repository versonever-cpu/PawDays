# 競品與相鄰類別 App 研究（2026-11-28）

> 範圍：只做研究與建議，**不變更產品規則或程式碼**。是否採納由負責人決定。
> 證據等級：【S】= 本次搜尋到的第三方頁面（App Store 頁面、評測部落格、聚合評論，皆未獨立驗證，多為行銷或聯盟內容）；【K】= 一般產品知識，本次未查證；【—】= 本次搜尋查無資料。
> 與既有 `docs/CLAUDE_COMPETITOR_*` 文件可能有重疊，整併時請以較新者為準。

## 1. 資料來源與限制

- 預算約 20 次工具呼叫，只做 7 組標準搜尋，無逐一開啟頁面。Petora、PetKit Journal、Dogo、Planta、Apple Health、Streaks、Lotsa 的使用者負評皆未查到，標【K】或【—】。
- 11pets 評論聚合：[Kimola](https://kimola.com/reports/in-depth-analysis-of-11pets-pet-care-user-feedback-app-store-us-150767)、[JustUseApp](https://justuseapp.com/en/app/1232470530/11pets-pet-care/reviews)、[App Store](https://apps.apple.com/us/app/id1232470530)。
- 寵物 App 綜述：[pmstani 部落格](https://pmstani.github.io/blog/health-wellness/best-apps-pet-health-tracking-vet-records-iphone)、[Newsweek](https://www.newsweek.com/readerschoice/best-pet-app-2026)、[Pangovet](https://resources.pangovet.com/pet-lifestyle/dogs/apps-for-dog-owners)、[PetLog](https://apps.apple.com/app/id6747721421)、[Pawtrack](https://apps.apple.com/ly/app/pawtrack/id6736639805)。
- 台灣 App Store：[寵物筆記/PetnotePlus](https://apps.apple.com/tw/app/petnoteplus-%E5%8F%AF%E5%85%B1%E4%BA%AB%E7%9A%84%E5%AF%B5%E7%89%A9%E5%81%A5%E5%BA%B7%E7%B4%80%E9%8C%84%E6%87%89%E7%94%A8%E7%A8%8B%E5%BC%8F/id1553584485)、[Memoark](https://apps.apple.com/tw/app/memoark/id6479235572)、[陪胖日記 PawBook](https://apps.apple.com/hk/app/%E9%99%AA%E8%83%96%E6%97%A5%E8%A8%98pawbook-%E5%AF%B5%E7%89%A9%E5%8F%8A%E8%B2%93%E7%8B%97%E5%81%A5%E5%BA%B7%E7%AD%86%E8%A8%98/id6739098454)。
- 相鄰類別：[Huckleberry App Store](https://apps.apple.com/us/app/huckleberry-baby-child/id1169136078)、[Huckleberry 評測](https://www.champagneandcoffeestains.com/huckleberry-baby-tracker-app-review/)、[Medisafe/Medfriend](https://www.medisafe.com/the-value-of-a-medfriend/)（廠商自研，非獨立）、[MyTherapy 帕金森panel](https://techguide.parkinsons.org.uk/catalogue/my-therapy/review)、[Bearable](https://www.choosingtherapy.com/bearable-app-review/)、[Daylio](https://www.choosingtherapy.com/daylio-app-review/)、[Finch](https://www.yogajournal.com/lifestyle/finch-self-care-app/?scope=anon)、[Lotsa/CaringBridge 比較（Caring Village，為競品廠商，偏頗風險）](https://caringvillage.com/blog/caregiver-tech/caringbridge-alternatives/)。

## 2. 寵物 App

| App | 優點 | 缺點 | 可借鏡 | 不採用原因 |
|---|---|---|---|---|
| 11pets【S】 | 體重／生命徵象、用藥與疫苗排程、文件儲存；功能完整 | 改為訂閱後，舊用戶回報資料被鎖在付費牆後、彈窗擋住使用；介面被評為老舊；App Store 約 3.3 分（77 則，樣本小） | 全方位但分區清楚的資料模型 | 「資料被付費牆鎖住」是反面教材：PawDays 必須維持「資料永遠可匯出、免費版可讀自己的紀錄」 |
| PetDesk【S】 | 與診所直連：預約、疫苗提醒、處方續領 | 診所不用就無法使用；結果有時延遲 | 就診前摘要的概念 | 需診所端整合，違背免費服務與零後端成本；台灣診所覆蓋低 |
| Pawtrack【S】 | 說法不一：有稱 GPS，有稱疫苗提醒＋預約 | 資料互相矛盾，功能待確認 | — | 定位追蹤涉及硬體／隱私，不在範圍 |
| Petora【—】 | 本次查無資料 | — | — | 待後續補查 |
| PetLog【S】 | 免登入即可用基本功能；食物／症狀／用藥／行為／體重同一日誌 | 有 Plus 付費層，細節未查 | 「免登入先用」降低門檻（PawDays 已有本機試用） | 症狀欄位需避免暗示診斷 |
| PetKit Journal【—】 | 本次查無評論 | — | — | 與自家硬體綁定，不適用 |
| PetnotePlus／寵物筆記【S】 | 台灣上架，4.9 分（193 則），家人共享、疫苗提醒、多寵物；基本免費 | 有付費進階方案 | 家人共享的定位與文案 | 已有家庭共享，僅比對差異 |
| 陪胖日記 PawBook【S】 | 飲水與體重圖表；日記 | 附「線上獸醫諮詢」 | 飲水量趨勢小圖 | 獸醫諮詢屬醫療建議，不做 |
| 鏟屎官日記／iPetsCat【S】 | 疫苗、體檢、驅蟲、記帳、物品管理一站式 | 功能廣但深度與介面未驗證 | 「驅蟲、體檢」預設週期模板 | 週期預設需標註「僅供參考，依獸醫指示」 |
| 喵喵食譜【S】 | 自製鮮食份量計算；稱不收集資料 | 專注單一用途 | 隱私聲明寫法 | 份量／熱量計算接近飲食建議，不做 |
| Memoark【S】 | AI 依症狀／飲食提供建議 | 準確性待自行評估 | — | 違反「不做 AI 診斷」 |
| Dogo【—】 | 本次查無資料（訓練類） | — | 小步驟、短課程式的鼓勵 | 訓練內容生產成本高，不在範圍 |
| Rover/Wag【K】 | 保姆媒合 | 平台抽成、非日記工具 | 僅作脈絡 | 商業媒合不在範圍 |

## 3. 相鄰類別 App

| App | 優點 | 缺點 | 可借鏡 | 不採用原因 |
|---|---|---|---|---|
| Huckleberry【S】 | 一鍵記錄睡眠／尿布／餵食；圖表直觀 | 付費推播過多；小工具偶有計時未啟動的回報；$9.99/月（約為本專案訂閱價的數倍） | 首頁「上次餵食／上次排泄」一眼看 | 睡眠預測屬推論／建議，不做 |
| Glow Baby【S，資料薄】 | 社群、跨家庭 App | 無專屬負評資料 | — | 社群與 AI 洞察不符免費、隱私預設 |
| Baby Tracker【K】 | 簡潔、清單式記錄 | 未查證 | 記錄後可「撤銷」 | — |
| Medisafe【S】 | Medfriend：漏吃通知家人；彈性排程 | 免費版限制藥數；報表難找 | 「漏記時通知共同照護者」 | 廠商自研成效數據不可當依據；多藥交互作用屬醫療判斷，不做 |
| MyTherapy【S】 | 完全免費；易用；庫存與症狀紀錄；就診報告 | 未見照護者通知 | 藥品庫存（剩餘天數僅依使用者輸入）提醒 | 不提供劑量建議 |
| Apple Health【K】 | 資料集中、可匯出 | 未查證 | 圖表與時間範圍切換 | 平台專屬，無法替代 |
| Streaks【K】 | 每日小目標、清晰完成態 | 未查證；連續天數可能造成壓力 | 完成態視覺 | 連續天數對寵物照護易產生罪惡感 |
| Finch【S】 | 可完全關閉連勝；溫和 | 仍有人覺得是另一種義務 | 「溫和、無罪惡感」措辭 | 養成遊戲開發成本高 |
| CaringBridge【S】 | 免費近況更新、留言 | 偏單向更新 | 「分享給親友唯讀近況」 | 公開性與隱私預設衝突 |
| Lotsa Helping Hands【S】 | 共享任務日曆、請求協助 | 介面被評偏舊；進階需訂閱 | 「誰負責」任務認領（今天誰餵） | 不做志工媒合 |
| Bearable【S】 | 高度客製、可匯出給醫師 | 可記項目越多越累 | 預設少量欄位、可自選 | 相關性分析屬推論，不做 |
| Daylio【S】 | 點選即記、不必打字 | 連勝可能成負擔；備份需手動 | 圖示點選式快速記錄 | 心情分析不做 |
| Planta【—】 | 本次查無資料；一般認知為澆水提醒 | — | 【K】提醒「稍後再提醒」與完成後自動順延 | — |
| 週期／孕期 App【K】 | 日曆標記、預測週期、極簡輸入 | 未查證 | 日曆點點標記、輸入後立即回饋 | 預測類功能不做 |

## 4. 納入參考改良名單（P0–P2）

表頭：效／工作量 S/M/L；已有？＝yes/no/partial。「契合」皆指對照負責人偏好（首頁精簡、少重複按鈕、快速輸入、行動版整齊、圖示置中、預設私密、免費、不診斷）。

### P0
| # | 想法 | 來源 | 契合 | 工 | 風險／守則 | 已有 |
|---|---|---|---|---|---|---|
| 1 | 資料永不被付費牆鎖住：免費版永遠可檢視並匯出自己的全部紀錄 | 11pets 負評 | 高；信任與隱私 | S | 在訂閱文件明載；不得有降級後隱藏資料 | partial（ZIP 已有，政策文字待補） |
| 2 | 首頁「上次餵食／喝水／排泄 X 小時前」單行摘要 | Huckleberry | 高；精簡 | S | 僅顯示使用者輸入時間，不判斷正常與否 | partial |
| 3 | 一鍵記錄＋短暫「撤銷」提示 | Huckleberry、Daylio | 高；快速輸入 | S | 避免誤觸污染健康紀錄 | partial |
| 4 | 提醒可「稍後提醒」「今天略過」且措辭溫和，不顯示連勝 | Planta【K】、Finch | 高；不給壓力 | S | 不用「你漏了！」語氣 | partial |
| 5 | 預設只顯示少量欄位，其餘折疊可自選 | Bearable 負評 | 高；首頁精簡 | S | — | partial |
| 6 | 共同照護者「今天誰已餵」可見 | Lotsa、PetnotePlus | 高；已有家庭共享 | M | 僅共享成員可見；RLS 雙帳號驗證前不宣稱已驗證 | partial |

### P1
| # | 想法 | 來源 | 契合 | 工 | 風險／守則 | 已有 |
|---|---|---|---|---|---|---|
| 7 | 漏記提醒通知共同照護者（選擇加入） | Medisafe Medfriend | 中；需通知基礎 | M | 推播尚未驗證；預設關閉；不宣稱已驗證 | no |
| 8 | 藥品庫存（依使用者輸入的數量與每日次數算「約剩幾天」） | MyTherapy | 高 | M | 只算使用者輸入，不建議劑量 | no |
| 9 | 就診前摘要含「最近 30 天體重／飲水／用藥」小圖 | PawBook、MyTherapy | 高；已有摘要 | M | 資訊性；不下結論 | partial |
| 10 | 體重趨勢小圖，可切換 1／3／12 月 | Apple Health、PawBook | 高 | S | 不標註「過重／過輕」 | partial |
| 11 | 疫苗、驅蟲、體檢常用週期「範本」，使用者自行確認日期 | 鏟屎官日記 | 中 | S | 標註「僅供參考，請依獸醫指示」；不預設日期 | no |
| 12 | 圖示點選式快速記錄（食量／心情用圖示，不用打字） | Daylio | 高 | S | 圖示置中、點擊區 44px 以上 | partial |
| 13 | 日曆月視圖以點點標示有紀錄日 | 週期 App【K】 | 高 | M | — | no |
| 14 | 免登入先試用且明確分離本機與雲端資料 | PetLog | 高 | S | 不得靜默上傳本機紀錄 | yes |
| 15 | 離線寫入佇列與錯誤重試 | 一般 PWA 慣例 | 高 | L | 衝突與重複需驗證；先本機優先 | no |
| 16 | 提醒完成後自動順延到下次（週期照護） | Planta【K】 | 高 | M | — | partial |

### P2
| # | 想法 | 來源 | 契合 | 工 | 風險／守則 | 已有 |
|---|---|---|---|---|---|---|
| 17 | iOS 主畫面小工具／捷徑一鍵記錄 | Huckleberry 小工具 | 中；PWA 限制 | L | 原生化再評估；Huckleberry 小工具有穩定性負評 | no |
| 18 | 唯讀分享連結（給保姆／親友） | CaringBridge | 中 | M | 預設私密、可撤銷、到期；需審核 | no |
| 19 | 保姆交接卡（飲食、用藥、注意事項、緊急聯絡，列印／PNG） | Lotsa | 高 | M | 內容為使用者自填 | partial |
| 20 | 匯出給獸醫的 PDF／PNG 單頁 | Bearable、MyTherapy | 高 | S | 已有 PNG；加 PDF 屬增量 | partial |
| 21 | 記錄後立即回饋小動畫（輕量，可關閉） | 週期 App【K】 | 中 | S | 尊重「減少動態效果」設定 | no |
| 22 | 溫和日回顧：「本週記錄了 N 次」，無連勝、無排名 | Finch | 中 | S | 避免罪惡感；可關閉 | no |
| 23 | 隱私聲明白話版（不收集什麼、照片預設私密） | 喵喵食譜 | 高 | S | 避免誇大；雙帳號 RLS 未驗證前不寫「已驗證」 | partial |
| 24 | 自訂常用品項／備註一鍵帶入（最近使用） | Bearable、Daylio | 高 | S | — | yes（最近文字已有） |
| 25 | 隱藏／封存已離世或不在的寵物，保留紀錄 | 一般產品慣例【K】 | 中 | M | 刪除須明確確認，附匯出 | no |

## 5. 不做清單

| 項目 | 來源 | 原因 |
|---|---|---|
| AI 症狀諮詢／診斷建議 | Memoark | 違反守則 5，不做 AI 診斷 |
| 線上獸醫諮詢導流 | PawBook | 屬醫療建議與商業媒合 |
| 劑量計算、藥物交互作用提示 | Medisafe | 禁止用藥劑量建議 |
| 睡眠／行為預測、趨勢解讀（「異常」警示） | Huckleberry、Bearable | 屬診斷性推論 |
| 飲食份量／熱量建議 | 喵喵食譜 | 近似營養與健康建議 |
| 連續天數、排行榜、徽章 | Streaks、Daylio | 對照護製造壓力與罪惡感 |
| 付費牆鎖住既有資料 | 11pets 負評 | 破壞信任，見 P0-1 |
| 社群、公開動態、陌生人互動 | Glow Baby | 與私密預設衝突，且需內容審核 |
| 保姆／遛狗媒合 | Rover、Wag | 商業平台，非日記工具 |
| GPS 定位追蹤 | Pawtrack | 需硬體與位置隱私成本 |
| 診所直連與處方續領 | PetDesk | 需診所端整合，台灣覆蓋低 |
| 遊戲化養成寵物（虛擬） | Finch | 開發成本高，偏離主線 |
| 付費或廣告第三方 SDK | 多數商業 App | 免費服務與私密預設 |
| NT$490 終身方案實作 | 本專案文件 | 守則 9：尚未實作，維持未支援 |

## 6. 後續建議

1. 整併前先對照 `docs/CLAUDE_COMPETITOR_*`，避免重複項目。
2. 優先評估 P0-1、P0-2、P0-3（低工作量、高契合）。
3. 涉及推播、共享、離線的項目，須先完成雙帳號與端對端驗證，再宣稱已支援。
4. 本文第三方資料皆未獨立驗證，採納任何一項前請先查證當前版本與價格。
