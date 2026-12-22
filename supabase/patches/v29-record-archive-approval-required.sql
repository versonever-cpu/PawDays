-- PawDays v29｜完成紀錄封存長期庫與延後刪除（APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_record_archive_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 取代：supabase/patches/completed-retention-review-only.sql（ChatGPT 709ac3c 草稿，從未套用）。
-- 前置：001_init、v25-features、frequency-and-care-reversal（care_routines.completion_log）。
-- 設計說明：docs/V29_RECORD_ARCHIVE.md
--
-- 重點：
--  * 預設關閉；預設保留 180 天（待持有人最終確認），刪除緩衝 30 天。
--  * 「封存」＝把完成紀錄整列搬到 record_archive，主表不再出現，主畫面不必改查詢。
--  * 「刪除」＝同樣先封存，並設定 purge_after；緩衝期內可還原，過期後下次執行才真正清除。
--  * 只處理：已吃藥紀錄（medication_logs.status='taken'）、例行照護完成紀錄
--    （health_records 備註以「例行照護｜」開頭且無體重／回診／診所欄位）。
--  * 永不處理：體重、就醫、疫苗以外的健康紀錄、觀察、日記、照片、基金、散步，
--    以及仍被 care_routines.completion_log 引用、可還原的照護完成憑據。
--  * 全部 RPC 為 security invoker、search_path=''、anon 不可呼叫；寫入仍受各表 RLS 約束。
--  * 重新執行本檔不會改變既有資料（idempotent DDL）。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 1. 每隻毛孩的保留設定 --------------------------------------------------------
create table if not exists public.completed_record_retention (
  pet_id uuid primary key,
  owner_id uuid not null default auth.uid(),
  enabled boolean not null default false,
  strategy text not null default 'archive' check (strategy in ('archive','delete')),
  keep_days integer not null default 180 check (keep_days between 30 and 3650),
  purge_grace_days integer not null default 30 check (purge_grace_days between 7 and 365),
  kinds text[] not null default array['medication','care']
    check (cardinality(kinds) between 1 and 2 and kinds <@ array['medication','care']),
  time_zone text not null default 'Asia/Taipei' check (char_length(time_zone) between 1 and 64),
  revision integer not null default 1 check (revision > 0),
  confirmation_id uuid,
  confirmed_at timestamptz,
  last_run_at timestamptz,
  last_count integer not null default 0 check (last_count between 0 and 250),
  updated_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade,
  check (not enabled or confirmed_at is not null)
);
alter table public.completed_record_retention enable row level security;

-- 2. 封存長期庫 --------------------------------------------------------------
-- row_data 是原始列的完整快照；還原後只留下 id/owner/pet 的「已還原」標記，
-- 讓之後的自動執行不會把使用者剛還原的舊紀錄再封存一次，也不保留重複的敏感內容。
create table if not exists public.record_archive (
  source_table text not null check (source_table in ('medication_logs','health_records')),
  id uuid not null,
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  record_on date not null,
  row_data jsonb not null,
  archived_at timestamptz not null default now(),
  run_id uuid not null,
  purge_after timestamptz,
  restored_at timestamptz,
  primary key (source_table, id),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade,
  constraint record_archive_row_identity check (
    jsonb_typeof(row_data) = 'object'
    and row_data->>'id' = id::text
    and row_data->>'owner_id' = owner_id::text
    and row_data->>'pet_id' = pet_id::text
    and octet_length(row_data::text) <= 20000),
  constraint record_archive_restored_not_purged check (restored_at is null or purge_after is null)
);
create index if not exists record_archive_owner_pet_date_idx on public.record_archive(owner_id, pet_id, record_on desc);
create index if not exists record_archive_purge_idx on public.record_archive(owner_id, pet_id, purge_after) where purge_after is not null;
create index if not exists record_archive_run_idx on public.record_archive(owner_id, run_id);
alter table public.record_archive enable row level security;

