# Claude｜健康、基金、活動紀錄刪除（2026-11-05，PR #20 移植）

分支：`claude/develop-record-delete` → 合併進 `develop`。只用假資料、本機真實 IndexedDB；**沒有動正式資料庫、main、付費設定**。

## 為什麼做
站長要求「加入刪除紀錄功能，刪除前要確認」。PR #20（舊版 main）已做過，比對 develop 後只有這三種紀錄還不能刪：

| PR #20 項目 | develop 現況 | 本輪 |
|---|---|---|
| 登出清除散步計時 | `returnToGuest()` 已清除 | 不移植 |
| 儲存中按完成打卡不遺失 | `saveCurrentWalk()` 已在忙碌時直接返回 | 不移植 |
| 負數金額 | `formatMoney` 已顯示 `-NT$` | 不移植 |
| Esc 關閉對話框 | 已有 | 不移植 |
| 停用／恢復用藥 | 「療程已結束」與編輯表單可改回使用中 | 不移植 |
| 日記／照片刪除 | `diaryDelete`、`photoDelete` 已有（日記刪除保留相簿照片） | 不移植 |
| **健康紀錄、基金收支、活動紀錄刪除** | 只有編輯或沒有操作 | **本輪實作** |
| Netlify 只改文件跳過部署 | develop 不正式部署 | 暫不移植，發布前再處理 |

## 行為
- 健康紀錄、基金紀錄：「編輯」視窗底部有「刪除這筆紀錄」。活動紀錄：活動歷史每列有「刪除」。
- **兩段確認**（與 `diaryDelete` 相同）：第一次按只會變成「再按一次確認刪除，無法復原」，第二次才刪。沒有可見按鈕的程式呼叫一律不刪。
- 拒絕刪除：
  - 例行照護的完成紀錄（被 `care_routines.completion_log` 引用，或正在等待撤回）：請到例行照護撤回，否則撤回會壞。
  - 剛新增、畫面上還有「復原」的體重。
  - 仍在保存中的活動計時。
- 群組共同支出：只刪目前毛孩的那一筆分攤，確認文字與完成訊息都會說「其他毛孩的分攤保留」。
- 新字串都用 `uiCopy(中文, 英文)`，不改英文對照表。
- 寫入走既有 `write(table,{},'delete',id)`：雲端未讀取完成、離線、忙碌時沿用原本的拒絕規則。

## 修改範圍（依看板鎖定）
`app.js`：`editHealth`、`editFund` 視窗結尾、`walk()` 活動歷史列、`handleAction` 新增 `recordDelete`、新增 `RECORD_DELETE_TABLES`／`recordDeleteButton`／`recordDeleteBlocked`。未改體重／今日提醒、保留設定、推播、`sw.js`。

## 驗證
- 新增 `tests/test_record_delete.py`：兩段確認、程式呼叫不刪、例行照護完成紀錄被擋、群組分攤說明、基金餘額更新、活動列表刪除、重新載入後仍刪除。
- 本機 Chromium 通過：`test_record_delete`、`sweep_all_buttons`（508 個控制項）、`test_local_ui`、`test_empty_states`、`test_accessibility_basics`、`test_fund_pagination`、`test_diary_photo_management`、`test_content_guards`、`test_boundary_data`、`test_fund_native_keyboard`、`test_custom_fund_categories`；`check_release_scope`、`check_secrets_and_deps` 通過。
- **未測試**：WebKit（本環境沒有 WebKit，以 CI 為準）、雲端刪除與 RLS、家人共享成員權限、iPhone 實機。
