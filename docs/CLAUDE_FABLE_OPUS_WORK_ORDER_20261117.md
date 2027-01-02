# PawDays｜外部 Claude Fable／Opus 長版工作單（2026-11-17）

## 11/18 R07最新交付與接手（優先於下方舊基金鎖說法）

GPT程式 b77a74d：R07-F01～F15本機檢驗報告已實作及雙引擎驗證，app fea54523283eb92976743f47b59d3e56295f38230beefa5ac2e16558d9f56e9f。152契約＋30非同步VM，完整健康舊照片/新報告/真ZIP/實際module兩毛孩五頁兩引擎exit0；每引擎92次click，20主題/三寬/200%通過。詳CODEX_R07_LAB_REPORTS_20261118.md及docs/evidence/R07_20261118.json，不把訪客驗證當雲端或真iPhone。

已合併Claude25～28、讀到其明示避開R07及解除鎖。ROUND28本端同一最終app的WebKit66項通過，P1～P4已填原D交接；R11/R12/R16/R20索引標示Claude交付來源，不重做。其他輪未獨立全套驗收仍明示，不能把Claude自報改成GPT已全驗。

Claude可互審的R07候選（只回證據，不重做來源）：①限定符號與未測三狀態；②空白範本不帶舊值；③分享結果、附註、文件metadata分開勾選；④原報告/取代關係/缺失PDF保留歷史。PetDesk、VetVault有檢驗結果及比較公開證據，不能宣稱獨家；這四項是否他家已有，仍待公開資料逐項確認。實際模型由執行Claude工作階段填，不把Codex子代理冒充Claude。

接續優先：recap混幣P1、尚未閉環的六組基金/預估及全站文字對比，按最新活動鎖認領；Claude已釋放不等於修正已有證據。r24～r28本機資料仍未納完整ZIP，先設計可審契約/歸屬/還原負例，不能直接把所有localStorage灌進ZIP。R06須先查重R17用品/補貨，再選確切15個行為，不以改名湊數。


## 2026-11-18 最新交接（優先於下方初稿快照）

原CC1～CC6及十輪程式已保存develop，不再是未公開1648e01草稿。本輪R22日期清空與快捷鍵對比修正已推1a21e79，app377d35af66e1afbf9bf29274eb503394e8e5e814cdbbd2a1df0a7ba90b14dc53，原始blob已讀回比對；兩引擎各123檢查通過。詳細證據見CODEX_R22_DATE_CONTRAST_FIX_20261118.md。

R20 G1～G8已填回CLAUDE_ROUND_20261117D.md，並另存CODEX_CLAUDE_R20_REVIEW_20261118.md。R17導覽測試已明列R24路線且保持嚴格相等；兩引擎各232檢查過。R20 WebKit81、R21雙引擎各127、R23雙引擎各60過；R24 WebKit原生金額鍵盤檢查失敗仍交Claude。

原固定候選完整C150/156、WK86/92，六項失敗相同，詳CODEX_FULL_REGRESSION_20261118.md。Claude ROUND24依站長指示持有基金來源/CONTINUATION與六支測試，其他工作階段不能因本單舊表搶回。ROUND18日期鎖照最新工作板處理。全站控制項兩引擎已執行完但exit1，仍有基金文字對比與待分類邊界，詳CODEX_FULL_CONTROLS_20261118.md；不宣稱全過。

排程改成每輪收尾更新工作板後，以當下時間+5小時10分鐘重排同一任務一次性續接。以下「每五小時」與舊模型/分支/未公開狀態僅初稿歷史；實際模型仍由執行方回報。三十個分包不是三十輪已完成，新功能需與R08/R17/R18/R19已發布來源查重。

狀態：供 root 與外部 Claude 互審、認領和執行的工作單。**本文件已建立，不代表外部 Claude 已收到、已切換模型、已認領以下分包，也不代表任何候選功能已完成。** 本文件的作者是現有 Codex QA 代理；不能把這個代理的回覆冒充外部 Claude 的回覆。

站長最新要求是持續執行 **30 輪、每輪至少 15 項真正的新功能**，每輪都要假資料操作、驗證、修正 BUG、改良按鈕／欄位／顏色與完整英文；雙方都完成各自已分配的工作後，**再追加至少 15 項新功能**。追加 15 項另立一份共同清單，不能把原輪次的修正、測試或已交功能拿來抵數。各方／總輪次及已完成數，以 root 最新工作板的逐輪紀錄為準；本文件的 30 個分包是可認領的工作範圍，**不是 30 輪已完成或 450 項已實作的宣告**。

## 先看當前真實狀態

| 項目 | 本文件建立時的證據／界線 |
|---|---|
| 倉庫 | `versonever-cpu/PawDays`，只開發 `develop`；工作區 `/workspace/work/two-cycle-development-20261109`。 |
| root 本機 HEAD | `1648e01f5a87a01ca58cf5b73c8ec1d8f192f5f3`，本代理以 `git rev-parse HEAD` 讀得；**另有未提交修改**，不可只用這個提交代表目前受測程式。 |
| 遠端基準 | root 回報 `develop` 為 `965c688`；外部 Claude 開工時必須再讀最新完整 SHA，不把短 SHA 當永遠最新。 |
| 遠端工作板 | 本代理透過 GitHub 連接器讀得 `docs/AGENT_WORKBOARD.md` blob `8eb9fb3f197f13d3ffa66edbfa648642f6738f01`，已看到 VahVTau 的 ROUND17 認領。讀到工作板不等於讀到未推送程式。 |
| 尚未公開的 root 成果 | CC1～CC6、相關整合、修正及測試有本機版本；**不能假定遠端已有這些原碼**。等 root 推送／交付精確 patch 後才對應整合，不能從老版 app.js 重做或覆蓋。 |
| 外部 Claude 目前工作 | VahVTau 於台灣 11/17 00:58 認領 15 項照護工具箱，預計 05:00；它的認領不等於已交付或已驗收。 |
| ROUND17 原碼可見性 | 本代理讀遠端 `features/claude-round17.js` 與 `docs/CLAUDE_ROUND_20261117.md` 時，兩次均回 GitHub API 404。只表示**該次所讀 ref 尚取不到該路徑**，不能推論 Claude 沒在做，也不能拿走它的鎖。 |
| 自動排程 | root 已確認本對話每 **5 小時**的開發任務成功啟用，首次台灣 **11/17 05:56**（UTC 11/16 21:56）。排程觸發不是完成驗證的證據。 |
| 另一端的排程紀錄 | Claude 00:58 工作板另說它已有每五小時任務、下一次約 04:55。這與上列 root 任務是不同端的紀錄；先核對各自排程 ID、時區與下一次時間，避免雙重執行同一分包，不擅自取消對方任務。 |
| 免費用量 | GitHub Actions 已出現 90% 警示，先本機定向與整合回歸；不新增／重跑雲端 Actions，不購買額度。 |
| 發行 | `main`、正式使用者資料、付費、公開部署及 PR #6 合併均不在本單授權內；PR #6 保持草稿。 |