do $$
declare t text;
begin
  foreach t in array array['completed_record_retention','record_archive'] loop
    if not exists (select 1 from pg_policies where schemaname='public' and tablename=t and policyname=t||'_select_own') then
      execute format('create policy %I on public.%I for select to authenticated using (owner_id = (select auth.uid()))', t||'_select_own', t);
    end if;
    if not exists (select 1 from pg_policies where schemaname='public' and tablename=t and policyname=t||'_insert_own') then
      execute format('create policy %I on public.%I for insert to authenticated with check (owner_id = (select auth.uid()))', t||'_insert_own', t);
    end if;
    if not exists (select 1 from pg_policies where schemaname='public' and tablename=t and policyname=t||'_update_own') then
      execute format('create policy %I on public.%I for update to authenticated using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()))', t||'_update_own', t);
    end if;
    if not exists (select 1 from pg_policies where schemaname='public' and tablename=t and policyname=t||'_delete_own') then
      execute format('create policy %I on public.%I for delete to authenticated using (owner_id = (select auth.uid()))', t||'_delete_own', t);
    end if;
  end loop;
end$$;
-- Supabase 的預設權限會把新表 ALL（含 TRUNCATE）給 anon/authenticated；先全部收回再明確授權。
revoke all on public.completed_record_retention, public.record_archive from public, anon, authenticated;
-- 專案慣例為 security invoker RPC，因此使用者需要自己列的 select/insert/update 權限
-- （select ... for update 也需要 update 權限）。RLS 限制只能動自己的毛孩；
-- 繞過 RPC 直接改設定只會影響自己的資料，前端一律走 RPC。不授予 delete（刪毛孩時 cascade）。
grant select, insert, update on public.completed_record_retention to authenticated;
-- invoker RPC 需要以使用者身分搬移資料；RLS 仍限制只能動自己的列。
grant select, insert, update, delete on public.record_archive to authenticated;

-- 3. 內部：候選紀錄 -------------------------------------------------------------
create or replace function public.pawdays_retention_candidates(p_pet_id uuid, p_cutoff date, p_kinds text[])
returns table(source_table text, id uuid, record_on date)
language sql stable security invoker set search_path = '' as $$
  select 'medication_logs'::text, l.id, l.dose_on
    from public.medication_logs l
   where l.pet_id = p_pet_id and l.owner_id = (select auth.uid())
     and 'medication' = any(p_kinds) and l.status = 'taken' and l.dose_on < p_cutoff
     and not exists (select 1 from public.record_archive a
                      where a.source_table = 'medication_logs' and a.id = l.id)
  union all
  select 'health_records'::text, h.id, h.occurred_on
    from public.health_records h
   where h.pet_id = p_pet_id and h.owner_id = (select auth.uid())
     and 'care' = any(p_kinds) and h.occurred_on < p_cutoff
     and h.kind in ('other','vaccine') and h.note like '例行照護｜%'
     and h.weight_kg is null and h.next_visit_at is null and h.clinic_name is null and h.clinic_phone is null
     and not exists (select 1 from public.record_archive a
                      where a.source_table = 'health_records' and a.id = h.id)
     and not exists (select 1 from public.care_routines r
                       cross join lateral jsonb_array_elements(coalesce(r.completion_log->'entries','[]'::jsonb)) e
                      where r.pet_id = p_pet_id and r.owner_id = (select auth.uid())
                        and e->'record'->>'id' = h.id::text)
$$;

create or replace function public.pawdays_retention_assert_pet(p_pet_id uuid)
returns void language plpgsql stable security invoker set search_path = '' as $$
begin
  if auth.uid() is null or not exists (select 1 from public.pets where id = p_pet_id and owner_id = auth.uid()) then
    raise exception 'Pet access denied' using errcode = '42501';
  end if;
end$$;

