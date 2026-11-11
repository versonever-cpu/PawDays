# Claude 11項功能獨立QA與待驗收（2026-11-09）

初稿由GPT的獨立唯讀QA代理撰寫。下方歷史審查先只讀原始碼／CI中繼資料；其後root取得工作板精確鎖，再由修正代理套用前端防護並補專屬測試。未修改正式服務；瀏覽器審批用量限制到期後才按正常審批重跑。

## 核對版本與實際證據

- 2026-11-09 20:33台灣時間透過GitHub連接器讀取develop：`features/claude-market-care.js` blob **0ead350ae22cd8a46f91249d38956fbc6cc81600**；不是本機仍含0ee舊版的快照。
- `tests/test_record_delete.py` blob **b44f34c2f615e5786c9ae9b9432f8a13cfd7adf5**尚無`claude_market_care_cases.py`呼叫；現行CI在Chromium、WebKit兩組均執行test_record_delete。只要root加上專屬fixture呼叫，即會跟隨兩引擎執行；現有fixture不會因位於fixtures目錄而自動被執行。
- 已獨立讀GitHub jobs API：[run 42615153570](https://github.com/versonever-cpu/PawDays/actions/runs/42615153570) 的browser-smoke job **129153072180**及Safari-engine job **129153072724**，均為completed／success。這證明該次既有工作成功，**不代表尚未接線的11項專屬fixture已跑過，也不代表真機或正式雲端已驗收**。
- Claude工作板記載該run對應5d33af4；本代理未把工作板敘述替代其他尚未查核的端對端證據。
- 專屬fixture已有假雲端文件CRUD、TTL120、revision衝突、部分到期、範本、同名提醒、今天／全部毛孩、假linkIdentity、自己一鍵復原及家人確認兩分支；仍需root在接線後取得實際兩引擎結果。

## 優先問題

| ID | 優先 | 當前證據與範圍 | 建議與驗收 |
|---|---|---|---|
| CQ-01 | P0 | 最新`mcCloudDocAction`在讀清單、簽名網址後，直接用先前pet／document開modal；未比對開始時帳號、毛孩、modal/view序號。程式碼約59–76行。**靜態確認缺guard，未實際重現最新版**。 | 延遲createSignedUrl，切換帳號／毛孩／關閉畫面，晚到成功與失敗均不得重開舊文件或顯示A的私密URL／名稱；所有await後檢查原scope＋pet＋view，真點下載連結亦綁來源。 |
| CQ-02 | P0 | `mcCloudDocSubmit`以currentPet與表單值起始，await getClient／清單／file bytes／upload／insert間未重驗原帳號、毛孩、form存活、輸入版本。上傳路徑在await後讀動態meta.user.id。約87–113行。**靜態風險，未實際重現最新版**。 | 表單開啟或提交時固定owner/pet/scope／view與所選File；每次await後、每次寫入前重驗。A選檔後切B不能把A檔案用B身分上傳。已開始的請求晚完成時不得在B顯示成功或另開A畫面。 |
| CQ-03 | P0 | 舊0ee已由root真Chromium重現「開撤銷確認→另一操作移除log→按Undo卻新增taken」。最新版只在**雲端其他家人**記錄時開確認，自己／guest已恢復一鍵；最新mcDoseUndo約257行仍只解析action/slot→close→呼叫原toggle，未存或核對原log ID／status／scope。**最新版家人分支待實測；不能把舊guest重現直接稱為最新版重現**。 | 確認時只對當初顯示的同一筆taken執行撤銷；ID、status、版本／時間、記錄者、帳號／毛孩或日期已變，一律停止，不走「缺log就新增given」分支。另測兩人同時撤銷的後端條件刪除／CAS；僅前端檢查不能宣稱解決伺服器競爭。 |
| CQ-04 | P1 | 最新mcDoseUndo先close原確認再呼叫base；未保存原完整待辦sheet session／scroll／焦點。mcClose為通用close，家人確認的Keep也未保存返回來源。**靜態缺少還原流程；舊版改動所有撤銷時root的keyboard案例失敗，不把它當最新家人分支已重現**。 | 在完整待辦表／健康／首頁以鍵盤開家人確認，取消／保留／成功後回正確原列表與對應按鈕，保持列表捲動。await期間換帳號／毛孩或新畫面不能被舊還原蓋掉。 |
| CQ-05 | P1 | insert失敗後`storage.remove`的回傳error未檢查，catch亦被忽略，但錯誤固定說「已移除剛上傳的檔案」。約110–111行。**靜態確認訊息過度承諾，未實測失敗清理**。 | 只有確認remove成功才說已移除；失敗／換帳號時顯示待清理且不刪他帳號資料。用假remove返回error及reject兩種驗證，不得抹掉原始保存錯誤與草稿。 |
| CQ-06 | P1 | mcState.docs為以scope/pet分組的長存Map，未見帳號變更時清掉舊scope資料；晚到mcLoadDocs亦無scope回應核對。**靜態風險**。 | 登出／換帳號清除舊私密metadata與pending狀態；晚到A讀取不能重新填入A快取或重畫B。來源不可僅靠UI目前沒顯示就判定隔離完成。 |
| CQ-07 | P1 | 專屬11項fixture未接CI；現有假雲端案例未覆蓋上述晚到／換帳號／已移除log／清理失敗。 | root接入test_record_delete與sync快檢，保留所有舊斷言，加入本表正常與失敗流程，分別取得Chromium／WebKit結果。 |

## 11項功能的驗收邊界

| # | 程式／假資料fixture所示能力 | 尚需證據 |
|---|---|---|
| 1 雲端文件 | owner-only頁、選PDF／照片、簽名URL120秒、revision編輯、二次刪除、清理呼叫 | 專屬fixture兩引擎；CQ-01/02/05/06；正式合成PDF上傳與原檔讀回；iPhone Safari開啟 |
| 2 到期欄位 | cloud expires_on／guest本機對照；日期先後檢查 | 雲端寫入／讀回與guest備份攜帶契約分開；實際格式與舊資料兼容 |
| 3 到期提醒 | 30日內／過期首頁旗標 | 重開後與不同日期／時區；只是App內顯示，不能稱背景推播送達 |
| 4 家人撤銷確認 | 當前版只other-family cloud taken確認，自己一鍵 | CQ-03/04；最新版家人競爭與焦點；兩真帳號 |
| 5 今日紀錄 | 已載入記錄、時間、記錄者的排序 | 未填時間與不同來源語意、沒有載齊時不假稱完整；真共享 |
| 6 同名提醒 | 第一次提醒、再次確定建立 | 原文／大小寫／Unicode、重試及配額失敗保留輸入；不可硬合併同名不同寵 |
| 7 追蹤範本 | 只預填名稱／單位，未自動設健康正常範圍 | 各範本實填／儲存、版本與舊資料；不是診斷或劑量指引 |
| 8 接下來 | 已載入用藥／照護／回診／文件的整理 | 過期／暫停／未知安排與時區；不能把計畫當已完成 |
| 9 資料承諾 | 本機頁與免費匯出入口 | 方案限制／升降級不擋出口的真回歸；法律文字不是技術備份保證 |
| 10 全部毛孩 | 各寵已載入數量與切換 | 同名／同日、多毛孩隔離及雲端載入不完整；跨帳號重開 |
| 11 Google連結 | 假linkIdentity呼叫與身分清單 | manual linking設定回讀；實際OAuth同意／取消／既有另一帳號衝突；不可把假client當Google往返成功 |

## 使用者最新授權與尚未完成項目

使用者已明確同意開啟外洩密碼防護與手動帳號綁定，root負責讀／改／回讀精確兩個設定，本代理沒有做外部變更。設定已啟用與功能端對端驗收是不同證據。

| 項目 | 目前本代理可證明 | 完成條件 |
|---|---|---|
| 外洩密碼防護 | 已取得明確授權；未讀後台實值 | 回讀enabled，再用經授權隔離測試帳號驗拒絕已外洩密碼／可用新密碼，不在聊天或repo存密碼 |
| 手動帳號綁定 | 持有人回報已開啟並保存；App有按鈕與假client案例，未獨立讀回後台實值 | 回讀enabled，真Google往返＋同uid多身分＋取消／衝突不改原帳號 |
| 正式PDF與iPhone | 未完成 | 授權的合成PDF、私有物件與metadata逐項讀回；iPhone Safari／Files實機驗收；清理須有明確授權及可核對範圍 |
| iPhone背景推播 | 未完成 | 真iPhone安裝與同意、App進背景／鎖屏實際接收；UI設定／模擬SW不能替代送達 |
| 兩真帳號隔離 | 未完成 | A/B各自與共享寵的Auth／table／Storage／簽名URL／撤權後快取端對端；不得用管理權限測試替代RLS |
| Supabase每日備份 | 未完成 | 唯讀查方案／最近備份時間與成功狀態／保留期／可恢復範圍；不因頁面有備份開關就宣稱資料可還原，也不擅自啟用付費方案 |

原生iPhone／正式帳號／雲端原檔／真正Google授權及備份恢復均未由本代理操作，不能列為已通過。對照177主清單時只補證據與未完成項，不因CI綠就勾整個模組。

## 僅供互審的修正草案

另附`patches/codex-market-care-review-20261109.patch`（若存在）：針對上述source blob的建議，不代表已套用或已驗證。root與Claude先比對最新develop、領取精確函式範圍，再整合／產生app副本／重跑全部受影響正常與失敗流程。前端snapshot guard不能替代伺服器RLS或原子條件撤銷。

## 已套用的前端修正與回歸範圍

- `mcOrigin`固定帳號、毛孩、畫面序號、分頁與帳號世代。切換A→B→A仍使舊回應失效；雲端文件快取在帳號世代變更時清除。
- 文件清單／簽名連結／刪除在await前後檢查來源；私密sheet帶來源，真正點開連結也重新核對，帳號或毛孩變更會關閉舊私密sheet。
- 雲端表單固定原owner、pet、輸入快照及File物件；更改欄位、同名同大小但不同File、關閉或換帳號後不發出下一筆上傳／insert。已經送出的upload不能由前端收回，需後端孤立物件核對；不在替換帳號下發出清理寫入。
- 失敗insert後檢查Storage remove的error，不再一律聲稱檔案已移除；刪除流程也檢查cleanup-confirm RPC error，未確認時明說待核對。
- 家人給藥確認固定原log ID、狀態、記錄者、日期、時段、revision與時間；失效時停止原toggle，避免缺log分支新增taken。自己／guest仍保留一鍵復原。Keep、X、Escape、背景取消回到原完整待辦session與完成區展開狀態、焦點。後端跨裝置條件刪除／CAS仍屬未驗收限制。
- Google綁定先固定來源，傳`skipBrowserRedirect:true`避免SDK在await回傳前自動跳頁；回應後重驗原帳號／畫面，驗HTTPS與無URL帳密才發出明確導頁。沒有毛孩的雲端帳號也可顯示與使用綁定入口。假導頁不等於真正Google授權。

`tests/fixtures/claude_market_care_cases.py`保留11項正常與失敗流程，使用`pawdays-synthetic-acceptance.pdf`真實可讀的一頁合成PDF；末尾呼叫`claude_market_care_races.py`，最新整合涵蓋26組延遲回應／實際控制項案例：簽名URL關閉、換寵、換帳號、晚到錯誤；準備期改輸入、換帳號、替換同屬性File；upload在途換帳號；清理失敗文字；四種家人紀錄失效；Keep／X／Escape／背景回待辦；Google準備期換帳號、回應期換帳號或關閉、非HTTPS拒絕及零毛孩帳號。

執行狀態：11/11整合最新develop後，兩引擎專屬測試均已完成並通過，詳見下節；正式Auth、iPhone與雲端PDF驗收仍未完成。


## 2026-11-11 最新develop整合與本機實測

整合基準為`44043ca`（保留最新develop `d5c5f51` 的基金與Claude用品／年齡／常用品修正）。五處market-care衝突採局部三方整合，不以舊檔覆蓋；保留用品到期的`supNextExpiry`與`supplyOpen`掛點、最新近期待辦標籤。

- 原來源世代／表單／File／畫面防護、Google手動導向與零毛孩帳號、家人原log指紋核對皆保留。
- 合併後移除上傳分支中無對應定義的舊`still()`／`changed()`呼叫。帳號變更後不再用替換帳號發出insert或cleanup，已開始upload的孤立原檔仍需後端核對。
- `mcRemoved`同時要求Storage沒有error且回傳非空移除結果。insert失敗清理與刪除都採同一判定；刪除再核對cleanup-confirm RPC error。不把空結果或RPC失敗說成完全清理，也不宣稱尚未驗證的背景重試必會執行。
- 假client補正真實Storage回應形狀；每個案例重設mock狀態。新增失敗insert清理的error／空結果／reject，以及刪除原檔空結果／確認RPC error，合併後共26組競態與控制項案例。

實際命令為`PAWDAYS_BROWSER=chromium|webkit python -u tests/fixtures/claude_market_care_cases.py`（搭配既有隔離Playwright環境）。兩引擎各自exit 0：原11功能的正常／錯誤表單流程、有效單頁合成PDF、CQ01/02/05、自己一鍵／家人確認、英文、假Google清單／導向，以及26/26延遲回應與實際控制項案例全部通過；兩引擎皆無pageerror。這是本機假服務測試，沒有啟動GitHub Actions或操作正式資料。

受測market-care來源SHA256：`0181a4d1d01ed2a0aa46a9337f7cbb09ecf9a8fa3ca43a4c9689f65a6271778d`。測試站複製當時App SHA256：`63fce87b7a5d129c8acf8a85db1e543dcb323d0e116c42bfca4abf96dcf1a9a3`；之後P4等新增產生區塊若改App，仍需root的最終整合回歸。

完整本機輸出保留於`/workspace/work/market-care-merged-20261111-chromium.log`與`/workspace/work/market-care-merged-20261111-webkit.log`。真Google往返、真兩帳號RLS、iPhone Safari／背景推播／麥克風、每日備份與雲端原檔清理仍未由本輪證明。
