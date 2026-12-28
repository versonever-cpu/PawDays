# PD-103 臨時保姆限時授權（2026-12-29）

基準：`develop` `147196f19554bc80c31c4d0f6a46660185186ad6`。作者自驗，不計獨立票；下一位 Aries 主驗、Uni 二驗。

**正式放行仍是 0/25。** 下面的 25 案都在隔離環境通過，沒有套用正式資料庫、沒有部署，也沒有真 iPhone 結果。

## 規則

| 項目 | 做法 |
|---|---|
| 授權長度 | 1–14 個完整的 24 小時，伺服器計算；開始含、到期不含 |
| 邀請 | 隨機連結，48 小時內有效、只能用一次；資料庫只存雜湊 |
| 保姆看得到 | 名字、品種、過敏、照護備註、緊急聯絡、授權期間的用藥排程與勾選狀態 |
| 保姆可以做 | 勾選餵食、換水、散步、上廁所；回報已投藥 |
| 保姆看不到 | 日記、照片、基金、文件、健康紀錄；也不能改任何資料 |
| 重複投藥 | 同一劑已有紀錄時先提醒，不寫入；確認後才多記一筆，原紀錄不改 |
| 撤銷 | 主照顧者隨時可撤銷，立刻生效；移交主照顧者時自動撤銷 |
| 裝置上的照護卡 | 只放記憶體，不寫進任何儲存；到期、撤銷、登出、換帳號、關閉時清掉 |
| 稽核 | 只能新增，記角色、時間、裝置類型；主照顧者可看 |
| 上限 | 每隻毛孩同時最多 5 個有效授權 |

不提供用藥建議或劑量計算，只顯示主照顧者自己填的內容。

## 25 案

「DB」是 PGlite 與真的 PostgreSQL 16 臨時叢集；「UI」是真的 `app.js` 接上執行同一份 SQL 的本機假雲端。

| 案號 | 內容 | 隔離層 | 隔離結果 | 正式結果 | 相依 |
|---|---|---|---|---|---|
| PD103-01 | 建立 1 天授權 | DB、UI | PASS | NOT_RUN | — |
| PD103-02 | 建立 14 天授權 | DB | PASS | NOT_RUN | — |
| PD103-03 | 15 天拒絕 | DB、UI（選單只到 14 天） | PASS | NOT_RUN | — |
| PD103-04 | 0／負數／空值／無限時間拒絕 | DB | PASS | NOT_RUN | — |
| PD103-05 | 開始前 1 毫秒讀取拒絕 | DB、UI（只顯示何時開始） | PASS | NOT_RUN | — |
| PD103-06 | 開始那一刻可讀，只有固定欄位 | DB、UI | PASS | NOT_RUN | — |
| PD103-07 | 到期那一刻讀取拒絕（不含終點） | DB、UI | PASS | NOT_RUN | — |
| PD103-08 | 到期後讀取拒絕 | DB、UI | PASS | NOT_RUN | — |
| PD103-09 | 到期後勾選拒絕、零寫入 | DB | PASS | NOT_RUN | — |
| PD103-10 | 勾選餵食 | DB、UI | PASS | NOT_RUN | — |
| PD103-11 | 勾選散步、換水、上廁所 | DB、UI | PASS | NOT_RUN | — |
| PD103-12 | 改毛孩資料拒絕 | DB | PASS | NOT_RUN | PD-101 |
| PD103-13 | 改用藥資料與紀錄拒絕 | DB | PASS | NOT_RUN | PD-101 |
| PD103-14 | 回報已投藥；重複先提醒，確認後才多記 | DB、並發、UI | PASS | NOT_RUN | PD-101 |
| PD103-15 | OCR 匯入（任何紀錄表寫入）拒絕 | DB | PASS | NOT_RUN | OCR 本身未實作 |
| PD103-16 | 收據、保險、基金、照片拒絕 | DB | PASS | NOT_RUN | PD-101 |
| PD103-17 | 匯出：資料表直接讀取皆 0 列 | DB | PASS | NOT_RUN | PD-101 |
| PD103-18 | 邀請、撤銷、自行延長拒絕 | DB | PASS | NOT_RUN | PD-101 |
| PD103-19 | 移交、刪除拒絕 | DB | PASS | NOT_RUN | PD-101 |
| PD103-20 | 訂閱操作拒絕 | DB | PASS | NOT_RUN | 付款未實作 |
| PD103-21 | 別家毛孩拒絕 | DB | PASS | NOT_RUN | PD-101 |
| PD103-22 | 撤銷後立刻拒絕讀寫 | DB、並發、UI | PASS | NOT_RUN | PD-105 |
| PD103-23 | 沒有授權的人、未登入者拒絕 | DB、UI | PASS | NOT_RUN | PD-105 |
| PD103-24 | 勾選留下只能新增的稽核：角色＋時間＋裝置 | DB、UI | PASS | NOT_RUN | PD-106 |
| PD103-25 | 到期後清掉裝置上的照護卡 | DB、UI | PASS | NOT_RUN | PD-105 |

