-- 草稿，未套用，套用前需站長核准
-- PawDays v43｜家人共享補強（建立在已套用的 v28 之上；規格見 docs/SPEC_FAMILY_SHARING_PUSH.md）
-- 內容：
--   1. pet_member_events：成員異動紀錄（加入、權限變更、移除／退出、移交）。主照顧者看得到整隻毛孩的紀錄，
--      家人只看得到跟自己有關的列。只能由觸發器寫入，App 角色不能新增、修改、刪除。
--   2. pawdays_private.prune_pet_invites()：刪除過期或已使用超過 30 天的邀請雜湊（給排程或手動呼叫）。
-- 不改任何既有表、欄位、政策或資料；可重複執行；底部附回滾。
-- 前置：v28（pet_members、pet_invites、pawdays_pet_role）、v39（pawdays_private schema）。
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

commit;

-- 已知限制：移交時接手者原本的家人列會被刪除，會多記一筆 'removed'（actor 為原主照顧者）。
-- 若要精確，套用前可改在 pawdays_transfer_pet 結尾直接寫事件（需一併修改 v28 函式；見規格待決問題）。

-- 回滾：
-- begin;
-- drop trigger if exists pet_members_event_log on public.pet_members;
-- drop function if exists public.pawdays_member_event_log();
-- drop function if exists pawdays_private.prune_pet_invites();
-- drop table if exists public.pet_member_events;
-- commit;