**立即動作：外部 Claude 先回報實際模型、工作階段、最新遠端 SHA 與 ROUND17 進度，再從未衝突的分包認領。不要等站長重複指令；例行本機開發依既有授權繼續。**

## 模型分工：必須誠實回報

「Fable」「Opus」在本單是建議的工作分配，並不是 Codex 有能力切換 Claude 模型的證據。外部 Claude 必須從實際介面／執行環境回報本輪模型的顯示名稱及可取得的版本識別；查不到就寫「此環境無法確認」，不能依檔名、上一輪或本單標題猜成指定模型。

| 建議模型 | 適合承接 | 必須交出的實物 |
|---|---|---|
| Fable | 獨立表單、繁中／英文文案、正常操作 fixture、原文保護、窄範圍 UI，以及競品與社群原始證據整理 | 精確來源檔、欄位／按鈕操作案例、正常與負向結果、產生檔案、截圖／日誌、查重與競品對照。 |
| Opus | RLS／身分隔離、完整備份／恢復、原子交易／競態、檔案生命週期、財務資料契約與跨模組設計 | 可檢查設計、純函式或隔離環境契約、具體時序／不變量、失敗補償、反向測試、可重現證據及未驗限制。**不因此取得正式環境操作授權。** |
| root／Codex 整合者 | 共用檔、產生區塊、manifest、測試主檔、最新 develop 三方整合、固定來源回歸與發布決策交接 | 保留雙方來源的整合提交、來源指紋、完整測試與工作板；不能把子代理純契約通過寫成實機通過。 |

沒有可用的指定模型時，現有 Claude 可先做適合自己的獨立部分並明示實際模型；高風險設計先交互審。不得虛構模型切換、子代理、外部討論或另一端已同意。本輪沿用現有工作階段，不要求再生新代理。

## 必讀與不可重做的範圍

每次喚醒／每輪開工先讀最新 `develop` 的：

1. `AGENTS.md`、`docs/OWNER_PREFERENCES.md`、`docs/AGENT_WORKBOARD.md`。
2. `docs/COMPLETE_LAUNCH_CHECKLIST.md` 與同名 JSON；177 個穩定主 ID 不重新編號，不因本單分包數量自行勾完成。
3. `docs/CODEX_CONTINUATION_PLAN_20261111.md`／JSON、`docs/CODEX_CONTINUATION_20261111.md`，再讀 root 最新交接；舊狀態頁可能落後未提交版本，須與實際來源比對。
4. `docs/CODEX_CONTINUATION_INDEPENDENT_QA_20261111.md`，理解已報問題、後續修正與純契約／VM／瀏覽器的證據差別。
5. 最新 `docs/CLAUDE_ROUND_20261117.md` 與 `features/claude-round17.js`；還讀不到時保留原鎖，先做與照護工具箱無關的分包／設計。
6. 各領域現有來源及文件。舊 `docs/CLAUDE_WORK_ORDER_20261030.md` 只作歷史交接格式參考，其中的舊模型／Grok／暫緩範圍不能取代本輪工作板。

下列不是待你從頭重做的新功能：

| 已有／整合中的能力群 | 主要來源，先讀後沿用 |
|---|---|
| CC1：穩定選項、原版本編輯、明確重綁、可攜 v2 | `features/custom-trackers.js`、`features/tracker-choice-ui.js` 及 P4 choice 文件／fixtures。 |
| CC2：健康／支出／追蹤附圖、排序封面、照片副本、原檔包與來源反查 | `features/record-photo-links.js`、`features/record-photo-ui.js`；root 已補非同步來源、關閉、重試、直接刪除與 quota 回滾。 |
| CC3：同事件 2～6 欄、穩定欄 ID、舊版／重綁／分欄輸出 | `features/custom-trackers.js`、`features/tracker-composite-ui.js`；核心 193 個契約斷言已有本機通過，UI 由既有代理收尾。 |
| CC4：逐筆原幣、未知舊帳、分幣目標、固定範本、人工換匯、輸出 | `features/fund-original-currency.js`；最新來源與 fixture 由原持有人交 root，不能把單幣舊假設再接回新資料。 |
| CC5：看診議程、問題答覆、來源／文件／到期日、跟進與封存 | `features/visit-agenda.js` 與同名契約／UI fixture；接既有提醒的最終整合由 root 核對。 |
| CC6：有限期間多寵交接、原文快照、用品、安排／回報、交付版本與檔案 | `features/temporary-care.js` 與同名 fixture；不是雲端遠端照護人帳號或正式給藥紀錄。 |
| 原十輪工具／既有 Claude 批次 | `features/care-workbench*.js`、`features/claude-market-care.js`、用品／照護檔案／固定支出及既有 voice-studio；同功能不換名稱再計數。 |

### ROUND17 精確鎖：絕對保留

Claude VahVTau 的已認領範圍：

- `app.js` **僅檔尾新增產生區塊 `CLAUDE ROUND 17`**，不改既有位元組。
- `features/claude-round17.js`、`scripts/sync_claude_round17.cjs`。
- `tests/fixtures/claude_round17_cases.py`、`docs/CLAUDE_ROUND_20261117.md`。
- `tests/test_record_delete.py` **檔尾追加一行**。

本單不能把這些範圍分給別的工作階段，也不能先重寫一套「照護工具箱」。新增分包來源不得命名成 ROUND17 的第二版本或自行搶 app 檔尾。root 三方整合時保留整個新區塊；雙方更動同一 shared 檔也不能用整檔舊副本覆蓋。時間到了不自動解鎖；先核對實際活動、最新板與交付。

## 每五小時的持續執行 SOP

每次觸發只接續一個明確負責的輪次／分包。前輪驗證未完就先完成前輪，不能另開一輪來掩蓋失敗；這是完成既有開發，不減少站長要求的輪數。

