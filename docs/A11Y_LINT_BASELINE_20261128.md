# 無障礙與程式檢查基準（2026-11-28，只出報告、不擋 CI）

## 新增的開發工具（devDependencies，不會上線）
- axe-core 4.14.1（MPL-2.0）、@axe-core/playwright 4.14.1（MPL-2.0）、html-validate 11.23.0（MIT）。
- 測試用 Python Playwright 搭配預裝的 Chromium，把 `node_modules/axe-core/axe.min.js` 注入頁面，不用另外執行 `playwright install`。@axe-core/playwright 先裝好，留給之後的 Node 測試用。

## 執行
```
npm install
python tests/test_a11y_axe.py            # 報告寫到 tests/a11y_report/（不進 git）
npx html-validate index.html
```
這支測試一律以 0 結束；違規都修完後，再改成會讓 CI 失敗。這次沒有改 CI。

## 基準數字
| 檢查 | 結果 |
|---|---|
| axe（390 寬，5 個分頁，淺色和深色） | 2 條規則、10 個節點：page-has-heading-one（moderate，首頁、健康、回憶·活動、基金四頁 × 2 主題，各 1）；label-content-name-mismatch（serious，首頁 `.dose-check`，2 個主題各 1）。設定頁 0。 |
| html-validate（index.html） | 7 則，都是風格：5 個按鈕沒寫 type、DOCTYPE 大小寫、role=presentation 寫法。 |
| ESLint（app.js、backup.js、config.js、offline-queue.js） | 可能是 bug 的：23 則重複 key（英文對照表）、3 則 `close` 跟全域同名、1 則稀疏陣列。其餘 560 多則屬於風格或設計如此。 |
| stylelint（style.css 靜態檔） | 排版相關：no-descending-specificity 138、no-duplicate-selectors 45。其餘 200 多則是寫法風格。 |

詳細報告（scratchpad）：AXE_REPORT.md、HTML_VALIDATE.md、LINT_REPORT.md。下一批排版審核以 LINT_REPORT 的「排版相關」為起點。

## 11/28 修正批結果
| 檢查 | 修正後 |
|---|---|
| axe | **0 違規**（5 分頁 × 淺色／深色）。每頁加一個只給螢幕閱讀器的 h1「PawDays · 分頁名」（畫面不變）；打卡鈕朗讀名稱改成「畫面文字：原說明」。已截圖確認設定頁真的打開、深色真的套上。`tests/test_a11y_axe.py` 改成有違規就失敗（`A11Y_REPORT_ONLY=1` 可只出報告；`A11Y_SHOTS=<資料夾>` 存截圖），本機回歸會自動跑到。 |
| html-validate | **0**：分頁按鈕加 `type="button"`、DOCTYPE 大寫、overlay 改 `role="none"`。 |
| ESLint（Claude 範圍） | 稀疏陣列改成 `[null,'🧾']`。`close` 3 則**不改**：app.js 是 module，`close` 是模組內函式、不是 window.close，屬 ESLint 用 script 模式掃的誤報；改名會牽動上百個呼叫點。重複 key 23 則、「一次買斷」英文字樣屬 GPT。 |
| stylelint | **這批不動 style.css**。45 個重複選擇器多半是分層補丁（同一選擇器在後面刻意覆蓋，例如 `[data-theme=dark]`／`[data-accent=*]` 第二組色票、`.tabbar`、`.toast`），合併會改變中間其他規則的覆蓋順序；加上 app.js 執行時還注入大量 `!important` 樣式，靜態合併的收益小、回歸風險高。138 則 descending-specificity 同理。建議等 GPT 下次改 style.css（其 2px ink 清單整理）時一起分組處理，每組附 390／320 淺深色截圖比對。 |
| CI | `ci.yml` 仍在 GPT 鎖定範圍內，沒改。請 GPT 接線時：先 `npm ci`，再跑 `python tests/test_a11y_axe.py`（現在已是擋 CI 的嚴格模式）。 |
