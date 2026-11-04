-- PawDays v32｜寵物群組（PD-24-01，APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_pet_groups_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 前置：001_init、v25-features、v261-observations。不依賴 v28／v29／v30。
-- 規格：docs/LANE_24_PET_GROUPS.md
--
-- 模型重點：
--  * 群組＝同一個帳號擁有的多隻毛孩的集合，只是「一起操作」的捷徑。
--    群組不是家庭共享：不加入其他人、不改任何權限、照顧者看不到別人的群組。
--  * 每一筆紀錄仍只屬於一隻毛孩。「一起記錄」在一個交易裡為每隻成員各寫一筆，
--    所以既有查詢、RLS、ZIP、看診包、封存都不用改。
--  * 共同支出：可以整筆記在一隻毛孩，或平均分攤（整數分，餘數依成員順序逐一 +1 分），
--    各毛孩的基金加總永遠等於總額，不會多記也不會少記。
--  * 刪除群組或移出成員，不刪除任何紀錄。刪除毛孩只會移除它的成員資格。
--  * 「一起記錄」以 batch_id 冪等：回應遺失重送，回傳第一次的結果，不重複寫入；
--    即使中間成員變了，重送也不會補寫給新成員。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.pet_groups (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  name text not null check (char_length(trim(name)) between 1 and 40),
  sort_order smallint not null default 0 check (sort_order between 0 and 999),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (id, owner_id)
);
create index if not exists pet_groups_owner_idx on public.pet_groups(owner_id, sort_order);

create table if not exists public.pet_group_members (
  group_id uuid not null,
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  sort_order smallint not null default 0 check (sort_order between 0 and 999),
  added_at timestamptz not null default now(),
  primary key (group_id, pet_id),
  -- 群組和毛孩都必須屬於同一個帳號：別人的毛孩不能被拉進我的群組。
  foreign key (group_id, owner_id) references public.pet_groups(id, owner_id) on delete cascade,
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade
);
create index if not exists pet_group_members_pet_idx on public.pet_group_members(pet_id, owner_id);
create index if not exists pet_group_members_group_owner_idx on public.pet_group_members(group_id, owner_id);

-- 一起記錄的冪等紀錄（只存 id 清單與摘要，不存紀錄內容）。
create table if not exists public.pet_group_batches (
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  batch_id uuid not null,
  group_id uuid,
  target_table text not null check (target_table in ('diary_entries','health_observations','walk_sessions','fund_transactions')),
  payload_md5 text not null check (payload_md5 ~ '^[0-9a-f]{32}$'),
  pet_ids uuid[] not null check (cardinality(pet_ids) between 1 and 10),
  record_ids uuid[] not null check (cardinality(record_ids) = cardinality(pet_ids)),
  created_at timestamptz not null default now(),
  primary key (owner_id, batch_id)
);

-- 上限：每帳號 20 個群組、每群組 10 隻（與家庭共享的單毛孩成員上限 10 一致，避免一次寫入過多）。
create or replace function public.pawdays_pet_group_limits()
returns trigger language plpgsql security invoker set search_path = '' as $$
begin
  if tg_table_name = 'pet_groups' then
    if (select count(*) from public.pet_groups where owner_id = new.owner_id) >= 20 then
      raise exception 'Too many pet groups' using errcode = '54000';
    end if;
  elsif (select count(*) from public.pet_group_members where group_id = new.group_id) >= 10 then
    raise exception 'Too many pets in this group' using errcode = '54000';
  end if;
  return new;
end$$;
revoke all on function public.pawdays_pet_group_limits() from public, anon, authenticated;
drop trigger if exists pawdays_pet_group_limit on public.pet_groups;
create trigger pawdays_pet_group_limit before insert on public.pet_groups for each row execute function public.pawdays_pet_group_limits();
drop trigger if exists pawdays_pet_group_member_limit on public.pet_group_members;
create trigger pawdays_pet_group_member_limit before insert on public.pet_group_members for each row execute function public.pawdays_pet_group_limits();

create or replace function public.pawdays_pet_group_touch()
returns trigger language plpgsql security invoker set search_path = '' as $$
begin
  if new.id is distinct from old.id or new.owner_id is distinct from old.owner_id or new.created_at is distinct from old.created_at then
    raise exception 'Group identity is immutable' using errcode = '23514';
  end if;
  new.updated_at := clock_timestamp();
  return new;
