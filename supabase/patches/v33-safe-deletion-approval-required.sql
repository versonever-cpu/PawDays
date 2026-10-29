-- PawDays v33｜安全刪除毛孩／帳號資料與照片清理佇列（PD-21-03、PD-21-04，APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_safe_deletion_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 前置：001_init、v25-features。與 v28～v32 都不衝突，任何順序皆可。
-- 設計：docs/SAFE_DELETION_V33.md
--
-- 要解決的問題：
--  * 目前刪除日記或毛孩時，media_assets 列會被連帶刪除，但 Storage 裡的照片檔不會，留下孤兒檔案。
--    Supabase 不允許用 SQL 直接刪 storage.objects，只能由 Storage API 刪。
--  * 解法：media_assets 每刪一列，觸發器就把照片路徑寫進 storage_cleanup_queue；
--    App 依佇列呼叫 Storage API 刪檔，成功後再刪佇列列。中途關閉 App，下次開啟會繼續。
--  * 刪毛孩、刪全部資料都要先「預覽」再以預覽指紋確認，不會在使用者沒看過影響範圍時刪除。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 1. 照片清理佇列 ------------------------------------------------------------
-- 不對 auth.users 設外鍵：帳號被刪後，管理端（service role）仍要能看到殘留路徑並清掉。
create table if not exists public.storage_cleanup_queue (
  object_path text primary key check (char_length(object_path) between 3 and 512),
  owner_id uuid not null,
  reason text not null check (reason in ('media_deleted')),
  queued_at timestamptz not null default now(),
  constraint storage_cleanup_owner_path check (object_path like owner_id::text || '/%')
);
create index if not exists storage_cleanup_owner_idx on public.storage_cleanup_queue(owner_id, queued_at);
alter table public.storage_cleanup_queue enable row level security;
do $$
begin
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='storage_cleanup_queue' and policyname='storage_cleanup_select_own') then
    create policy storage_cleanup_select_own on public.storage_cleanup_queue for select to authenticated using (owner_id = (select auth.uid()));
  end if;
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='storage_cleanup_queue' and policyname='storage_cleanup_delete_own') then
    create policy storage_cleanup_delete_own on public.storage_cleanup_queue for delete to authenticated using (owner_id = (select auth.uid()));
  end if;
end$$;
revoke all on public.storage_cleanup_queue from public, anon, authenticated;
-- 使用者只能讀、刪自己的佇列；寫入只透過下面的觸發器。
grant select, delete on public.storage_cleanup_queue to authenticated;

-- 觸發器以 definer 執行：連帶刪除（例如刪日記帶走照片）由資料表擁有者身分執行，
-- 使用者本身也沒有佇列的 insert 權限。函式只寫入「被刪那一列自己的」擁有者與路徑，不能被直接呼叫。
create or replace function public.pawdays_queue_storage_cleanup()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.storage_cleanup_queue(object_path, owner_id, reason)
  values (old.object_path, old.owner_id, 'media_deleted')
  on conflict (object_path) do nothing;
  return old;
end$$;
revoke all on function public.pawdays_queue_storage_cleanup() from public, anon, authenticated;
drop trigger if exists pawdays_media_cleanup on public.media_assets;
create trigger pawdays_media_cleanup after delete on public.media_assets
  for each row execute function public.pawdays_queue_storage_cleanup();

-- 2. 刪除毛孩：預覽 → 確認 -----------------------------------------------------
create or replace function public.pawdays_delete_pet_preview(p_pet_id uuid)
returns jsonb language plpgsql stable security invoker set search_path = '' as $$
declare me uuid := auth.uid(); counts jsonb := '{}'::jsonb; t text; n bigint; photos bigint; bytes bigint; nm text;
begin
  select name into nm from public.pets where id = p_pet_id and owner_id = me;
  if me is null or nm is null then raise exception 'Pet access denied' using errcode = '42501'; end if;
  foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions',
                           'health_observations','care_routines','record_archive','completed_record_retention','pet_group_members'] loop
    if to_regclass('public.' || t) is not null then
      execute format('select count(*) from public.%I where pet_id = $1 and owner_id = $2', t) into n using p_pet_id, me;
      counts := counts || jsonb_build_object(t, n);
    end if;
  end loop;
  select count(*), coalesce(sum(size_bytes), 0) into photos, bytes from public.media_assets where pet_id = p_pet_id and owner_id = me;
  counts := counts || jsonb_build_object('media_assets', photos);
  return jsonb_build_object('pet_id', p_pet_id, 'name', nm, 'counts', counts, 'photo_bytes', bytes,
                            'fingerprint', md5(nm || ':' || counts::text));
