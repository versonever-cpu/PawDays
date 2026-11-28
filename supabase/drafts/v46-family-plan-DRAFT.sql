-- 草稿，未套用，套用前需站長核准
-- PawDays v46｜家庭方案（站長 2026-11-28 核准規格：docs/SPEC_FAMILY_PLAN_DRAFT.md；價格 B 檔 NT$180／月、NT$1,890／年由付款平台設定，資料庫不存價格）
-- 建立在 v28（家人共享）、v43（毛孩上限含共享）、v45（訂閱權益）之上。收費總開關仍關閉，不接金流。內容：
--   1. subscriptions.tier：'personal'（預設）或 'family'。家庭管理者付費的方案是 plan='subscriber' ＋ tier='family'，
--      所以管理者自動有個人訂閱權益（毛孩 10 隻、5 GB 等），不必另買。
--   2. families／family_members／family_invites／family_pets／family_events：每個帳號同一時間只在一個家庭；最多 5 個帳號（含管理者）；
--      邀請單次使用、7 天過期、可撤銷；沒有任何寫入權限開給 App，全部經 SECURITY DEFINER 函式。
--   3. 家庭內共享的毛孩：把毛孩「放入家庭」後，其他成員得到 pet_members 列（via_family_id 標記來源）。成員的毛孩數不計這些列
--      （pawdays_pet_count 排除 via_family_id）；成員自己的毛孩照成員自己的方案。
--   4. 共用容量池 10 GB：家庭毛孩的照片與文件只計一次（算在家庭池，不算在擁有者個人額度）；池滿只擋新增上傳，既有資料可讀、可匯出。
--   5. 成員退出或被移除：立即刪掉因家庭成員身分取得的 pet_members 列（讀寫匯出與短效連結都靠這些列授權）；另有明確授權的共享不動；
--      退出者自己放入家庭的毛孩一併移出家庭、容量立即離開家庭池。退出與移除不受任何次數限制擋住。
--   6. 冷卻（暫定值）：成員 30 天內最多加入 2 次家庭（＝最多換 1 次）；家庭建立滿 30 天後，管理者 30 天內最多補進 2 位成員（前 30 天可一次補滿）。
--   7. 家庭到期：管理者扣款失敗有 24 小時寬限（沿用 v45）；之後家庭失效：不能邀請、不能加入；成員回到自己的方案；家庭共享的毛孩依降級規則凍結
--      （仍在家庭、被授權者只能看凍結前的資料，可匯出，不能寫）；管理者續訂 → 自動恢復。
--   8. 隱私：成員只看得到被共享的毛孩；管理者看得到成員清單與加入日期，看不到成員私人毛孩；沒有任何函式回傳付款資訊。
--   9. 商店「家人共享」首版不開；家庭權益由 PawDays 帳號管理。
-- 可重複執行。回滾：supabase/drafts/v46-family-plan-rollback-DRAFT.sql
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- ===== 1. 方案層級 =====
alter table public.subscriptions add column if not exists tier text not null default 'personal';
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'subscriptions_tier_check') then
    alter table public.subscriptions add constraint subscriptions_tier_check check (tier in ('personal', 'family'));
  end if;
end $$;

