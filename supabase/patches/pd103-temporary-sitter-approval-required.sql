-- PD-103 臨時保姆限時授權（1–14 天自動失效）。REVIEW ONLY：尚未套用到正式庫，套用前需站長核准。
-- 建立在 v28（家人共享）與 v43 之上；可重複執行；回滾：supabase/checks/pd103-temporary-sitter-rollback.sql
-- 規則：
--   * 只有主照顧者能建立／撤銷授權。期間 1–14 天，starts_at 含、ends_at 不含；時間一律用資料庫伺服器時間判斷。
--   * 邀請碼只存 SHA-256、48 小時失效、只能用一次。
--   * 保姆「不是」pet_members：既有各表的家人政策對保姆完全無效，直接查任何毛孩資料表都是 0 列。
--     保姆只能走兩個函式：pawdays_sitter_card（照護卡）與 pawdays_sitter_check（勾日常、回報已投藥）。
--   * 未開始、已到期、已撤銷、別隻毛孩、沒有授權：一律同一個錯誤 42501（PostgREST 會回 403），不透露毛孩是否存在。
--   * 稽核 pet_sitter_events 只能新增：角色＋伺服器時間＋裝置。同一劑用藥已有紀錄時先提醒，不會默默再記一次。
--   * 毛孩移交給別人時，舊主照顧者發出的授權全部自動撤銷。
-- 不改任何既有資料表、資料列、政策。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create schema if not exists pawdays_private;
revoke all on schema pawdays_private from public, anon, authenticated;

-- 唯一的時間來源。取用鎖之後才呼叫，所以等鎖等到過期的寫入也會被拒絕。
create or replace function pawdays_private.sitter_now()
returns timestamptz language sql volatile set search_path = ''
as $$ select pg_catalog.clock_timestamp() $$;
revoke all on function pawdays_private.sitter_now() from public, anon, authenticated;

create table if not exists public.pet_sitter_grants (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null,
  sitter_id uuid references auth.users(id) on delete set null,
  display_name text not null default '' check (char_length(display_name) <= 40),
  code_hash text not null unique check (code_hash ~ '^[0-9a-f]{64}$'),
  code_expires_at timestamptz not null,
  starts_at timestamptz not null,
  ends_at timestamptz not null,
  accepted_at timestamptz,
  revoked_at timestamptz,
  created_at timestamptz not null,
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on update cascade on delete cascade,
  constraint pet_sitter_grants_window check (
    isfinite(starts_at) and isfinite(ends_at)
    and ends_at >= starts_at + interval '24 hours' and ends_at <= starts_at + interval '336 hours'),
  constraint pet_sitter_grants_code_ttl check (code_expires_at <= created_at + interval '48 hours'),
  constraint pet_sitter_grants_not_owner check (sitter_id is null or sitter_id <> owner_id)
);
create index if not exists pet_sitter_grants_sitter_idx on public.pet_sitter_grants(sitter_id, pet_id) where revoked_at is null;
create index if not exists pet_sitter_grants_owner_pet_idx on public.pet_sitter_grants(owner_id, pet_id);

create table if not exists public.pet_sitter_events (
  id bigint generated always as identity primary key,
  pet_id uuid not null references public.pets(id) on delete cascade,
  grant_id uuid not null references public.pet_sitter_grants(id) on delete cascade,
  op_id uuid not null,
  actor_id uuid,                 -- 當下的帳號；帳號刪除後仍保留 id，不設外鍵
  actor_role text not null check (actor_role in ('owner', 'temporary_sitter', 'system')),
  kind text not null check (kind in ('grant_created', 'grant_accepted', 'grant_revoked', 'feed', 'water', 'walk', 'toilet', 'medication_given')),
  medication_id uuid,
  medication_name text check (char_length(medication_name) <= 200),
  dose_on date,
  dose_time time,
  repeat_confirmed boolean not null default false,
  device text not null check (char_length(device) between 1 and 80),
  created_at timestamptz not null,
  unique (grant_id, op_id),
  constraint pet_sitter_events_med check ((kind = 'medication_given') = (medication_id is not null and dose_on is not null))
);
create index if not exists pet_sitter_events_pet_idx on public.pet_sitter_events(pet_id, created_at desc);

