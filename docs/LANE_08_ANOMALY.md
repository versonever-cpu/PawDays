# 實際服藥與紀錄變化提醒（2026-10-29）

本輪在 `develop` 的草稿分支實作兩塊，**沒有**修改 `docs/COMPLETE_LAUNCH_CHECKLIST.md`、`docs/COMPLETE_LAUNCH_CHECKLIST.json`、`docs/STATUS.md`、`sw.js`、`.github/workflows/ci.yml`，也**沒有**勾選任何清單完成。PD-08-05 與醫療界線仍待完整驗收。正式 Supabase、`main`、Netlify 正式站都沒有套用。

## 實際服藥時間與狀態（對齊 PD-08-05）

- 預定時段仍放在 `dose_time`。`actual_time` 是飼主記下的實際時刻，可以和預定時段不同。
- 狀態：已服 `taken`、略過 `skipped`、延後 `delayed`。沒有紀錄就是未確認。
- 首頁待辦與健康頁用藥卡可看到預定／實際／狀態／記錄者。一點「待吃藥」仍記成已服，實際時刻用當下時間；補記過去日期不會把預定時段假裝成實際時刻。
- 「實況」可改狀態、實際時刻與備註，或改回未確認。已服的實際時刻不可晚於現在；略過不留實際時刻。
- 記錄者：本機顯示「本機記錄」；若雲端列已有 `recorded_by` 則顯示「本人記錄」，不顯示帳號識別碼。本輪**不**新增或改寫 `recorded_by`，家庭共享 SQL（v28）維持原檔。
- 本機試用直接把欄位放在既有 `medication_logs` 物件。雲端需先有 `actual_time`、`actual_note`，以及狀態允許 `delayed`。草稿在 `supabase/patches/dose-actual-approval-required.sql`，只在本機 PGlite 驗過，**尚未**對正式庫執行。欄位未開通時，雲端仍可記已服／略過，但不會把實際時刻靜默寫成成功。

## 紀錄變化提醒（觀察／體重，不是診斷）

文案固定說明：只整理已保存的紀錄，不是診斷、不是健康分數，也不會建議劑量或處置。不會用品種或年齡推算處置。介面標題是「紀錄變化提醒」，不把紀錄差距寫成生病。

三項都用現有資料，開關與門檻只存在這台裝置（依帳號與毛孩分開）：

| 項目 | 預設 | 怎麼算 |
| --- | --- | --- |
| 連續記錄為沒吃 | 2 天，可調 1–7 | 食慾狀態是「沒吃」。沒填、未觀察、不確定不算；中間空一天就中斷。今天還沒填時，沿用到昨天的連續紀錄。 |
| 如廁次數比前一段少 | 少 50%，可調 20–90 | 最近 3 天對照再往前 7 天。只加總有填的便便與尿尿次數，沒填不當成零次。前一段至少要有 3 天有填。 |
| 體重相對先前基準 | 10%，可調 5–30 | 最近一筆對照「更早各筆的中位數」。只有兩筆時，基準是較早那一筆。 |

體重**輸入**時與上一筆差 20% 要勾選確認（既有行為）沒有改，那個確認只核對打字，和這項 10% 紀錄對照是兩件事。

達到門檻才出現在首頁；健康頁一直有「調整提醒」。可各別「今天先不顯示」。主開關關掉就不再提示，紀錄仍在。

## 尚未完成

- 清單上的 PD-08-05、PD-01-04 **沒有**改成完成。
- 正式資料庫未升級；兩帳號 RLS、真實 iPhone、行事曆與背景通知都還沒驗。
- 雲端 ZIP 還原、家庭共享、檔案保留、基金、主題與語系都不在本輪。
- Netlify 發佈仍是原本 10 個檔。建置時把 `features/*.js` 併進 `app.js`，不另增公開檔。原始碼頁面另外用 `<script>` 載入同一份檔案，方便本機與測試。

## 驗證

本機偽資料，不是正式庫、也不是真機。這次工作區裡已通過：

- `node --check`：`app.js`、`features/dose-actual.js`、`features/health-cues.js`，以及 Netlify 指令產出的 `dist/app.js`
- `node tests/check_dose_actual_logic.mjs`
- `node tests/check_health_cues_logic.mjs`
- `node tests/check_dose_actual_pglite.mjs`（只在本機 PGlite，沒有連正式庫）
- `python3 tests/test_dose_actual_and_cues.py`
- 回歸：`test_med_not_today.py`、`test_inline_tasks.py`、`test_daily_weight.py`、`test_today_tasks_and_forms.py`、`test_offline_pwa_shell.py`、`test_memories_calendar.py`、`test_observations_backup.py`
- Netlify 建置後公開檔仍是原本 10 個

草稿 PR 不會跑 GitHub CI。真實 iPhone、兩帳號 RLS 與正式 Supabase 都還沒驗。
