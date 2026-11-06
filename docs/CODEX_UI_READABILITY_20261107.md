# PawDays｜20 組外觀、控制可讀性與假資料回歸（2026-11-07）

## 本輪範圍
以 develop `6320512` 起點，所有程式只推 develop、保留 PR #6 draft；不改 main、Supabase 正式資料、OAuth 或 Netlify 部署。與 Claude 第 20 批及分享審閱的 generated 模組隔離。採用真正 Chromium / Playwright WebKit 的本機假資料測試，WebKit 僅為 Safari 引擎近似，不等於 iPhone 實機。

### 已有驗收基線
- GitHub [42278457208](https://github.com/versonever-cpu/PawDays/actions/runs/42278457208) 的 **Chromium browser-smoke 105/105、Safari WebKit 70/70 CI 步驟成功**（兩 job 最終 success），程式基準 `61a38c0`。
- 這版 WebKit 以 20 配色 ×（5 主頁＋4 彈窗）＝180 稽核情境（假寵物、日記、基金及備份流程）回報：**nontext-contrast 705、text-contrast 45、touch-target 40**。這是跨配色／頁面重複的掃描報告數，**非 790 個不同 bug**；且部分純文字按鈕／背景推算可能誤報。CI 沒將候選掃描視為致命失敗，不能把全綠解讀成零可及性問題。

### 本輪交付
1. 純文字型 `.mini-link` 點擊入口加明確底線，文字呈現不再只靠主題色區別，鍵盤聚焦保持 3px 清楚外框（style.css）。
2. `tests/fixtures/control_accessibility_audit.js` 回報帶入類別、動作、可見文字與比值；略過 `inert` 背景，避免把彈窗後面不可操作的背景誤列為可見控制。
3. Chromium `tests/test_accessibility_basics.py` 及 Safari WebKit `tests/test_webkit_smoke.py` 將 180 情境回報轉為**逐類代表元件**（表單、按鈕、欄位、觸控尺寸）的清單，供修復真缺陷，不憑同名 action 直接刪有不同 pet/record scope 的按鈕。
4. 使用既有 20 配色 `--green`／`--paper` 設計 token，為次要／外框按鈕、非狀態編輯小鈕、未選取的快速分類及一般未出錯輸入框補更清楚的 1px 主題色邊框。保留成功、待完成、提醒、刪除、輸入錯誤的原狀態顏色。
5. 新增雙瀏覽器**計算實際 CSS 顏色**的 WCAG 1.4.11 測試：20 配色下基金主頁的 secondary/outline 按鈕、支出金額輸入框相對 `--paper` 至少 3:1，不能靠預設色票推定通過。

### 仍需追蹤
- 本輪新 CSS 和新強制對比斷言 **尚未得到終版 CI 全綠確認**；不能把上一版 `61a38c0` 結果算給新改動。
- 針對上面 705／45／40 個重複候選，要按新代表元件清單去重、確認是否真未達規範，才改變布局、色彩或刪除 UI。整個頁面中所有圖示、漸層與原生 iOS 介面仍需要真人檢視。
- 正式登入／帳號切換／Storage RLS、Google OAuth、iPhone 相簿及分享面板不可由假資料 WebKit 自動測試取代。
- 現階段功能仍有 checklist 部分完成項；本輪是回歸／可讀性改良，**不是 15 個新的完整功能**。

已知歷史：Supabase 正式專案的唯讀 security advisor 檢查另見 [SUPABASE_READONLY_AUDIT_20261107.md](SUPABASE_READONLY_AUDIT_20261107.md)。不做未經批准的正式資料操作。


## WebKit 逐元件證據與後續修正

- 原始 [42280378699](https://github.com/versonever-cpu/PawDays/actions/runs/42280378699) 的 WebKit 70/70 CI 步驟通過；180情境仍有 705 nontext / 45 text / 40 touch 重複候選。從真實瀏覽器 log 取樣顯示：
  - `button.pet-switch` 邊界約 **1.74:1**；
  - `button.button.outline` 的紀錄總覽、首頁排序、聲音與紀錄推薦等約 **1.74:1**；
  - `button.panel.panel-button.observation-group` 的飲食／排泄／嘔吐／護理卡約 **1.74:1**；
  - `button.mini-link.reminder-button` 的提醒設定約 **1.67:1**；
  - `button.button.wide[data-action=addDiary]` 與 `button.button.secondary.wide[data-action=fundGoal]` 各 **42px 高**，低於 PawDays 44px 手機目標；
  - 深色模式 `button.avatar.avatar-button` 及 `div.walk-face` 的「文字」比值被列為 **1.66–2.18:1**，但取樣文字是彩色 `🐕` Emoji。此為使用繼承色估算彩色圖像的假陽性，不能當一般文字不足。
- `347bba3`：針對上述確定的可見按鈕與卡片，調整 `.pet-switch`、`.panel.panel-button.observation-group`、`.mini-link.reminder-button` 的主題外框，並讓 `.button` 至少 44px 高。先前 `aeb69f7` 也補一般 `.button.secondary/.outline`、非狀態小按鈕、未選取類別與正常輸入框的主題外框。沒有改業務資料與按鈕 action。
- `f9b07c6`：稽核器在文字對比步驟排除純 Emoji 文字節點，保留有真正字母、數字與漢字的可讀文字核查；對 avatar 仍保留非文字邊框候選供人工核對真實頭像環圈。
- 將配色掃描擴大為每瀏覽器 **20 種 ×（5 個頁籤＋10 個視窗）＝300 個情境**，新增用藥、活動補記、存入基金、外觀、看診準備包和照護交接卡。兩引擎強制檢查主題計算後的基金 secondary/outline 按鈕、支出金額欄 3:1，以及首頁已知低對比元件、所有常見 `.button/.mini-button/.mini-link` 44px 點擊高度。
- 最新候選 [42282214026](https://github.com/versonever-cpu/PawDays/actions/runs/42282214026) 基於 `54606de` 已啟動；查詢時兩個 CI job **尚在執行**，因此上述新 CSS、300情境及硬性 3:1/44px 斷言**尚不可標為正式通過**。