-- 稽核只能新增；只有毛孩整隻被刪除（連帶刪除）時才會消失。
create or replace function public.pawdays_sitter_event_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if tg_op = 'DELETE' and not exists (select 1 from public.pets p where p.id = old.pet_id) then return old; end if;
  raise exception 'sitter events are append-only' using errcode = '23514';
end $$;
revoke all on function public.pawdays_sitter_event_guard() from public, anon, authenticated;
drop trigger if exists pet_sitter_events_guard on public.pet_sitter_events;
create trigger pet_sitter_events_guard before update or delete on public.pet_sitter_events
  for each row execute function public.pawdays_sitter_event_guard();

-- 移交毛孩（owner_id 改變）時自動撤銷舊授權。
create or replace function public.pawdays_sitter_handover_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if new.owner_id is distinct from old.owner_id then
    if new.sitter_id = new.owner_id then new.sitter_id := null; end if;
    if new.revoked_at is null then
      new.revoked_at := pawdays_private.sitter_now();
      insert into public.pet_sitter_events(pet_id, grant_id, op_id, actor_id, actor_role, kind, device, created_at)
        values (new.pet_id, new.id, gen_random_uuid(), (select auth.uid()), 'system', 'grant_revoked', 'server', new.revoked_at);
    end if;
  end if;
  return new;
end $$;
revoke all on function public.pawdays_sitter_handover_guard() from public, anon, authenticated;
drop trigger if exists pet_sitter_grants_handover on public.pet_sitter_grants;
create trigger pet_sitter_grants_handover before update on public.pet_sitter_grants
  for each row execute function public.pawdays_sitter_handover_guard();

alter table public.pet_sitter_grants enable row level security;
alter table public.pet_sitter_events enable row level security;
revoke all on public.pet_sitter_grants, public.pet_sitter_events from public, anon, authenticated;
-- 邀請碼雜湊不開放讀取；兩張表都沒有任何直接寫入權限。
grant select (id, pet_id, owner_id, sitter_id, display_name, code_expires_at, starts_at, ends_at, accepted_at, revoked_at, created_at)
  on public.pet_sitter_grants to authenticated;
grant select on public.pet_sitter_events to authenticated;
drop policy if exists pet_sitter_grants_owner_read on public.pet_sitter_grants;
create policy pet_sitter_grants_owner_read on public.pet_sitter_grants for select to authenticated
  using (owner_id = (select auth.uid()));
drop policy if exists pet_sitter_events_owner_read on public.pet_sitter_events;
create policy pet_sitter_events_owner_read on public.pet_sitter_events for select to authenticated
  using (public.pawdays_pet_role(pet_id) = 'owner');

-- 主照顧者建立授權。starts 為 null 代表現在開始；days 只能是 1–14。
create or replace function public.pawdays_sitter_invite(target_pet uuid, invite_hash text, days integer, starts timestamptz default null, device text default 'web')
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  t timestamptz; s timestamptz; g public.pet_sitter_grants%rowtype;
begin
  perform 1 from public.pets p where p.id = target_pet and p.owner_id = me for update;
  if me is null or not found then raise exception 'not allowed' using errcode = '42501'; end if;
  t := pawdays_private.sitter_now(); s := coalesce(starts, t);
  if days is null or days < 1 or days > 14 then raise exception 'days must be 1 to 14' using errcode = '22023'; end if;
  if not isfinite(s) or s < t - interval '10 minutes' or s > t + interval '60 days' then
    raise exception 'start time out of range' using errcode = '22023';
  end if;
  if (select count(*) from public.pet_sitter_grants x where x.pet_id = target_pet and x.revoked_at is null and x.ends_at > t
        and (x.accepted_at is not null or x.code_expires_at > t)) >= 5 then
    raise exception 'sitter limit reached' using errcode = '22023';
  end if;
  insert into public.pet_sitter_grants(pet_id, owner_id, code_hash, code_expires_at, starts_at, ends_at, created_at)
    values (target_pet, me, invite_hash, t + interval '48 hours', s, s + make_interval(hours => days * 24), t)
    returning * into g;
  insert into public.pet_sitter_events(pet_id, grant_id, op_id, actor_id, actor_role, kind, device, created_at)
    values (target_pet, g.id, gen_random_uuid(), me, 'owner', 'grant_created', left(coalesce(nullif(btrim(device), ''), 'unknown'), 80), t);
  return jsonb_build_object('id', g.id, 'starts_at', g.starts_at, 'ends_at', g.ends_at, 'code_expires_at', g.code_expires_at);
