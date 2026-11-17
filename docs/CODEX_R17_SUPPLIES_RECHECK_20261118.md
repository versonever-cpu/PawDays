# R17／Claude ROUND21 用品功能複驗（2026-11-18）

本輪接續既有30輪佇列，沒有重新建立批次。R17由Claude ROUND21實作的16項能力C-R21-F01～F16，原逐項定義見CLAUDE_ROUND_20261117E.md；本輪只補驗，不把驗證再算成16項新功能。

## 實際執行

原工作樹db7d384整合版（程式來源02072ef），以既有Playwright164、既有pw-browsers，分別設定PAWDAYS_BROWSER=chromium及webkit，直接執行 `python tests/fixtures/claude_round21_cases.py`。

兩引擎均exit0、各127檢查通過。fixture從健康頁既有用品入口，輸入假毛孩、備品/批號/日期/購買數量/價格/商店、補貨/取消/復原、分享/檔案/來源切換等正常與錯誤操作。未改任何原斷言、超時或產品來源；只有測試用公開config為空，不連正式資料。app.js以完整副本供測試，沒有刪除ROUND22～24。

日誌：/workspace/work/resume-2355-evidence/r21-chromium.log、r21-webkit.log。app SHA256同前一輪照片/提醒整合版1488b95e6e37b82ee6c8ba903efee4ab90604ad30c7f13adad5873154e2ead0c。

## 尚未完成

此127檢查是既有fixture在390px的操作覆蓋，不代表全站全部按鈕、20主題、320/430px和200%全部驗收。全站英文/控制項掃描、完整WebKit仍有未完成與失敗；基金六組由Claude ROUND24接手，這端不撞檔。真iPhone、正式雲端、同步與資料庫授權不由本輪推定通過。

R20 G1～G8互審及已執行日期邊界反例另見CODEX_CLAUDE_R20_REVIEW_20261118.md。R17的補貨價錢原幣別在更改毛孩幣別後的歷史標示仍需專屬案例，不因127檢查過就宣稱這一點已驗證。