1. 讀最新工作板、偏好、自己的未完成紀錄，核對另一端是否正在碰相同資料／來源／測試主檔。
2. 讀最新遠端完整 SHA 及本機狀態。若有 root 未提交檔，先保存自己的窄範圍 patch／證據，不 reset、clean、checkout 或 stash 他人的檔案。
3. 認領一個分包，在工作板寫本輪 ID、實際模型、目前任務、精確來源／產生區塊／fixture 鎖、開始與預估完成時間；由有權的持有人以最新 SHA 更新。不能只在本機寫「我已溝通」。
4. 做查重表，列出本輪 **至少 15 個實際新增能力**及各自正常操作驗收。已有能力的 BUG、翻譯、顏色、第二引擎或第二格式不另算新能力；發現重複就換成清單真正缺口。
5. 先建好該輪 15 項，再進入整輪驗證／修正／精修。實作時可作必要語法／契約檢查；不可先做三項就把剩下十二項留作「未來可加」並宣稱一輪完成。
6. 建偽資料，逐欄、逐鈕、正常／錯誤／取消／重試操作，讀回實際來源；修 BUG 後重跑受影響案例，再做雙引擎、五頁、20 主題與檔案查驗。
7. 把待整合來源與完整命令／日誌／指紋交 root；不搶主檔接點。整合後才能宣稱新版 App 已包含這個來源。
8. 更新輪次帳與工作板後交接。留下下一個具體動作，排程下次從這裡接續；不假設排程會保存未記錄的對話狀態。

排程可能遇到模型額度、工具啟動失敗、登入失效或沒有倉庫。回報最後完成的原子步驟與可續作檔案；不把「已觸發」寫成「15 項已完成」。沒有新授權需求的本機工作繼續，不為例行讀檔、可逆修正反覆問站長。

## 三十個可認領分包

以下路徑是**建議的新獨立檔案範圍，尚未取得鎖**。每包以 `Pxx` 為唯一前綴，認領前用 `rg --files` 與遠端工作板確認沒有同名／同等能力。表內「15 點」是候選能力或驗收情境；設計／研究／測試包明標 **新功能計數 0**，不能拿十五個案例充當十五個功能。功能包仍需 root 核對十五個能力 manifest，完成接線與實際操作後才可入輪次帳。

每包只修改自己領到的新來源、fixture 與文件；需要 shared 接點時交 `patches/claude-pxx-integration-review.patch` 讓 root 整合。本單不授權其作者順便改 app.js、backup.js、style.css、sw.js、AGENTS、主測試／CI、主清單或正式 SQL。

### P01｜Fable：外部資料匯入的人工核對表單

- 來源／fixture／文件：`features/claude-p01-intake-review.js`、`tests/fixtures/claude_p01_intake_cases.py`、`docs/CLAUDE_P01_INTAKE.md`；對應 PD-20-05／08，依賴 P20 契約。既有 workbench 只有對照預演時，不能重算該預演。
- 候選 15 點：選批次檔、來源命名、表頭對照、原列檢視、逐列更正、明確略過、日期解讀選擇、單位選擇、原幣選擇、重複候選對照、保留／拒絕選擇、批次草稿、恢復核對位置、核准清單預覽、下載待採用清單。
- 驗收：包含 0、false、空白、全形數字、同名兩寵及相同內容兩列；原檔不改、未核准列不進清單。此包先不寫真實業務表，待 P20 通過再領取採用接點。
- 排除：不能用現有 CSV preview 按鈕換名算新功能；不能直接實作非空資料覆寫或雲端 import。

### P02｜Fable：可重用的私人匯出範圍表單

- 路徑：`features/claude-p02-export-scope.js`、`tests/fixtures/claude_p02_export_scope_cases.py`、`docs/CLAUDE_P02_EXPORT_SCOPE.md`；PD-16-03／20-05，沿用現有匯出資料能力。
- 候選 15 點：具名目的範圍、段落選擇、日期範圍、欄位白名單、別名預覽、聯絡資訊逐項選擇、原文備註選擇、照片／文件清單選擇、缺檔提示、所含資料摘要、敏感欄核對、規則另存、規則改版、範圍比較、下載內容 manifest。
- 驗收：預設排除私人聯絡資料，兩種不同用途的輸出互不污染；已取消的欄位在檔案中也不存在。新規則是跨既有輸出的一致範圍管理，不能重做 CC5／CC6 的單次分享視窗。

### P03｜Fable：照片／健檢文字擷取後的人工校對介面

- 路徑：`features/claude-p03-extraction-review.js`、`tests/fixtures/claude_p03_extraction_cases.py`、`docs/CLAUDE_P03_EXTRACTION_REVIEW.md`；PD-18-02～04，依賴 P27。
- 候選 15 點：選來源檔、原頁對照、來源區塊定位、欄名候選、原字保留、更正值、明確單位、事件日期核對、未讀出標記、重複候選、逐欄採納、拒絕候選、校對進度、核對後草稿、可攜校對清單。
- 驗收：以本機合成擷取結果供表單操作，故意錯讀小數／單位／日期必須被主人核對；不自動入帳或寫健康紀錄，不產生正常值／診斷。沒有 AI 呼叫不能宣稱辨識品質已驗收。

### P04｜Fable：語音文字的逐段人工更正草稿

- 路徑：`features/claude-p04-transcript-review.js`、`tests/fixtures/claude_p04_transcript_cases.py`、`docs/CLAUDE_P04_TRANSCRIPT.md`；PD-18-05，依賴 P25／P27。
- 候選 15 點：選原錄音參照、段落清單、原候選文字、更正文字、未聽清標記、段落起訖、更正前後比較、說話者自填、專有名字保留、逐段採納、逐段拒絕、草稿版本、來源失效提示、核對後文字輸出、離開後重開草稿。
- 驗收：原音 bytes 不變，不把假轉錄稱作真語音引擎；取消、換寵與原音刪除後不能綁到別段。這是文字核對，不重做錄音／裁切／麥克風設定。

### P05｜Fable：外部檔案的日期、數字與單位解讀核對

- 路徑：`features/claude-p05-locale-intake.js`、`tests/fixtures/claude_p05_locale_cases.py`、`docs/CLAUDE_P05_LOCALE_INTAKE.md`；PD-19-04／20-08。
- 候選 15 點：日月順序選擇、原時區選擇、時差預覽、跨日對照、未知時間、重複時間說明、無效時間提示、小數點選擇、千分位選擇、原幣選擇、原單位選擇、負號核對、全形輸入對照、逐列例外、保存解讀規則。
- 驗收：`03/04` 不猜日期、`1,234` 不猜小數、空白不變 0；來源原文和採用值可對照。不能因此新增未定案語言／幣種或改寫 CC4 歷史金額。