end $$;

create or replace function public.pawdays_sitter_accept(invite_code text, sitter_name text default '', device text default 'web')
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  t timestamptz; g public.pet_sitter_grants%rowtype;
begin
  if me is null then raise exception 'not allowed' using errcode = '42501'; end if;
  if invite_code is null or char_length(invite_code) < 22 or char_length(invite_code) > 128 then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  select * into g from public.pet_sitter_grants
    where code_hash = encode(pg_catalog.sha256(convert_to(invite_code, 'UTF8')), 'hex') for update;
  t := pawdays_private.sitter_now();
  if g.id is null or g.accepted_at is not null or g.revoked_at is not null or g.code_expires_at <= t or g.ends_at <= t then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  if g.owner_id = me then raise exception 'own pet' using errcode = '22023'; end if;
  if exists (select 1 from public.pet_members m where m.pet_id = g.pet_id and m.member_id = me) then
    raise exception 'already family' using errcode = '22023';
  end if;
  update public.pet_sitter_grants set sitter_id = me, accepted_at = t,
         display_name = left(coalesce(btrim(sitter_name), ''), 40) where id = g.id;
  insert into public.pet_sitter_events(pet_id, grant_id, op_id, actor_id, actor_role, kind, device, created_at)
    values (g.pet_id, g.id, gen_random_uuid(), me, 'temporary_sitter', 'grant_accepted', left(coalesce(nullif(btrim(device), ''), 'unknown'), 80), t);
  return jsonb_build_object('grant_id', g.id, 'pet_id', g.pet_id, 'starts_at', g.starts_at, 'ends_at', g.ends_at);
end $$;

create or replace function public.pawdays_sitter_revoke(target_grant uuid, device text default 'web')
returns timestamptz language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  t timestamptz; g public.pet_sitter_grants%rowtype;
begin
  select * into g from public.pet_sitter_grants where id = target_grant and owner_id = me for update;
  if me is null or g.id is null then raise exception 'not allowed' using errcode = '42501'; end if;
  if g.revoked_at is not null then return g.revoked_at; end if;
  t := pawdays_private.sitter_now();
  update public.pet_sitter_grants set revoked_at = t where id = g.id;
  insert into public.pet_sitter_events(pet_id, grant_id, op_id, actor_id, actor_role, kind, device, created_at)
    values (g.pet_id, g.id, gen_random_uuid(), me, 'owner', 'grant_revoked', left(coalesce(nullif(btrim(device), ''), 'unknown'), 80), t);
  return t;
end $$;

-- 我目前（或即將）臨時照顧誰。還沒開始的只回時間，不回毛孩名字；到期、撤銷的不會出現。
create or replace function public.pawdays_sitter_mine()
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare me uuid := (select auth.uid()); t timestamptz := pawdays_private.sitter_now(); out jsonb;
begin
  if me is null then raise exception 'not allowed' using errcode = '42501'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('grant_id', g.id, 'pet_id', g.pet_id, 'starts_at', g.starts_at, 'ends_at', g.ends_at,
           'state', case when g.starts_at > t then 'upcoming' else 'active' end,
           'pet_name', case when g.starts_at <= t then p.name end) order by g.starts_at, g.id), '[]'::jsonb) into out
    from public.pet_sitter_grants g join public.pets p on p.id = g.pet_id
   where g.sitter_id = me and g.revoked_at is null and g.ends_at > t;
  return jsonb_build_object('server_now', t, 'grants', out);
end $$;

-- 照護卡：固定欄位清單。晶片、日記、體重／就診、收據、基金、照片、成員都不在內。
create or replace function public.pawdays_sitter_card(target_pet uuid)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  t timestamptz := pawdays_private.sitter_now();
  g public.pet_sitter_grants%rowtype; p public.pets%rowtype; em jsonb;
