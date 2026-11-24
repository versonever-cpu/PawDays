# Claude 本輪 30 項與首頁重排規格（2026-11-24；每批開工前先在 AGENT_WORKBOARD 登記精確鎖）

## A. 排版改良修正（8）
1. 統一按鈕系統：高度、圓角、主要／次要／文字連結三層（背景進行中）
2. 首頁四層：縮小毛孩卡、今日照護面板、今日快記 2×2、近期動態
3. 「＋記一筆」浮動按鈕與底部選單；有表單開著時隱藏 — 第 2 批完成；第 3 批：往下捲時收起、往上捲或到底時再出現；舊 ↑ 全部隱藏（站長 20:02 實機回報）
4. 儲存提示改成浮在分頁列上方、5 秒可復原；移除首頁佔位的復原橫幅
5. 頁首與卡片標題列：標題靠左、動作靠右、垂直置中
6. 卡片內距與段落間距統一用 8／12／16
7. 320px 窄螢幕：中文標籤不斷成一字一行、按鈕不溢出
8. 深色模式加 20 種配色下的對比與邊框一致

## B. 既有按鈕、欄位、開關審核（8）
9. 全站可點元素至少 44px，列出不合格清單並修正
10. 每個表單或底部選單只有一個主要按鈕，儲存鍵固定在最下方
11. 防呆只在欄位真的被改過時才問「放棄修改」
12. 小工具分層：各頁只露出 2～3 個高頻工具，其餘收進「更多工具」（原第 12 項的活動取消防誤觸已由 Codex 完成 `4dc7a7b`）
13. 必填與選填的標示一致；錯誤訊息出現在欄位旁邊
14. 數字欄位（體重、金額）一律叫出數字鍵盤；快捷鍵只作輔助
15. 開關與核取方塊：標籤可點、狀態文字清楚、螢幕閱讀器讀得到
16. 系統提示文案改口語（晶片未填、超過餘額、本機儲存）

## C. 新功能（7）
17. 看診摘要：7／30 天，複製文字、下載 PNG、分享；附「不提供醫療判斷」聲明 — **第 3 批完成**：既有「看診準備包」補上近 30 天、存成圖片（PNG）與固定註記
18. 異常快記：時間戳＋症狀標籤＋照片／備註（放進＋記一筆）
19. 「帶入上次」：例行照護、用藥、基金表單
20. 基金「最近」和「常用」合成同一排快選
21. 照護交接卡：複製文字與分享
22. 活動完成時可順手勾排便／尿尿，寫進日常觀察
23. 本機備份還原延伸：現有 `restoreGuestArchive` 只能還原到空環境，要改成可合併到已有資料（先預覽、先自動備份、只合併不刪除、50 MB 上限）

## D. 全功能驗證（7）
24. 113 個回歸測試加新增檢查，每次推送前都全部通過
25. 5 個分頁加主要表單，在 390 與 320 寬做前後截圖比對
26. 可點元素逐一點擊巡檢：不能有錯誤、不能有開了關不掉的視窗
27. 切換多隻毛孩後，各頁狀態有正確重置
28. 備份匯出→還原往返測試：筆數與照片數量一致
29. 鍵盤與螢幕閱讀器基本檢查（標籤、焦點順序、狀態公告）
30. 用新版重錄全功能示範影片，加場景時間軸與未驗證清單

> 每項：假資料實測、本機回歸、只推 develop、交接寫進留言板。雲端兩帳號權限、iPhone 實機與 Safari、正式站部署都不在本輪的驗證範圍。

---

## 首頁重排與看診摘要規格（站長 11/24 17:2x 已拍板：底部維持 5 頁、合併今日快記＋「＋記一筆」浮動按鈕、下一個功能做看診摘要）

整合 Perplexity 首頁藍圖與其他 AI 建議，並依 PawDays 現有功能和安全原則調整。站長已決定：
- 底部維持 5 個分頁。
- 首頁合併成「今日快記」，並加「＋記一筆」浮動按鈕。
- 下一個大功能做「看診摘要一鍵匯出」。

