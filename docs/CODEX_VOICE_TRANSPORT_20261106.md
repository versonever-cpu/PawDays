# 錄音操作續作與交接（2026-11-06）

本輪接續 `af000b0` 的錄音工作室。入口仍為 **首頁 → 毛孩的聲音**。領取時 develop 為 `99e2f63`；實際工作目錄已整合至 `ce9b9e1`，包含 Claude batch 13 金額顏色與 batch 14 備註系統聽寫提示。

## 新增操作

| 改良 | 使用者可操作的結果 |
|---|---|
| 起訖微調 | 在「微調剪輯區段」以 0.1 秒調開始／結束；會違反來源範圍或 0.5～10 秒長度的按鈕自動停用 |
| 整段移動 | 整段往前／往後 0.1 秒，保留原本長度；整數刻度避免小數累積誤差 |
| 首段／末段 | 一鍵選取最前或最後 10 秒；短於 10 秒則取整段 |
| 循環試聽 | 預設關閉，只重播選定的剪輯；切換循環先停止，必須再次點試聽，不會自動開始聲音 |
| 試聽進度 | 依真正 AudioContext 時間顯示選定區段的進度；循環跨越一輪仍留在選定長度內，停止或離開頁面會取消動畫並歸零 |
| 播放時間／定位 | 已存錄音顯示目前與總秒數，可滑動或用鍵盤移動位置；尚未取得有效原生時間資訊時停用定位並說明 |
| 暫停／繼續 | 保留同一音訊元素與位置，繼續播放不建立第二段音訊；等待繼續回應時仍可用停止取消 |
| 完成與中斷 | 播放結束、停止、切頁、切換帳號／毛孩均清除時間事件與資源，舊音訊的遲到事件不能更新新視窗 |
| 可及性 | 大按鈕、原生定位滑桿、即時「播放／停止」名稱與時間說明；微調工具預設收合，循環試聽不會被當成未儲存音訊 |

保留免費每帳號在本機一段、剪輯 0.5～10 秒、來源最多 8 MB／120 秒的規則。循環與播放狀態只在當前視窗使用；不寫進錄音、不改 ZIP、不開通付款、不自動上傳。

## 分工與檔案

- 只改 `features/voice-studio.js` 與 app.js 的 `VOICE_STUDIO_GENERATED` 區塊；沿用 `scripts/sync_voice_studio.cjs`。
- 新增 `tests/fixtures/voice_transport_cases.py`，由已接雙引擎 CI 的 `tests/test_preferences_and_fund.py` 呼叫。CI／runner 不變。
- 不改 Claude 的 insights／聽寫、Grok 導覽／回憶、英語目錄、style.css、backup.js 或 sw.js。已比對 app.js 專屬區塊之外的內容完全一致。
- 音檔保存與資料庫結構維持原契約；微調只改待保存的選取範圍，播放控制不改音訊位元組。

## 合成資料驗證

測試使用兩隻假毛孩與一段 12 秒 WAV（前兩秒靜音、後十秒有聲），外部請求封鎖，只用 localhost／真實 IndexedDB。

- 真正下載首段與末段 WAV，驗證 22,050 Hz、單聲道、音長十秒；首段開頭是靜音，末段開頭有聲，確認不是只改畫面數字。
- 0.1 秒邊界、保持長度移動、連點無誤差、無效欄位與舊下載連結撤銷。
- 兩引擎實際 Web Audio 循環跨越一輪，進度仍在範圍內，停止／切頁不繼續播放。
- 播放時間、暫停／繼續、鍵盤定位、未知時間與定位失敗、等待繼續時停止、播放結束，以及遲到事件的測試介面。
- Chromium 另用真正 HTMLAudioElement 播放、讀取進度、暫停、定位與繼續。WebKit 的時間／故障案例使用明確的音訊測試介面，沒有當成 iPhone 音訊硬體證據。
- 窄螢幕、200% 字體、44px 操作與英文；原始 `meta.state`、已存音訊雜湊前後相同。