end$$;
revoke all on function public.pawdays_pet_group_touch() from public, anon, authenticated;
drop trigger if exists pawdays_pet_group_touch on public.pet_groups;
create trigger pawdays_pet_group_touch before update on public.pet_groups for each row execute function public.pawdays_pet_group_touch();

alter table public.pet_groups enable row level security;
alter table public.pet_group_members enable row level security;
alter table public.pet_group_batches enable row level security;
do $$
declare t text; c text;
begin
  foreach t in array array['pet_groups','pet_group_members','pet_group_batches'] loop
    foreach c in array array['select','insert','update','delete'] loop
      continue when t = 'pet_group_batches' and c <> 'select';
      continue when t = 'pet_group_members' and c = 'update';
      if not exists (select 1 from pg_policies where schemaname='public' and tablename=t and policyname=t||'_'||c||'_own') then
        if c = 'insert' then
          execute format('create policy %I on public.%I for insert to authenticated with check (owner_id = (select auth.uid()))', t||'_'||c||'_own', t);
        elsif c = 'update' then
          execute format('create policy %I on public.%I for update to authenticated using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()))', t||'_'||c||'_own', t);
        else
          execute format('create policy %I on public.%I for %s to authenticated using (owner_id = (select auth.uid()))', t||'_'||c||'_own', t, c);
        end if;
      end if;
    end loop;
  end loop;
end$$;
-- 2026-10-30 安全修補：批次紀錄對登入者唯讀。以前可直接 INSERT 假批次（之後真正送出會被當成「已處理」而不寫入），
-- 或刪掉舊批次讓重送再寫一次。新增與 30 天清理改由 pawdays_private.group_batch_record 執行。
drop policy if exists pet_group_batches_insert_own on public.pet_group_batches;
drop policy if exists pet_group_batches_delete_old_own on public.pet_group_batches;
-- Supabase 預設會把新表 ALL 授予 anon/authenticated；先全部收回再明確授權。
revoke all on public.pet_groups, public.pet_group_members, public.pet_group_batches from public, anon, authenticated;
grant select, insert, update, delete on public.pet_groups to authenticated;
grant select, insert, delete on public.pet_group_members to authenticated;
grant select on public.pet_group_batches to authenticated;

create schema if not exists pawdays_private;
revoke all on schema pawdays_private from public, anon;
grant usage on schema pawdays_private to authenticated;
create or replace function pawdays_private.group_batch_record(
  p_token uuid, p_batch_id uuid, p_group_id uuid, p_table text, p_md5 text, p_pet_ids uuid[], p_record_ids uuid[])
returns void language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  -- 一次性憑證：只有 pawdays_group_record 在同一交易內設定過才吻合。
  if p_token is null or coalesce(current_setting('pawdays.group_record_token', true), '') <> p_token::text then
    raise exception 'Group batches are written only by pawdays_group_record' using errcode = '42501';
  end if;
  perform set_config('pawdays.group_record_token', '', true);
  insert into public.pet_group_batches(owner_id, batch_id, group_id, target_table, payload_md5, pet_ids, record_ids)
  values (me, p_batch_id, p_group_id, p_table, p_md5, p_pet_ids, p_record_ids);
  delete from public.pet_group_batches where owner_id = me and created_at < now() - interval '30 days';
end$$;
revoke all on function pawdays_private.group_batch_record(uuid, uuid, uuid, text, text, uuid[], uuid[]) from public, anon;
grant execute on function pawdays_private.group_batch_record(uuid, uuid, uuid, text, text, uuid[], uuid[]) to authenticated;

