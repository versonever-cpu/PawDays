-- PawDays v30｜家庭共享增補（對齊 v28，APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_family_v30_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 前置：supabase/patches/v28-family-sharing-approval-required.sql
--       （pet_members、pet_invites、pawdays_pet_role、pawdays_accept_invite、medication_logs.recorded_by）
--       以及 v25 的 medication_logs_dose_slot_uq（同一藥物、同一天、同一預定時段只能一筆）。
-- 本檔不重建家庭／成員／邀請表，也不改 v28 既有政策名稱。
--
-- 模型（沿用 v28 命名，不另起 schema）
--   擁有人 owner     ：pets.owner_id。個人日記、照片、用藥預設只屬於擁有人。
--   照顧者 caregiver ：pet_members.role。可記錄該毛孩的給藥。
--   只能看 viewer    ：pet_members.role。
--   毛孩授權         ：一筆 pet_members／pet_invites 只涵蓋一隻 pet_id。
--                     沒有邀請的毛孩不會因為「有家庭」就公開。
--
-- 本檔新增
--   PD-08-05  medication_logs.actual_at（實際時間）；status 加上 unconfirmed（未確認）。
--             dose_time 仍是預定時段。taken＝已給，skipped＝略過。
--   PD-13-03  pet_invites.revoked_at＋pawdays_revoke_invite。接受函式會拒絕已撤銷的碼。
--   PD-13-04  pawdays_remove_member。刪除成員列後，RLS 立即失去存取。
--   PD-13-05  recorded_label 文字快照（帳號刪除只把 uuid 設成 null）。
--             medication_log_revisions 保留誰在何時新增、修改、刪除。
--   PD-13-06  pawdays_record_dose：先鎖同一時段，再寫入；撞上唯一索引就回傳既有記錄者，不覆蓋。
--
-- 設計說明：docs/LANE_13_FAMILY.md
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

do $$ begin
  if to_regclass('public.pet_members') is null or to_regclass('public.pet_invites') is null then
    raise exception 'v28 family sharing must be applied before v30';
  end if;
  if not exists (
    select 1 from information_schema.columns
     where table_schema = 'public' and table_name = 'medication_logs' and column_name = 'recorded_by'
  ) then
    raise exception 'v28 recorded_by column must exist before v30';
  end if;
end $$;

-- PD-08-05：預定時段仍是 dose_time；實際時間是 actual_at。status 補上未確認。
alter table public.medication_logs
  add column if not exists actual_at timestamptz,
  add column if not exists recorded_label text not null default '';

do $$ begin
  if not exists (
    select 1 from pg_constraint
     where conrelid = 'public.medication_logs'::regclass and conname = 'medication_logs_recorded_label_check'
  ) then
    alter table public.medication_logs
      add constraint medication_logs_recorded_label_check check (char_length(recorded_label) <= 40);
  end if;
end $$;

do $$
declare r record;
begin
  for r in
    select conname from pg_constraint
     where conrelid = 'public.medication_logs'::regclass and contype = 'c'
       and pg_get_constraintdef(oid) ilike '%status%'
       and pg_get_constraintdef(oid) not ilike '%unconfirmed%'
  loop
    execute format('alter table public.medication_logs drop constraint %I', r.conname);
  end loop;
  if not exists (
    select 1 from pg_constraint
     where conrelid = 'public.medication_logs'::regclass and conname = 'medication_logs_status_check'
  ) then
    alter table public.medication_logs
      add constraint medication_logs_status_check check (status in ('taken','skipped','unconfirmed'));
  end if;
end $$;

alter table public.pet_invites add column if not exists revoked_at timestamptz;

-- 顯示用快照。帳號刪除後 uuid 會消失，這段文字留下。
create or replace function public.pawdays_actor_label(target_pet uuid)
returns text language sql stable security definer set search_path = ''
as $$
  select case
    when exists (
      select 1 from public.pets p
       where p.id = target_pet and p.owner_id = (select auth.uid())
    ) then '擁有人'
    else coalesce(
      nullif(left(btrim((
        select m.display_name from public.pet_members m
         where m.pet_id = target_pet and m.member_id = (select auth.uid())
      )), 40), ''),
      '成員')
  end
$$;
revoke all on function public.pawdays_actor_label(uuid) from public, anon;
grant execute on function public.pawdays_actor_label(uuid) to authenticated;