-- 4. 預覽（不修改任何資料）-----------------------------------------------------
create or replace function public.pawdays_retention_preview(p_pet_id uuid, p_days integer, p_kinds text[], p_zone text)
returns jsonb language plpgsql stable security invoker set search_path = '' as $$
declare cutoff date; n integer; med integer; care integer; fp text; protected integer; oldest date;
begin
  perform public.pawdays_retention_assert_pet(p_pet_id);
  if p_days is null or p_days not between 30 and 3650
     or p_kinds is null or cardinality(p_kinds) not between 1 and 2 or not p_kinds <@ array['medication','care']
     or cardinality(p_kinds) <> (select count(distinct k) from unnest(p_kinds) k) then
    raise exception 'Invalid retention options' using errcode = '23514';
  end if;
  if p_zone is null or not exists (select 1 from pg_catalog.pg_timezone_names where name = p_zone) then
    raise exception 'Invalid timezone' using errcode = '23514';
  end if;
  cutoff := (current_timestamp at time zone p_zone)::date - p_days;
  select count(*), count(*) filter (where c.source_table = 'medication_logs'), count(*) filter (where c.source_table = 'health_records'),
         md5(coalesce(string_agg(c.source_table || ':' || c.id::text, ',' order by c.source_table, c.id), '')),
         min(c.record_on)
    into n, med, care, fp, oldest
    from public.pawdays_retention_candidates(p_pet_id, cutoff, p_kinds) c;
  select count(*) into protected
    from public.health_records h
   where h.pet_id = p_pet_id and h.owner_id = auth.uid() and h.occurred_on < cutoff
     and 'care' = any(p_kinds) and h.note like '例行照護｜%'
     and exists (select 1 from public.care_routines r
                   cross join lateral jsonb_array_elements(coalesce(r.completion_log->'entries','[]'::jsonb)) e
                  where r.pet_id = p_pet_id and r.owner_id = auth.uid() and e->'record'->>'id' = h.id::text);
  return jsonb_build_object('cutoff', cutoff, 'count', n, 'medication', med, 'care', care,
                            'oldest', oldest, 'protected', protected, 'fingerprint', fp, 'zone', p_zone);
end$$;

-- 5. 儲存設定（啟用必須帶預覽指紋與確認；固定 confirmation_id 可安全重試）--------
create or replace function public.pawdays_save_retention(
  p_pet_id uuid, p_expected_revision integer, p_enabled boolean, p_strategy text,
  p_days integer, p_grace_days integer, p_kinds text[], p_zone text,
  p_fingerprint text, p_confirmation_id uuid, p_ack boolean)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare old public.completed_record_retention; preview jsonb; saved public.completed_record_retention;
begin
  perform public.pawdays_retention_assert_pet(p_pet_id);
  -- 以毛孩列鎖序列化第一次儲存與後續更新。
  perform 1 from public.pets where id = p_pet_id and owner_id = auth.uid() for update;
  select * into old from public.completed_record_retention where pet_id = p_pet_id and owner_id = auth.uid() for update;
  if p_confirmation_id is not null and old.confirmation_id = p_confirmation_id then
    if old.enabled is distinct from p_enabled or old.strategy is distinct from p_strategy or old.keep_days is distinct from p_days
       or old.purge_grace_days is distinct from p_grace_days or old.kinds is distinct from p_kinds or old.time_zone is distinct from p_zone then
      raise exception 'Confirmation payload changed' using errcode = '40001';
    end if;
    return to_jsonb(old);  -- 回應遺失後的重試
  end if;
  if coalesce(old.revision, 0) is distinct from p_expected_revision then
    raise exception 'Retention settings changed' using errcode = '40001';
  end if;
  if p_enabled is null or p_strategy is null or p_strategy not in ('archive','delete') or p_confirmation_id is null
     or p_grace_days is null or p_grace_days not between 7 and 365 then
    raise exception 'Invalid retention settings' using errcode = '23514';
  end if;
  preview := public.pawdays_retention_preview(p_pet_id, p_days, p_kinds, p_zone);
  if p_enabled and (p_ack is not true or p_fingerprint is distinct from preview->>'fingerprint') then
    raise exception 'Preview or confirmation changed' using errcode = '40001';
  end if;
  insert into public.completed_record_retention as s
    (pet_id, owner_id, enabled, strategy, keep_days, purge_grace_days, kinds, time_zone, revision, confirmation_id, confirmed_at, updated_at)
  values (p_pet_id, auth.uid(), p_enabled, p_strategy, p_days, p_grace_days, p_kinds, p_zone,
          coalesce(old.revision, 0) + 1, p_confirmation_id, case when p_enabled then current_timestamp end, current_timestamp)
  on conflict (pet_id) do update set enabled = excluded.enabled, strategy = excluded.strategy, keep_days = excluded.keep_days,
    purge_grace_days = excluded.purge_grace_days, kinds = excluded.kinds, time_zone = excluded.time_zone,
    revision = excluded.revision, confirmation_id = excluded.confirmation_id, confirmed_at = excluded.confirmed_at,
    updated_at = excluded.updated_at
  returning * into saved;
  -- 改回「只封存」或關閉時，取消尚未到期的延後刪除。
  if not p_enabled or p_strategy = 'archive' then
    update public.record_archive set purge_after = null
     where owner_id = auth.uid() and pet_id = p_pet_id and purge_after is not null;
  end if;
  return to_jsonb(saved);
