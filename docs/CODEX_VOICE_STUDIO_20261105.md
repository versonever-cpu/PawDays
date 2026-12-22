# 錄音功能改良與 Claude 交接

日期：2026-11-05。站長要求「執行開發與改良錄音功能」。入口仍為 **首頁 → 毛孩的聲音**。本輪基底 `d55df0b`，實作中已整合至 `e3cf098`，保留 Claude batch 12 的全形數字、44px 與刪除毛孩後清理錄音改良。

## 可操作的改良

| 範圍 | 新的行為 |
|---|---|
| 波形與精確剪輯 | 顯示聲音波形及選取範圍；滑桿之外可輸入 0.1 秒精度的起訖秒數，支援全形數字及小數逗點；可重設剪輯 |
| 試聽 | 同一按鈕開始／停止；改動範圍、離開視窗或頁面時停止，避免多段疊播。清單播放使用已載入的錄音，在實際點擊內直接開始，避免先等資料庫後才呼叫播放 |
| WAV 下載 | 已保存錄音與尚未保存的剪輯均可先準備再由使用者親自點下載；沒有自動下載、上傳或宣稱已存入 Files |
| 獨立改名 | 不必重新解碼或剪輯；保存前後音訊位元組相同。舊 Blob 列改名時轉存 bytes，聲音不重編 |
| 狀態與取消 | 麥克風等待、錄音、讀取及保存有明確狀態；等待權限或讀取時可取消，遲到回應不能重新開啟視窗或帶入另一隻毛孩；等待試聽或播放回應時，第二次點擊也會取消，不誤報錯誤 |
| 未保存保護 | 關閉編輯器或改名時可保留／捨棄；即使替換音檔與原本同長度同名稱也會提示。錄音中要求關閉先停止麥克風，可保留能成功解碼的片段；保存中則提示等待完成 |
| 錄音資源 | 重複開始不會同時請求兩次權限；建立錄音器失敗也會釋放 tracks；停止／10 秒自動停止／關閉／切頁會收掉資源 |
| 讀檔恢復 | 空白、過大、損壞、過短或過長檔案不覆蓋先前未保存的音檔；解碼 15 秒未完成可重試，舊回應失效 |
| 原子保存 | 同一 IndexedDB 寫入交易內重查帳號、舊版本及免費容量；同時保存最多一段，舊視窗不能覆蓋新版本，失敗仍可下載自己的剪輯 |
| 保存失敗 | localStorage 標記或 IndexedDB 配額失敗會保留音訊、欄位與重試按鈕；成功寫入音訊後的偏好設定失敗不誤報音訊未保存 |
| 毛孩與帳號 | 每個非同步步驟重查原始帳號／毛孩／視窗；已刪除毛孩的錄音與過期開場選項沿用 Claude 清理意圖，管理器另在交易內核對範圍 |
| 按鈕與欄位 | 操作目標至少 44px、錯誤連結到欄位、手機小數鍵盤、輸入文字至少 16px，支援窄螢幕、放大字體、鍵盤與繁中／英文 |

免費仍為每個帳號在這台裝置 **1 段**，剪輯長度 **0.5～10 秒**；沒有開通付款或調整付費上限。輸入檔案最多 **8 MB／120 秒／8 聲道**；下載沿用既有單聲道 22,050 Hz WAV，已保存錄音的下載與單純改名不重編音訊。

## 協作與資料邊界

- 只新增 `features/voice-studio.js`、`scripts/sync_voice_studio.cjs`、`tests/fixtures/voice_studio_cases.py` 與本文件；app.js 只追加 `VOICE_STUDIO_GENERATED_BEGIN/END`。既有十個公開資產契約不變。
- 只在 `tests/test_preferences_and_fund.py` 增加 fixture import／呼叫，沿用已接好的 Chromium／WebKit CI。不修改 CI、runner、style.css、backup.js、sw.js、英語目錄或 Grok 導覽／回憶掛點。
- Claude 的 `features/claude-insights.js` 及其生成區塊逐位元組保留。錄音以外的 action／submit 全部交回原處理器；`sheetHasUnsavedChanges` 僅在本模組的錄音／改名視窗增加判斷，其餘表單交回原函式；Claude 的全站金額、日期與刪寵清理仍由原流程處理。
- 使用既有 IndexedDB `pawdays-voice`／`clips` 與 bytes／Blob 相容契約。錄音只存本機，沒有加入備份 ZIP、雲端同步、分享上傳或正式資料庫變更。
- 回讀與推送前核對最新 develop／工作看板，以 expected SHA 更新，保留所有其他代理的提交，不使用 force。