create or replace function public.pawdays_medication_log_stamp()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if tg_op = 'UPDATE' then
    -- Keep the original recorder. Null is allowed so account deletion can clear the uuid.
    if new.recorded_by is not null and new.recorded_by is distinct from old.recorded_by then
      new.recorded_by := old.recorded_by;
    end if;
    new.recorded_label := old.recorded_label;
  else
    new.recorded_label := coalesce(public.pawdays_actor_label(new.pet_id), '');
  end if;
  if new.status = 'taken' and new.actual_at is null and (tg_op = 'INSERT' or old.status is distinct from 'taken') then
    new.actual_at := pg_catalog.now();
  end if;
  return new;
end $$;
revoke all on function public.pawdays_medication_log_stamp() from public, anon, authenticated;

drop trigger if exists pawdays_medication_log_stamp_biu on public.medication_logs;
create trigger pawdays_medication_log_stamp_biu
  before insert or update on public.medication_logs
  for each row execute function public.pawdays_medication_log_stamp();

-- 給藥只能記成目前登入者。這是限制型政策，會和 v28 既有的允許型政策一起生效。
do $$ begin
  if not exists (
    select 1 from pg_policies
     where schemaname = 'public' and tablename = 'medication_logs' and policyname = 'medication_logs_recorder_identity'
  ) then
    create policy medication_logs_recorder_identity on public.medication_logs
      as restrictive for insert to authenticated
      with check (recorded_by = (select auth.uid()));
  end if;
end $$;

create table if not exists public.medication_log_revisions (
  id uuid primary key default gen_random_uuid(),
  log_id uuid not null,
  pet_id uuid not null,
  owner_id uuid not null,
  action text not null check (action in ('insert','update','delete')),
  actor_id uuid references auth.users(id) on delete set null,
  actor_label text not null default '' check (char_length(actor_label) <= 40),
  status text,
  dose_on date,
  dose_time time,
  actual_at timestamptz,
  created_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade
);
create index if not exists medication_log_revisions_pet_idx
  on public.medication_log_revisions(owner_id, pet_id, created_at desc);
create index if not exists medication_log_revisions_log_idx
  on public.medication_log_revisions(log_id, created_at);
alter table public.medication_log_revisions enable row level security;
revoke all on public.medication_log_revisions from public, anon, authenticated;
grant select on public.medication_log_revisions to authenticated;

do $$ begin
  if not exists (
    select 1 from pg_policies
     where schemaname = 'public' and tablename = 'medication_log_revisions' and policyname = 'medication_log_revisions_read'
  ) then
    create policy medication_log_revisions_read on public.medication_log_revisions
      for select to authenticated
      using (
        owner_id = (select auth.uid())
        or public.pawdays_pet_role(pet_id) in ('viewer','caregiver')
      );
  end if;
end $$;

create or replace function public.pawdays_medication_log_revision()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare
  pet uuid := coalesce(new.pet_id, old.pet_id);
  actor uuid := (select auth.uid());
  label text;
begin
  -- Clearing recorded_by on account deletion is not a care edit.
  if tg_op = 'UPDATE'
     and new.recorded_by is null and old.recorded_by is not null
     and new.recorded_label is not distinct from old.recorded_label
     and new.status is not distinct from old.status
     and new.actual_at is not distinct from old.actual_at
     and new.dose_on is not distinct from old.dose_on
     and new.dose_time is not distinct from old.dose_time
     and new.owner_id is not distinct from old.owner_id
     and new.pet_id is not distinct from old.pet_id
  then
    return new;
  end if;
  if actor is not null and not exists (select 1 from auth.users where id = actor) then
    actor := null;
  end if;
  label := coalesce(public.pawdays_actor_label(pet), '');
  insert into public.medication_log_revisions(
    log_id, pet_id, owner_id, action, actor_id, actor_label, status, dose_on, dose_time, actual_at
  ) values (
    coalesce(new.id, old.id),
    pet,
    coalesce(new.owner_id, old.owner_id),
    lower(tg_op),
    actor,
    left(label, 40),
    coalesce(new.status, old.status),
    coalesce(new.dose_on, old.dose_on),
    coalesce(new.dose_time, old.dose_time),
    coalesce(new.actual_at, old.actual_at)
  );
  return coalesce(new, old);
end $$;
revoke all on function public.pawdays_medication_log_revision() from public, anon, authenticated;

drop trigger if exists pawdays_medication_log_revision_aiud on public.medication_logs;
create trigger pawdays_medication_log_revision_aiud
  after insert or update or delete on public.medication_logs
  for each row execute function public.pawdays_medication_log_revision();

