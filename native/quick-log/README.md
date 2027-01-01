# 主畫面快速紀錄

狀態（2026-12-23）：網頁端的連結和長按圖示捷徑已完成並測過；Android／iPhone 小工具只有原始碼，**沒有編譯，也沒有在手機上跑過**。

| 平台 | 現在可用 | 真正的主畫面小工具 |
|---|---|---|
| Android（Chrome 安裝到主畫面） | 長按圖示：記一筆、體重、異常（Android 只顯示前三項） | 要打包成 Android App；原始碼在 `android/` |
| iPhone | 沒有。加到主畫面的網頁 App 不提供捷徑，也不能放小工具 | 要 Mac＋Xcode＋Apple 開發者帳號；原始碼在 `ios/`，接在 PR #24 的外殼上 |
| 電腦（Chrome／Edge 安裝） | 在圖示按右鍵：四個捷徑 | 不做 |

## 連結

- 網頁：`index.html#quick=log|weight|abnormal|diary|expense`
- 原生殼：`pawdays://quick/log`（同樣五個）。需要 `@capacitor/app`，網頁端由 `features/claude-round31.js` 接手。

只打開既有表單，不會自己存檔；打開後網址會清掉，重新整理不會再跳出來；畫面上有還沒存的內容時不會蓋掉。
小工具不顯示毛孩名字或健康資料，所以不需要共用儲存空間。「小工具裡不能直接按完成」沿用持有人在 PR #24 的決定。

## 下一步

1. PR #24 的 Capacitor 外殼加上 Android 平台與 `@capacitor/app`（現在只有 iOS）。
2. Android：把 `android/` 併進產生的專案，編譯測試版 APK，用實機確認四個按鈕、App 已開啟／未開啟、有未存內容三種情況。
3. iPhone：把 `ios/QuickLogWidget.swift` 加進 Widget 擴充，走 TestFlight 實機確認。