-- ===== 2. 家庭資料表 =====
create table if not exists public.families (
  id uuid primary key default gen_random_uuid(),
  manager_id uuid not null unique references auth.users(id) on delete cascade,
  name text not null default '' check (char_length(name) <= 40),
  created_at timestamptz not null default now()
);
create table if not exists public.family_members (
  member_id uuid primary key references auth.users(id) on delete cascade,      -- 一個帳號同一時間只在一個家庭
  family_id uuid not null references public.families(id) on delete cascade,
  role text not null default 'member' check (role in ('manager', 'member')),
  joined_at timestamptz not null default now()
);
create unique index if not exists family_members_one_manager on public.family_members(family_id) where role = 'manager';
create index if not exists family_members_family_idx on public.family_members(family_id);
create table if not exists public.family_invites (
  id uuid primary key default gen_random_uuid(),
  family_id uuid not null references public.families(id) on delete cascade,
  created_by uuid not null references auth.users(id) on delete cascade,
  code_hash text not null unique check (code_hash ~ '^[0-9a-f]{64}$'),
  expires_at timestamptz not null default now() + interval '7 days',
  used_at timestamptz,
  used_by uuid references auth.users(id) on delete set null,
  revoked_at timestamptz,
  created_at timestamptz not null default now()
);
create index if not exists family_invites_family_idx on public.family_invites(family_id, created_at desc);
create table if not exists public.family_pets (
  pet_id uuid primary key references public.pets(id) on delete cascade,        -- 一隻毛孩只能放進一個家庭
  family_id uuid not null references public.families(id) on delete cascade,
  shared_by uuid not null references auth.users(id) on delete cascade,
  shared_at timestamptz not null default now()
);
create index if not exists family_pets_family_idx on public.family_pets(family_id);
create table if not exists public.family_events (
  id bigint generated always as identity primary key,
  family_id uuid references public.families(id) on delete cascade,
  user_id uuid references auth.users(id) on delete set null,
  kind text not null check (kind in ('create', 'join', 'leave', 'remove', 'invite_create', 'invite_revoke', 'pet_share', 'pet_unshare', 'lapse', 'resume')),
  created_at timestamptz not null default now()
);
create index if not exists family_events_user_kind_idx on public.family_events(user_id, kind, created_at desc);
create index if not exists family_events_family_idx on public.family_events(family_id, created_at desc);
alter table public.pet_members add column if not exists via_family_id uuid references public.families(id) on delete cascade;
create index if not exists pet_members_via_family_idx on public.pet_members(via_family_id) where via_family_id is not null;

alter table public.families enable row level security;
alter table public.family_members enable row level security;
alter table public.family_invites enable row level security;
alter table public.family_pets enable row level security;
alter table public.family_events enable row level security;
revoke all on public.families, public.family_members, public.family_invites, public.family_pets, public.family_events from public, anon, authenticated;
grant select on public.families, public.family_members, public.family_pets, public.family_events to authenticated;
grant select, insert, update, delete on public.families, public.family_members, public.family_invites, public.family_pets, public.family_events to service_role;

-- 讀取：同一個家庭的成員看得到家庭、自己的成員列；管理者看得到全家成員、邀請與事件；成員看得到家庭放入的毛孩
-- （政策裡用 SECURITY DEFINER 小函式判斷，避免 families ↔ family_members 互相引用造成無窮遞迴；函式只回答「我自己」的身分，不洩漏別人）
create or replace function public.pawdays_in_family(f uuid)
returns boolean language sql stable security definer set search_path = ''
as $$ select exists (select 1 from public.family_members m where m.family_id = f and m.member_id = (select auth.uid())) $$;
create or replace function public.pawdays_manages_family(f uuid)
returns boolean language sql stable security definer set search_path = ''
as $$ select exists (select 1 from public.families x where x.id = f and x.manager_id = (select auth.uid())) $$;
revoke all on function public.pawdays_in_family(uuid), public.pawdays_manages_family(uuid) from public, anon;
grant execute on function public.pawdays_in_family(uuid), public.pawdays_manages_family(uuid) to authenticated;
drop policy if exists families_read on public.families;
create policy families_read on public.families for select to authenticated
  using (public.pawdays_in_family(id));
drop policy if exists family_members_read on public.family_members;
create policy family_members_read on public.family_members for select to authenticated
  using (member_id = (select auth.uid()) or public.pawdays_manages_family(family_id));
drop policy if exists family_pets_read on public.family_pets;
create policy family_pets_read on public.family_pets for select to authenticated
  using (shared_by = (select auth.uid()) or public.pawdays_in_family(family_id));
drop policy if exists family_events_read on public.family_events;
create policy family_events_read on public.family_events for select to authenticated
  using (user_id = (select auth.uid()) or public.pawdays_manages_family(family_id));
-- family_invites：不開 select 給 App（邀請碼只存雜湊；管理者用 pawdays_my_family() 看待處理數量）

-- ===== 3. 常數與狀態 =====
create or replace function public.pawdays_family_seat_limit()
returns integer language sql immutable set search_path = '' as $$ select 5 $$;             -- 含管理者（站長 11/28）
create or replace function public.pawdays_family_pool_bytes()
returns bigint language sql immutable set search_path = '' as $$ select 10737418240 $$;    -- 10 GB 全家共用（站長 11/28）
create or replace function public.pawdays_family_invite_interval()
returns interval language sql immutable set search_path = '' as $$ select interval '7 days' $$;

