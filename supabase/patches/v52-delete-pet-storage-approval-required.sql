-- PawDays v52｜刪除毛孩後能清掉照片檔（PD-21-04，APPROVAL REQUIRED）
-- 狀態：草案。只在本機 PGlite 驗證（tests/check_v52_delete_pet_storage_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 前置：001、fix-private-photo-policies、v28、v33、v35（正式庫都已套用）。不改使用者的紀錄或檔案，只替清理佇列補欄位。
-- 注意：套用後不要再單獨重跑 v33 或 v35，否則觸發器會換回舊版而讓刪除失敗；若重跑了，要接著重跑本檔。
--
-- 要解決的問題：
--  1. Storage 的刪檔政策要求毛孩還在。v33 刪掉毛孩後，使用者刪不掉佇列裡的檔案，照片與文件會永久留在雲端。
--  2. 家人上傳的照片，路徑開頭是家人的帳號；v33 佇列卻要求開頭是主照顧者，所以刪照片、刪毛孩會整個失敗（23514）。
--  3. v33 佇列只用路徑當主鍵。照片與文件兩個 bucket 若有同名路徑，第二個檔案不會排進佇列，永久留在雲端。
--  4. 佇列只記路徑的話，同一路徑後來重建的新檔案也會被當成「待清理」。所以佇列要記住檔案本身的編號（object_id）。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 1. 佇列：路徑格式改成「上傳者/毛孩/檔名」；主鍵改成 bucket＋路徑；記住排入當下那個檔案的編號。
--    佇列仍只有觸發器能寫入，使用者沒有 insert 權限。
alter table public.storage_cleanup_queue drop constraint if exists storage_cleanup_owner_path;
alter table public.storage_cleanup_queue add constraint storage_cleanup_owner_path
  check (object_path ~ '^[0-9a-f-]{36}/[0-9a-f-]{36}/[^/]+$');
alter table public.storage_cleanup_queue drop constraint if exists storage_cleanup_queue_pkey;
alter table public.storage_cleanup_queue add constraint storage_cleanup_queue_pkey primary key (bucket_id, object_path);
alter table public.storage_cleanup_queue add column if not exists object_id uuid;
-- 套用前就在佇列裡的列補上編號。檔案建立時間晚於排入時間的，是後來重建的，不補。
update public.storage_cleanup_queue q set object_id = o.id from storage.objects o
  where q.object_id is null and o.bucket_id = q.bucket_id and o.name = q.object_path and o.created_at <= q.queued_at;

-- 2. 觸發器：依 bucket＋路徑排入，並記住檔案編號。同一路徑再次被刪時，改記最新的檔案。
create or replace function public.pawdays_queue_storage_cleanup()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.storage_cleanup_queue(bucket_id, object_path, owner_id, reason, object_id)
  values ('pawdays-private', old.object_path, old.owner_id, 'media_deleted',
    (select o.id from storage.objects o where o.bucket_id = 'pawdays-private' and o.name = old.object_path))
  on conflict (bucket_id, object_path) do update
    set owner_id = excluded.owner_id, object_id = excluded.object_id, queued_at = now(), checks = 0, last_checked_at = null;
  return old;
end$$;
create or replace function public.pawdays_queue_document_cleanup()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.storage_cleanup_queue(bucket_id, object_path, owner_id, reason, object_id)
  values ('pawdays-documents', old.object_path, old.owner_id, 'document_deleted',
    (select o.id from storage.objects o where o.bucket_id = 'pawdays-documents' and o.name = old.object_path))
  on conflict (bucket_id, object_path) do update
    set owner_id = excluded.owner_id, object_id = excluded.object_id, queued_at = now(), checks = 0, last_checked_at = null;
  return old;
end$$;

-- 3. 清理確認：分 bucket 核對，並且只認排入當下的那個檔案。函式的參數與回傳格式不變。
create or replace function public.pawdays_storage_cleanup_confirm(p_paths text[])
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid(); removed text[] := '{}'; present text[] := '{}'; r record;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  if p_paths is null or cardinality(p_paths) = 0 or cardinality(p_paths) > 100 then
    raise exception 'Give 1 to 100 paths' using errcode = '23514';
  end if;
  for r in select q.bucket_id, q.object_path, q.object_id from public.storage_cleanup_queue q
            where q.owner_id = me and q.object_path = any(p_paths) order by q.object_path, q.bucket_id for update loop
    if (r.bucket_id = 'pawdays-private' and exists (select 1 from public.media_assets m where m.object_path = r.object_path))
       or (r.bucket_id = 'pawdays-documents' and exists (select 1 from public.pet_documents d where d.object_path = r.object_path)) then
      -- 紀錄又在使用這個檔案（例如復原）：取消清理，不算已刪除，回報在 ignored。
      delete from public.storage_cleanup_queue where bucket_id = r.bucket_id and object_path = r.object_path;
    elsif exists (select 1 from storage.objects o where o.bucket_id = r.bucket_id and o.name = r.object_path
                    and (r.object_id is null or o.id = r.object_id)) then
      update public.storage_cleanup_queue set checks = checks + 1, last_checked_at = now()
        where bucket_id = r.bucket_id and object_path = r.object_path;
      present := present || r.object_path;
    else
      delete from public.storage_cleanup_queue where bucket_id = r.bucket_id and object_path = r.object_path;
      removed := removed || r.object_path;
    end if;
  end loop;
  -- 同一路徑在兩個 bucket 都有時，只要一邊還在就不能回報已刪除。
  select coalesce(array_agg(distinct x), '{}') into removed from unnest(removed) x where x <> all(present);
  select coalesce(array_agg(distinct x), '{}') into present from unnest(present) x;
  return jsonb_build_object('removed', to_jsonb(removed), 'still_present', to_jsonb(present),
    'ignored', (select coalesce(jsonb_agg(x), '[]'::jsonb) from unnest(p_paths) x where x <> all(removed) and x <> all(present)));
