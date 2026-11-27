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