-- 這個帳號目前是不是「付費的家庭管理者」（家庭方案：tier='family'，已付／已取消但未到期／扣款失敗仍在 24 小時寬限內）。
-- 與收費總開關無關：資料庫裡有家庭，一定是有人真的買了家庭方案。
create or replace function public.pawdays_family_paid(u uuid)
returns boolean language sql stable security definer set search_path = ''
as $$
  select exists (select 1 from public.subscriptions s where s.user_id = u and s.tier = 'family' and (
      (s.status in ('active', 'canceled') and s.current_period_end > now())
   or (s.status = 'past_due' and s.current_period_end + public.pawdays_grace_interval() > now())))
$$;
create or replace function public.pawdays_family_active(f uuid)
returns boolean language sql stable security definer set search_path = ''
as $$ select exists (select 1 from public.families fa where fa.id = f and public.pawdays_family_paid(fa.manager_id)) $$;
revoke all on function public.pawdays_family_seat_limit(), public.pawdays_family_pool_bytes(), public.pawdays_family_invite_interval(),
  public.pawdays_family_paid(uuid), public.pawdays_family_active(uuid) from public, anon, authenticated;

-- ===== 4. 毛孩數：家庭共享的毛孩不佔成員名額（取代 v43／v45 的 pawdays_pet_count） =====
create or replace function public.pawdays_pet_count(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select (select count(*) from public.pets where owner_id = u)::int
       + (select count(*) from public.pet_members where member_id = u and via_family_id is null)::int
$$;
revoke all on function public.pawdays_pet_count(uuid) from public, anon, authenticated;

-- ===== 5. 容量：家庭毛孩的附件只算一次，算在家庭池，不算在擁有者個人額度 =====
create or replace function public.pawdays_storage_used_files(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$ select count(*)::int from public.media_assets m
      where m.owner_id = u and not exists (select 1 from public.family_pets fp where fp.pet_id = m.pet_id) $$;
create or replace function public.pawdays_document_used_files(u uuid)
returns integer language plpgsql stable security definer set search_path = ''
as $$
declare d integer := 0;
begin
  if to_regclass('public.pet_documents') is not null then
    execute 'select count(*)::int from public.pet_documents x where x.owner_id = $1
             and not exists (select 1 from public.family_pets fp where fp.pet_id = x.pet_id)' into d using u;
  end if;
  return d;
end $$;
create or replace function public.pawdays_storage_used_bytes(u uuid)
returns bigint language plpgsql stable security definer set search_path = ''
as $$
declare n bigint; d bigint := 0;
begin
  select coalesce(sum(m.size_bytes), 0) into n from public.media_assets m
    where m.owner_id = u and not exists (select 1 from public.family_pets fp where fp.pet_id = m.pet_id);
  if to_regclass('public.pet_documents') is not null then
    execute 'select coalesce(sum(x.size_bytes), 0) from public.pet_documents x where x.owner_id = $1
             and not exists (select 1 from public.family_pets fp where fp.pet_id = x.pet_id)' into d using u;
  end if;
  return n + d;
end $$;
create or replace function public.pawdays_family_pool_used_bytes(f uuid)
returns bigint language plpgsql stable security definer set search_path = ''
as $$
declare n bigint; d bigint := 0;
begin
  select coalesce(sum(m.size_bytes), 0) into n from public.media_assets m
    where m.pet_id in (select pet_id from public.family_pets where family_id = f);
  if to_regclass('public.pet_documents') is not null then
    execute 'select coalesce(sum(x.size_bytes), 0) from public.pet_documents x
             where x.pet_id in (select pet_id from public.family_pets where family_id = $1)' into d using f;
  end if;
  return n + d;
end $$;
revoke all on function public.pawdays_storage_used_files(uuid), public.pawdays_document_used_files(uuid),
  public.pawdays_storage_used_bytes(uuid), public.pawdays_family_pool_used_bytes(uuid) from public, anon, authenticated;

-- 上傳上限：毛孩在「有效家庭」裡 → 看家庭池（10 GB）；否則照擁有者個人額度（與 v45 相同）
create or replace function public.pawdays_storage_quota_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare fam uuid;
        q bigint := public.pawdays_storage_quota_bytes(new.owner_id);
        is_doc boolean := tg_table_name = 'pet_documents';
        f integer := case when is_doc then public.pawdays_document_quota_files(new.owner_id)
                          else public.pawdays_storage_quota_files(new.owner_id) end;
begin
  select fp.family_id into fam from public.family_pets fp where fp.pet_id = new.pet_id;
  if fam is not null then
    perform pg_advisory_xact_lock(hashtextextended('pawdays_family_pool:' || fam::text, 0));
    if public.pawdays_family_pool_used_bytes(fam) + new.size_bytes > public.pawdays_family_pool_bytes() then
      raise exception 'family storage pool full' using errcode = '22023';
    end if;
    return new;
  end if;
  if q is null and f is null then return new; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_storage_quota:' || new.owner_id::text, 0));
  if (q is not null and public.pawdays_storage_used_bytes(new.owner_id) + new.size_bytes > q)
     or (f is not null and (case when is_doc then public.pawdays_document_used_files(new.owner_id)
                                 else public.pawdays_storage_used_files(new.owner_id) end) + 1 > f) then
    raise exception 'storage quota reached' using errcode = '22023';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_storage_quota_guard() from public, anon, authenticated;

-- ===== 6. 凍結：家庭有效時，家庭共享的毛孩不凍結；家庭失效後依降級規則（share_frozen_at）凍結 =====
create or replace function public.pawdays_member_frozen_at(target_pet uuid)
returns timestamptz language sql stable security definer set search_path = ''
as $$
  select case when exists (select 1 from public.family_pets fp where fp.pet_id = p.id and public.pawdays_family_active(fp.family_id)) then null
              when public.pawdays_effective_plan(p.owner_id) = 'subscriber' then null
              else nullif(least(coalesce(p.share_frozen_at, 'infinity'::timestamptz),
                                coalesce(case when t.e <= now() then t.e end, 'infinity'::timestamptz)),
                          'infinity'::timestamptz) end
  from public.pets p
  cross join lateral (select public.pawdays_family_trial_end(p.owner_id) e) t
  where p.id = target_pet and p.owner_id <> (select auth.uid())
    and exists (select 1 from public.pet_members m where m.pet_id = p.id and m.member_id = (select auth.uid()))
$$;
revoke all on function public.pawdays_member_frozen_at(uuid) from public, anon;
grant execute on function public.pawdays_member_frozen_at(uuid) to authenticated;

-- 管理者續訂／失效時的處理：失效 → 家庭毛孩凍結在失效當下；續訂 → 清掉家庭毛孩的凍結標記（由 pawdays_member_frozen_at 判斷即時恢復）
create or replace function pawdays_private.apply_family(f uuid)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare active boolean := public.pawdays_family_active(f); n integer := 0;
begin
  if active then
    update public.pets p set share_frozen_at = null
      where p.id in (select pet_id from public.family_pets where family_id = f) and p.share_frozen_at is not null;
    get diagnostics n = row_count;
    if n > 0 then insert into public.family_events(family_id, kind) values (f, 'resume'); end if;
  else
    update public.pets p set share_frozen_at = now()
      where p.id in (select pet_id from public.family_pets where family_id = f)
        and p.share_frozen_at is null and public.pawdays_effective_plan(p.owner_id) <> 'subscriber';
    get diagnostics n = row_count;
    if n > 0 then insert into public.family_events(family_id, kind) values (f, 'lapse'); end if;
  end if;
  return jsonb_build_object('active', active, 'changed', n);
end $$;
revoke all on function pawdays_private.apply_family(uuid) from public, anon, authenticated;

create or replace function public.pawdays_family_subscription_apply()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare f uuid;
begin
  for f in select id from public.families where manager_id = new.user_id loop
    perform pawdays_private.apply_family(f);
  end loop;
  return new;
end $$;
revoke all on function public.pawdays_family_subscription_apply() from public, anon, authenticated;
drop trigger if exists subscriptions_apply_family on public.subscriptions;
create trigger subscriptions_apply_family after insert or update of tier, status, current_period_end on public.subscriptions
  for each row execute function public.pawdays_family_subscription_apply();

-- 每日補跑：付款後端沒通知到的到期家庭
create or replace function pawdays_private.family_sweep()
returns integer language plpgsql volatile security definer set search_path = ''
as $$
declare r record; n integer := 0;
begin
  for r in select f.id from public.families f join public.subscriptions s on s.user_id = f.manager_id
           where s.tier = 'family' and s.current_period_end < now() + interval '1 day'
             and s.current_period_end > now() - interval '60 days' loop
    perform pawdays_private.apply_family(r.id); n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function pawdays_private.family_sweep() from public, anon, authenticated;

-- ===== 7. 降級／自選保留毛孩時，家庭共享的毛孩不算「已佔名額」（取代 v45 兩個函式裡的一行） =====
create or replace function pawdays_private.apply_entitlements(u uuid)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  plan text := public.pawdays_effective_plan(u);
  slots integer; archived integer := 0; restored integer := 0; frozen integer := 0; resumed integer := 0; pushes integer := 0;
begin
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || u::text, 0));
  if plan = 'subscriber' then
    update public.pets set archived_at = null, archived_reason = null
      where owner_id = u and archived_reason = 'downgrade';
    get diagnostics restored = row_count;
    update public.pets set share_frozen_at = null where owner_id = u and share_frozen_at is not null;
    get diagnostics resumed = row_count;
    update public.subscriptions set free_pick_pending = false where user_id = u and free_pick_pending;
  else
    slots := greatest(0, public.pawdays_pet_quota_for(u)
                         - (select count(*) from public.pet_members where member_id = u and via_family_id is null)::int);
    with keep as (
      select id from public.pets where owner_id = u and archived_at is null order by created_at, id limit slots),
    arch as (
      update public.pets p set archived_at = now(), archived_reason = 'downgrade'
      where p.owner_id = u and p.archived_at is null and p.id not in (select id from keep)
      returning 1)
    select count(*) into archived from arch;
    update public.pets p set share_frozen_at = now()
      where p.owner_id = u and p.share_frozen_at is null
        and coalesce(public.pawdays_family_trial_end(u) <= now(), true)
        and not exists (select 1 from public.family_pets fp where fp.pet_id = p.id and public.pawdays_family_active(fp.family_id))
        and exists (select 1 from public.pet_members m where m.pet_id = p.id);
    get diagnostics frozen = row_count;
    if to_regclass('public.push_reminders') is not null then
      execute 'delete from public.push_reminders where owner_id = $1 and sent_at is null' using u;
      get diagnostics pushes = row_count;
    end if;
    if archived > 0 then
      update public.subscriptions set free_pick_pending = true where user_id = u;
    end if;
  end if;
  return jsonb_build_object('plan', plan, 'archived', archived, 'restored', restored,
                            'frozen', frozen, 'resumed', resumed, 'push_removed', pushes);