## 檢查

```sh
node tests/check_pd103_pglite.mjs                 # 25 案＋移交、刪除、邀請碼、上限、回滾
node tests/test_pd103_mutations.mjs               # 11 個 SQL 假案，都要被擋下
python3 tests/test_pd103_concurrency.py           # 真 PostgreSQL，兩條以上連線；沒有 PostgreSQL 就失敗
python3 tests/test_pd103_sitter_ui.py             # Chromium；390／320、中文／英文
PAWDAYS_BROWSER=webkit python3 tests/test_pd103_sitter_ui.py
node tests/test_pd103_mutations.mjs --ui          # 9 個畫面假案，都要被擋下
```

## 檔案

- `supabase/patches/pd103-temporary-sitter-approval-required.sql`：未套用。順序在 v45 之後。
- `supabase/checks/pd103-temporary-sitter-rollback.sql`：回滾；會刪掉授權與稽核資料，正式執行前要另外核准。
- `features/temporary-sitter.js`：畫面；由 `scripts/sync_temporary_sitter.cjs` 複製到 `app.js` 結尾。
- 資料庫還沒套用時，App 其他功能不受影響，打開「臨時保姆」只會說明尚未啟用。

## 和團隊原始模型的交叉比對

用 `pd103-original-20261229.zip`（SHA-256 `eb037c645678558cda06d1ebea107728a72dcec1762339ada3157668f9c71899`）裡的 `pd103_matrix.py` 算出 288 格預期答案（1／14 天 × 撤銷與否 × 8 個時間點 × 3 種人與毛孩 × 3 種動作），再逐格問這份 SQL：288/288 一致。

原始模型有三處和規格不同，這份實作沒有沿用：

1. `create_grant` 只擋 0 和超過 14 天，1 秒到 23 小時 59 分 59 秒也會通過。規格是 1–14 天，這裡只收整數天。
2. `pd103_core.py` 的 `authorize` 只看冒號前的字，`read_care_card:任何字` 都會通過；`pd103_matrix.py` 已修，但 `pd103_audit_cache.py` 還在用舊版。
3. `check_with_audit` 只有第二次勾選的提示，仍會直接寫入；投藥要先確認才寫，這裡在資料庫就擋下。

`versofighting` 靜態核對（.md SHA-256 `8cb314348478922fb8c8d0cc2d21ba51500485eeb7e07f7caf1d4f88cc8b0f41`）列出的 PD-103 缺案是 12–20、24、25，以及產品整合層。這 11 案和畫面在隔離環境都補上了；正式環境仍未驗。

## 還沒驗（正式 0/25 的原因）

1. 正式 Supabase：需要 Verso 另外核准套用 SQL，再用兩個以上測試帳號驗。
2. 真的 Supabase API（PostgREST、JWT）：隔離環境用本機小程式代替。
3. 實體 iPhone Safari：桌面 WebKit 不能代替。
4. GitHub CI：草稿 PR 不會觸發。CI 步驟已接好，但沒有在 GitHub 上跑過，包含並發測試所需的 PostgreSQL。

## 限制

- 已經顯示在保姆畫面上的內容，撤銷後要等下一次讀取、勾選或回到前景才會清掉；到期則會準時清掉。螢幕截圖收不回來。
- 收據金額、獸醫分享連結、OCR 屬於其他票，這裡只驗保姆拿不到。
