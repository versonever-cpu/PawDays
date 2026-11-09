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
--  * 2026-10-30 安全修補：
--    - 預覽指紋改為「內容指紋」：每張表每一列的完整內容都納入，筆數相同但內容被改（含照片換一張）也會失效。
--    - 使用者不能再直接 DELETE 佇列列（以前可以先刪佇列、讓照片檔永遠變孤兒）。
--      只能呼叫 pawdays_storage_cleanup_confirm：它檢查 Storage 裡該檔案真的不存在了才移除佇列列；
--      「排入佇列」不等於「已刪除」，檔案還在就保留並累計檢查次數。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 1. 照片清理佇列 ------------------------------------------------------------
-- 不對 auth.users 設外鍵：帳號被刪後，管理端（service role）仍要能看到殘留路徑並清掉。
create table if not exists public.storage_cleanup_queue (
  object_path text primary key check (char_length(object_path) between 3 and 512),
  owner_id uuid not null,
  reason text not null check (reason in ('media_deleted','document_deleted')),
  queued_at timestamptz not null default now(),
  constraint storage_cleanup_owner_path check (object_path like owner_id::text || '/%')
);
alter table public.storage_cleanup_queue add column if not exists checks integer not null default 0;
-- 照片在 pawdays-private；v35 的文件在 pawdays-documents。路徑都以 uuid 命名，不會跨 bucket 重複。
alter table public.storage_cleanup_queue add column if not exists bucket_id text not null default 'pawdays-private'
  check (bucket_id in ('pawdays-private','pawdays-documents'));
alter table public.storage_cleanup_queue add column if not exists last_checked_at timestamptz;
create index if not exists storage_cleanup_owner_idx on public.storage_cleanup_queue(owner_id, queued_at);
alter table public.storage_cleanup_queue enable row level security;
do $$
begin
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='storage_cleanup_queue' and policyname='storage_cleanup_select_own') then
    create policy storage_cleanup_select_own on public.storage_cleanup_queue for select to authenticated using (owner_id = (select auth.uid()));
  end if;
end$$;
-- 舊版草案允許使用者直接刪除佇列列；重跑時移除。
drop policy if exists storage_cleanup_delete_own on public.storage_cleanup_queue;
revoke all on public.storage_cleanup_queue from public, anon, authenticated;
-- 使用者只能讀自己的佇列；新增只透過觸發器，移除只透過下方確認函式。
grant select on public.storage_cleanup_queue to authenticated;

-- 可信的清理確認：App 先用 Storage API 刪檔（使用者只能刪自己資料夾），再呼叫這個函式。
-- 函式以 definer 讀 storage.objects，檔案真的不在了才移除佇列列；仍在的回報 still_present。
-- 帳號已刪除、無人再開 App 的殘留路徑，需由管理端（service role）處理，見 docs/SAFE_DELETION_V33.md。
create or replace function public.pawdays_storage_cleanup_confirm(p_paths text[])
returns jsonb language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid(); removed text[] := '{}'; present text[] := '{}'; r record;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  if p_paths is null or cardinality(p_paths) = 0 or cardinality(p_paths) > 100 then
    raise exception 'Give 1 to 100 paths' using errcode = '23514';
  end if;
  for r in select q.object_path, q.bucket_id from public.storage_cleanup_queue q
            where q.owner_id = me and q.object_path = any(p_paths) order by q.object_path for update loop
    if exists (select 1 from storage.objects o where o.bucket_id = r.bucket_id and o.name = r.object_path) then
      update public.storage_cleanup_queue set checks = checks + 1, last_checked_at = now() where object_path = r.object_path;
      present := present || r.object_path;
    else
      delete from public.storage_cleanup_queue where object_path = r.object_path;
      removed := removed || r.object_path;
    end if;
  end loop;
  return jsonb_build_object('removed', to_jsonb(removed), 'still_present', to_jsonb(present),
    'ignored', (select coalesce(jsonb_agg(x), '[]'::jsonb) from unnest(p_paths) x where x <> all(removed) and x <> all(present)));
end$$;
revoke all on function public.pawdays_storage_cleanup_confirm(text[]) from public, anon;
grant execute on function public.pawdays_storage_cleanup_confirm(text[]) to authenticated;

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