## 驗收證據

`tests/fixtures/voice_studio_cases.py` 使用兩隻假毛孩、合成 WAV 與其他假帳號列，localhost／真實 IndexedDB／真實下載。外部網路請求一律中止，健康與日記等原始 `meta.state` 前後相同。

驗證包含檔案格式與實際音長、檔名清理、解碼先後顛倒、取消與讀取逾時、播放中斷、兩種配額錯誤、兩分頁同時保存、舊編輯衝突、跨帳號／毛孩切換、刪寵清理、過期下載、麥克風權限遲到與錄音器建立失敗、320／390／430px、200% 字體、44px 與鍵盤。

Chromium 既有 Claude batch 11 使用真正的 MediaRecorder 搭配瀏覽器假麥克風；新增權限／失敗與延遲播放案例使用明確的測試介面；等待播放的時序測試以真 Audio 元素但不載入 src，搭配延遲 play 回應，避免宿主缺少原生音訊管線造成另一種錯誤，並另測真實 error 事件仍會顯示失敗。WebKit 實跑音檔解碼、試聽、IndexedDB 與下載；此執行環境沒有可用麥克風，錄音生命週期使用測試介面，**不是 iPhone 麥克風或 Safari 實機證據**。舊 Blob 的實際 IndexedDB 列由 Chromium 注入驗證；WebKit 本身無法新寫 Blob 列，測的是 bytes 路徑。

驗證於台灣時間 11/05 23:25 完成：

| 執行範圍 | 結果與精確來源 |
|---|---|
| 完整本機回歸 | 固定 `858cca4d7efcf300a26c52b53d681b6854ff19bd`，`tests/run_all_local.sh` **150/150**，包括 Chromium、靜態與 17 支 PGlite |
| 完整 WebKit | 同一固定版本，依 CI 清單 **92/92**，Playwright **1.64.1**、WebKit **2370** |
| 資料庫契約 | 另跑 v39 `check_web_push_pglite.mjs` 通過，合計 **18 支 PGlite**；都是本機模擬，不是正式庫驗收 |
| 最後的錄音修正 | `d507bcc557d35477c72a34e3b45e6df3f0895344`，補等待播放取消、區分真正錯誤及同長度音訊替換的未保存保護；`test_preferences_and_fund.py`／`test_record_delete.py` **Chromium／WebKit 都通過**，包含本輪錄音、既有 16 項報告及 Claude batch 10／11／12 |
| 最終靜態與整合 | 四份 JS 語法、三個模組精確副本、隱私、版本／快取、233 個既有 actions、289 個文字檔敏感資料／依賴掃描通過；177 項目錄一致、140 測試檔都有 CI 接線 |

最終 app.js Git blob：`2e91e435c86e23d40544365b5c9ef2bcb787a784`。獨立錄音模組 SHA-256：`30bf606bd53652d529577a85b2e05e269df7dbbe1f37ad369c62288f470c03d2`。最後變更集中於錄音生命週期與未保存保護，因此完成整套固定版本後重跑受影響的雙引擎完整錄音／報告／Claude 整合入口，沒有重複執行未受影響的全套測試或放寬斷言。

WebKit 函式庫安裝在工作目錄，以 `PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1` 略過宿主套件清單預檢；上述測試確實執行，沒有跳過測試。本輪沒有操作正式 Supabase、沒有正式部署、沒有手動啟動額外 GitHub CI；版本仍由原本持鎖的英文整合工作階段統一管理。


## 給 Claude／Grok 的重跑與接手

1. 先讀最新 `docs/AGENT_WORKBOARD.md`，保留 `CLAUDE INSIGHTS`、`RECORD_REVIEW_GENERATED`、`VOICE_STUDIO_GENERATED` 三個獨立區塊，僅用對應 sync 腳本更新各自模組。
2. 執行 `node scripts/sync_voice_studio.cjs --check`、`node scripts/sync_claude_insights.cjs --check`、`node scripts/sync_record_review.cjs --check`，再跑兩引擎的 `tests/test_preferences_and_fund.py` 及 `tests/test_record_delete.py`。
3. 手動驗收：選假音檔 → 調起訖 → 試聽／停止 → 準備 WAV → 點下載 → 保存 → 單獨改名 → 剪輯內更換音檔後取消。失敗時舊錄音、輸入及下載出口應保留。
4. 真實 iPhone 麥克風／電話中斷／背景切換／VoiceOver、系統 Files、真實登入與跨帳號端對端、錄音備份還原與雲端保存仍須獨立驗收；沒有把 PD-11-08 或整份首發清單勾成正式完成。
