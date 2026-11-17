# 接續輪獨立 QA（2026-11-11）

本文件由 `claude_qa_review` 維護，僅有此文件寫權。已讀 `AGENTS.md`、`docs/OWNER_PREFERENCES.md`、工作板與接續規劃；不改產品、測試、工作板、SQL、雲端設定，不建立新代理或提交。下列為來源追查，沒有以此宣稱瀏覽器、iPhone、雲端或全功能驗收完成。所有問題已直接回報 root／對應既有代理。

本檔保留原輪日期與檔名；2026-11-16 恢復後仍由同一既有 Codex QA 代理追加獨立證據，並非外部 Claude 的回覆。實際遠端工作板與 Claude 交接由 root 負責。

## 檢查來源與證據界線

- CC2 契約：`features/record-photo-links.js`，SHA-256 `c7a539ae1100068512619508cd03c5021fbd8baecc16d271a91556b1606527cb`。
- CC2 UI 初次檢查：`features/record-photo-ui.js`，SHA-256 `df62047685f9834a5ff33fb702e21bcbbed75e75c4ef04cc2c797807e3fa930c`。此檔由 root 持續修正，下表位置與結論指這個快照，後續重查另外記錄。
- 交互檢查：`app.js` 的 `write`、`savePhoto`、`deleteGuestPhoto`、`writeRoutineTransaction`、基金與週總覽、`inspectGuestArchive`，以及照片案例。新 CC3／CC4／CC5／CC6 尚在既有代理實作，不能把設計承諾列為來源驗收。
- 不啟動瀏覽器、不新增 GitHub Actions／雲端測試、不操作真帳號。root 的既有雙引擎結果屬 root 證據，不能寫成此代理重跑。

## CC2 已確認的來源缺口

| ID | 等級 | 觸發與影響 | 建議與交接狀態 |
|---|---|---|---|
| IQ-01 | P1 | `open()` 只記 pet／seq，在 `refreshCustomTrackers()` 後沒有核對原 `customViewSeq`。等待時關閉或改開別的視窗，舊回應仍能開照片編輯器，覆蓋新畫面。 | 開始時固定帳號、毛孩、畫面版本與 token；返回前全部比對；`open()` 明確返回這次開成的 session。已交 root。 |
| IQ-02 | P1 | `rpOpenReference` 在 `await open()` 後直接改 `active.table/record`；`open` 因換寵／帳號中止時，可能對 null 拋錯，或改到其他新 session。 | 只使用 `open()` 返回且與來源快照相符的 session，來源仍存在才選取。已交 root。 |
| IQ-03 | P1 | 進行上傳時只停用 button，紀錄種類／紀錄 select 仍可改。`uploads()` await 完後以可變 `u.table/u.record` 附檔；會把原本操作的照片附到後來選的另一筆。`rpPack` 最後 manifest 也讀可變來源。 | 每次操作固定 table、record、草稿版本與附加區操作版本；等待時禁改相關欄，恢復前仍重核。已交 root。 |
| IQ-04 | P1 | `savePhoto()` 已成功存原檔後，若 `fresh()`／attach 失敗，佇列標 failed，但重試忽略既存 `item.id`，再次存同一檔，造成重複本機原檔。 | 把「原檔保存成功」與「草稿關聯成功」分開記；重試先核對並重用已成功 asset ID，不重傳／重記。清理失敗要說尚未確認。已交 root。 |
| IQ-05 | P1 | 正常相簿刪除經 `deleteGuestPhoto()` 直接改 media_assets 與 `saveGuest()`，沒有走新增的 write 刪除 wrapper。既有關聯因此留下不存在的 asset ID，新的 `P.portable`／ZIP 檢查會拒絕這份自己產生的備份。 | 關聯與照片 metadata 在同次 guest 保存移除，配額失敗整體還原；原檔 bytes 後刪，未確認清理時保留警告。已交 root。 |
| IQ-06 | P1 | 本機 `writeRoutineTransaction(...,'undo')` 直接刪 health_records，亦未走 write wrapper。CC2 允許選這種照護完成紀錄附圖，撤回後留下不存在的來源紀錄，ZIP 關聯驗證會失敗。 | 保留照護原子性／CAS／固定重試資料，在同次 transaction 拆來源關聯；或暫明確阻止這類來源附圖，不能只修一般 recordDelete。已交 root。 |
| IQ-07 | P1 | 上傳後 `fresh()` 因關閉／換視窗而失敗，但 catch 在仍是同寵 guest 時吞掉失敗，接著 `show(u)` 可經 `freshIfOpen` 的非 active fallback 重開舊視窗。 | 只有初次 open 可明確要求 initial 顯示；舊 session 的 show 需核對 active／view／editor，上傳 catch 遇 scope 變更直接中止。已交 root，並已看到 root 修正。 |