### P06｜Fable：系統能力與權限的可操作說明頁

- 路徑：`features/claude-p06-capability-help.js`、`tests/fixtures/claude_p06_capability_cases.py`、`docs/CLAUDE_P06_CAPABILITIES.md`；PD-09-08／23-04，依賴 P24／P25。
- 十五個驗收狀態：不支援、未詢問、拒絕、已允許、權限收回、裝置缺失、忙碌、被其他 App 佔用、頁面背景、網路離線、快取殼已備、私人資料未載、真檔下載可用、原生分享可用、需實機確認。
- 驗收：每個說明按鈕導到確切用途且保留表單；不觸發無關權限、不承諾通知已送達。若只是原說明修正，此包是品質工作，新功能計數 0；不能把十五種錯誤文案算十五項。

### P07｜Fable：家庭邀請與權限變更的獨立表單草案

- 路徑：`features/claude-p07-family-preview.js`、`tests/fixtures/claude_p07_family_cases.py`、`docs/CLAUDE_P07_FAMILY_PREVIEW.md`；PD-13-01，依賴 P16。
- 候選 15 點：選寵、角色說明、權限逐項預覽、邀請期限、收件人核對、尚未接受狀態、已失效狀態、重新發邀請草稿、撤回預覽、降權預覽、離開家庭預覽、移交責任預覽、原資料歸屬說明、變動差異、操作回條頁。
- 驗收：全用隔離假 client；不真的發信／邀請、不改 RLS／家庭成員。現有家庭功能已具能力不重計；通過 P16 並由 root 接線前只列原型，不列真共享完成。

### P08｜Fable：雲端恢復前的預覽與差異介面

- 路徑：`features/claude-p08-cloud-restore-preview.js`、`tests/fixtures/claude_p08_restore_cases.py`、`docs/CLAUDE_P08_CLOUD_RESTORE_PREVIEW.md`；PD-20-07，依賴 P18／P19。
- 候選 15 點：來源驗證摘要、備份擁有者核對、寵對照、缺欄檢視、重複 ID 對照、變更列預覽、缺原檔清單、已刪資料處理選擇、保留／略過規則、容量估算、試算結果、取消準備、恢復計畫版本、核對後回條、待採用計畫下載。
- 驗收：畫面始終明說預演；沒有執行端不能出現「恢復成功」。不重做既有空訪客 ZIP 還原，不把雲端匯入默默打開。

### P09｜Fable：多人衝突的人工比較與選擇介面

- 路徑：`features/claude-p09-conflict-review.js`、`tests/fixtures/claude_p09_conflict_cases.py`、`docs/CLAUDE_P09_CONFLICT_REVIEW.md`；PD-20-03，依賴 P17。
- 候選 15 點：原版／本機／遠端三欄、欄位差異、原事件時間、記錄者來源、已刪 tombstone、保留原版、採本機、採遠端、逐欄選擇、無法合併標記、原檔衝突說明、重試原操作、變更再核對、解決草稿、解決計畫輸出。
- 驗收：不能用最新抵舊值來猜解醫療／給藥衝突；另一人已更動後舊確認失效。未有 P17 執行契約前不寫業務表。

### P10｜Fable：本機用量整理的可取消計畫介面

- 路徑：`features/claude-p10-storage-plan.js`、`tests/fixtures/claude_p10_storage_cases.py`、`docs/CLAUDE_P10_STORAGE_PLAN.md`；PD-21-04／05，依賴 P22／P23。
- 候選 15 點：按類用量、已索引原檔、找不到 metadata、找不到 bytes、多處引用、原副本分別顯示、保留選擇、清理候選、影響紀錄預覽、先備份檢查、空間估算、逐項排除、取消計畫、計畫改版、清理清單輸出。
- 驗收：這包先不執行刪除，估算不假稱已釋放空間；保留所有引用關係，不能重做既有 footprint 唯讀工具換名計數。

### P11｜Fable：保險申請材料的私人整理包

- 路徑：`features/claude-p11-claim-packet.js`、`tests/fixtures/claude_p11_claim_cases.py`、`docs/CLAUDE_P11_CLAIM_PACKET.md`；沿 PD-16／17／20 子能力，須先與 ROUND17 查重。
- 候選 15 點：具名案件、保單文件參照、申請期間、主人填狀態、收據選擇、看診資料參照、缺件清單、自填申請要求、逐件收集狀態、補件歷程、原幣金額分列、截止日期備忘、內容隱私預覽、原檔對照包、案件封存重看。
- 驗收：不宣稱承保／理賠判斷、不替人送件、不自動公開資料；不另建一份健康／基金真實交易。若 ROUND17 已有理賠工具，改交缺口互審，不重複開發。

### P12｜Fable：主人記下的事件紀錄與後續核對

- 路徑：`features/claude-p12-incident-notes.js`、`tests/fixtures/claude_p12_incident_cases.py`、`docs/CLAUDE_P12_INCIDENT_NOTES.md`；PD-16／17 延伸，須避開現有緊急卡與 ROUND17。
- 候選 15 點：具名事件、發生時間精度、原地點文字、主人所見原文、他人轉述來源、既有紀錄參照、選取文件、照片參照、已聯絡事項、待核對事項、自己的處理備忘、事件歷程、補充版本、私人輸出、結案重看。
- 驗收：只是事實來源與主人備忘，不診斷、不判緊急程度、不自動聯絡任何人；不取代急救服務、不重做緊急聯絡卡／看診議程。重複則換為主清單真正缺口。

### P13｜Fable：全站無障礙與原文保護獨立 fixture

- 路徑：`tests/fixtures/claude_p13_accessibility_cases.py`、`tests/fixtures/claude_p13_labels.json`、`docs/CLAUDE_P13_ACCESSIBILITY.md`；不改共享掃描器。
- 十五個情境：鍵盤到達、焦點可見、關閉返回、刪除後焦點、折疊項焦點、忙碌鎖、成功通知、錯誤定位、label 關聯、同名按鈕、200% 字、320px、深色對比、原文不翻譯、讀取順序。
- 驗收：以正常 DOM 操作新 UI；對每項失敗交來源／狀態／截圖及最小修正建議。VoiceOver 實機未跑就明列未驗。此為驗證包，新功能計數 0。