## 一、首頁四層結構（390×844 首屏完成大部分每日操作）

| 層 | 內容 | 對應現有功能 |
|---|---|---|
| 頂部列（不固定，52px） | 左：問候語「慢慢記，慢慢愛」。右：毛孩切換膠囊（頭像＋名字＋▼，開啟管理毛孩）、設定齒輪 | 切換毛孩、帳號與資料安全 |
| 1 緊湊毛孩卡（約 110px） | 64px 頭像。名字＋性別／結紮。品種・年齡。「相伴 N 天」小膠囊。右側：「緊急／走失」紅色小膠囊、編輯鉛筆 | 現有毛孩卡（縮小，資訊不刪） |
| 2 今日照護面板（約 130px） | 上：待辦橫滑卡（藥、例行照護，右側一鍵完成；全部完成時顯示「今天的照護都完成了」）。下：4 格今日狀態：飲食／喝水／排泄／體重，未記錄時顯示灰字「＋記錄」 | 今日待辦＋今天的摘要＋日常觀察的最後一筆 |
| 3 今日快記 2×2 | 飲食補給、排泄、精神與異常、體重。每格顯示最後一筆時間，右上「＋」開啟原本的表單 | 日常觀察 4 卡＋快速記錄體重（梳理、日記、支出、玩耍移到浮動按鈕） |
| 4 近期動態 | 分段切換「本週健康｜回憶」。健康：7 天體重小折線＋下次例行照護日期。回憶：最近一則日記卡 | 體重趨勢、例行照護、日記 |

其他首頁區塊（所有毛孩、照護工具箱、紀錄總覽、常用推薦）收進第 4 層下方的「更多」摺疊區；資料與入口都不刪。

## 二、全域互動

- **＋記一筆浮動按鈕**：56px 綠色圓鈕，位於分頁列上方 16px、靠右，取代回頂端箭頭（回頂端改為點目前的分頁）。點開是底部選單，不用扇形：拍照／異常快記、體重、日記、支出、開始玩耍計時、梳理、用藥打卡。有開啟的表單時，浮動按鈕會隱藏。
- **儲存提示**：改成分頁列上方的浮動提示「✓ 喝水已記錄・復原」，不推擠版面；顯示 5 秒（給復原按鈕足夠時間），螢幕閱讀器會讀出；同時移除首頁那條佔位的復原橫幅。
- **防呆提示**：例行照護等表單只有在欄位真的被改過時，關閉才問「放棄修改」；沒改就直接關閉。
- **活動計時**：計時超過 1 分鐘後按「取消本次計時」需要再確認一次。

## 三、看診摘要一鍵匯出（純本機，不做診斷）

- **入口**：健康頁「看診準備包」頂部的「產生看診摘要」。
- **期間**：7 天／30 天。
- **內容**：基本資料、晶片號碼、過敏與注意事項、期間內體重變化、日常觀察異常（嘔吐、排泄、精神）的次數與時間、用藥打卡紀錄、疫苗／回診、站長自填的「想問獸醫的事」。
- **輸出**：複製文字、下載 PNG 圖片，以及支援的裝置上可用系統分享。只顯示使用者自己輸入的紀錄，固定附註「本摘要僅整理飼主紀錄，不提供醫療判斷」。

## 四、不採用或延後（原因）

- 人齡換算、品種理想體重區間：沒有統一的醫學標準，容易被當成健康判斷，所以不做。
- 震動回饋：iPhone Safari 不支援網頁震動，所以不做。
- 長按頭像開啟走失卡：只當作額外捷徑，可見的「緊急／走失」按鈕保留（無障礙需要）。
- 家庭共享、推播：需要雲端兩帳號權限實測與站長核准，延後。
- 備份匯入還原：列為下一個資料安全項目，要先定好覆蓋／合併規則。
- 處方單拍照辨識：不做（醫療資料辨識有誤判風險）。