-- 帳本清理：v30 之後登入者不能直接刪 client_operations（防止刪帳本後重放）。
-- 刪除全部資料時，帳本裡的結果副本也應一併清掉；只在「這個帳號已經沒有任何毛孩」時允許，
-- 此時舊操作即使重送也會因為找不到毛孩而失敗，不會把資料寫回來。
-- 2026-11-09：原本放在 pawdays_private 並開放 authenticated 使用該 schema；v39 會把 pawdays_private
-- 對 app 角色完全關閉（放推播密鑰），導致「刪除全部資料」權限不足。改放 public（definer，只刪呼叫者自己的帳本，
-- 且帳號必須已無毛孩），v33 不再建立或開放 pawdays_private。舊版若已建立，移除舊函式（schema 不存在時只會略過）。
drop function if exists pawdays_private.purge_account_ledgers();
create or replace function public.pawdays_purge_account_ledgers()
returns bigint language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid(); n bigint := 0;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  if exists (select 1 from public.pets where owner_id = me) then
    raise exception 'Ledger purge only after all pets are deleted' using errcode = '42501';
  end if;
  -- 兩種只能新增、不能由使用者刪的冪等紀錄：離線帳本（v30）與群組批次（v32，RLS 只允許刪 30 天前）。
  if to_regclass('public.client_operations') is not null then
    execute 'delete from public.client_operations where owner_id = $1' using me;
    get diagnostics n = row_count;
  end if;
  if to_regclass('public.pet_group_batches') is not null then
    execute 'delete from public.pet_group_batches where owner_id = $1' using me;
  end if;
  return n;
end$$;
revoke all on function public.pawdays_purge_account_ledgers() from public, anon;
grant execute on function public.pawdays_purge_account_ledgers() to authenticated;

-- 2. 刪除毛孩：預覽 → 確認 -----------------------------------------------------
create or replace function public.pawdays_delete_pet_preview(p_pet_id uuid)
returns jsonb language plpgsql stable security invoker set search_path = '' as $$
declare me uuid := auth.uid(); counts jsonb := '{}'::jsonb; digests jsonb := '{}'::jsonb; t text; n bigint; h text; photos bigint; bytes bigint; nm text; petrow text;
begin
  select name, md5(to_jsonb(p)::text) into nm, petrow from public.pets p where id = p_pet_id and owner_id = me;
  if me is null or nm is null then raise exception 'Pet access denied' using errcode = '42501'; end if;
  -- 內容指紋：每一列完整內容的雜湊（依雜湊排序，與實體順序無關）。筆數相同但內容不同也會變。
  foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions',
                           'health_observations','care_routines','record_archive','completed_record_retention','pet_group_members','media_assets','pet_documents'] loop
    if to_regclass('public.' || t) is not null then
      execute format('select count(*), coalesce(md5(string_agg(md5(to_jsonb(x)::text), '','' order by md5(to_jsonb(x)::text))), '''')
                        from public.%I x where x.pet_id = $1 and x.owner_id = $2', t) into n, h using p_pet_id, me;
      counts := counts || jsonb_build_object(t, n);
      digests := digests || jsonb_build_object(t, h);
    end if;
  end loop;
  select count(*), coalesce(sum(size_bytes), 0) into photos, bytes from public.media_assets where pet_id = p_pet_id and owner_id = me;
  return jsonb_build_object('pet_id', p_pet_id, 'name', nm, 'counts', counts, 'photo_bytes', bytes,
                            'fingerprint', md5(nm || ':' || petrow || ':' || counts::text || ':' || digests::text));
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
declare me uuid := auth.uid(); pets bigint; photos bigint; bytes bigint; t text; h text; digests jsonb := '{}'::jsonb;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  select count(*) into pets from public.pets where owner_id = me;
  select count(*), coalesce(sum(size_bytes), 0) into photos, bytes from public.media_assets where owner_id = me;
  -- 內容指紋涵蓋這個帳號擁有的所有資料表（存在才算）。
  foreach t in array array['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions',
                           'health_observations','care_routines','record_archive','completed_record_retention','media_assets',
                           'pet_groups','pet_group_members','pet_documents'] loop
    if to_regclass('public.' || t) is not null then
      execute format('select coalesce(md5(string_agg(md5(to_jsonb(x)::text), '','' order by md5(to_jsonb(x)::text))), '''')
                        from public.%I x where x.owner_id = $1', t) into h using me;
      digests := digests || jsonb_build_object(t, h);
    end if;
  end loop;
  return jsonb_build_object('pets', pets, 'photos', photos, 'photo_bytes', bytes,
                            'fingerprint', md5(me::text || ':' || pets || ':' || photos || ':' || bytes || ':' || digests::text),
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
  perform public.pawdays_purge_account_ledgers();
  foreach t in array array['pet_groups'] loop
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
-- drop function if exists public.pawdays_storage_cleanup_confirm(text[]);
-- drop function if exists public.pawdays_purge_account_ledgers();
-- drop trigger if exists pawdays_media_cleanup on public.media_assets;
-- drop function if exists public.pawdays_queue_storage_cleanup();
-- drop table if exists public.storage_cleanup_queue;
-- commit;
