-- PawDays v52｜刪除毛孩後能清掉照片檔（PD-21-04，APPROVAL REQUIRED）
-- 狀態：草案。只在本機 PGlite 驗證（tests/check_v52_delete_pet_storage_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 前置：001、fix-private-photo-policies、v28、v33、v35（正式庫都已套用）。不改任何既有資料列或檔案。
--
-- 要解決的兩個問題：
--  1. Storage 的刪檔政策要求毛孩還在。v33 刪掉毛孩後，使用者刪不掉佇列裡的檔案，照片與文件會永久留在雲端。
--  2. 家人上傳的照片，路徑開頭是家人的帳號；v33 佇列卻要求開頭是主照顧者，所以刪照片、刪毛孩會整個失敗（23514）。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 1. 路徑格式改成「上傳者/毛孩/檔名」。佇列仍只有觸發器能寫入，使用者沒有 insert 權限。
alter table public.storage_cleanup_queue drop constraint if exists storage_cleanup_owner_path;
alter table public.storage_cleanup_queue add constraint storage_cleanup_owner_path
  check (object_path ~ '^[0-9a-f-]{36}/[0-9a-f-]{36}/[^/]+$');

-- 2. 只對「已經在自己清理佇列裡、而且 bucket 相同」的檔案開放讀取與刪除。
--    Storage API 刪檔前要先看得到檔案，所以 select 也要開。子查詢受佇列自己的 RLS 限制，看不到別人的列。
drop policy if exists pawdays_queued_file_read on storage.objects;
drop policy if exists pawdays_queued_file_delete on storage.objects;
create policy pawdays_queued_file_read on storage.objects for select to authenticated using (
  bucket_id in ('pawdays-private','pawdays-documents')
  and exists (select 1 from public.storage_cleanup_queue q
    where q.owner_id = (select auth.uid()) and q.bucket_id = storage.objects.bucket_id and q.object_path = storage.objects.name));
create policy pawdays_queued_file_delete on storage.objects for delete to authenticated using (
  bucket_id in ('pawdays-private','pawdays-documents')
  and exists (select 1 from public.storage_cleanup_queue q
    where q.owner_id = (select auth.uid()) and q.bucket_id = storage.objects.bucket_id and q.object_path = storage.objects.name));
commit;

-- 回滾（若佇列已有家人路徑，要先清完那些檔案，否則加回舊限制會失敗）：
-- begin;
-- drop policy if exists pawdays_queued_file_read on storage.objects;
-- drop policy if exists pawdays_queued_file_delete on storage.objects;
-- alter table public.storage_cleanup_queue drop constraint if exists storage_cleanup_owner_path;
-- alter table public.storage_cleanup_queue add constraint storage_cleanup_owner_path check (object_path like owner_id::text || '/%');
-- commit;