## 五、整合版建議的增補（第二份回饋）

已涵蓋在上面的：今日快記、浮動提示、防呆條件、看診摘要、異常快記（放進＋記一筆）、首頁與待辦共用打卡狀態。

**新增的小修整（第 4 步）**
- 基金：超過餘額時其實已經記帳成功（餘額會變負數），只把提示文案改清楚，例如「已記下這筆支出，基金餘額為 −NT$350」，旁邊放「＋存入」。
- 基金：「最近」和「常用」合成同一排快選，點一下就帶入分類、金額與備註。
- 例行照護、用藥、基金表單：頂部加「帶入上次」。
- 體重只有 1 筆時，圖表改成提示「再記 1 筆就能看到變化」。
- 晶片等緊急欄位沒填時，提示改口語，並附「前往補填」直接跳到編輯毛孩檔案的對應欄位。
- 照護交接卡：加「複製文字」與「分享」。
- 活動完成時可順手勾「有排便／尿尿」（寫進日常觀察）。
- 匯出入口集中到「資料與備份」，分成「分享用（文字／CSV）」與「完整備份（ZIP）」。
- 檢查切換毛孩時，各頁篩選與暫存狀態都有正確重置。

**備份匯入還原（第 5 步，資料安全）**
- 只在本機試用模式還原，不會自動寫進雲端帳號。
- 還原前顯示預覽（每類幾筆、照片幾張），並先自動下載一份目前資料的備份。
- 預設「合併」：同一筆紀錄保留較新的，不刪除現有資料。
- 會檢查檔案格式與大小上限（50 MB），格式不對就拒絕，不會改到任何資料。

## 六、執行順序

1. 按鈕與排版系統更新（進行中）。
2. 首頁四層、浮動按鈕、浮動提示、防呆只在有變更時出現、計時取消確認。
3. 看診摘要匯出。
4. 小修整（上面清單）。
5. 備份匯入還原（本機、預覽、先自動備份、只合併不刪除）。
6. 每一步都要通過全部回歸測試和新增檢查才推 develop；全部完成後重錄示範影片給站長。

---

## 唯讀稽核結果（develop `3381c49`，假資料，訪客模式）

- #11 Dirty-guard false positives (closing untouched asks 放棄修改): groomingDiary, moodDiary, fund insightRepeatExpense (11 occurrences). Cause: sheet._initial snapshot taken in openModal before prefill. Fix: re-snapshot `sheet._initial=modalDraftSnapshot(sheet)` after prefill. addRoutine untouched = clean.
- #12 walkReset 「取消本次計時」 wipes immediately with no confirm or undo. Fix: if walkElapsed()>=60, show a toast with 5s 復原 that restores {walkSeconds, activeWalk, draft}.
- #14 fund.amount and insightBudget.budget are type=number (accepts e, changes on wheel) → change to text+inputmode. Money inputmode is mixed (numeric: fund.amount, r18Add.price, fcGoal.amount; decimal: ftAdd.amount, r22Claim.*) → unify.
- #16 Copy rewrites (use as given):
  - 晶片: 還沒填晶片號碼、常去的醫院或緊急聯絡人；補齊後，走失或急診時更快派上用場。［前往補填］
  - Over balance: 已記下這筆支出，基金目前是 −NT$X。［＋存入］
  - Local mode: 📱 資料只存在這支手機；清除瀏覽器資料會一起不見，記得定期備份
  - Photo/IndexedDB: 照片只存在這支手機的瀏覽器裡，清除網站資料會一起不見；做「完整備份（ZIP）」就能連照片一起存下來。
  - Old template currency: 舊的固定支出沒有記錄幣別，所以先暫停自動記帳；原本的設定都還在。重新建立一筆並選好幣別就能恢復。
  - Reconciled-only: 這頁只算已確認幣別、跟目前顯示幣別相同的紀錄；還沒確認的舊帳不算在內，可到「原幣別帳本」逐筆確認。
  - Restore blocked: 這支手機已經有 PawDays 資料，為了不覆蓋，只能還原到全新環境；請先備份目前資料，不要清除。
  - v42 approval: 雲端帳號暫時還不能存這個欄位，這次沒有保存；本機試用可以正常使用。
  - Copy fallback (5 variants): 這個瀏覽器無法自動複製，請長按文字自行複製。
  - Supabase config dev msg: 雲端登入暫時無法使用，可以先用本機試用
