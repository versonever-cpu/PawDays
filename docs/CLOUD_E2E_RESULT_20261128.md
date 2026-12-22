# 雲端兩帳號權限與私人照片實測（2026-11-28）

**結論：30/30 通過。** 用測試帳號 A／B（example.invalid、假資料）在正式 Supabase 專案以公開 publishable key 實測；測完由 A 自己刪除所有測試資料與照片，未留殘餘。

- 腳本：`tests/cloud/test_rls_two_accounts.py <放 e2e_accounts.json 的資料夾>`（帳密檔不進 repo）
- 方式：Supabase REST／Storage API（不經瀏覽器 UI）
- 唯讀核對 `pg_policies`：pets／health_records／media_assets 為 owner_id = auth.uid()，另有家庭共享 member 政策；storage `pawdays-private` 讀寫刪都限本人資料夾＋本人毛孩

| # | 項目 | 結果 | HTTP／備註 |
|---|---|---|---|
| 1 | 兩個測試帳號都能登入、user id 不同 | ✅ |  |
| 2 | A 新增假毛孩 | ✅ | 201 |
| 3 | A 新增假健康紀錄 | ✅ | 201 |
| 4 | A 上傳假照片到私人 bucket | ✅ | 200 |
| 5 | A 新增照片紀錄 | ✅ | 201 |
| 6 | A 讀得到自己的 pets | ✅ |  |
| 7 | A 讀得到自己的 health_records | ✅ |  |
| 8 | A 讀得到自己的 media_assets | ✅ |  |
| 9 | A 用簽名網址取回自己的照片（內容一致） | ✅ | 200 |
| 10 | B 讀不到 A 的 pets | ✅ | 200 n=0 |
| 11 | B 改不了 A 的 pets | ✅ | 200 |
| 12 | B 刪不了 A 的 pets | ✅ | 200 |
| 13 | B 讀不到 A 的 health_records | ✅ | 200 n=0 |
| 14 | B 改不了 A 的 health_records | ✅ | 200 |
| 15 | B 刪不了 A 的 health_records | ✅ | 200 |
| 16 | B 讀不到 A 的 media_assets | ✅ | 200 n=0 |
| 17 | B 改不了 A 的 media_assets | ✅ | 200 |
| 18 | B 刪不了 A 的 media_assets | ✅ | 200 |
| 19 | B 不能冒用 A 的 owner_id 新增紀錄 | ✅ | 403 |
| 20 | B 列不出 A 的照片資料夾 | ✅ | 200 |
| 21 | B 拿不到 A 照片的簽名網址 | ✅ | 400 |
| 22 | B 直接下載 A 的照片被拒 | ✅ | 400 |
| 23 | 未登入公開網址下載被拒（bucket 私人） | ✅ | 400 |
| 24 | B 刪不掉 A 的照片檔 | ✅ | del=200 |
| 25 | A 的毛孩名稱未被 B 改動 | ✅ |  |
| 26 | 未登入讀 pets 拿不到資料 | ✅ | 401 |
| 27 | 清理：A 刪除測試照片檔 | ✅ | 200 |
| 28 | 清理：A 刪除測試毛孩（連帶紀錄） | ✅ | 200 |
| 29 | 清理後 health_records 不留殘餘 | ✅ |  |
| 30 | 清理後 media_assets 不留殘餘 | ✅ |  |

## 已驗證
- B 讀／改／刪不到 A 的毛孩、健康紀錄、照片紀錄（RLS 回空結果，A 資料不變）
- B 不能冒用 A 的 owner_id 新增紀錄（403）
- B 列不出、簽不出、下載不到、刪不掉 A 的私人照片；未登入公開網址也拿不到
- A 能讀自己的資料，簽名網址取回的照片位元組一致

## 尚未驗證
- 家庭共享（member）情境：A 邀 B 成為成員後的可讀可寫範圍
- 瀏覽器 UI 登入流程（Google 登入、切換帳號清除舊資料）、iPhone Safari
- 其他資料表（diary_entries、medications、fund_transactions、walk_sessions、pet_documents 等）與 `pawdays-documents` bucket
- 刪除毛孩後 Storage 檔案的自動清理（001_init.sql 註明需另外的清理機制）