以上是可直接由控制流程確認的缺口；本代理尚未跑真 DOM 非同步重現，修正後也仍需正常入口的雙引擎驗證。未發現足夠證據可稱為已發生跨帳號原檔外洩；`fresh/scoped` 已限制讀取後顯示，故不把畫面覆蓋問題誇稱為外洩。

### root 修正後的獨立重查

已重讀修正快照（UI SHA-256 `8a01eea892bfd8033c2f87b452a17f9312646078fc7e89443d574648df33e3a4`）：IQ-01／02 使用 owner／pet／view／token 與精確返回 session；IQ-03 所有相關 input／select／textarea 與按鈕在 busy 時停用，change handler 也拒絕；IQ-04 重用 item.id；IQ-05／06 新增 saveGuest wrapper，在同一次保存只清除「前次持久化存在、此次確定移除」的來源／原檔參照，失敗還原 staged profile；IQ-07 移除任意 inactive session 的重新顯示 fallback。沒有修改照護交易的 CAS 與原子內容。

本代理以 Node VM 載入實際契約／UI 來源，使用合成 DOM／儲存 stub，獨立執行三項通過：busy 中 change 被忽略，上傳仍附原 h1；延遲 open 在 view 改變後回 null 且未開新 modal；直接來源移除時同次保存清關聯，而 quota 失敗會保留原關聯、其他 profile 欄及已存快照。這是來源執行／邏輯驗證，**不是瀏覽器、IndexedDB 或實機驗收**。第一次 VM 嘗試因 root 同時新增 saveGuest wrapper、stub 尚缺該依賴而停止；補齊 stub 後上列三項通過，不曾把該環境錯誤列產品錯誤。root 回報功能／20 主題／實際 ZIP 空訪客還原雙引擎已通過，本代理未重跑，應引用 root 的最終紀錄。

## CC2 已確認的防護與待補驗收

契約會 clone 後再編排、限定 guest／同寵來源及圖片 metadata、限制三張與容量、嚴格驗證形狀／版本／時間，且保存失敗不改輸入物件。原檔讀取後有 `fresh` 檢查；關聯保存使用 fresh profile 展開其他欄。新增 write wrapper 呼叫捕捉的 `originalPhotoWrite`，沒有遞迴呼叫 global write；一般 health／fund 的 write 刪除同次持久化清理關聯，失敗會還原 staged profile。這些防護不能替代上表未覆蓋的直接刪除路徑。

修正後應補：延遲 refresh 後換視窗／關閉；延遲相簿來源返回後換寵／登入；上傳中改來源；保存原檔後關聯失敗再重試；相簿刪附圖原檔及配額失敗；撤回附圖照護完成與配額失敗；對上述最後狀態做真正 ZIP 產生、空訪客還原、舊 Blob 讀回。這些是驗收條件，沒有在此文件勾通過。

11/16 root 交接：`record-photos-races-chromium.log`／`record-photos-races-webkit.log` 已有實際全案 PASS，包括 20 主題、ZIP／空訪客還原、延遲 open、上傳中關閉、quota 與正常相簿刪除。本代理沒有重跑瀏覽器；前段「尚待雙引擎」指初次檢查時狀態，最終應以 root 原始日誌及其來源指紋為準。沒有新確認問題時，不再要求修改已通過的 CC2 來源。

## CC3 交接核對範圍

契約由 `/root/cycles_3_4` 負責，UI 由 `/root/finish_cycles_3_4` 負責。本代理已讀契約並獨立執行 `node tests/fixtures/composite_tracker_contract_cases.cjs`，**193 assertions 通過**（契約 SHA-256 `d37a3d026b924e9d8e9794882dd67a0cbf45e2287eacfa0abbf0dbd6e55d9fb6`）。涵蓋十五能力的穩定欄位／選項 ID、歷史版本與舊版編輯、0／false／未提供、全事件驗證保存、CAS／固定重試回條、重綁對照與確認、複製新 ID、分欄 CSV、v3 與舊 v1／v2 可攜保留。來源重查未發現新的阻擋問題。

UI SHA-256 `4717cee20294522fe9f1c65eda19aaa1000eff5c8d8403cc04db0baa786f67e1` 的 `node --check` 通過，已與 base tracker／choice／photo wrapper 比對：原紀錄編輯保持 ctx.id，明確重綁才換版本，複製才建新 ID，不改 profile domain，主要欄位偏好依 mode／owner／pet／tracker 分開。非同步帶入核對相同 form／view／輸入簽章；原文標籤在翻譯 observer 前保護。**UI 瀏覽器操作與附圖往返仍由 root／UI 代理驗證，不能以 193 個契約斷言代替。** 已請 UI 代理涵蓋必填錯誤後修正、失敗保存後同 ID 重試、重綁勾選切換及原來源照片入口。

## CC4 幣別設計的必守邊界