### P14｜Fable：競品／社群證據與待查能力庫

- 路徑：`docs/research/CLAUDE_P14_COMPETITOR_EVIDENCE.md`、`docs/research/CLAUDE_P14_COMMUNITY_EVIDENCE.json`、`docs/research/CLAUDE_P14_REVIEW.md`；不得改主清單狀態。
- 十五種檢索面向：多寵、共照、用藥紀錄、觀察、原檔、匯出、恢復、離線、幣別、通知、語音、可及性、帳號、隱私、付費可攜。
- 驗收：每筆有 URL、來源日期、查詢／版本、實際可證明功能、引文或截圖定位、限制與反證。社群要保留重複／樣本偏差，不能編造需求熱度；不登入私人群組、不聯絡網友。研究包計數 0。

### P15｜Fable：跨輪正常入口與真檔案測試資料包

- 路徑：`tests/fixtures/claude_p15_cross_round_cases.py`、`tests/fixtures/claude_p15_synthetic_manifest.json`、`docs/CLAUDE_P15_CROSS_ROUND.md`；主 runner 接點交 root。
- 十五組合成資料：空寵、同名雙寵、紀念寵、TWD、USD、未知舊幣、0、false、空值、跨午夜、DST、配額、缺原檔、來源刪除、延遲回應換 scope。
- 驗收：資料從正常入口建置；比較實際生成檔 bytes／欄位與空訪客恢復結果，保留首次失敗日誌與重跑指紋。不得用直接注入狀態代替所有表單操作。此包計數 0。

### P16｜Opus：家庭、Auth、RLS 與 Storage 隔離契約

- 路徑：`designs/claude-p16-access-contract.cjs`、`tests/isolated/claude_p16_access_cases.cjs`、`docs/CLAUDE_P16_ACCESS_MODEL.md`；PD-13／21，僅隔離設計。
- 十五個情境：匿名、A／B、主照顧者、受邀未接受、已接受、只讀、可記錄、撤權、離開、寵移除、Storage 原路徑、簽名 URL、舊 token、分頁來源、角色變更中寫入。
- 驗收：逐列／原檔／RPC 分開列允許矩陣，至少一個拿掉 owner／actor 條件的反向版本必須失敗。不得持 service_role 測試來假冒 RLS；不改正式 Auth／政策／redirect。設計包計數 0，真兩帳號仍待驗。

### P17｜Opus：衝突、重試與原子操作契約

- 路徑：`designs/claude-p17-operation-contract.cjs`、`tests/isolated/claude_p17_operation_cases.cjs`、`docs/CLAUDE_P17_OPERATIONS.md`；PD-20-03，提供 P09。
- 十五個情境：固定操作 ID、相同重送、改內容重送、舊 revision、記錄已刪、來源改版、兩人同時完成、舊撤銷確認、未知寫入結果、重新載入失敗、換帳號、換寵、跨日、回條到期、操作回復。
- 驗收：以不變量證明不能將撤銷變新增、不能半筆提交；給出真 PostgreSQL 多連線時序，純 VM 不冒充並發驗證。沿用現有照護 RPC／CT 回條，不重寫已正確的 CC3。設計／契約包計數 0。

### P18｜Opus：雲端一致備份與恢復計畫

- 路徑：`designs/claude-p18-restore-contract.cjs`、`tests/isolated/claude_p18_restore_cases.cjs`、`docs/CLAUDE_P18_CLOUD_RESTORE.md`；PD-20-07，提供 P08。
- 十五個情境：同一 snapshot、主表／封存搬移、列去重、來源 ID 完整性、原檔 manifest、tombstone、分頁界線、容量上限、另一 owner、同名寵、已存在資料、重試、取消、部分原檔失敗、恢復後核對。
- 驗收：比較精確 ID 集合與檔案 hash，不只總數；設計 staging／提交／補償及無端點時 fail closed。不得啟用正式恢復或默默變更 guest-empty-only 規則。設計包計數 0。

### P19｜Opus：備份版本、加密與恢復相容契約

- 路徑：`designs/claude-p19-backup-compat.cjs`、`tests/isolated/claude_p19_backup_cases.cjs`、`docs/CLAUDE_P19_BACKUP_COMPAT.md`；PD-20-05／08。
- 十五個情境：ZIP 舊版本、CT v1／v2／v3、舊 Blob、新 bytes、原幣 metadata、照片關聯、議程、交接版本、缺來源、外寵引用、檔頭偽造、CRC、密碼錯、加密截斷。
- 驗收：讀真實格式測資、來源量及容量限制不退化；密碼／登入資訊不入檔。維持既有 backup.js 與產生器，由 root 接入，不另造不相容 ZIP。驗證包計數 0。

### P20｜Opus：非空訪客批次採用的原子設計

- 路徑：`designs/claude-p20-intake-commit.cjs`、`tests/isolated/claude_p20_intake_cases.cjs`、`docs/CLAUDE_P20_INTAKE_COMMIT.md`；PD-20-08，提供 P01。
- 十五個情境：預覽來源固定、准入列白名單、穩定新 ID、既有 ID 衝突、同內容不同事實、寵對照、版本保存、附件歸屬、未知幣、總容量、回條、quota、回滾、原檔補償、取消／再次採用。
- 驗收：不覆蓋既有紀錄；整批失敗原 canonical 資料不變。正式採用接點須 root 明確認領並回歸；此設計不能當成已開放非空 ZIP 覆蓋。設計包計數 0。

### P21｜Opus：財務核對與跨寵分攤補缺設計

- 路徑：`designs/claude-p21-fund-reconciliation.cjs`、`tests/isolated/claude_p21_fund_cases.cjs`、`docs/CLAUDE_P21_FUND_RECONCILIATION.md`；PD-15，依 CC4。
- 十五個情境：原幣事實、未知舊帳、同幣跨寵、最小單位、分攤餘數、合併目標、未知目標、範本原幣、換匯兩端、成對改／撤、已撤回列、週 CSV、全域搜尋、整理報告、基金小包隱私。
- 驗收：不能把 USD 加到 TWD、不能補猜未知幣；保留 CC4 與原群組記帳用途，區分「人之間分攤」和「每隻毛孩各一筆」。不重算 CC4 已交十五項、不連銀行或計價建議。設計／核對包計數 0。

### P22｜Opus：資料保留、原檔引用與清理計畫契約