end $$;
revoke all on function pawdays_private.apply_entitlements(uuid) from public, anon, authenticated;

create or replace function public.pawdays_set_active_pets(keep_ids uuid[])
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  s public.subscriptions%rowtype;
  slots integer;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if public.pawdays_effective_plan(me) = 'subscriber' then
    return jsonb_build_object('changed', false, 'reason', 'subscriber');
  end if;
  keep_ids := coalesce(array(select distinct x from unnest(keep_ids) x where x is not null), '{}');
  if exists (select 1 from unnest(keep_ids) k where not exists (select 1 from public.pets p where p.id = k and p.owner_id = me)) then
    raise exception 'not your pet' using errcode = '42501';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || me::text, 0));
  slots := greatest(0, public.pawdays_pet_quota_for(me)
                       - (select count(*) from public.pet_members where member_id = me and via_family_id is null)::int);
  if cardinality(keep_ids) > slots then raise exception 'too many active pets' using errcode = '22023'; end if;
  select * into s from public.subscriptions where user_id = me for update;
  if found and not s.free_pick_pending and s.active_pets_changed_at is not null
     and s.active_pets_changed_at > now() - interval '30 days' then
    raise exception 'active pets change cooldown' using errcode = '22023';
  end if;
  update public.pets set archived_at = case when id = any(keep_ids) then null else coalesce(archived_at, now()) end,
                         archived_reason = case when id = any(keep_ids) then null else 'downgrade' end
    where owner_id = me;
  insert into public.subscriptions(user_id, active_pets_changed_at, free_pick_pending)
    values (me, now(), false)
    on conflict (user_id) do update set active_pets_changed_at = now(), free_pick_pending = false;
  return jsonb_build_object('changed', true, 'active', cardinality(keep_ids));