begin
  select * into g from public.pet_sitter_grants x where x.pet_id = target_pet and x.sitter_id = me and x.revoked_at is null
     and x.accepted_at is not null and x.starts_at <= t and x.ends_at > t order by x.ends_at desc, x.id limit 1;
  if me is null or g.id is null then raise exception 'not allowed' using errcode = '42501'; end if;
  select * into p from public.pets where id = target_pet;
  em := case when jsonb_typeof(p.profile_details->'emergency') = 'object' then p.profile_details->'emergency' else '{}'::jsonb end;
  return jsonb_build_object(
    'server_now', t, 'grant_id', g.id, 'ends_at', g.ends_at,
    'pet', jsonb_build_object('id', p.id, 'name', p.name, 'species', p.species, 'breed', p.breed, 'birthday', p.birthday,
             'allergies', p.allergies, 'care_notes', p.care_notes),
    'emergency', jsonb_build_object('clinic', em->>'clinic', 'clinic_phone', em->>'clinic_phone',
             'contact_name', em->>'contact_name', 'contact_phone', em->>'contact_phone'),
    'medications', (select coalesce(jsonb_agg(jsonb_build_object('id', m.id, 'name', m.name, 'dose', m.dose, 'instructions', m.instructions,
             'dose_times', m.dose_times, 'reminder_time', m.reminder_time, 'dose_pattern', m.dose_pattern, 'start_on', m.start_on, 'end_on', m.end_on, 'repeat_kind', m.repeat_kind,
             'repeat_interval', m.repeat_interval, 'weekdays', m.weekdays) order by m.created_at, m.id), '[]'::jsonb)
             from public.medications m where m.pet_id = target_pet and m.active),
    'dose_logs', (select coalesce(jsonb_agg(jsonb_build_object('medication_id', l.medication_id, 'dose_on', l.dose_on, 'dose_time', l.dose_time,
             'status', l.status) order by l.dose_on, l.dose_time, l.id), '[]'::jsonb)
             from public.medication_logs l where l.pet_id = target_pet and l.dose_on >= (t at time zone 'UTC')::date - 1),
    'events', (select coalesce(jsonb_agg(jsonb_build_object('id', e.id, 'kind', e.kind, 'at', e.created_at, 'mine', e.actor_id = me,
             'medication_id', e.medication_id, 'dose_on', e.dose_on, 'dose_time', e.dose_time) order by e.id desc), '[]'::jsonb)
             from public.pet_sitter_events e where e.pet_id = target_pet and e.actor_role = 'temporary_sitter'
              and e.kind in ('feed', 'water', 'walk', 'toilet', 'medication_given') and e.created_at >= greatest(g.starts_at, t - interval '36 hours')));
end $$;

-- 勾選日常／回報已投藥。先鎖授權列再取時間：撤銷先完成→拒絕；勾選先完成→留下一筆，之後才撤銷。
create or replace function public.pawdays_sitter_check(target_pet uuid, op uuid, task text, device text,
  medication uuid default null, dose_day date default null, dose_slot time default null, confirm_repeat boolean default false)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  t timestamptz; r record; g public.pet_sitter_grants%rowtype; e public.pet_sitter_events%rowtype;
  m public.medications%rowtype; fresh_log uuid; dup boolean := false;
