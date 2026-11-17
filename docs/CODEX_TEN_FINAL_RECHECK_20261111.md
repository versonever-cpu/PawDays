# 十輪整合回歸補驗（2026-11-11）

這份紀錄保留較早候選的實際失敗，以及合併後的定向重驗；不能用各輪獨立通過替代整站通過。

## 原整批結果

產品快照：`950e55f`，`app.js` SHA256 `8f85da9746fbbe05c721f2f3150d70ea72cb9ce676437e650ebaa62eb52531cd`。

| 引擎 | 實際完成 | 失敗入口 |
|---|---|---|
| Chromium | 154／155 | `tests/test_preferences_and_fund.py` |
| WebKit | 90／92 | 同上，以及 `tests/test_retention_frontend.py` |

Chromium 的偏好／基金總入口在較早的匯出檔檢查案例停下：斷言仍要求5個工具，而本輪已新增10個工具，畫面實際是15個。這是在進入本輪10個fixture之前失敗，不能把整個總入口記作通過。

WebKit 的偏好／基金總入口在錯誤提示的可見狀態等待失敗。保留輸入、持續的表單錯誤與短暫toast需分開核對；最新develop已加入持續錯誤訊息的等待，合併後再實測。

WebKit 的保留設定案例，在依序輸入錯誤天數並點「下一步」時逾時。日誌顯示定位與捲動已完成，點擊動作後仍未在5秒內返回；此證據不足以確認產品根因，不能直接歸因於資源負載或放寬等待掩蓋。

## 已做的驗收修正

- 匯出檔檢查案例不再只要求舊的5個入口。現在嚴格核對15個唯一工具ID，原五個及本輪十個全部必須存在，缺少、重複或多出的入口都會失敗。
- Python語法編譯通過；瀏覽器補驗須等待合併來源生成完成。

## 英文殘留

較早Chromium全站走訪：418個入口、900次控制操作、357個欄位操作、0頁面錯誤，仍有4種中文介面片段。四種都來自「主人感覺的程度」「和進食的關係」兩個標籤，分別出現在摘要與optional欄位。最新develop英文來源已含兩個精確對照；本補驗不重複修改同一來源，待合併後重新生成與實際走訪。

## 合併後狀態

合併後產品快照：`44043ca`（來源包含d5c5f51），`app.js` SHA256 `63fce87b7a5d129c8acf8a85db1e543dcb323d0e116c42bfca4abf96dcf1a9a3`。

- 匯出檔檢查完整案例已在Chromium、WebKit通過，包含15個唯一工具入口、實際檔案／下載、20主題、非同步取消／來源漂移及原資料不變。
- 原保留設定測試在同時重驗時，Chromium第48行填天數、WebKit第80行換尺寸後點按各逾時；未放寬5秒門檻、未修改產品。另以僅增加外部列印的相同案例，在Chromium與WebKit均通過全部18組手機版面與正常／錯誤流程，exit 0；仍不足以確認逾時根因或宣稱原入口穩定，原失敗保留。
- 完整偏好／基金總入口兩引擎都已越過前段基金日期錯誤驗收、錄音及所有舊workbench工具與market UX。在開始新tracking fixture時，兩者均被來源／產生區塊同步閘門擋下（本輪P4並行開發已修改來源而尚未重新生成）。這不是十輪新工具的行為失敗，也不是完整總入口通過；不移除同步閘門，固定來源後仍須重跑。

最終完整回歸、全站英文及主題檢查以root固定候選版本的紀錄為準；本文件不代表iPhone實機、正式Auth或真正跨帳號資料隔離已驗收。

## 可重現指令與日誌

- 聚焦檢查：`/workspace/work/run_ten_legacy_focus_20261111.py`，日誌`/workspace/work/ten-legacy-focus-{chromium,webkit}-20261111.log`；兩個inspector實測通過，保留設定原入口逾時保留。
- 保留設定僅加列印診斷：`/workspace/work/debug_retention_20261111.py`（Chromium）及`debug_retention_theme_20261111.py`（WebKit）；日誌`ten-retention-debug-{engine}-20261111.log`，兩者exit0，未放寬時間／原斷言。
- 完整偏好入口：`PYTHONPATH=/workspace/work/playwright164:/workspace/work/two-cycle-development-20261109/tests PLAYWRIGHT_BROWSERS_PATH=/workspace/work/pw-browsers PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 PAWDAYS_BROWSER=<engine> python -u tests/test_preferences_and_fund.py`；日誌`/workspace/work/ten-legacy-prefs-{engine}-20261111.log`。