### 最終實測（11/06 16:45 台灣時間）

固定程式來源為本機 `fd8dbae227d9598e914ef53b78c9f72ccceab6fe`；此後只補本交接文件，沒有再改程式。提交前確認最新 develop `522d0fa` 的本輪檔案仍與基底相符，保留 Claude 16:41 的 batch 13／14 完成紀錄。

| 檢查 | 實際結果 |
|---|---|
| 完整本機 runner | `PYTHONPATH=/workspace/work/playwright164 bash tests/run_all_local.sh`，**150/150，failed=0**；含 Chromium 全部整合案例、四個 JS 語法檢查、隱私／依賴／祕密掃描、需求／測試覆蓋與發布一致性 |
| CI WebKit 清單 | 依 `.github/workflows/ci.yml` 的 WebKit job 展開全部 **92 支**執行。首次 **91/92**；`test_care_routines.py` 第 33 行等待 150ms 的提示斷言失敗，未修改程式或測試，獨立重跑通過。不能把首次結果寫成 92/92 |
| 新錄音操作 | Chromium、WebKit 的 `voice_transport_cases` 各自通過，且已由上述完整整合入口再次執行；既有錄音工作室／報告與 Claude batch 10～14 也包含在回歸中 |
| 本機資料庫契約 | runner 內 17 支 PGlite，加獨立 `check_web_push_pglite.mjs`（v39 驗證／回滾／再套用），**18 支通過**；沒有連正式庫 |
| 模組同步 | voice-studio、claude-insights、record-review 三個 `--check` 通過；app.js 的錄音區塊以外內容與 `ce9b9e1` 逐位元組一致 |
| 手機畫面 | Chromium 合成音檔實際截圖檢查剪輯、微調、已暫停定位畫面；自動測試另覆蓋 320／390／430px、200% 字體、44px 控制與英文 |

測試使用 Playwright **1.64.1**、Chromium 與 WebKit **27.2／2370**。WebKit 缺的 Linux 動態庫只裝在工作目錄；`PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1` 略過系統套件清單預檢，實際 WebKit 瀏覽器與測試仍完整執行，不代表 iPhone 實機測試。`node_modules` 僅暫時連到隔離依賴目錄，交付前移除該連結。

受測與遠端交付內容需一致：app.js Git blob `8bc2f17540beb09a3ec96e88a94118995f44c816`；voice-studio Git blob `62bb7d02abb1f2fd8abc014184ca7a83f40b8d2f`，SHA-256 `2ab4c09dc7ba8a0e93e6d94b615ef0260de0a003ff81cd7c9df08535ef29e293`。只交付本節所述模組、app 專屬區塊、新 fixture／原入口接線與本文五檔。

## 給 Claude／Grok 的接手方式

1. 先讀 develop 的工作看板。更新錄音時只同步自己的生成區塊，保留其他模組；錄音動作由 `handleAction`／`handleSubmit` 進入。
2. 重跑 `node scripts/sync_voice_studio.cjs --check`、`node scripts/sync_claude_insights.cjs --check`、`node scripts/sync_record_review.cjs --check`。
3. 兩引擎跑 `tests/test_preferences_and_fund.py`（包含前輪報告／錄音及本輪控制）與 `tests/test_record_delete.py`（Claude batch 10～14）。
4. 手動驗收：選檔 → 展開微調 → 選末段 → 移動／調邊界 → 循環試聽／停止 → 保存 → 播放／暫停／定位／繼續 → 停止。只切換循環而沒有改音訊，關閉時不應詢問捨棄錄音。

錄音仍為本機保存，未正式部署；真實 iPhone 的音訊中斷、背景、VoiceOver、定位與硬體播放仍需實機驗收。沒有把 PD-11-08 或整份首發清單勾成正式完成。