end$$;

-- 6. 執行一批（最多 250 筆；固定 run_id 可重試；has_more=true 時前端以新 run_id 再呼叫）
create or replace function public.pawdays_run_retention(p_pet_id uuid, p_expected_revision integer, p_run_id uuid)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare s public.completed_record_retention; cutoff date; c record; n integer := 0; purged integer := 0;
        purge_at timestamptz; snap jsonb; more boolean;
begin
  perform public.pawdays_retention_assert_pet(p_pet_id);
  if p_run_id is null then raise exception 'Run id required' using errcode = '23514'; end if;
  select * into s from public.completed_record_retention where pet_id = p_pet_id and owner_id = auth.uid() for update;
  if not found or not s.enabled or s.confirmed_at is null or s.revision is distinct from p_expected_revision then
    raise exception 'Retention disabled or changed' using errcode = '40001';
  end if;
  if exists (select 1 from public.record_archive where owner_id = auth.uid() and run_id = p_run_id) then
    return jsonb_build_object('run_id', p_run_id, 'replayed', true,
      'archived', (select count(*) from public.record_archive where owner_id = auth.uid() and run_id = p_run_id),
      'has_more', false, 'policy', to_jsonb(s));
  end if;
  cutoff := (current_timestamp at time zone s.time_zone)::date - s.keep_days;
  purge_at := case when s.strategy = 'delete' then current_timestamp + make_interval(days => s.purge_grace_days) end;
  for c in select * from public.pawdays_retention_candidates(p_pet_id, cutoff, s.kinds) x
            order by x.record_on, x.source_table, x.id limit 250 loop
    if c.source_table = 'medication_logs' then
      delete from public.medication_logs l where l.id = c.id and l.owner_id = auth.uid() and l.pet_id = p_pet_id
        and l.status = 'taken' returning to_jsonb(l) into snap;
    else
      delete from public.health_records h where h.id = c.id and h.owner_id = auth.uid() and h.pet_id = p_pet_id
        and h.note like '例行照護｜%' returning to_jsonb(h) into snap;
    end if;
    continue when snap is null;  -- 同時被其他裝置修改或刪除
    insert into public.record_archive(source_table, id, pet_id, owner_id, record_on, row_data, run_id, purge_after)
    values (c.source_table, c.id, p_pet_id, auth.uid(), c.record_on, snap, p_run_id, purge_at);
    n := n + 1; snap := null;
  end loop;
  with gone as (
    delete from public.record_archive a
     where a.owner_id = auth.uid() and a.pet_id = p_pet_id and a.purge_after is not null
       and a.purge_after <= current_timestamp and s.strategy = 'delete'
    returning 1)
  select count(*) into purged from gone;
  more := exists (select 1 from public.pawdays_retention_candidates(p_pet_id, cutoff, s.kinds));
  update public.completed_record_retention set last_run_at = current_timestamp, last_count = n
   where pet_id = p_pet_id and owner_id = auth.uid() returning * into s;
  return jsonb_build_object('run_id', p_run_id, 'replayed', false, 'archived', n, 'purged', purged,
                            'has_more', more, 'cutoff', cutoff, 'policy', to_jsonb(s));
end$$;

