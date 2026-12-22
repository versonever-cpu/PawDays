-- PawDays v43｜家人共享補強＋毛孩數量上限（2026-11-28 站長核准套用；規格見 docs/SPEC_FAMILY_SHARING_PUSH.md）
-- 建立在已套用的 v28 之上。內容：
--   1. pet_member_events：成員異動紀錄（加入、權限變更、移除／退出、移交）。主照顧者看得到整隻毛孩的紀錄，
--      家人只看得到跟自己有關的列。只能由觸發器寫入，App 角色不能新增、修改、刪除。
--   2. pawdays_private.prune_pet_invites()：刪除過期或已使用超過 30 天的邀請雜湊。
--   3. 站長決定（11/28）：每隻毛孩最多 5 位家人（原 15）；家人加入的共享毛孩也算進家人自己帳號的毛孩數，
--      避免用家人帳號繞過隻數上限。上限目前 2 隻（與 App 測試版一致），集中在 pawdays_pet_quota()。
--      - pawdays_accept_invite：改成 5 位上限，並檢查加入者「自己的毛孩＋已加入的共享毛孩」未達上限。
--      - pets 新增前觸發器：同一帳號「自己的毛孩＋共享毛孩」已達上限就拒絕。
-- 不改既有資料；套用前已唯讀確認沒有任何毛孩超過 5 位家人、沒有帳號超過 2 隻（含共享）。可重複執行。
-- 回滾：supabase/checks/v43-family-sharing-rollback.sql
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.pet_member_events (
  id bigint generated always as identity primary key,
  pet_id uuid not null references public.pets(id) on delete cascade,
  owner_id uuid not null,                       -- 事件發生當下的主照顧者
  member_id uuid not null,                      -- 被影響的家人（帳號刪除後仍保留 id，不設外鍵以免連帶刪掉紀錄）
  actor_id uuid,                                -- 誰做的（auth.uid()；排程或系統為 null）
  kind text not null check (kind in ('joined', 'permissions', 'removed', 'left', 'transferred')),
  detail jsonb not null default '{}'::jsonb check (jsonb_typeof(detail) = 'object' and pg_column_size(detail) <= 2048),
  created_at timestamptz not null default now()
);
create index if not exists pet_member_events_pet_idx on public.pet_member_events(pet_id, created_at desc);
create index if not exists pet_member_events_member_idx on public.pet_member_events(member_id);
alter table public.pet_member_events enable row level security;

drop policy if exists pet_member_events_read on public.pet_member_events;
create policy pet_member_events_read on public.pet_member_events for select to authenticated
  using (member_id = (select auth.uid()) or public.pawdays_pet_role(pet_id) = 'owner');
revoke all on public.pet_member_events from public, anon, authenticated;
grant select on public.pet_member_events to authenticated;

-- 觸發器：只記錄「哪些開關變了」，不存任何健康內容。
create or replace function public.pawdays_member_event_log()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare
  areas text[] := array['can_diary', 'can_observe', 'can_dose', 'can_health', 'can_activity'];
  a text; changed jsonb := '{}'::jsonb; o jsonb; n jsonb;
  uid uuid := (select auth.uid());
begin
  if tg_op = 'INSERT' then
    insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind)
    values (new.pet_id, new.owner_id, new.member_id, uid,
            -- 邀請加入時五個開關全關；移交時原主照顧者以「全部開啟」加入，用這點區分
            case when new.can_diary and new.can_observe and new.can_dose and new.can_health and new.can_activity
                 then 'transferred' else 'joined' end);
    return new;
  elsif tg_op = 'UPDATE' then
    o := to_jsonb(old); n := to_jsonb(new);
    foreach a in array areas loop
      if o -> a is distinct from n -> a then changed := changed || jsonb_build_object(a, n -> a); end if;
    end loop;
    if changed <> '{}'::jsonb then
      insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind, detail)
      values (new.pet_id, new.owner_id, new.member_id, uid, 'permissions', changed);
    end if;
    return new;
  else
    -- 毛孩整個被刪除時（cascade）不記錄，紀錄會跟著毛孩一起刪
    if exists (select 1 from public.pets p where p.id = old.pet_id) then
      insert into public.pet_member_events(pet_id, owner_id, member_id, actor_id, kind)
      values (old.pet_id, old.owner_id, old.member_id, uid,
              case when uid = old.member_id then 'left' else 'removed' end);
    end if;
    return old;
  end if;