end $$;
revoke all on function public.pawdays_set_active_pets(uuid[]) from public, anon;
grant execute on function public.pawdays_set_active_pets(uuid[]) to authenticated;

-- ===== 8. 家庭操作（App 只能呼叫這些） =====
-- 建立家庭：必須是已付費的家庭方案管理者；每人一個家庭
create or replace function public.pawdays_family_create(family_name text default '')
returns uuid language plpgsql volatile security definer set search_path = ''
as $$
declare me uuid := (select auth.uid()); fid uuid;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if not public.pawdays_family_paid(me) then raise exception 'family plan required' using errcode = '22023'; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_family_user:' || me::text, 0));
  if exists (select 1 from public.family_members where member_id = me) then
    raise exception 'already in a family' using errcode = '22023';
  end if;
  insert into public.families(manager_id, name) values (me, left(coalesce(btrim(family_name), ''), 40)) returning id into fid;
  insert into public.family_members(member_id, family_id, role) values (me, fid, 'manager');
  insert into public.family_events(family_id, user_id, kind) values (fid, me, 'create');
  return fid;
end $$;

-- 邀請：只有管理者、家庭有效；待處理邀請＋現有成員不得超過 5 位；7 天、單次、可撤銷。回傳邀請碼（只這一次看得到，資料庫只存雜湊）
create or replace function public.pawdays_family_invite_create()
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid()); fid uuid;
  raw text := upper(left(replace(gen_random_uuid()::text, '-', ''), 12) || left(replace(gen_random_uuid()::text, '-', ''), 12));
  exp timestamptz := now() + public.pawdays_family_invite_interval();
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  select id into fid from public.families where manager_id = me;
  if fid is null then raise exception 'not a family manager' using errcode = '42501'; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_family:' || fid::text, 0));
  if not public.pawdays_family_active(fid) then raise exception 'family not active' using errcode = '22023'; end if;
  if (select count(*) from public.family_members where family_id = fid)
   + (select count(*) from public.family_invites where family_id = fid and used_at is null and revoked_at is null and expires_at > now())
     >= public.pawdays_family_seat_limit() then
    raise exception 'family seats full' using errcode = '22023';
  end if;
  insert into public.family_invites(family_id, created_by, code_hash, expires_at)
    values (fid, me, encode(pg_catalog.sha256(convert_to(raw, 'UTF8')), 'hex'), exp);
  insert into public.family_events(family_id, user_id, kind) values (fid, me, 'invite_create');
  return jsonb_build_object('code', raw, 'expires_at', exp);
