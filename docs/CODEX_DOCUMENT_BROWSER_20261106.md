# 文件查找盤點與錄音復原（2026-11-06）

本輪承接 `d67de2b`，領取看板後由 develop `8cba505` 建立隔離目錄。只新增 `DOCUMENT_BROWSER_GENERATED`、更新 `VOICE_STUDIO_GENERATED`；保留 Claude batch 17 與其他代理鎖。沒有操作正式資料庫、付費、main 或部署。

## 錄音續作（PD-11-08）

入口：首頁 → 毛孩的聲音 → 剪輯。

- **復原／重做剪輯**：保存目前視窗最多 20 步有效區段，可復原秒數輸入、微調、整段移動、首末段與重設；分支修改清除舊重做。更換來源後歷史重新開始，不影響名稱，不會復原已保存的音檔。
- **來源尾端邊界**：原本以四捨五入取得最大刻度，0.56 秒音檔可能允許選到 0.6 秒，導致實際輸出比畫面選取短。本輪使用不超出來源的 0.1 秒刻度。
- **WebKit 解碼容差**：實測三秒 WAV 解碼為 132,295／44,100 秒（少五個取樣點），因此保留八個取樣點的容差，避免整秒被誤降成 2.9 秒，也讓半秒音檔保存後可重新剪輯。這不是允許多出 0.1 秒。
- 原免費一段、原子保存、來源限制、開場聲音與不進 ZIP 的契約維持。新增操作不改健康／基金／日記紀錄。

## 十二項文件新功能

入口：**健康 → 毛孩文件 → 查找、檢查與匯出文件清冊**。僅本機試用可用，雲端不顯示入口。對應清單 PD-17-01～05、PD-22-01／02／03／05 的增量，不代表這些 task ID 已完整驗收。

| # | 新增功能 | 可操作的結果 |
|---|---|---|
| 1 | 關鍵字查找 | 搜尋文件名稱、檔名及日期，全形／半形與英文大小寫可對應；備註預設不搜尋，中文組字不中斷 |
| 2 | 分類篩選 | 疫苗、晶片、保險、健檢、其他，可與其他條件合用 |
| 3 | 格式篩選 | PDF／照片分開查閱 |
| 4 | 日期狀態 | 分開找已填與未填文件日期的項目 |
| 5 | 多種排序 | 日期新舊、名稱、標示容量；同值採固定順序，不合併同日文件 |
| 6 | 文件分頁 | 每頁 10 份，上一／下一頁與筆數，條件變更自動回第一頁 |
| 7 | 容量／資料摘要 | 顯示有效文件資訊份數、標示總容量與未填日期份數；零份為 0 B，並有新增入口，不把標示容量當作已核實存在 |
| 8 | 原檔檢查及取消 | 逐一唯讀核對這隻全部原檔是否存在、大小、MIME 與檔頭；區分缺檔、不符、讀取失敗。可取消，遲到結果不更新畫面 |
| 9 | 問題清單 | 檢查後只看缺檔／不符／失敗，未檢查不當作正常 |
| 10 | CSV 文件清冊 | 包含全部篩選結果而不限本頁；UTF-8、公式防護，備註依明確勾選，不默默上傳 |
| 11 | JSON 文件清冊 | 帶 schema、產生時間、毛孩名稱、備註選擇、檢查狀態與時間；只有 metadata，不含原檔、帳號或檔案位元組 |
| 12 | 清除查找條件 | 一鍵清除查找／篩選／排序／問題條件；備註隱私勾選維持使用者的選擇，不暗中開啟 |

另提供**安全準備原檔**：讀取完成後先核對毛孩／帳號／視窗／metadata，再顯示真正點擊的開啟與下載連結。沒有非同步自動彈視窗；切換毛孩、條件變更或離頁會撤銷連結。編輯／新增仍使用原有流程；本模組不修改 metadata、IndexedDB 原檔或 ZIP 格式。

清冊清楚顯示會包含這隻名稱、文件名稱、檔名與日期；備註預設省略，勾選後才顯示、搜尋及輸出。清冊**不是備份，不能還原**。檔頭／大小符合不代表每頁 PDF 或圖像內容都能正常開啟，也不代表已備份。

## 偽資料驗證

- `tests/fixtures/document_browser_cases.py`：24 份本隻假文件加另一隻文件，真正 localStorage／IndexedDB；刻意造一筆缺檔、一筆大小不符、一筆壞檔頭、一次讀取失敗，測試取消及遲到回應。實際下載 CSV、JSON 與原始 PDF 位元組；檢查跨頁內容、備註權限、公式字串、HTML 跳脫、metadata 變更後拒絕舊清冊、空清單、手機／大字／英文及帳號隔離。
- `tests/fixtures/voice_history_cases.py`：3 秒、12 秒與 0.56 秒合成 WAV，驗證復原／重做分支、20 步上限、無效輸入復原、換來源重設。實際下載 22,050 Hz／11,025 幀的半秒 WAV，保存後重新開啟仍可剪輯。
- 兩者由既有雙引擎 CI 入口 `tests/test_preferences_and_fund.py` 呼叫；fixture 也核對新文件模組的生成內容完全一致。沒有更動 CI／runner。
- 網站只在 localhost，空設定、外部請求封鎖；只用偽文件／音檔。前後比對原 `meta.state`、文件 metadata 原始文字及 IndexedDB 原檔位元組，不把測試資料送進正式庫。