-- 取代 v28 的接受函式：多拒絕已撤銷的碼，並把同一隻毛孩的成員上限定在 10。
-- 雜湊、單次使用、7 天內有效、擁有人不能加入自己的毛孩，規則不變。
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
  if not found or inv.used_at is not null or inv.revoked_at is not null or inv.expires_at < pg_catalog.now() then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  if inv.owner_id = me then raise exception 'owner cannot join own pet' using errcode = '22023'; end if;
  if (select count(*) from public.pet_members where pet_id = inv.pet_id and member_id <> me) >= 10 then
    raise exception 'member limit' using errcode = '22023';
  end if;
  insert into public.pet_members(pet_id, owner_id, member_id, role, display_name)
    values (inv.pet_id, inv.owner_id, me, inv.role, left(coalesce(btrim(member_name), ''), 40))
    on conflict (pet_id, member_id) do update set role = excluded.role, display_name = excluded.display_name;
  update public.pet_invites set used_at = pg_catalog.now(), used_by = me where id = inv.id;
  return inv.pet_id;
end $$;
revoke all on function public.pawdays_accept_invite(text, text) from public, anon;
grant execute on function public.pawdays_accept_invite(text, text) to authenticated;

create or replace function public.pawdays_revoke_invite(invite_id uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  update public.pet_invites
     set revoked_at = pg_catalog.now()
   where id = invite_id and owner_id = me and used_at is null and revoked_at is null;
  if not found then raise exception 'invalid invite' using errcode = '22023'; end if;
end $$;
revoke all on function public.pawdays_revoke_invite(uuid) from public, anon;
grant execute on function public.pawdays_revoke_invite(uuid) to authenticated;

create or replace function public.pawdays_remove_member(target_pet uuid, target_member uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  delete from public.pet_members
   where pet_id = target_pet and member_id = target_member
     and (owner_id = me or member_id = me);
  if not found then raise exception 'not allowed' using errcode = '42501'; end if;
end $$;
revoke all on function public.pawdays_remove_member(uuid, uuid) from public, anon;
grant execute on function public.pawdays_remove_member(uuid, uuid) to authenticated;

-- 同一時段已經有人記錄時，回傳對方的快照，不新增第二筆、也不改掉先寫入的人。
create or replace function public.pawdays_record_dose(
  p_medication uuid,
  p_dose_on date,
  p_dose_time time,
  p_actual_at timestamptz,
  p_label text
) returns jsonb
language plpgsql volatile security invoker set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  med record;
  inserted uuid;
  existing record;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if p_dose_on is null then raise exception 'invalid dose' using errcode = '22023'; end if;
  perform pg_catalog.pg_advisory_xact_lock(
    pg_catalog.hashtext(p_medication::text || '|' || p_dose_on::text || '|' || coalesce(p_dose_time::text, ''))
  );
  select id, pet_id, owner_id into med from public.medications where id = p_medication;
  if not found then raise exception 'not allowed' using errcode = '42501'; end if;
  if public.pawdays_pet_role(med.pet_id) not in ('owner','caregiver') then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  select l.id, l.recorded_label, l.recorded_by, l.actual_at, l.status
    into existing
    from public.medication_logs l
   where l.medication_id = p_medication
     and l.dose_on = p_dose_on
     and l.dose_time is not distinct from p_dose_time;
  if found then
    return pg_catalog.jsonb_build_object(
      'ok', false,
      'conflict', true,
      'log_id', existing.id,
      'recorded_label', existing.recorded_label,
      'recorded_by', existing.recorded_by,
      'actual_at', existing.actual_at,
      'status', existing.status
    );
  end if;
  begin
    insert into public.medication_logs(
      pet_id, owner_id, medication_id, dose_on, dose_time, status, recorded_by, recorded_label, actual_at
    ) values (
      med.pet_id, med.owner_id, med.id, p_dose_on, p_dose_time, 'taken', me,
      left(coalesce(btrim(p_label), ''), 40), p_actual_at
    ) returning id into inserted;
  exception when unique_violation then
    select l.id, l.recorded_label, l.recorded_by, l.actual_at, l.status
      into existing
      from public.medication_logs l
     where l.medication_id = p_medication
       and l.dose_on = p_dose_on
       and l.dose_time is not distinct from p_dose_time;
    return pg_catalog.jsonb_build_object(
      'ok', false,
      'conflict', true,
      'log_id', existing.id,
      'recorded_label', existing.recorded_label,
      'recorded_by', existing.recorded_by,
      'actual_at', existing.actual_at,
      'status', existing.status
    );
  end;
  return pg_catalog.jsonb_build_object('ok', true, 'conflict', false, 'log_id', inserted);
end $$;
revoke all on function public.pawdays_record_dose(uuid, date, time, timestamptz, text) from public, anon;
grant execute on function public.pawdays_record_dose(uuid, date, time, timestamptz, text) to authenticated;

commit;