end $$;

create or replace function public.pawdays_family_invite_revoke()
returns integer language plpgsql volatile security definer set search_path = ''
as $$
declare me uuid := (select auth.uid()); fid uuid; n integer;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  select id into fid from public.families where manager_id = me;
  if fid is null then raise exception 'not a family manager' using errcode = '42501'; end if;
  update public.family_invites set revoked_at = now() where family_id = fid and used_at is null and revoked_at is null;
  get diagnostics n = row_count;
  if n > 0 then insert into public.family_events(family_id, user_id, kind) values (fid, me, 'invite_revoke'); end if;
  return n;
end $$;

-- 把家庭裡所有「已放入家庭的毛孩」同步成某位成員的 pet_members 列（成員共同照護權限；另有明確授權的列不動）
create or replace function pawdays_private.family_sync_member(f uuid, m uuid)
returns integer language plpgsql volatile security definer set search_path = ''
as $$
declare n integer;
begin
  insert into public.pet_members(pet_id, owner_id, member_id, display_name, can_diary, can_observe, can_dose, can_health, can_activity, via_family_id)
  select fp.pet_id, p.owner_id, m, '', true, true, true, true, true, f
  from public.family_pets fp join public.pets p on p.id = fp.pet_id
  where fp.family_id = f and p.owner_id <> m
  on conflict (pet_id, member_id) do nothing;
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function pawdays_private.family_sync_member(uuid, uuid) from public, anon, authenticated;