- 路徑：`designs/claude-p22-file-lifecycle.cjs`、`tests/isolated/claude_p22_lifecycle_cases.cjs`、`docs/CLAUDE_P22_FILE_LIFECYCLE.md`；PD-21-04／05。
- 十五個情境：一檔多引用、關聯拆除、來源刪除、寵刪除、照護撤回、交付版本引用、原檔缺失、孤兒檔候選、尚在上傳、失敗清理、延後重試、緩衝期、保留開關、備份先行、範圍核對。
- 驗收：清理回傳 error／未確認時不得說已刪除；移除關聯不刪原檔；保留規則預設關閉。本單不啟用正式排程或刪正式資料。契約包計數 0。

### P23｜Opus：用量限制與失敗補償的一致契約

- 路徑：`designs/claude-p23-quota-contract.cjs`、`tests/isolated/claude_p23_quota_cases.cjs`、`docs/CLAUDE_P23_QUOTA.md`；PD-20／21。
- 十五個情境：文字額度、metadata 額度、原檔額度、單檔上限、總包上限、預覽估算、實際寫滿、第二張失敗、已成功原檔重試、profile 合併、同次刪關聯、IndexedDB abort、localStorage 失敗、重載、降級只讀。
- 驗收：保存前後 hash／ID 集合可核對；成功原檔不重存，失敗表單仍可修正重試。不得增加付費服務或降低原容量驗證。契約包計數 0。

### P24｜Opus：原生通知、Widget 與時區邊界設計

- 路徑：`designs/claude-p24-device-schedule.cjs`、`tests/isolated/claude_p24_schedule_cases.cjs`、`docs/CLAUDE_P24_NATIVE_SCHEDULE.md`；PD-09-05～08。
- 十五個情境：技術路線、權限未問／拒絕、背景、鎖屏、離線、撤權、時區變更、DST、跨日、取消、改期、排程去重、Widget 刷新限制、私人快取、使用者核對。
- 驗收：區分 App 內待辦、Calendar、Web Push 與原生通知；列 iPhone 真機最小步驟及可證明指標。不把排程建立當送達，不新開 Apple 付費／憑證／正式 push。設計包計數 0。

### P25｜Opus：錄音生命週期與來源守衛契約

- 路徑：`designs/claude-p25-recording-lifecycle.cjs`、`tests/isolated/claude_p25_recording_cases.cjs`、`docs/CLAUDE_P25_RECORDING.md`；PD-18-05／23-04。
- 十五個情境：權限拒絕、缺麥克風、裝置 busy、MIME 支援、開始取消、停止雙擊、背景中斷、track 結束、零 bytes、長度上限、裁切副本、原音保存、換寵／帳號、quota、刪除／原檔取回。
- 驗收：以現有 voice-studio 合約為基礎，讀真偽資料與原音 bytes；真 iPhone 收音、Safari 麥克風權限、音質沒驗就分開記。只交獨立契約／fixture，不搶錄音來源。驗證包計數 0。

### P26｜Opus：離線雲端操作帳本的隔離設計

- 路徑：`designs/claude-p26-offline-ledger.cjs`、`tests/isolated/claude_p26_offline_cases.cjs`、`docs/CLAUDE_P26_OFFLINE_LEDGER.md`；PD-20-03。
- 十五個情境：未啟用、離線寫入拒絕、操作 ID、原 owner、原 pet、版本、重送、改 payload、伺服器未知結果、撤權、登出、帳號切換、佇列加密界線、容量、人工衝突解決。
- 驗收：此包不得開啟現有雲端離線寫入；保留目前 fail closed。以合成端點驗證擬案，不把歷史 v30 草案再送正式庫。設計包計數 0。

### P27｜Opus：AI／OCR／語音的隱私與人工採用契約

- 路徑：`designs/claude-p27-ai-intake.cjs`、`tests/isolated/claude_p27_ai_cases.cjs`、`docs/CLAUDE_P27_AI_BOUNDARY.md`；PD-18-01～08，提供 P03／P04。
- 十五個情境：未啟用、用途說明、逐檔同意、最小資料、供應商／地區、成本上限、撤回、保留／刪除、原文保存、未知值、單位錯、低信心、人工校對、採用回條、醫療禁止輸出。
- 驗收：不帶密鑰、不呼叫付費 API、不真上傳私人檔；沒有供應商與成本定案時保持 mock／手動流程。禁止診斷、正常值評分與用藥劑量建議。設計包計數 0。

### P28｜Opus：購買、權益與免費出口契約

- 路徑：`designs/claude-p28-entitlement.cjs`、`tests/isolated/claude_p28_purchase_cases.cjs`、`docs/CLAUDE_P28_ENTITLEMENT.md`；PD-22-06／07。
- 十五個情境：未購買、待付款、取消、失敗、已驗證、還原、退款、到期、跨裝置、離線暫態、偽造回條、重送、降級、匯出權利、容量說明。
- 驗收：NT$490 不當成已上架售價／已成交原價；真支付未啟用；降級不擋免費帶走資料。不得設定商品、扣款或改方案。設計包計數 0。

### P29｜Opus：schema 演進、profile domain 與遷移檢查

- 路徑：`designs/claude-p29-schema-evolution.cjs`、`tests/isolated/claude_p29_schema_cases.cjs`、`docs/CLAUDE_P29_SCHEMA_EVOLUTION.md`；PD-01-02／20／21。
- 十五個情境：版本識別、嚴格鍵、未知欄、舊版讀取、domain 合併、完整 profile 保留、舊 Blob、原幣欄、穩定 ID、歷史快照、缺引用、外寵引用、容量、回滾、能力探測。
- 驗收：未支援雲端新欄時不偷偷寫入；一次 domain 更新不覆蓋照片／基金／議程／交接。SQL 如有必要先交精確 review-only 設計，沒有正式遷移版號或套用授權。設計包計數 0。

### P30｜Opus：整合候選與失敗注入驗收包

- 路徑：`tests/isolated/claude_p30_release_contract_cases.cjs`、`tests/fixtures/claude_p30_release_cases.py`、`docs/CLAUDE_P30_RELEASE_REVIEW.md`；PD-23。
- 十五個情境：最新雙方來源、產生器一致、主檔不覆蓋、欄位正常／錯誤、來源切換、原文、20 主題、窄寬、200% 字、忙碌、quota、真檔案、備份恢復、舊功能、缺憑證工具失敗。
- 驗收：固定受測產品 SHA／未提交差異指紋；故意破壞一條來源守衛、幣別或版本檢查時，對應測試必須失敗。列實機／雲端／商店尚未證明項，不觸發 CI 或發行。驗證包計數 0。