end$$;

-- 4. 只對「已經在自己清理佇列裡、bucket 相同、就是當初那個檔案、而且沒有紀錄在用」的檔案開放讀取與刪除。
--    Storage API 刪檔前要先看得到檔案，所以 select 也要開。子查詢受各表自己的 RLS 限制，看不到別人的列。
--    毛孩還在時，主照顧者本來就能讀、刪該毛孩的檔案（001、v28 的既有政策），本檔不改那個範圍。
drop policy if exists pawdays_queued_file_read on storage.objects;
drop policy if exists pawdays_queued_file_delete on storage.objects;
create policy pawdays_queued_file_read on storage.objects for select to authenticated using (
  bucket_id in ('pawdays-private','pawdays-documents')
  and exists (select 1 from public.storage_cleanup_queue q
    where q.owner_id = (select auth.uid()) and q.bucket_id = storage.objects.bucket_id
      and q.object_path = storage.objects.name and q.object_id = storage.objects.id)
  and not exists (select 1 from public.media_assets m where storage.objects.bucket_id = 'pawdays-private' and m.object_path = storage.objects.name)
  and not exists (select 1 from public.pet_documents d where storage.objects.bucket_id = 'pawdays-documents' and d.object_path = storage.objects.name));
create policy pawdays_queued_file_delete on storage.objects for delete to authenticated using (
  bucket_id in ('pawdays-private','pawdays-documents')
  and exists (select 1 from public.storage_cleanup_queue q
    where q.owner_id = (select auth.uid()) and q.bucket_id = storage.objects.bucket_id
      and q.object_path = storage.objects.name and q.object_id = storage.objects.id)
  and not exists (select 1 from public.media_assets m where storage.objects.bucket_id = 'pawdays-private' and m.object_path = storage.objects.name)
  and not exists (select 1 from public.pet_documents d where storage.objects.bucket_id = 'pawdays-documents' and d.object_path = storage.objects.name));
commit;

-- 回滾（佇列若還有家人路徑，或兩個 bucket 同名的路徑，要先清完那些檔案，否則會整筆失敗、維持原狀）：
-- begin;
-- drop policy if exists pawdays_queued_file_read on storage.objects;
-- drop policy if exists pawdays_queued_file_delete on storage.objects;
-- alter table public.storage_cleanup_queue drop constraint if exists storage_cleanup_owner_path;
-- alter table public.storage_cleanup_queue add constraint storage_cleanup_owner_path check (object_path like owner_id::text || '/%');
-- alter table public.storage_cleanup_queue drop constraint if exists storage_cleanup_queue_pkey;
-- alter table public.storage_cleanup_queue add constraint storage_cleanup_queue_pkey primary key (object_path);
-- alter table public.storage_cleanup_queue drop column if exists object_id;
-- create or replace function public.pawdays_storage_cleanup_confirm(p_paths text[])
-- returns jsonb language plpgsql security definer set search_path = '' as $$
-- declare me uuid := auth.uid(); removed text[] := '{}'; present text[] := '{}'; r record;
-- begin
--   if me is null then raise exception 'Login required' using errcode = '42501'; end if;
--   if p_paths is null or cardinality(p_paths) = 0 or cardinality(p_paths) > 100 then
--     raise exception 'Give 1 to 100 paths' using errcode = '23514';
--   end if;
--   for r in select q.object_path, q.bucket_id from public.storage_cleanup_queue q
--             where q.owner_id = me and q.object_path = any(p_paths) order by q.object_path for update loop
--     if exists (select 1 from storage.objects o where o.bucket_id = r.bucket_id and o.name = r.object_path) then
--       update public.storage_cleanup_queue set checks = checks + 1, last_checked_at = now() where object_path = r.object_path;
--       present := present || r.object_path;
--     else
--       delete from public.storage_cleanup_queue where object_path = r.object_path;
--       removed := removed || r.object_path;
--     end if;
--   end loop;
--   return jsonb_build_object('removed', to_jsonb(removed), 'still_present', to_jsonb(present),
--     'ignored', (select coalesce(jsonb_agg(x), '[]'::jsonb) from unnest(p_paths) x where x <> all(removed) and x <> all(present)));
-- end$$;
-- create or replace function public.pawdays_queue_storage_cleanup()
-- returns trigger language plpgsql security definer set search_path = '' as $$
-- begin
--   insert into public.storage_cleanup_queue(object_path, owner_id, reason)
--   values (old.object_path, old.owner_id, 'media_deleted')
--   on conflict (object_path) do nothing;
--   return old;
-- end$$;
-- create or replace function public.pawdays_queue_document_cleanup()
-- returns trigger language plpgsql security definer set search_path = '' as $$
-- begin
--   if to_regclass('public.storage_cleanup_queue') is not null then
--     execute 'insert into public.storage_cleanup_queue(object_path, owner_id, reason, bucket_id) values ($1, $2, $3, $4) on conflict (object_path) do nothing'
--       using old.object_path, old.owner_id, 'document_deleted', 'pawdays-documents';
--   end if;
--   return old;
-- end$$;
-- commit;