end$$;

create or replace function public.pawdays_delete_pet(p_pet_id uuid, p_confirm_name text, p_fingerprint text)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare me uuid := auth.uid(); preview jsonb; paths text[];
begin
  -- 鎖住毛孩列，避免預覽之後、刪除之前有新紀錄寫入卻沒被看見。
  perform 1 from public.pets where id = p_pet_id and owner_id = me for update;
  if me is null or not found then raise exception 'Pet access denied' using errcode = '42501'; end if;
  preview := public.pawdays_delete_pet_preview(p_pet_id);
  if p_confirm_name is distinct from preview->>'name' then
    raise exception 'Type the pet name exactly to confirm' using errcode = '23514';
  end if;
  if p_fingerprint is distinct from preview->>'fingerprint' then
    raise exception 'Records changed since preview; review again' using errcode = '40001';
  end if;
  select coalesce(array_agg(object_path order by object_path), '{}') into paths from public.media_assets where pet_id = p_pet_id and owner_id = me;
  delete from public.pets where id = p_pet_id and owner_id = me;  -- 其餘資料表全部 on delete cascade
  return jsonb_build_object('deleted', true, 'counts', preview->'counts', 'queued_paths', to_jsonb(paths));
end$$;

-- 3. 刪除帳號內全部資料（不含 Auth 帳號本身；那一步需要管理端，見設計文件）------------
create or replace function public.pawdays_delete_my_data_preview()
returns jsonb language plpgsql stable security invoker set search_path = '' as $$
declare me uuid := auth.uid(); pets bigint; photos bigint; bytes bigint;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  select count(*) into pets from public.pets where owner_id = me;
  select count(*), coalesce(sum(size_bytes), 0) into photos, bytes from public.media_assets where owner_id = me;
  return jsonb_build_object('pets', pets, 'photos', photos, 'photo_bytes', bytes,
                            'fingerprint', md5(me::text || ':' || pets || ':' || photos || ':' || bytes),
                            'confirm_phrase', '刪除全部資料');
end$$;

create or replace function public.pawdays_delete_my_data(p_confirm_phrase text, p_fingerprint text)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare me uuid := auth.uid(); preview jsonb; n bigint; t text;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  perform 1 from public.pets where owner_id = me for update;
  preview := public.pawdays_delete_my_data_preview();
  if p_confirm_phrase is distinct from '刪除全部資料' then raise exception 'Confirmation phrase mismatch' using errcode = '23514'; end if;
  if p_fingerprint is distinct from preview->>'fingerprint' then raise exception 'Data changed since preview; review again' using errcode = '40001'; end if;
  delete from public.pets where owner_id = me;
  -- 不屬於任何毛孩的帳號層資料（存在才刪）。
  foreach t in array array['client_operations','pet_groups','pet_group_batches'] loop
    if to_regclass('public.' || t) is not null then
      execute format('delete from public.%I where owner_id = $1', t) using me;
    end if;
  end loop;
  select count(*) into n from public.storage_cleanup_queue where owner_id = me;
  return jsonb_build_object('deleted', true, 'pets', preview->'pets', 'photos_queued', n);
end$$;

revoke all on function public.pawdays_delete_pet_preview(uuid) from public, anon;
revoke all on function public.pawdays_delete_pet(uuid, text, text) from public, anon;
revoke all on function public.pawdays_delete_my_data_preview() from public, anon;
revoke all on function public.pawdays_delete_my_data(text, text) from public, anon;
grant execute on function public.pawdays_delete_pet_preview(uuid) to authenticated;
grant execute on function public.pawdays_delete_pet(uuid, text, text) to authenticated;
grant execute on function public.pawdays_delete_my_data_preview() to authenticated;
grant execute on function public.pawdays_delete_my_data(text, text) to authenticated;
commit;

-- 回滾（佇列若仍有路徑，先處理完或匯出，否則那些照片檔會變成孤兒）：
-- begin;
-- drop function if exists public.pawdays_delete_my_data(text, text);
-- drop function if exists public.pawdays_delete_my_data_preview();
-- drop function if exists public.pawdays_delete_pet(uuid, text, text);
-- drop function if exists public.pawdays_delete_pet_preview(uuid);
-- drop trigger if exists pawdays_media_cleanup on public.media_assets;
-- drop function if exists public.pawdays_queue_storage_cleanup();
-- drop table if exists public.storage_cleanup_queue;
-- commit;
