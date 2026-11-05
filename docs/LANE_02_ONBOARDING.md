# PD-02 導覽與首次使用（Wave 3）

日期：2026-11-05。分支 `cursor/lane-02-onboarding-5197`，草稿 PR 指向 `develop`。起始 develop `976ad61`（看板已含 PD-09、PD-10 的領取紀錄）。

這輪只補仍缺的首次導覽，不把清單勾成完成，也不做進場動畫或寵物音效。那兩項留到上架前另驗。

## 對照現況

| 編號 | 這輪之前 | 這輪補上 |
|---|---|---|
| PD-02-01 五個底部分頁 | 首頁、回憶、健康、活動、基金已在，日記／相簿／月曆在回憶裡。`tests/test_tabs_memories.py` 已有。 | 沒有改分頁。同一支測試在這輪再跑過。 |
| PD-02-02 最少首次建立 | 名字＋貓／狗、收編日已預填，就能進主畫面。 | 空白訪客會先看到說明：只要名字和貓或狗。建立成功後回到今日首頁。 |
| PD-02-03 略過後可補齊 | 略過的照片、生日、品種等只在毛孩資料頁列出。 | 新增「先略過，稍後再補」。略過後不再出現第一次說明，空狀態仍留「建立毛孩檔案」。略過記在這台裝置，依訪客或帳號分開，不寫進 ZIP。 |
| PD-02-04 多毛孩切換 | 只有首頁標題有「切換毛孩」，其他頁沒有標出目前是誰。 | 每個使用 `heading` 的頁面（含回憶、相簿、月曆、健康、活動、基金）顯示「目前：名字」。管理清單標出「目前」。日記、健康等表單與 CSV／自訂匯出寫明記在哪一隻。計時中不能改到另一隻。英文介面不插入這段中文，避免覆蓋進行中的英文稿。 |
| PD-02-05 生日與大約年齡 | 已可填日期、約略年齡或都不填；未知不會造出假生日。約略年齡收在摺疊區。 | 表單上方加「知道生日／大約幾歲／先不填」。選大約年齡會清掉生日欄；選先不填會清掉生日和歲數。歲與月仍走既有數字鍵盤（`inputmode=numeric`）。舊的「不知道生日？填約略年齡」摺疊保留。 |
| PD-02-06 原生日期 | 日期欄維持 `type=date`，最早 1990-01-01，過去事實不能晚於今天。 | 沒有改日期規則。`tests/test_date_inputs.py` 再跑過。 |

## 程式放在哪

- 判斷在 `features/onboarding.js`。`scripts/sync_onboarding.cjs` 把同一份放進 `app.js`，公開檔仍是原來十個。`scripts/check_release_scope.cjs` 會順便檢查兩份一致；沒有改 `ci.yml`。
- `app.js` 只加掛點：`heading`、沒有毛孩時的空狀態、`ageEstimateFields`、表單上的目前毛孩註記、建立後回到首頁、略過按鈕，以及生日三選一的 `change`。
- 沒有改 `style.css`（PD-10 鎖著檔尾）、`sw.js`、`backup.js`、`cardPhoto`／`cardDrawPhoto`／`cardShow`、v39／v40、清單與 `STATUS`。

略過狀態的鍵是 `pawdays-onboarding-v1:` 加上模式與帳號。訪客共用一把；每個雲端帳號各一把。這不是備份偏好，還原 ZIP 不會帶走或覆寫它。

## 這輪實際跑過的偽資料測試

電腦上的 Chrome，視窗 390×844，時區台北。不是 iPhone 實機，也沒有連正式 Supabase。

- `node scripts/sync_onboarding.cjs --check`：嵌入副本一致；先不填不會產生生日字串。
- `node scripts/sync_custom_trackers.cjs --check`
- `node --check`：`app.js`、`backup.js`、`sw.js`、`config.js`
- `node scripts/check_release_scope.cjs`（開發模式通過）
- `tests/test_first_run_minimal.py`：訪客看到歡迎；只填名字與貓，0.20 秒內進入主畫面；略過項目之後在毛孩頁補上。接著檢查各頁目前毛孩、日記不寫到另一隻、計時中拒絕切換、略過後仍有下一步、模擬的新帳號（只改畫面上的 `meta.mode`，沒有真的註冊）仍會看到自己的歡迎、讀取中不催建檔。
- `tests/test_empty_states.py`、`tests/test_tabs_memories.py`、`tests/test_trends_age_axes.py`、`tests/test_date_inputs.py`、`tests/test_pet_detail.py`、`tests/test_profile_backup.py`、`tests/test_storage_failclosed.py`

## 還沒驗、不能當成完成

- 沒有 iPhone 實機，也沒有量真人從打開到建好第一隻要幾秒。自動測試的 0.20 秒只代表程式路徑，不是飼主操作時間。
- 新帳號只在測試裡把模式改成雲端、帳號 id 設成 `new-account`。沒有真的註冊、登入或寫入正式庫。
- 略過只記在這台瀏覽器。換手機、清網站資料，或另一個帳號，會再看到第一次說明。這是刻意的，避免把訪客的略過套到新帳號。
- 雲端讀取中只顯示「正在讀取」，不提供建立按鈕。讀取失敗時仍沿用原本的錯誤橫幅。
- 測試版最多兩隻毛孩的限制沒有改。
- 進場動畫、寵物音效沒有做。
- 清單 PD-02-01～02-06 維持未勾。