## 每輪真正的新功能怎麼計數

上面有設計和互審包是為了讓新功能能安全落地，**不能拿它們抵站長要求的開發輪數**。開發者每次認領實作輪，另交以下 manifest，至少十五列：

| 必填欄 | 寫法 |
|---|---|
| 輪次／能力 ID | `DEV-實際輪次-01`～至少 `15`；延用主清單 ID 作對應，不另造完成狀態。 |
| 使用者能多做什麼 | 一個能獨立描述、可操作與讀回的能力；不是「加按鈕」「加測試」這種工程步驟。 |
| 查重 | 原入口／原來源／ROUND17／CC1～CC6 是否已有；若已有，指出真正新增差異或剔除。 |
| 來源與保存 | 原始 ID、事件時間／原時區、版本、可攜欄、同寵歸屬、取消與重試規則。 |
| 實際驗收 | 哪個正常入口、填什麼偽資料、按什麼、保存後讀回哪個結果；附失敗／修正／重跑。 |
| 證據級別 | 原型／已實作未接線／已整合／純契約／VM／Chromium／WebKit／真裝置／真雲端，不能混用。 |

雙方各自已認領輪數完成後，root 檢查相同能力沒有被雙方算兩次，再開 `AFTER-BOTH-01`～`15` 的追加能力 manifest。追加輪仍照同樣 SOP，不把前輪剩餘 BUG 改成「新十五項」。30 個分包候選用完但實作輪數仍不足時，依 177 主清單與已互審需求繼續補領，不能宣告研究／設計包就是完成一輪。

## 每包共通資料與 UI 驗收

### 真正操作的偽資料

- 至少有 Mochi、Biscuit、同名不同 ID、紀念寵、TWD／USD 與未知舊幣資料。只用合成名字、電話、PDF、影像、錄音及假 client。
- 0、false、空白／未提供、不同單位／版本、同日多筆、跨午夜／時區、DST、原檔缺失與來源刪除均要適用時覆蓋。
- 從正常入口實填，不只直接改 meta.state。直接注入只能作競態／不支援 schema 的明確隔離情境，報告要分開。
- 保存後重開／重載／切換兩寵及五個分頁讀回；原文不能被英文翻譯器改掉，日期不能拿 created_at 冒充事件時間。
- 每個新增／改動欄位和按鈕有操作表：有效、錯誤、取消、重試、忙碌與可返回原處。發現同類 BUG 要掃同類入口一起修。

### 版面、顏色與語言

- 保留繁中台灣預設，新增內建字同時有英文；使用者原文與原選項快照不翻譯。
- 工具按鈕圖上文下、等寬填滿整行；可點目標至少 44px；不框中框、不重複同頁摘要。
- 每個選擇題有合理的自填路徑；自己新增項目預設一列＋，填完才加下一列。
- 清單放編輯；刪除收在編輯內並兩步確認。可編輯紀錄需能改日期／時間。
- 支出／減少用紅且保留 −，存入／增加用綠且保留 +，0／未知維持原色；不能只靠顏色判斷。
- 自動功能預設關閉，明顯開關與確認，說清楚背景／同步／通知的實際邊界。
- 每輪看五頁與變更視窗的 390px 明暗截圖，並檢查 320／390／430px、200% 字及二十組主題；無左右溢出、奇怪斷詞或截字。

### 檔案與保存

- 產生 ZIP／CSV／JSON／PDF／圖片後，真的點下載連結並讀檔核對；「準備好」不代表手機已存到 Files。
- 保存原 bytes、原 ID、來源／缺檔清單；只修改關聯不可誤刪共用原檔。清理未確認時不能寫「已移除」。
- 保留舊 Blob、新 byte-array、既有 ZIP 版本、CT 可攜版本；只在本機空訪客做完整 ZIP 恢復，不覆蓋雲端。
- profile 更新以最新 domain 展開後替換自有欄，保存失敗一起回滾；包 write 時呼叫捕捉的 base，不在 wrapper 內遞迴呼叫 global write。
- 非同步操作固定 owner／mode／pet／view／form／來源版本，返回前重核；不只比較最後一個寵 ID 而漏掉 A→B→A。

## 命令、來源指紋與整合方式

在自己環境實際執行適用命令，回報完整命令與 exit code。沒有終端／依賴／瀏覽器時，交可檢查檔案與未執行清單，不能編造 PASS。

```text
git status --short
git rev-parse HEAD
git rev-parse origin/develop
git diff --stat
rg --files features tests scripts docs
node --check features/自己認領的來源.js
node --check app.js
node --check backup.js
node --check sw.js
node --check config.js
```

上列只是基礎，不替代本包的真契約、UI 或檔案測試。產生器的確切命令由其來源／package.json 確認，先用既有 `--check` 能力；未取得 shared 鎖不執行會改 app.js 的 sync。主測試及 CI 接點給 root，尤其不能搶 ROUND17 已領的 `tests/test_record_delete.py` 檔尾。

遠端讀取優先用可用 GitHub 連接器；git 網路受限時不要改走未核准通道。每次推送前再讀最新 develop，以正常 merge／三方比較與預期 SHA 保護；拒絕時保留成果、取最新、合併、重測。禁止 force push，禁止把整個老 app.js 蓋回去。只能由擁有對應範圍的執行者按已授權流程推 develop；本文件作者未提交或推送本文件。

未提交變更的受測版本至少要保存：HEAD、相對 HEAD 的 diff／來源檔 hash、產生區塊 hash、測試指令及日誌時間。若測試後程式變了，舊通過只能對應舊指紋，不可當新整合版證據。

### 額度安排

1. 留足整合後重驗餘量，先純契約／語法，再定向 UI，最後固定來源整合回歸；出錯才擴大檢查，不無故重跑整套。
2. GitHub Actions 90% 規則優先：本機 Chromium／WebKit，現有雲端結果只讀。草稿／doc-only 跳過不是功能 CI 通過。
3. 某模型額度不足，交精確進度與下一步給另一端接未衝突部分；不把模型用完當成已交付，也不重開一堆代理消耗額度。
4. 平台自動審批拒絕某動作，記原動作與原理由，完成不受影響部分；不繞過、換工具重試同一被拒動作或聲稱已測。

## 競品與社群：需要互審的證據規則

