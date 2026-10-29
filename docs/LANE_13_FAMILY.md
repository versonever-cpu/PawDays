# 模組 13｜家庭共享第一刀（對齊 v28，未套正式庫）

狀態：**草案。只在本機 PGlite 與瀏覽器偽資料驗證。沒有套用正式 Supabase，也沒有改正式 SQL。** 2026-10-29。

| 項目 | 位置 |
|---|---|
| 既有模型 | `supabase/patches/v28-family-sharing-approval-required.sql` |
| 本刀增補 | `supabase/patches/v30-family-actor-approval-required.sql` |
| 隔離測試 | `tests/check_family_v30_pglite.mjs` |
| 本機畫面 | `features/family.js`（帳號頁「家人共享（草案）」） |

清單檔 `docs/COMPLETE_LAUNCH_CHECKLIST.*` 本輪不改。PD-13-01～13-06、13-11 與 PD-08-05 **都還沒有驗收完成**。真機、兩個正式測試帳號、正式 session 都還沒做。

## 資料模型（不另起一套表）

v28 已經用這些名字表達家庭授權，v30 沿用：

| 概念 | 現有結構 |
|---|---|
| 擁有人 | `pets.owner_id`。角色函式回傳 `owner` |
| 照顧者 | `pet_members.role = caregiver` |
| 只能看 | `pet_members.role = viewer` |
| 毛孩授權 | 一筆 `pet_members` 或 `pet_invites` 只綁一隻 `pet_id` |
| 邀請 | `pet_invites` 只存 SHA-256，最多 7 天、單次使用 |
| 接受 | `pawdays_accept_invite` |
| 移除 | 刪除 `pet_members` 那一列；v30 另外提供 `pawdays_remove_member` |

沒有被邀請的毛孩、日記、照片，仍只受原本「只有擁有人」的政策保護，不會因為建立邀請就公開。

## v30 增補了什麼

- `medication_logs.actual_at`：實際服藥時間。`dose_time` 仍是預定時段。
- `status` 增加 `unconfirmed`（未確認）。既有 `taken`（已給）、`skipped`（略過）保留。
- `recorded_label`：稱呼快照，最多 40 字。寫入時由成員稱呼產生，不採用客戶端自行填的名字。`recorded_by` 仍是 v28 的帳號 id；帳號刪除時 id 變 null，文字快照留下。
- `medication_log_revisions`：新增、修改、刪除各留一筆。只給看得到該毛孩的人讀；一般帳號不能自己插入軌跡。
- `pet_invites.revoked_at` 與 `pawdays_revoke_invite`。已撤銷的碼不能接受。
- `pawdays_record_dose`：同一藥物、同一天、同一預定時段先鎖定再寫入。已經有紀錄時回傳先寫入者的稱呼與實際時間，不覆蓋。這支函式是 security invoker，仍受 RLS 約束。
- 接受邀請時，同一隻毛孩最多 10 位成員（不含擁有人）。

## 畫面（本機草案）

`features/family.js` 在帳號頁開啟。它只寫這台裝置的 `localStorage`，不呼叫 Supabase。

- 可看擁有人與成員、勾選要授權的毛孩、產生邀請、複製 `#family=` 連結（可貼到 LINE）、接受前先確認、撤銷、再按一次移除。
- 用藥按成「已吃藥」時，訪客寫入 `recorded_label = 本機記錄` 與 `actual_at`。已登入時把帳號 id 與 email 記在這台裝置的草案層，並顯示記錄者。
- **登入狀態不會把 `recorded_label`、`actual_at` 送進雲端。** 正式庫還沒有這些欄位，送出去會讓給藥儲存失敗。
- 已完成的時段會顯示「此時段已有紀錄，不會再新增一筆。」伺服器的併發保護在 `pawdays_record_dose`，目前只在 PGlite 驗證。

`features/family.js` 還沒有放進 Netlify 那十個公開檔。正式網站若還沒有這個檔，按鈕會顯示「家人共享草案尚未載入」，其他頁面仍可使用。`sw.js` 沒有把這個檔放進離線快取。

## 本輪沒有做（下一刀）

- PD-13-07 離線時不可宣稱尚未給藥。
- PD-13-08 擁有人移交、最後一位擁有人離開、解散家庭。
- PD-13-09 兩個真實測試帳號的資料列、照片、邀請與匯出隔離。
- PD-13-10 撤權後清快取、Widget、舊照片簽名連結。
- 正式套用 v28／v30、讀回政策與筆數。PD-13-11 因此仍未完成。
- 照顧者在雲端真正按下「吃好了」並通過 RLS。現在的雲端給藥仍走擁有人自己的寫入。

## 回退（僅在已套用的測試庫；不要對正式庫執行）

先確認沒有人要保留 `unconfirmed` 列，再依序：

1. 刪除 `pawdays_medication_log_stamp_biu`、`pawdays_medication_log_revision_aiud`。
2. 刪除本檔新增的函式：`pawdays_actor_label`、`pawdays_medication_log_stamp`、`pawdays_medication_log_revision`、`pawdays_record_dose`、`pawdays_revoke_invite`、`pawdays_remove_member`。
3. 用 v28 檔內的原文重新建立 `pawdays_accept_invite`。
4. 刪除限制型政策 `medication_logs_recorder_identity` 與表 `medication_log_revisions`。
5. 刪除欄位 `actual_at`、`recorded_label`、`pet_invites.revoked_at`。
6. 把 `medication_logs.status` 檢查改回只允許 `taken`、`skipped`。

不要刪除 v28 的 `pet_members`、`pet_invites`、`recorded_by`。那些不在這次回退範圍，而且正式庫目前也還沒有它們。

## 套用前

持有人要在對話裡明確同意「套用 v28 與 v30 到正式庫」之後，才能當成 migration 執行，並讀回 RLS、政策數量與各表筆數。在那之前，這份 SQL 只存在於 repo。
