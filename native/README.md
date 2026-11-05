# PawDays 原生殼（路線 B 骨架）

這是 Capacitor iOS 殼與 Widget 擴充的骨架，不是已上架的 App，也還沒有在 iPhone 上跑過 WidgetKit。

完整契約、假資料優先序，以及還沒做完的項目，見 [docs/LANE_09_NATIVE_AND_TRACE.md](../docs/LANE_09_NATIVE_AND_TRACE.md)。

在這個資料夾裡：

- `capacitor/`：Capacitor 8.6.0 設定與網頁殼複製腳本。`www/index.html` 目前只是佔位頁。
- `widget/`：小工具優先序的唯一實作、假資料與本機檢查。
- `ios-widget/`：要在 Mac 上加進 Xcode 的 Swift 來源。這裡沒有 `.xcodeproj`。

本機檢查（不進 GitHub CI）：

```text
node native/widget/check-widget-contract.mjs
```