-- 加入家庭
create or replace function public.pawdays_family_join(invite_code text)
returns uuid language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  inv public.family_invites%rowtype;
  fam public.families%rowtype;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if invite_code is null or char_length(invite_code) < 20 or char_length(invite_code) > 128 then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  if not exists (select 1 from auth.users where id = me and email_confirmed_at is not null) then
    raise exception 'email not verified' using errcode = '22023';
  end if;
  select * into inv from public.family_invites
    where code_hash = encode(pg_catalog.sha256(convert_to(invite_code, 'UTF8')), 'hex') for update;
  if not found or inv.used_at is not null or inv.revoked_at is not null or inv.expires_at < now() then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_family:' || inv.family_id::text, 0));
  perform pg_advisory_xact_lock(hashtextextended('pawdays_family_user:' || me::text, 0));
  select * into fam from public.families where id = inv.family_id;
  if not public.pawdays_family_active(fam.id) then raise exception 'family not active' using errcode = '22023'; end if;
  if exists (select 1 from public.family_members where member_id = me) then
    raise exception 'already in a family' using errcode = '22023';
  end if;
  if (select count(*) from public.family_members where family_id = fam.id) >= public.pawdays_family_seat_limit() then
    raise exception 'family seats full' using errcode = '22023';
  end if;
  -- 成員冷卻：30 天內最多加入 2 次家庭（＝最多換 1 次）
  if (select count(*) from public.family_events where user_id = me and kind = 'join' and created_at > now() - interval '30 days') >= 2 then
    raise exception 'family switch cooldown' using errcode = '22023';
  end if;
  -- 管理者補席冷卻：家庭建立滿 30 天後，30 天內最多補進 2 位（前 30 天可一次補滿）
  if fam.created_at < now() - interval '30 days'
     and (select count(*) from public.family_events where family_id = fam.id and kind = 'join' and created_at > now() - interval '30 days') >= 2 then
    raise exception 'family seat refill cooldown' using errcode = '22023';
  end if;
  insert into public.family_members(member_id, family_id, role) values (me, fam.id, 'member');
  update public.family_invites set used_at = now(), used_by = me where id = inv.id;
  insert into public.family_events(family_id, user_id, kind) values (fam.id, me, 'join');
  perform pawdays_private.family_sync_member(fam.id, me);
  return fam.id;
end $$;