每輪至少核對與該輪能力相關的官方說明／實際可見功能，以及可公開讀取的社群反饋。沿用已保存的研究來源，補日期與差異，不能重貼舊研究當新驗證。

每筆證據包含：產品／平台與版本、URL、讀取日期與時區、官方或網友來源、可定位引文／截圖、實際看到的能力、是否受地區／方案／裝置限制、需求推論、反例及查重結果。網友意見不等於全體市場，更不能編「大家都希望」。不把個人的醫療資料／帳號截圖搬入測試庫。

對於「競品沒有」一律改寫為：**「截至某日，在列明的來源、版本與查詢範圍內，未查得可驗證的相同能力。」** 無法開頁、登入牆、未測某方案或只看商店摘要，都要寫在限制。不能憑未查得宣稱世界首創、領先所有競品或已證明不存在。

Fable 交證據與候選差異，Opus／root 互審來源、定義和反證；Opus 的安全設計也由 Fable／root 以正常主人流程互審。未完成對方核對的結論標「待互審」。ROUND17 已另列的競品缺口保留其作者，先合併同一證據列，不再重開一份相同工具。

## 正式操作與還沒證明的事情

本單授權的是既有範圍內的本機開發、合成資料、隔離驗證、來源與文件交接；**不是**正式資料庫／Auth／Storage／排程／通知／商店／付費操作的授權清單。既有使用者授權要依精確對象與動作沿用，不能因本單寫「Opus 做 RLS」就改正式政策，也不為已授權例行本機工作另設批准流程。

| 項目 | 可以先完成 | 仍需分開證明 |
|---|---|---|
| Google 綁定 | 原 UI、取消／衝突 fixture、設定讀回證據整理 | 真正 Google OAuth 來回、同 uid 多身分、真帳號衝突；不能用假 linkIdentity 當真登入。 |
| 外洩密碼防護 | 沿用已授權兩個 Auth 設定的既有紀錄，核對方案與限制 | 免費／Pro 可用性及真拒絕流程；不假稱本單新開啟，也不升級付費。 |
| PDF／私人原檔 | 本機真 bytes、metadata、缺檔／到期／重試、檔案輸出 | 正式雲端實際上傳與取得、iPhone Safari／Files 開啟；模擬簽名 URL 不能代替。 |
| iPhone 推播 | 來源、排程與離線／拒絕的本機契約 | 真 iPhone 安裝、允許、背景／鎖屏實際送達。 |
| 兩真帳號隔離 | A／B 合成資料與權限模型、反向測試 | 真正兩個 Auth session 的 table／RPC／Storage／簽名 URL／撤權後快取，不以管理權測試代替。 |
| 每日備份 | 唯讀方案／最近備份狀態的可查證資料、設計與恢復計畫 | 實際備份成功時間、保留期、可恢復範圍與隔離恢復證據；不假稱畫面開關代表可還原。 |
| Safari／iPhone | 本機 Playwright WebKit 的明確版本／測試結果 | 真 Safari 裝置、照片 picker、Files、麥克風、VoiceOver、系統 Calendar。 |
| 雲端恢復／離線寫入 | 草案、隔離 mock、契約與失敗時序 | 真雲端端到端及對應明確動作授權；目前不能悄悄開功能。 |
| 商店與付款 | 需求、素材草稿、假回條與風險列舉 | 真商品／還原購買／TestFlight／App Store；不公開發布、不收費。 |

若需要站長親自登入、提供不可代辦的帳號動作或付費決定，只列最窄的一步；先完成其他已授權工作。所有尚未驗的裝置／雲端項目留在交接，不把它們藏在「全部通過」後面。

## 外部 Claude 的回覆模板

先回認領，後回交付。每次都明示這是外部 Claude 的實際回覆，而不是 Codex 代寫成已完成對話。

```text
實際模型／版本顯示：
工作階段識別／本次執行時間（台灣／UTC）：
讀取的 develop 完整 SHA／工作板 blob：
本機 HEAD／是否仍有未提交變更：
ROUND17 自己的進度／他人的鎖已避開：
本次認領 Pxx／DEV 輪次與十五個能力 ID：
精確來源／fixture／文件／產生區塊邊界：
預估完成時間／下次五小時觸發前留下的接點：

已實作的新能力（逐項，不把測試計功能）：
已修 BUG／按鈕欄位色彩與英文（另列）：
實際測試命令、引擎、exit code、來源指紋與日誌位置：
首次失敗、修正後重跑、未通過項：
真正下載檔名／bytes 或內容核對／ZIP 空訪客恢復結果：
五頁與變更視窗的明暗、二十主題、窄版、原文證據：
競品／社群來源、未查得範圍及互審人：
提交完整 SHA／若未提交明說未提交／若未推明說未推：
需要 root 的精確接點／尚未驗的真機、雲端與工具限制：
下一個可直接接續的具體動作：
```

命令失敗須保留原命令、主要錯誤、exit code／工具回傳、是否有部分產物及資料是否保存，並分清產品 BUG、fixture 錯誤、缺依賴、工具限制或外部服務拒絕。不能把未執行、skip、404、草稿跳過、僅語法通過或排程觸發寫成驗收 PASS。

## root 收件／互審清單

- [ ] 實際 Claude 模型與工作階段已由它本人回覆，沒有把 Codex 子代理冒稱 Claude。
- [ ] 最新 SHA／未提交差異與實際來源可取得，未假定本機成果已在遠端。
- [ ] ROUND17 與 CC1～CC6／既有十輪查重，shared 來源／主測試接點不撞鎖。
- [ ] 新功能十五列 manifest 與修正／測試／研究的計數分開，30 輪帳可對照。
- [ ] 正常與錯誤操作、原文、換寵／帳號／畫面、quota／重試、真檔案及固定來源雙引擎有實際證據。
- [ ] 財務不混原幣／未知，profile 其他 domain 保留，分享小包不夾帶不相干私人資料。
- [ ] 競品只說可證明範圍；「未查得」結論完成交叉覆核。
- [ ] Actions／模型額度規則遵守，沒有正式操作、付費、主分支或發布越界。
- [ ] 整合後重驗、更新真遠端工作板；雙方各自工作完成後才另立追加十五項。

文件建立本身沒有執行這三十個分包、沒有修改程式／工作板、沒有送訊給外部 Claude、沒有提交／推送或操作正式環境。下一步由 root 檢閱並把本工作單的實際遠端連結交給原 VahVTau 工作階段；外部 Claude 先完成已認領 ROUND17，再依最新鎖承接可獨立推進的分包。