每筆新交易保存 `record_currency` 的方向合理；未保存原幣別的舊資料仍是未知，不能拿目前毛孩幣別補標。已提醒 `/root/cycles_7_8` 與 root：只替換 `fund()` 不足以保護其餘原功能。

已找到的舊入口：`moneyBalance`、`fundSavings`／合併儲蓄、`fundWeekContext`、期間摘要／分類報表、`insightExpenses` 與年度／最大支出、搜尋／時間軸／單日明細、CARE_WORKBENCH 基金及帳本、原目標 submit、家庭分攤及固定支出自動／手動建立、一般 CSV。這些仍有「讀所有交易、用目前 pet currency 顯示」的前提。原目標更換幣別甚至明言改標全部歷史，必須被新流程攔住。

建議純顯示 helper 以明確來源列集核對原幣別，不改 canonical state、不 across await 暫改狀態，不全域篩 `owned()`（會誤藏匯出、刪除與附圖來源）。已知異幣交易不能混算；未知舊帳應另列為「未核對的原儲存數值」，不要併入已知 TWD／USD 的餘額、儲蓄達標／ETA、分類比例或週月比較。單加泛用免責文字，仍把未知 100 加已知 TWD100 顯示成 TWD200，不能算正確分帳。

固定範本需鎖原幣別；舊範本需核對，不能自動以新預設記帳。分攤需同一幣別與精確最小單位；成對換匯同次保存／還原，禁止留下單端。CSV／ZIP 需保存原幣別、來源與換匯群組，不能只在新視窗顯示。雲端不支援新欄時功能明示不可用，不偷偷送新 schema。

### CC4 已執行的純來源檢查

初稿 SHA-256 `ad714ba15763575cb9b000021a1ebea98f295379c6756bbeaa529367908c8089` 曾以 Node VM 重現：同 operation_id 改 TWD→USD 仍回 replayed 而不拒絕；未標幣別舊列可夾帶沒有 currency 的 household metadata。已交作者修正。最新重查改為嚴格必填鍵與 household 原幣別，回條保存 canonical request 並拒絕不同內容。

本代理另以實際新來源及合成資料，獨立執行 Node VM 三組通過：相同回條重送可重播、改內容拒絕；缺幣別 household 拒絕；原基金 view wrapper 排除未知／異幣／撤回列，正常返回、顯示拋錯都還原原 canonical array，顯示期間嘗試保存會拒絕而不呼叫持久化。這是純來源 VM 證據，沒有宣稱瀏覽器通過。

root 已採納兩模式：完全沒逐筆標幣資料時保留既有舊帳介面並明示未核對；有標幣資料後，原基金各顯示只計已核對且同該帳本預設的原幣別，未知原最小單位另在核對區。原合併／週總覽／計算機維持；同步 wrapper 使用 try/finally，不能 across await，更禁止在篩選期間保存。這比全域篩 owned 更能保護完整資料匯出與刪除來源，但仍須補齊下列入口。

### CC4 新確認問題與待收尾

| ID | 等級 | 已確認的來源缺口 | 交接 |
|---|---|---|---|
| IQ-08 | P1 | `weeklyReviewData` 仍把所有幣別相加；`recordSearchRows`／`memoryEvents` 把逐筆原金額套目前毛孩幣別。跨寵搜尋甚至可能用正在看的另一隻幣別。 | 已送作者／root，需逐筆原幣別與未知標示、週摘要分幣或同幣篩選；不能影響其他非基金歷史。 |
| IQ-09 | P1 | 獨立 RECORD_REVIEW 的 snapshot 仍用 `raw.currency||raw.currency_code||BASE`，忽略 record_currency；其報告／CSV 會把新異幣與未知原帳改標。入口 `[data-review-action=open]` 不在 WB fund／ledger／mapping guard 內。 | 已送作者／root，需修原來源幣別解析或明確隔離其基金面板，其餘整理功能保留。 |
| IQ-10 | P1 | 新 goal action 已導向分幣目標，但原 fundSavings 只有存在已標幣交易才讀新目標。空帳／全舊帳先保存新目標，主基金仍顯示舊 fund_target_minor。 | 已送作者，已明確保存的分幣目標需立即被同幣目標顯示讀取，不依是否有標幣交易決定。 |
| IQ-11 | P1 | 標榜 fund-only 的 portable JSON 使用 `pet:clone(p)`，會夾帶整份 profile_details，包括緊急電話／晶片、照護、所有議程與交接回報，超出基金檔案說明範圍。 | 已送作者／root，基金小包只投影明確身分與基金欄位；完整 ZIP 才是整份私人備份。 |