-- 撤掉某位成員因家庭成員身分取得的所有授權，並把他放進家庭的毛孩移出家庭（容量立即離開家庭池）
create or replace function pawdays_private.family_revoke_member(f uuid, m uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
begin
  delete from public.pet_members where member_id = m and via_family_id = f;
  delete from public.pet_members pm using public.family_pets fp
    where fp.family_id = f and fp.shared_by = m and pm.pet_id = fp.pet_id and pm.via_family_id = f;
  delete from public.family_pets where family_id = f and shared_by = m;
  delete from public.family_members where member_id = m and family_id = f;
end $$;
revoke all on function pawdays_private.family_revoke_member(uuid, uuid) from public, anon, authenticated;

-- 成員自己退出（管理者不能退出；轉移管理者延後）。不受任何次數限制擋住
create or replace function public.pawdays_family_leave()
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare me uuid := (select auth.uid()); r public.family_members%rowtype;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  select * into r from public.family_members where member_id = me for update;
  if not found then raise exception 'not in a family' using errcode = '22023'; end if;
  if r.role = 'manager' then raise exception 'manager cannot leave' using errcode = '22023'; end if;
  perform pawdays_private.family_revoke_member(r.family_id, me);
  insert into public.family_events(family_id, user_id, kind) values (r.family_id, me, 'leave');
end $$;

-- 管理者移除成員（立即生效，也不受次數限制）
create or replace function public.pawdays_family_remove(target_member uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare me uuid := (select auth.uid()); fid uuid;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  select id into fid from public.families where manager_id = me;
  if fid is null then raise exception 'not a family manager' using errcode = '42501'; end if;
  if target_member = me then raise exception 'cannot remove manager' using errcode = '22023'; end if;
  if not exists (select 1 from public.family_members where member_id = target_member and family_id = fid) then
    raise exception 'not a member' using errcode = '22023';
  end if;
  perform pawdays_private.family_revoke_member(fid, target_member);
  insert into public.family_events(family_id, user_id, kind) values (fid, target_member, 'remove');
end $$;

-- 把自己的毛孩放入／移出家庭（只有毛孩擁有者本人；封存的毛孩不能放入）
create or replace function public.pawdays_family_share_pet(target_pet uuid, share boolean default true)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare me uuid := (select auth.uid()); fid uuid; m record;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  select family_id into fid from public.family_members where member_id = me;
  if fid is null then raise exception 'not in a family' using errcode = '22023'; end if;
  if not exists (select 1 from public.pets p where p.id = target_pet and p.owner_id = me) then
    raise exception 'not your pet' using errcode = '42501';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_family:' || fid::text, 0));
  if share then
    if not public.pawdays_family_active(fid) then raise exception 'family not active' using errcode = '22023'; end if;
    if public.pawdays_pet_archived(target_pet) then raise exception 'pet archived' using errcode = '22023'; end if;
    insert into public.family_pets(pet_id, family_id, shared_by) values (target_pet, fid, me) on conflict (pet_id) do nothing;
    for m in select member_id from public.family_members where family_id = fid and member_id <> me loop
      insert into public.pet_members(pet_id, owner_id, member_id, display_name, can_diary, can_observe, can_dose, can_health, can_activity, via_family_id)
      values (target_pet, me, m.member_id, '', true, true, true, true, true, fid)
      on conflict (pet_id, member_id) do nothing;
    end loop;
    insert into public.family_events(family_id, user_id, kind) values (fid, me, 'pet_share');
  else
    delete from public.pet_members where pet_id = target_pet and via_family_id = fid;
    delete from public.family_pets where pet_id = target_pet and family_id = fid;
    insert into public.family_events(family_id, user_id, kind) values (fid, me, 'pet_unshare');
  end if;
end $$;

-- 我的家庭摘要（App「我的方案／家庭」畫面用）。管理者另外看到成員清單與待處理邀請數；成員只看到人數與容量，沒有付款資訊
create or replace function public.pawdays_my_family()
returns jsonb language plpgsql stable security definer set search_path = ''
as $$
declare me uuid := (select auth.uid()); r public.family_members%rowtype; out jsonb;
begin
  if me is null then return null; end if;
  select * into r from public.family_members where member_id = me;
  if not found then return jsonb_build_object('in_family', false); end if;
  out := jsonb_build_object('in_family', true, 'family_id', r.family_id, 'role', r.role,
    'active', public.pawdays_family_active(r.family_id),
    'seats_used', (select count(*) from public.family_members where family_id = r.family_id),
    'seat_limit', public.pawdays_family_seat_limit(),
    'pool_used_bytes', public.pawdays_family_pool_used_bytes(r.family_id),
    'pool_limit_bytes', public.pawdays_family_pool_bytes());
  if r.role = 'manager' then
    out := out || jsonb_build_object(
      'members', (select coalesce(jsonb_agg(jsonb_build_object('member_id', m.member_id, 'joined_at', m.joined_at) order by m.joined_at), '[]'::jsonb)
                  from public.family_members m where m.family_id = r.family_id and m.role = 'member'),
      'pending_invites', (select count(*) from public.family_invites where family_id = r.family_id and used_at is null and revoked_at is null and expires_at > now()));
  end if;
  return out;
end $$;

revoke all on function public.pawdays_family_create(text), public.pawdays_family_invite_create(), public.pawdays_family_invite_revoke(),
  public.pawdays_family_join(text), public.pawdays_family_leave(), public.pawdays_family_remove(uuid),
  public.pawdays_family_share_pet(uuid, boolean), public.pawdays_my_family(), public.pawdays_family_subscription_apply() from public, anon;
grant execute on function public.pawdays_family_create(text), public.pawdays_family_invite_create(), public.pawdays_family_invite_revoke(),
  public.pawdays_family_join(text), public.pawdays_family_leave(), public.pawdays_family_remove(uuid),
  public.pawdays_family_share_pet(uuid, boolean), public.pawdays_my_family() to authenticated;
revoke all on function public.pawdays_family_subscription_apply() from authenticated;

-- 排程（只在 Supabase 執行；沒有 pg_cron 的測試環境自動略過）
do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-family-sweep';
    perform cron.schedule('pawdays-family-sweep', '47 3 * * *', 'select pawdays_private.family_sweep()');
  end if;
end $$;

commit;