- #20 Fund: sheet has 帶入上一筆支出 + insightAmount chips + 最近 notes row; 常用 templates (ftManage) only on screen; screen tile insightRepeatExpense duplicates 帶入上一筆. Fix: single 快選 row in sheet (templates first, then recent notes); remove the duplicate tile or fix its baseline.
- #22 walkSave → saveCurrentWalk() saves silently. After save, offer 順手記錄排便／尿尿 chips → handleAction('observationGroup','elimination') with the walk's ended_at. Never auto-create.
- #26 sweep_all_buttons PASS (909 controls); 192 sheets opened; 0 errors, 0 stuck modals.
- #27 changePet blocked while timer runs (safe). weightRange and fold state are not per pet (fold key is tab+title). Fund 本週總覽／本月統計 after switching to 阿黃 still shows 小白 rows: check whether this is the 合併儲蓄 per-pet breakdown (likely by design).
- #28 Restore already exists: restoreGuestArchive/inspectGuestArchive restore guest mode into an empty local environment only. Manifest records.json {schema:'pawdays-v2-full-backup', version 1–9}, plus archive v5, groups v6, documents v7, preferences v8, custom_trackers v9; photos/*, documents/*. Limits: records ≤2 MB, photo ≤5 MB, document ≤10 MB, total ≤52 MB. Encrypted variant: AES-256-GCM, PBKDF2 600k. Gap: r17/r18 tool data (醫院電話、釘選備忘、出門清單、目標體重、願望清單、尺寸、每日花費…) is not in the ZIP. → Round item #23 = merge into a non-empty local environment + include r17/r18 data. AGENTS.md "no import capability" is outdated (fix in a docs PR, owner-visible).

---

## 第 1 輪社群回饋（2026-11-24，公開評論與商店頁，只摘使用者看得到的內容）