begin
  if me is null then raise exception 'not allowed' using errcode = '42501'; end if;
  for r in select x.* from public.pet_sitter_grants x where x.pet_id = target_pet and x.sitter_id = me
            and x.accepted_at is not null and x.revoked_at is null order by x.id for update loop
    t := pawdays_private.sitter_now();
    if r.starts_at <= t and r.ends_at > t then g := r; exit; end if;
  end loop;
  if g.id is null then raise exception 'not allowed' using errcode = '42501'; end if;
  -- v45 起，方案降級後的毛孩是唯讀（archived_at）；保姆也不能寫。未套用 v45 時這個欄位不存在，等同 null。
  if (select to_jsonb(p)->>'archived_at' from public.pets p where p.id = target_pet) is not null then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  if op is null then raise exception 'operation id required' using errcode = '22023'; end if;
  if task is null or task not in ('feed', 'water', 'walk', 'toilet', 'medication_given') then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  if device is null or char_length(btrim(device)) not between 1 and 80 then raise exception 'device required' using errcode = '22023'; end if;

  select * into e from public.pet_sitter_events x where x.grant_id = g.id and x.op_id = op;
  if e.id is not null then   -- 同一次操作重送：回原本那筆，不新增
    if e.kind <> task or e.medication_id is distinct from medication or e.dose_on is distinct from dose_day or e.dose_time is distinct from dose_slot then
      raise exception 'operation id already used' using errcode = '22023';
    end if;
    return jsonb_build_object('status', 'saved', 'replayed', true, 'id', e.id, 'at', e.created_at);
  end if;

  if task = 'medication_given' then
    select * into m from public.medications x where x.id = medication and x.pet_id = target_pet and x.active;
    if m.id is null then raise exception 'not allowed' using errcode = '42501'; end if;
    if dose_day is null or not isfinite(dose_day) or abs(dose_day - (t at time zone 'UTC')::date) > 1
       or (m.start_on is not null and dose_day < m.start_on) or (m.end_on is not null and dose_day > m.end_on)
       or (m.dose_pattern is null and m.start_on is not null and (
            (m.repeat_kind = 'once' and dose_day <> m.start_on)
            or (m.repeat_kind = 'every_n_days' and (dose_day - m.start_on) % m.repeat_interval <> 0)))
       or (m.dose_pattern is null and m.repeat_kind = 'weekly' and not extract(isodow from dose_day)::smallint = any (m.weekdays))
       or not (case
            when m.dose_pattern is not null then dose_slot is not null and exists (
              select 1 from jsonb_array_elements(m.dose_pattern->'slots') s
               where (s->>'time')::time = dose_slot
                 and (s->>'day')::int = (((dose_day - m.start_on) % (m.dose_pattern->>'days')::int) + (m.dose_pattern->>'days')::int) % (m.dose_pattern->>'days')::int)
            when m.dose_times is not null then coalesce(dose_slot = any (m.dose_times), false)
            else dose_slot is not distinct from m.reminder_time end) then
      raise exception 'dose not on schedule' using errcode = '22023';
    end if;
    dup := exists (select 1 from public.medication_logs l where l.medication_id = m.id and l.dose_on = dose_day and l.dose_time is null);
    if not dup then
      insert into public.medication_logs(pet_id, owner_id, medication_id, dose_on, dose_time, status, recorded_by)
        values (target_pet, g.owner_id, m.id, dose_day, dose_slot, 'taken', me) on conflict do nothing returning id into fresh_log;
      dup := fresh_log is null;
    end if;
    if dup and not coalesce(confirm_repeat, false) then
      return jsonb_build_object('status', 'already_recorded');   -- 沒有寫入任何東西
    end if;
  elsif medication is not null or dose_day is not null or dose_slot is not null then
    raise exception 'unexpected dose fields' using errcode = '22023';
  end if;

  insert into public.pet_sitter_events(pet_id, grant_id, op_id, actor_id, actor_role, kind, medication_id, medication_name, dose_on, dose_time, repeat_confirmed, device, created_at)
    values (target_pet, g.id, op, me, 'temporary_sitter', task, m.id, m.name, dose_day, dose_slot, dup, btrim(device), t) returning * into e;
  return jsonb_build_object('status', 'saved', 'replayed', false, 'id', e.id, 'at', e.created_at, 'repeat', dup);
end $$;

revoke all on function public.pawdays_sitter_invite(uuid, text, integer, timestamptz, text) from public, anon;
revoke all on function public.pawdays_sitter_accept(text, text, text) from public, anon;
revoke all on function public.pawdays_sitter_revoke(uuid, text) from public, anon;
revoke all on function public.pawdays_sitter_mine() from public, anon;
revoke all on function public.pawdays_sitter_card(uuid) from public, anon;
revoke all on function public.pawdays_sitter_check(uuid, uuid, text, text, uuid, date, time, boolean) from public, anon;
grant execute on function public.pawdays_sitter_invite(uuid, text, integer, timestamptz, text) to authenticated;
grant execute on function public.pawdays_sitter_accept(text, text, text) to authenticated;
grant execute on function public.pawdays_sitter_revoke(uuid, text) to authenticated;
grant execute on function public.pawdays_sitter_mine() to authenticated;
grant execute on function public.pawdays_sitter_card(uuid) to authenticated;
grant execute on function public.pawdays_sitter_check(uuid, uuid, text, text, uuid, date, time, boolean) to authenticated;

notify pgrst, 'reload schema';
commit;
