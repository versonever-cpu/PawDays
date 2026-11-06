# PawDays 介面欄位、便捷操作與配色稽核（2026-11-07）

## 固定版本與整合狀態
本輪讀取 develop `90e3cd47805d39f0ef0f9f0c258ab21d256eeeea`。Claude batch 20 已於該版交付，含 16 個便捷增量、6 個修正；`docs/CLAUDE_BATCH20_FEEDBACK_20261107.md` 提供假資料測試與 20 主題檢查。另一 GPT 的分享審閱仍在工作看板「進行中」，尚未提交，不能把它視作已整合。PR #6 維持 draft，main、Netlify、正式 Supabase 均未變更。

## 自動稽核補強
新增兩個彼此獨立、**不載入正式網站**的開發檔案：

- `tests/fixtures/control_accessibility_audit.js`：注入本機測試頁，盤查可見控制元件、欄位名稱、按鈕名稱、44px 點擊區、同一表單或視窗內的疑似重複動作；按 WCAG 2.2 AA 文字對比 4.5:1／大字 3:1、非文字控制元件邊界 **3:1** 回傳問題清單。原有 Claude `contrast_audit.js` 的部分控制邊界只以 1.35:1 判斷，因此新檢查更嚴格，不能拿原測試「全綠」直接推論所有控制都達到 WCAG 1.4.11。44px 來自專案規格，比 WCAG 2.2 AA 的一般 24px 門檻嚴格。
- `tests/test_control_accessibility_audit.cjs`：針對顏色解析、透明度混色、WCAG 比值及無效 document 驗證的 Node 契約測試。它不需要 Supabase、正式帳號或瀏覽器登入。

已從 GitHub 最新內容直接編譯並執行稽核核心數學測試：JS syntax、黑白 21:1、#777 白底約 4.478:1、RGBA、CSS `color(srgb)`、透明混色、無效文件拒絕均通過（7 項）。**本輪尚未用真實 20 主題頁面執行新稽核**，因此它發現的疑似重複控制與較嚴格的 3:1 實測缺口尚未確認；不能逕行刪除看似同名、卻操作不同寵物／紀錄的按鈕。

## 已核對與不能冒稱完成的部分
- Claude batch 20：海報照片多選、就醫包逐日統計、欄位快捷、即時主題預覽、字數計數等已推到 develop；測試文件記載 Chromium 本機 111 個通過和 20 主題檢查，但 iPhone、真人色弱觀察未驗。
- 基於 `90e3cd4` 的 GitHub workflow `42273824460` 當時兩個工作（browser-smoke／Safari WebKit）都還在執行。不可把 run-in-progress 當成 success；也不涵蓋之後新增的兩份獨立稽核程式。
- Claude batch 17 的真實 Supabase 專案雙測試帳號：測試文件記載 API 76 項、Chromium App 16 項通過，但本輪**沒有重新登入**。對已預先讀取的簽名照片網址，移除家庭成員後 CDN 仍可能暫時可用；未達嚴格的「即時撤權」驗收標準。
- 新增欄位及按鈕應「先查是否已存在」後才補：日期今天／昨天、用藥最近常用、重複貼上的快捷、相同記錄的兩個儲存動作是優先檢查候選；只對真正重複且相同作用域的入口提出刪除。不得自動刪掉確認、取消、復原、資料匯出或安全提示。

## 後續驗證命令（在完整 repo 且有瀏覽器的工作目錄）
```bash
node tests/test_control_accessibility_audit.cjs
node --check tests/fixtures/control_accessibility_audit.js
python3 tests/test_record_delete.py
PAWDAYS_BROWSER=webkit python3 tests/test_record_delete.py
bash tests/run_all_local.sh
```

若進一步串接 20 組主題測試，須先在工作看板領取 `tests/fixtures/claude_b20_cases.py` 的測試檔案所有權，於每組主題、每頁及每個視窗呼叫 `PawDaysControlAudit.inspect({scope: document.querySelector('.modal')||document.body})`，逐項人工確認可能是 false positive 的透明底按鈕、文字型連結及多筆列表動作。新稽核目前不會阻斷 CI，仍需接線與實跑。

安全規則：不修改 main，不對正式庫測試寫入、不使用或重設帳號密碼、不刪真實資料，不合併 PR #6。
