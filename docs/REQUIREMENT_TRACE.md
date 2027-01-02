# 需求追蹤表（自動產生）

由 `python3 scripts/trace_requirements.py --write` 產生；請勿手改。每列列出提到該任務 ID 的測試與其他檔案（程式、SQL、文件）。

**證據缺口（狀態寫部分實作，但沒有證據檔，也沒有程式／測試提到它）：** PD-01-03、PD-02-04、PD-03-01、PD-08-04、PD-08-06、PD-08-07、PD-08-08、PD-11-01、PD-11-02、PD-11-03、PD-11-04、PD-11-05、PD-14-01、PD-14-02、PD-16-04、PD-16-05、PD-21-05

| 任務 | 名稱 | 狀態 | 測試／檢查 | 其他關聯檔案 |
|---|---|---|---|---|
| PD-01-01 | 完整功能推出原則 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-01-02 | 規格版本與需求追蹤 | 已有部分實作／待完整驗收 | — | docs/CLAUDE_BATCH2_20261104.md<br>docs/REQUIREMENT_TRACE.md<br>docs/WORK_SPLIT_20261031.md<br>scripts/trace_requirements.py |
| PD-01-03 | 繁中台灣優先 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-01-04 | 醫療資訊界線 | 已有部分實作／待完整驗收 | tests/test_content_guards.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-01-05 | 零廣告與隱私預設 | 已有部分實作／待完整驗收 | tests/test_content_guards.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-01-06 | 發行範圍鎖定 | 已有部分實作／待完整驗收 | scripts/check_release_scope.cjs | docs/CLAUDE_BATCH3_20261105.md<br>docs/WORK_SPLIT_20261031.md |
| PD-02-01 | 五個底部分頁 | 已有部分實作／待完整驗收 | tests/test_tabs_memories.py | docs/CLAUDE_BATCH2_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-02-02 | 最少首次建立資料 | 已有部分實作／待完整驗收 | tests/test_first_run_minimal.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-02-03 | 略過後可補齊 | 已有部分實作／待完整驗收 | tests/test_first_run_minimal.py | app.js<br>docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-02-04 | 多毛孩切換 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-02-05 | 生日與大約年齡 | 已有部分實作／待完整驗收 | tests/test_pet_detail.py<br>tests/test_trends_age_axes.py | docs/I18N_AND_DISPLAY.md<br>docs/WORK_SPLIT_20261031.md |
| PD-02-06 | 原生日期輸入體驗 | 已有部分實作／待完整驗收 | tests/test_date_inputs.py | app.js<br>docs/CLAUDE_BATCH2_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-03-01 | 首頁順序 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-03-02 | 今日待辦彙整 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_frequency_recovery.py<br>tests/test_inline_tasks.py<br>tests/test_reminder_choices_activity.py<br>tests/test_reports_themes.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py<br>tests/test_trends_age_axes.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-03-03 | 完成進度 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_inline_tasks.py<br>tests/test_reminder_choices_activity.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-03-04 | 狀態與排序 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_frequency_recovery.py<br>tests/test_inline_tasks.py<br>tests/test_reports_themes.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-03-05 | 直接完成與撤銷 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_frequency_recovery.py<br>tests/test_inline_tasks.py<br>tests/test_reports_themes.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-03-06 | 跨午夜與時區 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-03-07 | 空狀態 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-04-01 | 上次數值與時間 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-04-02 | 一鍵同上次 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-04-03 | 體重數字鍵盤 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_daily_weight.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-04-04 | 飲食三選一 | 已有部分實作／待完整驗收 | — | app.js<br>docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-04-05 | 原頁保存回饋 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-04-06 | 真實復原 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-04-07 | 防重複與切換保護 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-05-01 | 食慾觀察 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | app.js<br>docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/GROUPED_OBSERVATIONS.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md<br>supabase/patches/v261-observations-approval-required.sql |
| PD-05-02 | 喝水觀察 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/GROUPED_OBSERVATIONS.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-05-03 | 便便觀察 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/GROUPED_OBSERVATIONS.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-05-04 | 尿尿觀察 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/GROUPED_OBSERVATIONS.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-05-05 | 嘔吐觀察 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/GROUPED_OBSERVATIONS.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-05-06 | 精神觀察 | 已有部分實作／待完整驗收 | — | docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-05-07 | 事件編輯刪除補登 | 已有部分實作／待完整驗收 | — | docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-05-08 | 最近七天彙整 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_grouped_observations.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/GROUPED_OBSERVATIONS.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-01 | 第二筆自動成圖 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_daily_weight.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-02 | 自動座標與區間 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_daily_weight.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-03 | 單位換算 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_daily_weight.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-04 | 同日多筆規則 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-05 | 數字有效性 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_daily_weight.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-06 | 異常差距確認 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-07 | 自訂圖表界線 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-06-08 | 圖表替代文字 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-01 | 內建照護類型 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_inline_tasks.py<br>tests/test_reminder_choices_activity.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md<br>supabase/patches/v27-care-routines-approval-required.sql |
| PD-07-02 | 頻率設定 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_frequency_recovery.py<br>tests/test_reminder_choices_activity.py<br>tests/test_reports_themes.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py<br>tests/test_trends_age_axes.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-03 | 固定日與完成後間隔 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_frequency_recovery.py<br>tests/test_reminder_choices_activity.py<br>tests/test_reports_themes.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py<br>tests/test_trends_age_axes.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-04 | 日期邊界 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_reminder_choices_activity.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-05 | 完成與下次日期 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_frequency_recovery.py<br>tests/test_inline_tasks.py<br>tests/test_reminder_choices_activity.py<br>tests/test_reports_themes.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py<br>tests/test_trends_age_axes.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-06 | 常見頻率範本 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_reminder_choices_activity.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-07 | 物種與年齡輔助 | 已有部分實作／待完整驗收 | tests/test_routine_suggestions.py | app.js<br>docs/CLAUDE_BATCH2_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-08 | 首頁與月曆整合 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_inline_tasks.py<br>tests/test_reminder_choices_activity.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-07-09 | 照護行事曆入口 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_reminder_choices_activity.py<br>tests/test_routine_cloud_atomic.py<br>tests/test_today_tasks_and_forms.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/TODAY_TASKS_AND_MOBILE_AUDIT.md<br>docs/WORK_SPLIT_20261031.md |
| PD-08-01 | 每藥每日三時段 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-08-02 | 排程與份量記錄 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-08-03 | 編輯後雙儲存按鈕 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-08-04 | 停用與結束處理 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-08-05 | 實際服藥時間與狀態 | 已有部分實作／待完整驗收 | tests/check_dose_actual_time_pglite.mjs<br>tests/test_dose_actual_status.py | app.js<br>docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md<br>style.css<br>supabase/patches/v36-dose-actual-time-approval-required.sql |
| PD-08-06 | 同步失敗與連點 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-08-07 | 回診卡 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-08-08 | 行事曆隱私 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-09-01 | iPhone 行事曆實機匯入 | 已有部分實作／待完整驗收 | tests/test_pet_detail.py | docs/DAILY_REMINDERS.md<br>docs/STATUS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-09-02 | 提醒狀態如實顯示 | 已有部分實作／待完整驗收 | tests/test_pet_detail.py | docs/DAILY_REMINDERS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-09-03 | 重複與修改策略 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_pet_detail.py<br>tests/test_reminder_choices_activity.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/DAILY_REMINDERS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-09-04 | 拒絕權限與無行事曆 | 已有部分實作／待完整驗收 | tests/test_pet_detail.py | docs/DAILY_REMINDERS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-09-05 | 原生 App 技術路線 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-09-06 | iPhone Widget | 待開發／待驗收 | — | docs/LANE_24_PET_GROUPS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-09-07 | Widget 刷新限制 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-09-08 | 原生通知策略 | 待開發／待驗收 | — | docs/DAILY_REMINDERS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-10-01 | 回憶整合 | 已有部分實作／待完整驗收 | tests/test_tabs_memories.py | docs/CLAUDE_BATCH2_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-10-02 | 日記完整操作 | 已有部分實作／待完整驗收 | tests/test_diary_photo_management.py | app.js<br>docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md<br>style.css |
| PD-10-03 | 照片管理 | 已有部分實作／待完整驗收 | tests/test_diary_photo_management.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-10-04 | 月曆時間軸 | 已有部分實作／待完整驗收 | — | docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-10-05 | 事件與計畫分別顯示 | 已有部分實作／待完整驗收 | tests/test_record_search.py | docs/RECORD_SEARCH_AND_ANNIVERSARIES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-10-06 | 日期與篩選 | 已有部分實作／待完整驗收 | tests/test_record_search.py | docs/RECORD_SEARCH_AND_ANNIVERSARIES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-10-07 | 搜尋與查找 | 已有部分實作／待完整驗收 | tests/test_record_search.py | docs/RECORD_SEARCH_AND_ANNIVERSARIES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-10-08 | 照片安全與效能 | 已有部分實作／待完整驗收 | tests/test_gallery_paging_orphans.py | app.js<br>docs/CLAUDE_BATCH2_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-11-01 | 現拍與選照片 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-11-02 | 手動裁切位置 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-11-03 | 方向與來源保留 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-11-04 | 上傳及綁定失敗 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-11-05 | 健康基本資料 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-11-06 | 相伴天數與年齡 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-11-07 | 生日與到家日倒數 | 已有部分實作／待完整驗收 | tests/test_preferences_and_fund.py | docs/PREFERENCES_AND_FUND.md<br>docs/RECORD_SEARCH_AND_ANNIVERSARIES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-12-01 | 貓狗常用預設 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/GROUPED_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-12-02 | 追蹤顯示管理 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_preferences_and_fund.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/PREFERENCES_AND_FUND.md<br>docs/WORK_SPLIT_20261031.md |
| PD-12-03 | 自訂追蹤項目 | 已有部分實作／待完整驗收 | tests/test_custom_trackers_backup.py<br>tests/test_custom_trackers_concurrency.py<br>tests/test_custom_trackers_contract.cjs<br>tests/test_custom_trackers_ui.py | AGENTS.md<br>docs/CUSTOM_TRACKERS_20261031.md<br>docs/STATUS.md<br>docs/WORK_SPLIT_20261031.md<br>features/custom-trackers.js |
| PD-12-04 | 自訂項目資料完整性 | 已有部分實作／待完整驗收 | tests/test_custom_trackers_backup.py<br>tests/test_custom_trackers_concurrency.py<br>tests/test_custom_trackers_contract.cjs<br>tests/test_custom_trackers_ui.py | docs/CUSTOM_TRACKERS_20261031.md<br>docs/WORK_SPLIT_20261031.md<br>features/custom-trackers.js |
| PD-12-05 | 精簡設定入口 | 已有部分實作／待完整驗收 | tests/test_settings_entry.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-12-06 | 功能發現與說明 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/GROUPED_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-13-01 | 家庭與毛孩授權模型 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-13-02 | 角色權限 | 已有部分實作／待完整驗收 | tests/check_role_matrix_pglite.mjs | docs/CLAUDE_BATCH3_20261105.md<br>docs/ROLE_PERMISSION_MATRIX.md<br>docs/WORK_SPLIT_20261031.md |
| PD-13-03 | 邀請連結 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-13-04 | 接受與移除成員 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-13-05 | 記錄者與修改軌跡 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-13-06 | 避免重複餵食給藥 | 已有部分實作／待完整驗收 | tests/test_dose_conflict_sync.py | app.js<br>docs/CLAUDE_BATCH3_20261105.md<br>docs/WORK_SPLIT_20261031.md |
| PD-13-07 | 離線協作狀態 | 已有部分實作／待完整驗收 | tests/test_dose_conflict_sync.py | app.js<br>docs/CLAUDE_BATCH3_20261105.md<br>docs/WORK_SPLIT_20261031.md |
| PD-13-08 | 擁有人移交與離開 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-13-09 | 跨家庭隔離測試 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-13-10 | 撤權後資料處理 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-13-11 | 共享 SQL 及正式套用 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-14-01 | 散步與玩耍計時 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-14-02 | 手動補登與修改 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-14-03 | 背景與中斷恢復 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-14-04 | 活動歷史與摘要 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_reminder_choices_activity.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/WORK_SPLIT_20261031.md |
| PD-15-01 | 保留基金分頁 | 已有部分實作／待完整驗收 | tests/test_fund_pagination.py | docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/PREFERENCES_AND_FUND.md<br>docs/WORK_SPLIT_20261031.md |
| PD-15-02 | 存入與支出分開 | 已有部分實作／待完整驗收 | tests/test_preferences_and_fund.py | docs/PREFERENCES_AND_FUND.md<br>docs/WORK_SPLIT_20261031.md |
| PD-15-03 | 目前毛孩自動帶入 | 已有部分實作／待完整驗收 | tests/test_fund_native_keyboard.py<br>tests/test_guest_pet_groups.py | docs/WORK_SPLIT_20261031.md |
| PD-15-04 | 支出分類 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_custom_fund_categories.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/CSV_STRUCTURED_EXPORT_20261030.md<br>docs/WORK_SPLIT_20261031.md |
| PD-15-05 | 分類圓餅圖與統計 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_preferences_and_fund.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/PREFERENCES_AND_FUND.md<br>docs/WORK_SPLIT_20261031.md |
| PD-15-06 | 多幣別資料模型 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-15-07 | 重複支出與範本需求覆核 | 待規格定案 | — | docs/WORK_SPLIT_20261031.md |
| PD-16-01 | 看診包彙整 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/GROUPED_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-16-02 | 資料完整度標示 | 已有部分實作／待完整驗收 | tests/test_grouped_observations.py | docs/GROUPED_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-16-03 | 分享前編輯與預覽 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/CODEX_TEN_ITEM_PLAN_20261030.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-16-04 | LINE 與系統分享 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-16-05 | 照護交接卡 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-16-06 | 可攜檔案輸出 | 已有部分實作／待完整驗收 | tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-17-01 | 文件類型 | 已有部分實作／待完整驗收 | tests/test_pet_documents.py | docs/PET_DOCUMENTS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-17-02 | 上傳與預覽 | 已有部分實作／待完整驗收 | tests/test_pet_documents.py | docs/PET_DOCUMENTS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-17-03 | 私密權限 | 已有部分實作／待完整驗收 | tests/check_pet_documents_pglite.mjs | docs/WORK_SPLIT_20261031.md<br>supabase/patches/v35-pet-documents-approval-required.sql |
| PD-17-04 | 文件資訊管理 | 已有部分實作／待完整驗收 | tests/test_pet_documents.py | docs/PET_DOCUMENTS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-17-05 | 文件備份與恢復 | 已有部分實作／待完整驗收 | tests/test_pet_documents.py | docs/PET_DOCUMENTS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-18-01 | AI 功能規格及成本定案 | 待規格定案 | — | docs/WORK_SPLIT_20261031.md |
| PD-18-02 | 拍照輸入結構化資料 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-18-03 | 健檢報告抓取數值 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-18-04 | 人工校對必經流程 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-18-05 | 語音輸入 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-18-06 | AI 隱私與刪除 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-18-07 | AI 品質驗收 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-18-08 | AI 醫療界線 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-19-01 | 淺色深色及跟隨系統 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-19-02 | 主題色 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/WORK_SPLIT_20261031.md |
| PD-19-03 | 語言範圍定案 | 待規格定案 | — | docs/WORK_SPLIT_20261031.md |
| PD-19-04 | 完整在地化 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-19-05 | 幣別範圍定案 | 待規格定案 | — | docs/WORK_SPLIT_20261031.md |
| PD-19-06 | 語系切換資料相容 | 已有部分實作／待完整驗收 | tests/test_backup_preferences_restore.py<br>tests/test_frontend_handoff.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/WORK_SPLIT_20261031.md |
| PD-20-01 | 完整離線能力範圍 | 已有部分實作／待完整驗收 | tests/test_offline_scope.py | docs/CLAUDE_BATCH3_20261105.md<br>docs/OFFLINE_SCOPE.md<br>docs/WORK_SPLIT_20261031.md |
| PD-20-02 | 登入帳號離線佇列 | 已有部分實作／待完整驗收 | tests/check_offline_ops_pglite.mjs<br>tests/test_offline_queue.py | docs/OFFLINE_QUEUE_V30.md<br>docs/STATUS.md<br>docs/WORK_SPLIT_20261031.md<br>offline-queue.js<br>supabase/patches/v30-offline-op-ledger-approval-required.sql |
| PD-20-03 | 衝突與協作同步 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md<br>supabase/patches/v30-offline-op-ledger-approval-required.sql |
| PD-20-04 | 免費完整 ZIP 備份 | 已有部分實作／待完整驗收 | tests/test_archive_backup.py<br>tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_custom_trackers_backup.py<br>tests/test_custom_trackers_concurrency.py<br>tests/test_group_backup.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/CUSTOM_TRACKERS_20261031.md<br>docs/STATUS.md<br>docs/V261_OBSERVATIONS.md<br>docs/V29_RECORD_ARCHIVE.md<br>docs/WORK_SPLIT_20261031.md |
| PD-20-05 | 備份版本與完整性 | 已有部分實作／待完整驗收 | tests/test_archive_backup.py<br>tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_custom_trackers_backup.py<br>tests/test_custom_trackers_concurrency.py<br>tests/test_frequency_recovery.py<br>tests/test_reports_themes.py<br>tests/test_trends_age_axes.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/CUSTOM_TRACKERS_20261031.md<br>docs/MOBILE_FREQUENCY_NINE_FEATURES.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-20-06 | 訪客恢復 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_custom_trackers_backup.py<br>tests/test_custom_trackers_concurrency.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/CUSTOM_TRACKERS_20261031.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-20-07 | 雲端安全恢復 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-20-08 | 跨版本與跨裝置恢復 | 已有部分實作／待完整驗收 | tests/test_backup_preferences.py<br>tests/test_backup_preferences_restore.py<br>tests/test_custom_trackers_backup.py<br>tests/test_custom_trackers_concurrency.py | docs/BACKUP_PREFERENCES_V8_20261031.md<br>docs/CUSTOM_TRACKERS_20261031.md<br>docs/V261_OBSERVATIONS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-20-09 | 備份加密與說明 | 已有部分實作／待完整驗收 | tests/test_backup_encryption.py | app.js<br>docs/CLAUDE_BATCH3_20261105.md<br>docs/WORK_SPLIT_20261031.md |
| PD-20-10 | 恢復演練 | 已有部分實作／待完整驗收 | tests/test_backup_ungated_drill.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-21-01 | 正式登入可靠性 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-21-02 | 權限與私密儲存 | 待開發／待驗收 | tests/check_rls_rollback_script_pglite.mjs | docs/SECURITY_AUDIT_2026-10-30.md<br>docs/STATUS.md<br>docs/WORK_SPLIT_20261031.md<br>supabase/checks/rls-two-account-rollback.sql |
| PD-21-03 | 安全刪除帳號 | 已有部分實作／待完整驗收 | tests/check_safe_deletion_pglite.mjs<br>tests/test_guest_erase_all.py | app.js<br>docs/CLAUDE_BATCH3_20261105.md<br>docs/SAFE_DELETION_V33.md<br>docs/STATUS.md<br>docs/WORK_SPLIT_20261031.md<br>supabase/patches/v33-safe-deletion-approval-required.sql |
| PD-21-04 | 安全刪除毛孩及附件 | 已有部分實作／待完整驗收 | tests/test_custom_trackers_backup.py<br>tests/test_custom_trackers_concurrency.py<br>tests/test_gallery_paging_orphans.py<br>tests/test_guest_pet_delete.py | app.js<br>docs/CLAUDE_BATCH2_20261104.md<br>docs/CUSTOM_TRACKERS_20261031.md<br>docs/SAFE_DELETION_V33.md<br>docs/WORK_SPLIT_20261031.md<br>supabase/patches/v33-safe-deletion-approval-required.sql |
| PD-21-05 | 工作階段與非同步隔離 | 已有部分實作／待完整驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-21-06 | 公開隱私與服務條款 | 已有部分實作／待完整驗收 | — | docs/CLAUDE_BATCH2_20261104.md<br>docs/PRIVACY_TERMS_DRAFT_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-21-07 | 依賴與祕密管理 | 已有部分實作／待完整驗收 | scripts/check_secrets_and_deps.cjs | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/SECURITY_AUDIT_2026-10-30.md<br>docs/WORK_SPLIT_20261031.md |
| PD-21-08 | 廢棄服務清理 | 已有部分實作／待完整驗收 | — | docs/CLAUDE_BATCH2_20261104.md<br>docs/SECURITY_AUDIT_2026-10-30.md<br>docs/SERVICE_INVENTORY_20261104.md<br>docs/STATUS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-22-01 | 完整空狀態 | 已有部分實作／待完整驗收 | tests/test_empty_states.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-22-02 | 按鈕與安全區 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_inline_tasks.py<br>tests/test_reminder_choices_activity.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-22-03 | 大字與輔助使用 | 已有部分實作／待完整驗收 | tests/test_accessibility_basics.py | app.js<br>docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md<br>style.css |
| PD-22-04 | 效能驗收 | 已有部分實作／待完整驗收 | tests/test_performance_budget.py | docs/CLAUDE_BATCH2_20261104.md<br>docs/PERFORMANCE_BUDGET.md<br>docs/WORK_SPLIT_20261031.md |
| PD-22-05 | 所有錯誤有下一步 | 已有部分實作／待完整驗收 | tests/check_routine_transactions_pglite.mjs<br>tests/test_brushing_schedules.py<br>tests/test_inline_tasks.py<br>tests/test_reminder_choices_activity.py | docs/BRUSHING_REMINDERS_ACTIVITY.md<br>docs/VIDEO_DIRECT_TASKS.md<br>docs/WORK_SPLIT_20261031.md |
| PD-22-06 | 付費模式定案 | 待規格定案 | — | docs/WORK_SPLIT_20261031.md |
| PD-22-07 | 付費體驗與還原購買 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-22-08 | 資料權利不受付費牆攔阻 | 已有部分實作／待完整驗收 | tests/test_backup_ungated_drill.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-23-01 | 資料庫升級及回退 | 已有部分實作／待完整驗收 | tests/check_patch_rollbacks_pglite.mjs | docs/CLAUDE_BATCH3_20261105.md<br>docs/WORK_SPLIT_20261031.md |
| PD-23-02 | 原資料無損遷移 | 已有部分實作／待完整驗收 | tests/test_legacy_lossless.py | docs/CLAUDE_BATCH2_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-23-03 | 瀏覽器與原生測試 | 已有部分實作／待完整驗收 | scripts/check_test_coverage.py | docs/CLAUDE_BATCH3_20261105.md<br>docs/TEST_MATRIX.md<br>docs/WORK_SPLIT_20261031.md |
| PD-23-04 | iPhone 完整實機驗收 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-23-05 | 雙帳號與家庭實測 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-23-06 | 長期與邊界資料 | 已有部分實作／待完整驗收 | tests/test_boundary_data.py | app.js<br>docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-23-07 | 發行版本一致 | 已有部分實作／待完整驗收 | scripts/check_release_consistency.cjs | app.js<br>docs/CLAUDE_BATCH2_20261104.md<br>docs/WORK_SPLIT_20261031.md |
| PD-23-08 | 商店提交素材與合規 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-23-09 | TestFlight 與驗收封版 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-23-10 | 公開發行決定 | 待開發／待驗收 | — | docs/WORK_SPLIT_20261031.md |
| PD-24-01 | 寵物群組需求決定 | 已有部分實作／待完整驗收 | tests/check_pet_groups_pglite.mjs<br>tests/test_group_backup.py<br>tests/test_group_home_identity.py<br>tests/test_group_walk_obs.py<br>tests/test_guest_pet_groups.py | app.js<br>docs/CLAUDE_GROUP_REPORT_20261030.md<br>docs/LANE_24_PET_GROUPS.md<br>docs/STATUS.md<br>docs/WORK_SPLIT_20261031.md<br>supabase/patches/v32-pet-groups-approval-required.sql |
| PD-24-02 | 禁止項維持排除 | 已有部分實作／待完整驗收 | tests/test_content_guards.py | docs/CLAUDE_TEN_ITEMS_20261103.md<br>docs/WORK_SPLIT_20261031.md |
| PD-24-03 | 參考產品能力覆核 | 已有部分實作／待完整驗收 | — | docs/CLAUDE_BATCH3_20261105.md<br>docs/REFERENCE_PRODUCT_REVIEW.md<br>docs/WORK_SPLIT_20261031.md |