後續重查：IQ-08 已在來源加入週摘要 filter／說明，搜尋與日曆逐筆顯示原幣或未知原單位，不刪非基金歷史；尚待正常入口雙引擎。IQ-10／11 已修正並由本代理再用 Node VM 驗證通過：沒有任何標幣交易前，明確保存的新 TWD 目標立即生效，餘額只用已核對同幣列，未知舊列仍完整保留；基金 JSON 只含 id／name／default_currency／legacy_goal_minor／legacy_goal_currency='unknown'／settings，合成緊急電話、議程與照護計畫字串不在輸出，嚴格 validatePortable 通過。IQ-09 的封閉 RECORD_REVIEW 原來源由 root 接手，尚待確認。上述不因核心 view VM 通過就列為 CC4 全輪完成。

另交 root 評估既有多人／多寵群組支出：暫阻擋原 petGroupFund 可以避免未標幣寫入，但新家庭分攤是一隻毛孩的一筆交易、具名人的分配，與原每隻毛孩各寫一份是不同功能，不能宣稱原群組記帳已完整保留。作者亦已收到舊自動範本應明示暫停、允許關閉舊開關的介面問題；新自動開始仍拒絕未核對原幣別。

## CC5／CC6 profile 整合

已與 `/root/cycles_5_6` 核對設計並讀目前保存程式：不新增 write wrapper；保存前核對帳號／毛孩／畫面／fingerprint，以最新 profile 展開後只替換自有 domain，呼叫當時 global write('pets',...)。因此可沿用照片 wrapper，不覆蓋 `record_photos`、currency 或另一計畫 domain。若後續需要包 write，必須捕捉當時 base 再呼叫，不能在 wrapper 內遞迴呼叫 global write。來源已讀；真表單保存與 quota 回滾仍需 UI 案例。

已讀 C5 初稿 `features/visit-agenda.js`（SHA-256 `62a5e4ec3b93419ca2ccb38101686710de33bcb26834012c98d6c48f78691ebb`），直接回報作者兩個 P1：ctx 用不存在的 `meta.state.observations`，需正確映射真正 `health_observations`；新議程 action save 在驗證／quota 保存成功前清掉 u.draft，失敗後再按保存會因找不到 backing agenda 而 TypeError，需成功後才清草稿。另提醒 exported reminderRows 需要真正接入既有回診提醒入口，不能只存 reminder_id 與顯示「已連結」。上述尚待作者修正及重查，未列功能完成。

11/16 重查：觀察來源、失敗保存草稿、保存後 view／root 守衛均已修正；改動日期時間時有 wallOffset／roundtrip 檢查，未改時才保留原偏移。C6 另找到實際來源 mismatch：初稿讀 care_profile.diet／food／habits 與 avatar_asset_id，實際資料是巢狀 lifestyle 與 avatar_media_id。作者已修正為保存原 lifestyle 值、*_other／_extra、note／as_of 與 avatar_media_id；沒有借翻譯後的展示文字當原始來源。

C6 初稿 portable 也會因曾參與計畫的另一隻毛孩後來刪除而拒絕整份歷史；已交作者修正。現保留已保存快照／版本／回報，缺成員時明示唯讀；新的寫入仍要求 selected pets 可存取，避免重新連到另一隻。該政策沒有默默刪舊回報。

本代理獨立執行 `node tests/fixtures/visit_agenda_contract_cases.cjs` 及 `node tests/fixtures/temporary_care_contract_cases.cjs` 均 PASS；兩份 fixture 的輸出分別列十五能力與契約邊界，沒有獨立 assertion 數字，故不杜撰計數。這些純契約測試不能代替真欄位、profile 其他 domain 保留、原檔包或 quota 的 UI 驗收。作者後來又補來源與缺成員規則，最終應重跑固定指紋版。

截至最近來源，`reminderRows` 仍只定義／匯出，尚未看到接入既有回診提醒 UI；已再次交作者／root，CC5-13 不能只靠「已連結」字樣算完成。C5／C6 的新 UI fixture 仍在既有作者建立，本代理沒有啟動瀏覽器。

新確認 IQ-12（P1，已交作者／root）：C5 的 petDocs 與 C6 的 readDocs 都是沒有到期日的原 metadata；實際 guest 到期日在 Claude 的 mcGuestExpiry map，經 mcPetDocs 才合併。原稿因此會把已填到期日的文件捕捉成空白、顯示「未填到期日」。需沿用各來源毛孩的既有 enrichment helper，保留原 ID 與原檔，不能猜日期；應從真的文件表單填 expiry 再放入議程／交接驗證，純人工 ctx 帶 expires_on 的 fixture 無法發現這項整合缺口。

## 尚未完成

本輪新來源雙引擎、每欄每鈕、20 主題及各頁截圖由 root 統一安排；此代理未啟動。真 iPhone 選圖／Files／背景推播、Google OAuth、兩個真帳號 RLS、正式 PDF 原檔與每日備份證據，均不能由上述本機／靜態檢查代替。