### 最終驗證結果（11/06 22:48 台灣時間）

| 來源／檢查 | 實際結果 |
|---|---|
| 固定來源 `a80e7a2` 完整本機清單 | **150 項全部執行，首次 149 通過、1 失敗**。唯一失敗是 `test_record_delete.py` 內 Claude batch 11 要求「原始長度 3.0 秒」，新顯示成「3.00 秒」。其餘包含按鈕掃描、備份、刪除、效能及所有本輪 fixture 通過 |
| 同來源 CI WebKit 清單 | **92 支全部執行，首次 91 通過、1 失敗**，同一個秒數文案相容斷言，沒有其他失敗。不把首次結果改寫成全綠 |
| 最終整合 `bb72813` | 保留 Claude 新 `d0a90fb` 的雲端預讀與主操作排序；修正整刻度一位小數顯示、其他來源保留兩位精度，沒有改原測試標準。七個入口 × Chromium／WebKit **14 次全部通過**：`test_preferences_and_fund.py`、`test_record_delete.py`、`test_pet_documents.py`、`test_cloud_mock.py`、`test_cloud_races.py`、`test_photo_account_switch.py`、`test_integrity_races.py` |
| 原檔／資料相容 | 既有文件新增、修改、刪除、ZIP v7 原檔往返及偽造檔拒絕，兩引擎通過；錄音新舊流程、半秒保存重開、真正 WAV／CSV／JSON／PDF 位元組下載與原 metadata／原檔不變均通過 |
| 本機資料庫契約 | runner 中 17 支 PGlite 加獨立 `check_web_push_pglite.mjs`，**18 支通過**；沒有連正式庫 |
| 最終靜態／同步 | 四個 JS 語法、四個生成區塊同步、隱私稽核、秘密／依賴掃描（312 個追蹤文字檔）、版本／發布範圍檢查通過。仍為 development mode，既有未開通項目未當作完成 |
| 手機 | 自動測試 320／390／430px、200% 字體、44px 控制及英文；實際檢查390px文件摘要／條件、問題列表、錄音復原／重做截圖。截圖只有偽資料 |

固定全套回歸與修正後整合結果分開記錄；沒有宣稱在最終整合來源再跑第二遍全站150項。測試使用 Playwright **1.64.1**、Chromium、WebKit **27.2／2370**。WebKit Linux 動態庫只裝在工作目錄；`PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1` 略過系統套件清單預檢，實際引擎及測試仍執行，不代表 iPhone。暫時 `node_modules` 連結交付前移除。

最終受測 app Git blob：`fab3dfd8d5d07ad8300786d2b4054d146e362dce`，SHA-256 `c5eebba4c1a09c4da0dbd6aecf49ef459fe8d9f0b2272821bb54b52d20f831e7`。錄音模組 blob：`72d4ec0e1fde61168714d5407aadbbf1400355ea`；文件模組 blob：`8a965a021057c5dbb6264c6ea3956b1615b8ba0e`。保留最新 `d0a90fb` 的原 app 位元組，只改錄音區塊並追加文件模組；交付以 expected-SHA 防止覆蓋其他代理，並核對遠端八檔。

## Claude／Grok 接手

1. 先讀 develop 的工作看板並領取新範圍。只同步自己的生成區塊，不以舊 app.js 整檔覆蓋。
2. 本輪檔案：`features/document-browser.js`、`scripts/sync_document_browser.cjs`、`features/voice-studio.js`、app.js 的兩個專屬區塊、兩個新 fixtures、既有測試入口四行接線與本文。不改 Claude insights、record-review、style.css、backup.js、sw.js、CI／runner。
3. 執行 `sync_document_browser.cjs --check`、`sync_voice_studio.cjs --check`、`sync_record_review.cjs --check`、`sync_claude_insights.cjs --check`；兩引擎跑 `test_preferences_and_fund.py`，並回歸既有 `test_pet_documents.py` 的新增／修改／ZIP／刪除與 `test_record_delete.py` 的 Claude 功能。
4. 手動驗收：選文件條件 → 勾備註 → 清冊下載 → 原檔檢查／取消／問題清單 → 準備原檔並真正點擊 → 切換毛孩；錄音微調 → 復原／重做 → 換來源 → 保存半秒並重開。

尚待 iPhone 真實麥克風、中文鍵盤、VoiceOver、PDF 多頁預覽與「檔案」保存驗收。WebKit Linux 不能當成實機；雲端文件、跨裝置、付款與正式發布仍未完成，沒有勾整份清單。