-- 7. 還原（最多 250 筆；可重試；衝突逐筆回報，不會中斷整批）-----------------------
create or replace function public.pawdays_restore_archived(p_pet_id uuid, p_items jsonb)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare it jsonb; a public.record_archive; tbl text; rid uuid; result jsonb := '[]'::jsonb; st text;
begin
  perform public.pawdays_retention_assert_pet(p_pet_id);
  if p_items is null or jsonb_typeof(p_items) <> 'array' or jsonb_array_length(p_items) not between 1 and 250 then
    raise exception 'Invalid restore list' using errcode = '23514';
  end if;
  for it in select value from jsonb_array_elements(p_items) loop
    tbl := it->>'table';
    begin rid := (it->>'id')::uuid; exception when others then rid := null; end;
    if tbl is null or tbl not in ('medication_logs','health_records') or rid is null then
      raise exception 'Invalid restore item' using errcode = '23514';
    end if;
    select * into a from public.record_archive
     where source_table = tbl and id = rid and owner_id = auth.uid() and pet_id = p_pet_id for update;
    if not found then
      st := 'missing';
    elsif a.restored_at is not null then
      st := 'already_restored';
    else
      begin
        if tbl = 'medication_logs' then
          insert into public.medication_logs select * from jsonb_populate_record(null::public.medication_logs, a.row_data);
        else
          insert into public.health_records select * from jsonb_populate_record(null::public.health_records, a.row_data);
        end if;
        update public.record_archive
           set restored_at = current_timestamp, purge_after = null,
               row_data = jsonb_build_object('id', id, 'owner_id', owner_id, 'pet_id', pet_id)
         where source_table = tbl and id = rid and owner_id = auth.uid();
        st := 'restored';
      exception when unique_violation or foreign_key_violation then
        st := 'conflict';  -- 同時段已有新紀錄，或原藥物已刪除；封存資料保持不變
      end;
    end if;
    result := result || jsonb_build_array(jsonb_build_object('table', tbl, 'id', rid, 'status', st));
  end loop;
  return jsonb_build_object('items', result);
end$$;

revoke all on function public.pawdays_retention_candidates(uuid, date, text[]) from public, anon;
revoke all on function public.pawdays_retention_assert_pet(uuid) from public, anon;
revoke all on function public.pawdays_retention_preview(uuid, integer, text[], text) from public, anon;
revoke all on function public.pawdays_save_retention(uuid, integer, boolean, text, integer, integer, text[], text, text, uuid, boolean) from public, anon;
revoke all on function public.pawdays_run_retention(uuid, integer, uuid) from public, anon;
revoke all on function public.pawdays_restore_archived(uuid, jsonb) from public, anon;
grant execute on function public.pawdays_retention_candidates(uuid, date, text[]) to authenticated;
grant execute on function public.pawdays_retention_assert_pet(uuid) to authenticated;
grant execute on function public.pawdays_retention_preview(uuid, integer, text[], text) to authenticated;
grant execute on function public.pawdays_save_retention(uuid, integer, boolean, text, integer, integer, text[], text, text, uuid, boolean) to authenticated;
grant execute on function public.pawdays_run_retention(uuid, integer, uuid) to authenticated;
grant execute on function public.pawdays_restore_archived(uuid, jsonb) to authenticated;
commit;

-- 回滾（僅在尚未有使用者封存資料時；若 record_archive 已有資料，先用還原 RPC 搬回或先匯出）：
-- begin;
-- drop function if exists public.pawdays_restore_archived(uuid, jsonb);
-- drop function if exists public.pawdays_run_retention(uuid, integer, uuid);
-- drop function if exists public.pawdays_save_retention(uuid, integer, boolean, text, integer, integer, text[], text, text, uuid, boolean);
-- drop function if exists public.pawdays_retention_preview(uuid, integer, text[], text);
-- drop function if exists public.pawdays_retention_candidates(uuid, date, text[]);
-- drop function if exists public.pawdays_retention_assert_pet(uuid);
-- drop table if exists public.record_archive;            -- 會刪除封存資料，務必先確認
-- drop table if exists public.completed_record_retention;
-- commit;