-- 一起記錄：為群組每隻成員各寫一筆，全部成功或全部不寫。
-- p_split 只用於 fund_transactions：'even'＝平均分攤；'first'＝整筆記在排序第一隻。
create or replace function public.pawdays_group_record(
  p_group_id uuid, p_batch_id uuid, p_table text, p_template jsonb, p_split text default null)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare
  me uuid := auth.uid();
  prior public.pet_group_batches;
  digest text;
  pets uuid[];
  ids uuid[] := '{}';
  n integer;
  i integer;
  total bigint;
  share bigint;
  extra bigint;
  r jsonb;
  cols text;
  rid uuid;
  tok uuid;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  if p_group_id is null or p_batch_id is null or p_template is null or jsonb_typeof(p_template) <> 'object' then
    raise exception 'Invalid group record' using errcode = '23514';
  end if;
  if p_table not in ('diary_entries','health_observations','walk_sessions','fund_transactions') then
    raise exception 'Group record not allowed for this table' using errcode = '42501';
  end if;
  if p_template ?| array['id','pet_id','owner_id','recorded_by','created_at','updated_at','revision'] then
    raise exception 'Template must not set identity fields' using errcode = '23514';
  end if;
  if exists (select 1 from jsonb_object_keys(p_template) k
              where not exists (select 1 from pg_catalog.pg_attribute a
                                 where a.attrelid = ('public.' || p_table)::regclass and a.attname = k and a.attnum > 0 and not a.attisdropped)) then
    raise exception 'Unknown column in template' using errcode = '23514';
  end if;
  if p_table = 'fund_transactions' then
    if p_split is null or p_split not in ('even','first') then raise exception 'Choose how to split the expense' using errcode = '23514'; end if;
  elsif p_split is not null then
    raise exception 'Split only applies to expenses' using errcode = '23514';
  end if;
  digest := md5(jsonb_build_array(p_group_id, p_table, p_template, p_split)::text);

  -- 冪等：同一 batch 已處理 → 回傳第一次的結果（不依目前成員重新計算）。
  select * into prior from public.pet_group_batches where owner_id = me and batch_id = p_batch_id;
  if found then
    if prior.payload_md5 <> digest then raise exception 'Batch id reused with different content' using errcode = '40001'; end if;
    return jsonb_build_object('batch_id', p_batch_id, 'replayed', true, 'pet_ids', to_jsonb(prior.pet_ids), 'record_ids', to_jsonb(prior.record_ids));
  end if;

  perform 1 from public.pet_groups where id = p_group_id and owner_id = me for share;
  if not found then raise exception 'Group access denied' using errcode = '42501'; end if;
  select array_agg(m.pet_id order by m.sort_order, m.pet_id) into pets
    from public.pet_group_members m where m.group_id = p_group_id and m.owner_id = me;
  n := coalesce(cardinality(pets), 0);
  if n = 0 then raise exception 'Group has no pets' using errcode = '23514'; end if;

  if p_table = 'fund_transactions' then
    begin total := (p_template->>'amount_minor')::bigint; exception when others then total := null; end;
    if total is null or total <= 0 then raise exception 'Expense amount required' using errcode = '23514'; end if;
    if p_split = 'even' and total < n then raise exception 'Amount too small to split' using errcode = '23514'; end if;
  end if;

  for i in 1..n loop
    rid := md5(p_batch_id::text || ':' || pets[i]::text)::uuid;
    r := p_template || jsonb_build_object('id', rid, 'pet_id', pets[i], 'owner_id', me);
    if p_table = 'fund_transactions' then
      if p_split = 'first' then
        continue when i > 1;
      else
        share := total / n; extra := total % n;
        r := r || jsonb_build_object('amount_minor', share + case when i <= extra then 1 else 0 end);
      end if;
    end if;
    select string_agg(format('%I', k), ', ' order by k) into cols from jsonb_object_keys(r) k;
    execute format('insert into public.%I (%s) select %s from jsonb_populate_record(null::public.%I, $1)', p_table, cols, cols, p_table) using r;
    ids := ids || rid;
  end loop;

  if p_table = 'fund_transactions' and p_split = 'first' then pets := pets[1:1]; end if;
  tok := gen_random_uuid();
  perform set_config('pawdays.group_record_token', tok::text, true);
  perform pawdays_private.group_batch_record(tok, p_batch_id, p_group_id, p_table, digest, pets, ids);
  return jsonb_build_object('batch_id', p_batch_id, 'replayed', false, 'pet_ids', to_jsonb(pets), 'record_ids', to_jsonb(ids));
end$$;
revoke all on function public.pawdays_group_record(uuid, uuid, text, jsonb, text) from public, anon;
grant execute on function public.pawdays_group_record(uuid, uuid, text, jsonb, text) to authenticated;
commit;

-- 回滾（群組只是集合，刪除不影響任何紀錄；一起記錄產生的紀錄會保留在各毛孩下）：
-- begin;
-- drop function if exists public.pawdays_group_record(uuid, uuid, text, jsonb, text);
-- drop function if exists pawdays_private.group_batch_record(uuid, uuid, uuid, text, text, uuid[], uuid[]);
-- drop table if exists public.pet_group_batches;
-- drop table if exists public.pet_group_members;
-- drop table if exists public.pet_groups;
-- drop function if exists public.pawdays_pet_group_limits();
-- drop function if exists public.pawdays_pet_group_touch();
-- commit;
