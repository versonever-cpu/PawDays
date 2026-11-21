# PawDays｜擴大競品社群研究與修正改良執行清單（2026-11-21）

**狀態：研究與待開發規格，非已實作。** 接續 docs/MARKET_FEEDBACK_AND_ENTITLEMENTS_20261121.md、docs/CLAUDE_COMPETITOR_COMMUNITY_20261109.md 與 docs/OWNER_BUG_REPORT_20261121.md；每輪先查重完整清單、AGENTS.md、OWNER_PREFERENCES.md、AGENT_WORKBOARD.md、Git HEAD/dirty tree/鎖；同功能只補缺口，不重算為新能力。禁止修改 main、正式 SQL/Auth、真資料、付費設定、合併 PR6 或啟動雲端工作。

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

## 全站共同驗收
新建假毛孩與假紀錄；所有按鈕、欄位的有效/錯誤/空白輸入；新增、編輯、刪除、取消、完成/撤銷、重新整理、五頁切換、原幣別歸屬；Chromium+WebKit、20主題、320/390/430px、深淺色、繁中/英文且不翻譯使用者原文。每項記錄 SHA、命令、操作矩陣、通過/失敗/未驗。真 iPhone、Google OAuth、兩真帳號隔離、平台備份還原保留待實證。先修現有 Bug，功能 ID 與既有 30 輪清單逐項去重；不得把瀏覽器、測試或按鈕數充作新功能。

## 調研限制
本輪搜尋涵蓋 Reddit、App Store、Google Play；未取得足以直接引用的 Dcard/PTT 新原文，故不宣稱完成這兩站的全面查核。部分 Reddit 文章為開發者描述/徵詢，不是飼主直接回饋。所有功能候選不代表競品獨家或 PawDays 尚未具備，須程式對照後才能確認缺口。