end $$;
revoke all on function public.pawdays_member_event_log() from public, anon, authenticated;

drop trigger if exists pet_members_event_log on public.pet_members;
create trigger pet_members_event_log after insert or update or delete on public.pet_members
  for each row execute function public.pawdays_member_event_log();

-- 清除過期／已使用的邀請雜湊（保留 30 天方便查「這個連結用過了嗎」）。只有 service_role 能呼叫。
create or replace function pawdays_private.prune_pet_invites()
returns integer language sql security definer set search_path = ''
as $$
  with d as (
    delete from public.pet_invites
    where (used_at is not null and used_at < now() - interval '30 days')
       or (used_at is null and expires_at < now() - interval '30 days')
    returning 1)
  select count(*)::int from d
$$;
revoke all on function pawdays_private.prune_pet_invites() from public, anon, authenticated;


-- ===== 毛孩數量上限（自己的＋共享的） =====
create or replace function public.pawdays_pet_quota()
returns integer language sql immutable set search_path = ''
as $$ select 2 $$;
revoke all on function public.pawdays_pet_quota() from public, anon;
grant execute on function public.pawdays_pet_quota() to authenticated;

create or replace function public.pawdays_pet_count(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select (select count(*) from public.pets where owner_id = u)::int
       + (select count(*) from public.pet_members where member_id = u)::int
$$;
revoke all on function public.pawdays_pet_count(uuid) from public, anon, authenticated;

create or replace function public.pawdays_pets_quota_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || new.owner_id::text, 0));
  if public.pawdays_pet_count(new.owner_id) >= public.pawdays_pet_quota() then
    raise exception 'pet quota reached' using errcode = '22023';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_pets_quota_guard() from public, anon, authenticated;

drop trigger if exists pets_quota_guard on public.pets;
create trigger pets_quota_guard before insert on public.pets
  for each row execute function public.pawdays_pets_quota_guard();

-- 接受邀請：家人上限 5 位；加入者自己的＋已加入的共享毛孩不能超過上限。其餘與 v28 相同。
create or replace function public.pawdays_accept_invite(invite_code text, member_name text default '')
returns uuid language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  inv public.pet_invites%rowtype;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if invite_code is null or char_length(invite_code) < 22 or char_length(invite_code) > 128 then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  select * into inv from public.pet_invites
    where code_hash = encode(pg_catalog.sha256(convert_to(invite_code, 'UTF8')), 'hex')
    for update;
  if not found or inv.used_at is not null or inv.expires_at < now() then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  if inv.owner_id = me then raise exception 'owner cannot join own pet' using errcode = '22023'; end if;
  if (select count(*) from public.pet_members where pet_id = inv.pet_id) >= 5 then
    raise exception 'member limit reached' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || me::text, 0));
  if not exists (select 1 from public.pet_members where pet_id = inv.pet_id and member_id = me)
     and public.pawdays_pet_count(me) >= public.pawdays_pet_quota() then
    raise exception 'pet quota reached' using errcode = '22023';
  end if;
  insert into public.pet_members(pet_id, owner_id, member_id, display_name)
    values (inv.pet_id, inv.owner_id, me, left(coalesce(btrim(member_name), ''), 40))
    on conflict (pet_id, member_id) do nothing;
  update public.pet_invites set used_at = now(), used_by = me where id = inv.id;
  return inv.pet_id;
end $$;
revoke all on function public.pawdays_accept_invite(text, text) from public, anon;
grant execute on function public.pawdays_accept_invite(text, text) to authenticated;

commit;


-- 已知限制：移交時接手者原本的家人列會被刪除，會多記一筆 'removed'（actor 為原主照顧者）。
-- 若要精確，套用前可改在 pawdays_transfer_pet 結尾直接寫事件（需一併修改 v28 函式；見規格待決問題）。
