-- PawDays v34｜補上 media_assets.diary_id 外鍵索引（效能，APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_media_diary_index_pglite.mjs）。
-- 前置：001_init。只新增索引，不改資料、不改政策。
--
-- 依據（2026-10-30 正式庫唯讀檢查）：Supabase Performance Advisor 列出 12 個「未建索引的外鍵」。
-- 逐一比對 pg_indexes 與 EXPLAIN 後：
--  * 11 個是誤報：(pet_id, owner_id) 外鍵已被既有 (owner_id, pet_id, …) 索引以兩欄等值條件涵蓋，
--    EXPLAIN 顯示 Index Only Scan using diary_pet_date_idx（欄位順序不同，Advisor 判斷不出來）。
--  * 真正缺的是 media_diary_fk（diary_id, pet_id, owner_id）：刪除日記時，資料庫要找出連帶的照片列，
--    目前沒有以 diary_id 開頭的索引，只能掃整張 media_assets。照片越多，刪日記越慢。
-- 不使用 CONCURRENTLY：migration 在交易內執行；目前 media_assets 只有個位數筆數，建立索引瞬間完成。
begin;
set local lock_timeout = '5s';
create index if not exists media_assets_diary_idx on public.media_assets(diary_id, pet_id, owner_id) where diary_id is not null;
commit;
-- 回滾（只刪索引，不影響資料；刪日記會變回較慢）：
-- begin;
-- drop index if exists public.media_assets_diary_idx;
-- commit;