- **11pets 的 App Store 評論（JustUseApp 彙整）**：老用戶說介面「原本就不好用，改版後還是不好用」。另一位回報 iPhone 鍵盤擋住聯絡表單的送出鍵。→ PawDays 的儲存鍵固定在表單底部；本批的浮動提示與「＋記一筆」都經檢查，不會蓋住儲存鍵、分頁列。[來源](https://justuseapp.com/en/app/1232470530/11pets-pet-care/reviews)
- **11pets 的評論分析（Kimola，App Store 與 Google Play）**：常見抱怨有三類。改收費後舊紀錄被鎖在付費牆後；介面複雜；iPad 月曆被截斷，選不到生日。→ PawDays 的既有紀錄一律可以完整匯出（ZIP）。NT$490 終身方案尚未實作，不宣稱付費功能。[App Store 分析](https://kimola.com/reports/in-depth-analysis-of-11pets-pet-care-user-feedback-app-store-us-150767)・[Google Play 分析](https://kimola.com/reports/insightful-customer-feedback-report-on-11pets-app-google-play-en-141201)
- **DogLog 的評論（Google Play、Apptail）**：使用者想要外出排泄的計時與提醒，也想在品種、食物選項加「其他」或自由輸入。也有人喜歡點兩筆事件就看到相隔多久。→ 「＋記一筆」放了「開始玩耍計時」，日常觀察保留自由備註。「兩筆相隔多久」列入後續觀察，只顯示時間，不做判斷。[Google Play](https://play.google.com/store/apps/details?id=com.mobikode.dog)・[Apptail](https://apptail.io/app/doglog-track-your-dogs-life-JYI/united-states)
- **Cat Food & Vomit Tracker、CatCare 的商店說明（開發者文字，不是使用者評論）**：嘔吐以「時間＋類型（毛球、食物、液體、泡沫）」記錄，看診前匯出摘要。有的 App 把超過 14 天的歷史和獸醫報告放在付費版。→ PawDays 的異常快記先記時間；看診摘要純本機產生、不收費（AI-19、AI-20）。[App Store](https://apps.apple.com/us/app/cat-food-vomit-tracker/id6760874055)・[Google Play](https://play.google.com/store/apps/details?id=app.vercel.cat_app_nine_kappa.twa&hl=en_US)
- **WagWatch、My Pet App 的 App Store 頁**：有評論稱讚體重記錄順手；也有人希望數字能自動畫成圖。→ 首頁「近期動態」加了 7 天體重小折線；本週只有 1 筆時改成「再記 1 筆就能看到這週的變化」。[WagWatch](https://apps.apple.com/app/id6787262395)・[My Pet App](https://apps.apple.com/us/app/id1576667292)
- **台灣上架的寵物筆記 PetnotePlus（App Store 台灣區約 4.9 分、208 則評分）與 iPetsCat**：兩者主打家人共享，並把吃喝拉撒和支出放在同一處記錄。→ PawDays 的首頁同時有今日狀態和支出入口（「＋記一筆」）。家人共享仍要先完成兩個真實帳號的權限實測（AI-28 維持 DEFER）。[寵物筆記](https://apps.apple.com/tw/app/%E5%AF%B5%E7%89%A9%E7%AD%86%E8%A8%98-%E5%8F%AF%E5%85%B1%E4%BA%AB%E7%9A%84%E5%81%A5%E5%BA%B7%E7%AE%A1%E7%90%86/id1553584485)・[iPetsCat](https://apps.apple.com/mo/app/ipetscat-%E5%AF%B5%E7%89%A9%E6%97%A5%E5%B8%B8%E7%94%9F%E6%B4%BB%E8%A8%98%E4%BA%8B/id6443765631)
- **Dcard／PTT**：本輪沒找到可以公開引用、談記錄麻煩或首頁排版的討論串；只找到 Dcard 寵物版鄉民開發的領養紀錄 App。第 2 輪改用站內關鍵字再找。[Dcard 寵物版開發的 App](https://apps.apple.com/us/app/id6737406473)

---

## 第 2 輪社群回饋（2026-11-25，公開商店頁與評論，只摘使用者看得到的內容）

搜尋了 Dcard、PTT、Reddit 與 App Store 的寵物照護 App 評論。Dcard、PTT 與 Reddit 的搜尋都沒有直接找到討論串（Reddit 只找到 App Store 商店頁），以下改以商店頁評論與功能描述為準；評論屬個別使用者意見，不代表普遍情況。

1. **更新後資料不見最傷信任**：11pets 有評論說更新後被鎖在外面，照開發者教的方法取回資料卻拿到空白 Excel；GreatPetCare 評論說介面改版後舊紀錄（例如體重）不見，也無法確認提醒是否還在。→ PawDays 改版時必須保留舊資料與入口，備份還原要真的能用（[justuseapp 11pets 評論](https://justuseapp.com/en/app/1232470530/11pets-pet-care/reviews)、[GreatPetCare](https://apps.apple.com/gb/app/greatpetcare/id934948619)）。
2. **同一件事要在每隻毛孩重打一次很煩**：My Pet 的評論希望疫苗等紀錄輸入一次就能複製給另一隻。→ 第 2 輪「帶入上次」與之後的多寵批次（AI-18）（[My Pet](https://apps.apple.com/us/app/id566849086)）。
3. **免費版限制毛孩數量會被抱怨**：PetFetch 評論說超過 3 隻就要訂閱（[PetFetch](https://apps.apple.com/app/petfetch/id590313331)）。
4. **想記的東西分類不夠細、也找不到**：寵物筆記（PetnotePlus）評論說食物不能分乾糧／濕糧，備忘錄也不能搜尋。→ PawDays 已有乾糧／罐頭／零食分列與全站搜尋，要確保合併頁後搜尋仍顯眼（[寵物筆記](https://apps.apple.com/tw/app/id1553584485)）。
5. **記錄要「點幾下就好」**：DogLog 的評論稱讚記一筆只要幾次點擊，也有人希望「距離上次尿尿／便便多久」的計時提醒（[DogLog Google Play](https://play.google.com/store/apps/details?id=com.mobikode.dog)、[Product Hunt](https://www.producthunt.com/products/doglog)）。
6. **看診前的整理是付費賣點**：PawLog 把看診 PDF 報告放在付費版；PetCents、PetLog 主打「看診準備單」。→ PawDays 的看診準備包（含 PNG）免費、純本機，值得在首頁讓人找得到（[PawLog](https://apps.apple.com/app/id6782466968)、[PetCents](https://apps.apple.com/us/app/-/id6766375081)）。
7. **症狀要能放在同一條時間軸看嚴重度**：Everkin、Pet Care Log 用每週症狀表或嚴重度記錄。→ 異常快記存成日常觀察，與時間軸、看診準備包共用（[Pet Care Log](https://apps.apple.com/bb/app/pet-care-log/id1112390158)）。
8. **家人共享是多數同類 App 的主打**：寵物筆記標示最多 15 人共享；I Fed the Pet、Our Pup 專做「誰餵過了」。→ PawDays 的家人共享仍待雲端兩帳號實測（AI-28 延後）（[寵物筆記](https://apps.apple.com/tw/app/id1553584485)、[I Fed the Pet](https://apps.apple.com/app/id6762333960)）。
9. **離線可用、之後再同步**：WagWatch 標示離線可記、之後同步（[WagWatch](https://apps.apple.com/app/id6787262395)）。→ 對應 AGENTS P2 離線佇列，本輪不做。

## 第 2 輪 30 項（Claude；標「Codex」的歸 GPT）

**A. 排版（8）**
1. 健康小工具只露出 3 個最常用（體重工具、醫院電話、呼吸與計時），其餘收進「更多工具」。✅ 第 1 批
2. 活動頁儲存後的「順手記錄」橫條：與 `.pd-side` 對齊、不推擠計時卡。✅ 第 1 批
3. 320px 全頁巡檢（續第 1 輪 #7）：設定頁、合併頁「更多工具」、看診準備包。
4. 20 組配色與深色下的新元件（快選、橫條、分層按鈕）對比與邊框（續 #8）。
5. 首頁釘選列：當「下次回診」與備忘同時存在時改成兩欄小卡，不再上下堆疊。
6. 回憶·活動合併頁頁首：放大鏡、切換鈕、標題在 320px 不擠。
7. 設定頁分組標題與間距統一 8／12／16。
8. 看診準備包入口移到健康頁頂端可見處（社群回饋 6）。

**B. 既有按鈕、欄位、開關審核（8）**
9. 觸控至少 44px 清單（續 #9）：列出不合格並修。
10. 每張表單只有一個主要按鈕（續 #10）。
11. 非基金數字欄位（體重、次數、份量、週期）一律 `type=text`＋`inputmode`（續 #14）。基金欄位歸 Codex。
12. 日常觀察批次表單的時間欄位：與快選時間不重複。
13. 用藥表單的必填與「可略過」標示與第 1 輪一致。
14. 例行照護「暫停」開關的狀態文字（暫停中／進行中）。
15. 搜尋入口在合併頁以外（健康、設定）是否找得到（社群回饋 4）。
16. 文案：異常快記、帶入上次、順手記錄的英文（Codex）。

**C. 新功能（7）**
17. 異常快記：先選發生什麼，對應表單自動勾好，只在按儲存時寫入。✅ 第 1 批
18. 帶入上次：新增例行照護（同類）與用藥（之前用過的藥名、份量、時間；不帶日期）。✅ 第 1 批
19. 活動完成後「順手記錄 便便／尿尿」橫條（只開表單，不自動寫入；30 分鐘或換毛孩後消失）。✅ 第 1 批
20. 照護交接卡分享與複製：已存在（`careHandoff` → 分享／複製文字），加測試鎖住。✅ 第 1 批
21. 「距離上次便便／尿尿多久」顯示在今日快記的排泄格（社群回饋 5；只顯示，不提醒）。
22. 看診準備包可勾選「只看異常」（嘔吐、軟便、精神不好）。
23. 多毛孩：把同一筆例行照護「複製到其他毛孩」（社群回饋 2；先預覽再建立）。

**D. 全功能驗證（7）**
24. 113 支回歸＋R30 新檢查，每批推送前全過。✅ 第 1 批
25. 5 個分頁、主要表單在 390／320、淺色／深色截圖比對。
26. 全站逐一點擊巡檢（續 #26）。
27. 多毛孩切換後各頁狀態重置（續 #27），含新橫條與分層開合。
28. 備份往返（Codex）：首頁顯示設定、小工具資料納入 ZIP。
29. 鍵盤與螢幕閱讀器：新元件的焦點順序與狀態公告（續 #29）。
30. 示範腳本加入第 2 輪新功能場景（影片在第 5 輪後才錄）。

### 第 2 輪結果（Claude，11/25）
- **完成（第 2 批）**：3（320px：心情與常見膠囊不斷字、用藥時間改兩欄、搜尋日期膠囊 44px 寬）、4（新元件 20 組配色對比全 ≥4.5:1，探針不改檔）、5（改為**縮小下次回診卡**而非兩欄：兩欄會打破「釘選列必須是首頁第一個元素」的既有測試）、6、7（設定分組 16／12／8）、8（已在健康頁頂端，加測試）、9（設定面板按鈕全 ≥44px）、10（用藥表單「最近用過」合成一排：點既有「最近」藥名也帶回份量／時間／頻率，開始日仍是今天）、11（非基金數字欄位擋滾輪與 e／+，保留 `type=number` 驗證）、12、13（驗證：時間欄只有一個；藥名必填）、14（暫停開關顯示「進行中／暫停中」）、15（健康頁首與設定都有「搜尋所有紀錄」）、21（排泄格顯示「上次：便便 3 小時前・尿尿 1 天前」，只顯示不提醒）、22（看診準備包「只列和平常不同的觀察」，取消勾選還原全文；沒記錄不代表正常）、23（例行照護「複製到其他毛孩」：先預覽、勾選才建立、同名略過、完成紀錄不複製）、27（換毛孩後排泄時間與活動橫條跟著換）。
- **部分**：25 只截了健康／例行照護／看診準備包／用藥在 390 與 320（淺色），深色與 5 個分頁全套未截；29 只確認新按鈕有 aria-label、暫停狀態文字對螢幕閱讀器隱藏（開關本身仍是 `role=switch`），未做完整焦點順序巡檢。
- **未做**：30 示範腳本（影片照計畫第 5 輪後才錄）；16、28 歸 Codex。
- **接手補修（容器重啟後）**：
  - 320px 首頁「＋記一筆」靜止時會蓋住待辦的「待吃藥」按鈕：已修，按鈕在窄螢幕改到下一行靠左，並加 R30 檢查「靜止時不蓋住首頁任何按鈕」。
  - 健康頁頁首搜尋鈕外框對比 1.96:1：已修，改成 ≥3:1。
  - 日期快捷鍵在 320px 會溢出 3px：已修，最小寬度改為不超過欄寬。
