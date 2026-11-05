# PD-13 家人共享（本輪證據）

狀態：**飼主可在本機走完邀請 → 成員 → 權限；雲端畫面補上撤銷邀請與「主照顧者不能直接退出」。沒有勾清單完成，沒有套用新的正式庫 SQL，沒有用兩個真實帳號驗收。**

本輪不把舊草稿 PR #13（`cursor/family-sharing-mvp-665d`）當基底。對照的是 develop 上已有的 [FAMILY_SHARING.md](FAMILY_SHARING.md)（主照顧者＋五項權限）與 `app.js` 裡既有的雲端家人畫面。

## 已經在 develop、本輪沿用

- 資料庫草案 `supabase/patches/v28-family-sharing-approval-required.sql`。設計文件寫 2026-11-05 已套用正式庫；**本輪沒有連正式庫、沒有再套用、沒有新增 SQL。**
- 雲端畫面：邀請（只存 SHA-256、`#join=`）、接受、移除、五項權限、移交、退出、共享毛孩的寫入範圍、備份只含自己擁有的毛孩。
- 重複給藥：雲端唯一索引衝突時顯示既有紀錄（PD-13-06 既有行為）。
- 離線時吃藥按鈕顯示「未同步・無法確認」（PD-13-07 既有行為）。

## 本輪補上的飼主路徑

開啟方式（預設關閉）：網址加上 `?family-rehearsal=1` 後重新整理。畫面上方出現「家人共享預演」。`?family-rehearsal=0` 或預演裡的「關閉本機預演」會關掉。預演資料放在 `localStorage` 的 `pawdays-family-rehearsal-book`，**不會寫進毛孩紀錄，也不會呼叫 Supabase。**

預演裡可以走完：

1. 主照顧者產生邀請連結。畫面上看得到完整碼；存下來的只有 SHA-256 與末四碼。7 天、單次。
2. 同一台瀏覽器按「以家人裝置查看」加入。加入時五項權限都是關的，畫面上逐項可見。
3. 主照顧者勾選並儲存權限、兩次確認後移除家人。移除後紀錄與「誰記錄的」還在。
4. 未使用的邀請可以撤銷。
5. 有權限時可記錄「今天 08:00 已吃藥」和「今天進食」。同一天再記會停住，並寫明不要重複給藥或重複餵食。PawDays 不提供劑量或餵食建議。
6. 主照顧者不能直接退出。要先輸入毛孩名字移交。移交後原主照顧者變成家人且五項權限開著，未使用的邀請作廢，記錄者不變。之後可以退出。
7. 退出或移除後，預演會記下已清除的暫存鍵（照片簽名連結、小工具）。桌面小工具尚未上線，沒有實際小工具資料可清。

雲端已登入、且讀得到家人資料時，主照顧者的家人畫面另外會列出未使用的邀請（兩次確認後刪除），以及「主照顧者不能直接退出」的說明。用藥明細若能對上其他記錄者，會顯示名字，不再一律寫「本人」。別人已記下的吃藥或今天的進食，會多一行確認提示。

## 檔案

| 檔案 | 角色 |
|---|---|
| `features/family-sharing.js` | 預演狀態機與畫面。Node 與瀏覽器同一份。 |
| `scripts/check_family_rehearsal.cjs` | 契約：雜湊、權限、重複給藥／進食、撤銷、移交、退出、別的家庭看不到。 |
| `tests/test_family_sharing_ui.py` | 既有雲端假客戶端流程，加上撤銷邀請，以及 Chromium 預演點按。契約由這個測試先跑，所以沒有改 CI 或 `run_all_local.sh`。 |
| `app.js` | 只加家人掛點：邀請清單、撤銷、不能直接退出、預演按鈕與表單、記錄者名字、給藥／進食提示。 |
| `index.html` | 載入 `features/family-sharing.js`，並留一個空的 `#family-rehearsal-slot`。 |

Netlify 建置只複製十個公開檔，**不會帶上 `features/family-sharing.js`。** 正式預覽網站上這支腳本會 404，預演按鈕不會出現；`app.js` 裡原本的雲端家人畫面與本輪加的撤銷、退出說明、記錄者與提示仍會跟著 `app.js` 出去。

## 本機驗證（偽資料）

- `node scripts/check_family_rehearsal.cjs` 通過。
- `python3 tests/test_family_sharing_ui.py`（Chromium／系統 Chrome）通過，含既有雲端假流程、撤銷邀請，以及預演的邀請、加入、權限、移除、重複給藥與進食、移交、退出。
- `node --check app.js`、`node scripts/check_release_scope.cjs`、`node scripts/check_secrets_and_deps.cjs` 通過。

沒有跑完整 `run_all_local.sh`，沒有跑 WebKit，沒有開 GitHub Actions（草稿 PR 也不跑 CI）。

## 還沒有做（不能當成完成）

- 兩個真實 Supabase 帳號的列、照片、邀請與匯出隔離（PD-13-09）。
- 撤權後對方手機上的簽名網址：預演只清自己的暫存鍵。正式簽名連結仍等到期，沒有額外的雲端撤銷 API。桌面小工具沒有上線（PD-13-10）。
- 進食在正式資料庫**沒有**唯一索引。雲端只在「別人今天已經記過進食」時顯示提示。預演會拒絕同一天的第二筆進食，這只是本機示範，不是伺服器保證。給藥的伺服器唯一索引仍是既有 PD-13-06。
- 預演畫面是繁體中文，沒有做全站英文對照。
- 沒有新的 `*approval-required.sql`。沒有改正式庫、`main`、清單勾選、`sw.js`、`backup.js`、`style.css`、workflows、`package.json`。
- 沒有改卡片頭像、v39／v40、push-dispatch，也沒有改 PD-02 導覽與 PD-10 回憶函式。
