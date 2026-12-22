-- PD-13 Family sharing v2 (2026-11-05). Owner approved applying family sharing on 2026-11-05.
-- Model: the pet owner is the "主照顧者". Family members join by a single-use invite and can always READ the
-- shared pet. Each write area is OFF until the owner switches it on for that member:
--   can_diary    diary entries and their photos (media_assets)
--   can_observe  daily observations (health_observations)
--   can_dose     dose ticks (medication_logs)
--   can_health   weight / vet / vaccine records (health_records)
--   can_activity walks and play (walk_sessions)
-- A member edits or deletes only rows they recorded themselves (recorded_by). Medicines, fund, routines, pet
-- profile and sharing settings stay owner-only. Rows always belong to the pet owner (owner_id), so owner backups,
-- archive and deletion keep working.
-- The owner can remove any member; a member can leave. The owner can hand the pet over to an existing member
-- (pawdays_transfer_pet): every row moves to the new owner in one transaction and the previous owner stays on as
-- a member with every write area switched on (they can leave afterwards).
-- Invite codes are random (>=128-bit), stored only as SHA-256 hashes, single use, at most 7 days.
-- Changes to existing objects (all reversible, see the rollback block):
--   * composite foreign keys that carry owner_id get ON UPDATE CASCADE (needed for the hand-over);
--   * media_path_owner_check: the path's 2nd folder must be the pet; the 1st is the uploader, not always the owner;
--   * observations_recorder_owner (recorded_by = owner_id) is dropped: a member records under their own id;
--   * the two identity triggers allow owner_id to change only to the pet's current owner (the hand-over cascade).
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.pet_members (
  pet_id uuid not null,
  owner_id uuid not null,
  member_id uuid not null references auth.users(id) on delete cascade,
  display_name text not null default '' check (char_length(display_name) <= 40),
  can_diary boolean not null default false,
  can_observe boolean not null default false,
  can_dose boolean not null default false,
  can_health boolean not null default false,
  can_activity boolean not null default false,
  created_at timestamptz not null default now(),
  primary key (pet_id, member_id),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on update cascade on delete cascade,
  constraint pet_members_not_owner check (member_id <> owner_id)
);
create index if not exists pet_members_member_idx on public.pet_members(member_id);
create index if not exists pet_members_owner_pet_idx on public.pet_members(owner_id, pet_id);

create table if not exists public.pet_invites (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  code_hash text not null unique check (code_hash ~ '^[0-9a-f]{64}$'),
  expires_at timestamptz not null,
  used_at timestamptz,
  used_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on update cascade on delete cascade,
  constraint pet_invites_ttl check (expires_at <= created_at + interval '7 days')
);
create index if not exists pet_invites_owner_pet_idx on public.pet_invites(owner_id, pet_id);

-- Who recorded each row (null for rows written before sharing existed).
alter table public.diary_entries add column if not exists recorded_by uuid default auth.uid() references auth.users(id) on delete set null;
alter table public.health_records add column if not exists recorded_by uuid default auth.uid() references auth.users(id) on delete set null;
alter table public.medication_logs add column if not exists recorded_by uuid default auth.uid() references auth.users(id) on delete set null;
alter table public.walk_sessions add column if not exists recorded_by uuid default auth.uid() references auth.users(id) on delete set null;
alter table public.media_assets add column if not exists recorded_by uuid default auth.uid() references auth.users(id) on delete set null;

-- 'owner', 'member' or null for the CURRENT user. SECURITY DEFINER only so policies can consult memberships without
-- recursion; it reads only the caller's own relation and returns one word.
create or replace function public.pawdays_pet_role(target_pet uuid)
returns text language sql stable security definer set search_path = ''
as $$
  select case
    when exists (select 1 from public.pets p where p.id = target_pet and p.owner_id = (select auth.uid())) then 'owner'
    when exists (select 1 from public.pet_members m where m.pet_id = target_pet and m.member_id = (select auth.uid())) then 'member'
  end
$$;
-- May the CURRENT user write this area for this pet? The owner always may.
create or replace function public.pawdays_pet_can(target_pet uuid, area text)
returns boolean language sql stable security definer set search_path = ''
as $$
  select exists (select 1 from public.pets p where p.id = target_pet and p.owner_id = (select auth.uid()))
      or exists (select 1 from public.pet_members m where m.pet_id = target_pet and m.member_id = (select auth.uid())
                  and case area when 'diary' then m.can_diary when 'observe' then m.can_observe when 'dose' then m.can_dose
                                when 'health' then m.can_health when 'activity' then m.can_activity else false end)
$$;
-- Owner of a pet the CURRENT user can see (null otherwise); used so member rows always carry the pet owner's id.
create or replace function public.pawdays_pet_owner(target_pet uuid)
returns uuid language sql stable security definer set search_path = ''
as $$
  select p.owner_id from public.pets p where p.id = target_pet
    and (p.owner_id = (select auth.uid()) or exists (select 1 from public.pet_members m where m.pet_id = p.id and m.member_id = (select auth.uid())))
$$;
revoke all on function public.pawdays_pet_role(uuid) from public, anon;
revoke all on function public.pawdays_pet_can(uuid, text) from public, anon;
revoke all on function public.pawdays_pet_owner(uuid) from public, anon;
grant execute on function public.pawdays_pet_role(uuid) to authenticated;
grant execute on function public.pawdays_pet_can(uuid, text) to authenticated;
grant execute on function public.pawdays_pet_owner(uuid) to authenticated;

-- Accept an invite by its raw code. Joins read-only; the owner switches write areas on afterwards.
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
  if (select count(*) from public.pet_members where pet_id = inv.pet_id) >= 15 then
    raise exception 'member limit reached' using errcode = '22023';
  end if;
  insert into public.pet_members(pet_id, owner_id, member_id, display_name)
    values (inv.pet_id, inv.owner_id, me, left(coalesce(btrim(member_name), ''), 40))
    on conflict (pet_id, member_id) do nothing;
  update public.pet_invites set used_at = now(), used_by = me where id = inv.id;
  return inv.pet_id;
end $$;
revoke all on function public.pawdays_accept_invite(text, text) from public, anon;
grant execute on function public.pawdays_accept_invite(text, text) to authenticated;

-- Hand the pet (and every record of it) to an existing member. Only the current owner may call it.
create or replace function public.pawdays_transfer_pet(target_pet uuid, new_owner uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  pet public.pets%rowtype;
  avatar uuid;
  arch jsonb;
  has_docs boolean := false;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  select * into pet from public.pets where id = target_pet and owner_id = me for update;
  if not found then raise exception 'not the owner' using errcode = '42501'; end if;
  if new_owner is null or new_owner = me
     or not exists (select 1 from public.pet_members where pet_id = target_pet and member_id = new_owner) then
    raise exception 'new owner must be a current member' using errcode = '22023';
  end if;
  avatar := pet.avatar_media_id;
  update public.pets set avatar_media_id = null where id = target_pet;
  -- archive rows keep a snapshot that names the owner; move them by delete + re-insert
  if to_regclass('public.pet_documents') is not null then
    execute 'select exists (select 1 from public.pet_documents where pet_id = $1)' into has_docs using target_pet;
    if has_docs then raise exception 'move or delete the pet documents first' using errcode = '22023'; end if;
  end if;
  if to_regclass('public.record_archive') is not null then
    execute 'select jsonb_agg(to_jsonb(a)) from public.record_archive a where a.pet_id = $1' into arch using target_pet;
    execute 'delete from public.record_archive where pet_id = $1' using target_pet;
  end if;
  -- pet groups belong to one account: the pet leaves the old owner's groups
  if to_regclass('public.pet_group_members') is not null then
    execute 'delete from public.pet_group_members where pet_id = $1' using target_pet;
  end if;
  delete from public.pet_invites where pet_id = target_pet;
  delete from public.pet_members where pet_id = target_pet and member_id = new_owner;
  update public.pets set owner_id = new_owner where id = target_pet;   -- cascades to every pet table
  insert into public.pet_members(pet_id, owner_id, member_id, can_diary, can_observe, can_dose, can_health, can_activity)
    values (target_pet, new_owner, me, true, true, true, true, true);
  if arch is not null then
    execute $q$insert into public.record_archive(source_table, id, pet_id, owner_id, record_on, row_data, archived_at, run_id, purge_after, restored_at)
      select r.source_table, r.id, r.pet_id, $2, r.record_on, jsonb_set(r.row_data, '{owner_id}', to_jsonb($2::text)),
             r.archived_at, r.run_id, r.purge_after, r.restored_at
        from jsonb_populate_recordset(null::public.record_archive, $1) r$q$ using arch, new_owner;
  end if;
  update public.pets set avatar_media_id = avatar where id = target_pet;
end $$;
revoke all on function public.pawdays_transfer_pet(uuid, uuid) from public, anon;
grant execute on function public.pawdays_transfer_pet(uuid, uuid) to authenticated;

alter table public.pet_members enable row level security;
alter table public.pet_invites enable row level security;
revoke all on public.pet_members, public.pet_invites from public, anon;
grant select, update, delete on public.pet_members to authenticated;
grant select, insert, delete on public.pet_invites to authenticated;

-- Composite foreign keys that carry owner_id follow the pet owner on a hand-over.
do $$
declare c record;
begin
  for c in select conrelid::regclass rel, conname, pg_get_constraintdef(oid) def from pg_constraint
            where contype = 'f' and connamespace = 'public'::regnamespace and confupdtype = 'a' and confdeltype = 'c'
              and confrelid in ('public.pets'::regclass, 'public.medications'::regclass, 'public.diary_entries'::regclass)
              and pg_get_constraintdef(oid) like '%owner_id)%'
  loop
    execute format('alter table %s drop constraint %I', c.rel, c.conname);
    execute format('alter table %s add constraint %I %s', c.rel, c.conname, replace(c.def, ' ON DELETE CASCADE', ' ON UPDATE CASCADE ON DELETE CASCADE'));
  end loop;
end $$;

alter table public.media_assets drop constraint if exists media_path_owner_check;
alter table public.media_assets add constraint media_path_owner_check check (object_path ~ ('^[0-9a-f-]{36}/' || pet_id::text || '/[^/]+$'));
alter table public.health_observations drop constraint if exists observations_recorder_owner;

create or replace function public.pawdays_observation_revision()
returns trigger language plpgsql security invoker set search_path=''
as $$
begin
  if new.id is distinct from old.id or new.pet_id is distinct from old.pet_id
     or (new.owner_id is distinct from old.owner_id
         and new.owner_id is distinct from (select p.owner_id from public.pets p where p.id = new.pet_id))
     or new.recorded_by is distinct from old.recorded_by
     or new.created_at is distinct from old.created_at then
    raise exception 'observation identity is immutable' using errcode='23514';
  end if;
  new.revision := old.revision + 1;
  new.updated_at := clock_timestamp();
  return new;
end $$;
create or replace function public.pawdays_care_routine_touch()
returns trigger language plpgsql security invoker set search_path = ''
as $$
begin
  if new.id is distinct from old.id or new.pet_id is distinct from old.pet_id
     or (new.owner_id is distinct from old.owner_id
         and new.owner_id is distinct from (select p.owner_id from public.pets p where p.id = new.pet_id))
     or new.created_at is distinct from old.created_at then
    raise exception 'care routine identity is immutable' using errcode = '23514';
  end if;
  new.updated_at := clock_timestamp();
  return new;
end $$;

do $$
declare t text; area text;
begin
  -- members table: owner manages; members see co-members of the same pet; a member can leave
  if not exists (select 1 from pg_policies where tablename='pet_members' and policyname='pet_members_read') then
    create policy pet_members_read on public.pet_members for select to authenticated
      using (owner_id = (select auth.uid()) or public.pawdays_pet_role(pet_id) is not null);
  end if;
  if not exists (select 1 from pg_policies where tablename='pet_members' and policyname='pet_members_owner_update') then
    create policy pet_members_owner_update on public.pet_members for update to authenticated
      using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
  end if;
  if not exists (select 1 from pg_policies where tablename='pet_members' and policyname='pet_members_delete') then
    create policy pet_members_delete on public.pet_members for delete to authenticated
      using (owner_id = (select auth.uid()) or member_id = (select auth.uid()));
  end if;
  -- no insert policy: members are created only by pawdays_accept_invite() / pawdays_transfer_pet()
  if not exists (select 1 from pg_policies where tablename='pet_invites' and policyname='pet_invites_owner') then
    create policy pet_invites_owner on public.pet_invites for all to authenticated
      using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()) and used_at is null and used_by is null);
  end if;

  -- members READ every pet table (additive; the owner-only policies are unchanged)
  if not exists (select 1 from pg_policies where tablename='pets' and policyname='pets_member_read') then
    create policy pets_member_read on public.pets for select to authenticated using (public.pawdays_pet_role(id) = 'member');
  end if;
  foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines'] loop
    if to_regclass('public.'||t) is not null and not exists (select 1 from pg_policies where tablename=t and policyname=t||'_member_read') then
      execute format('create policy %I on public.%I for select to authenticated using (public.pawdays_pet_role(pet_id) = ''member'')', t||'_member_read', t);
    end if;
  end loop;

  -- members WRITE only the areas the owner switched on, and only their own rows
  foreach t in array array['diary_entries:diary','media_assets:diary','health_observations:observe','medication_logs:dose','health_records:health','walk_sessions:activity'] loop
    area := split_part(t, ':', 2); t := split_part(t, ':', 1);
    if not exists (select 1 from pg_policies where tablename=t and policyname=t||'_member_insert') then
      execute format('create policy %I on public.%I for insert to authenticated with check (public.pawdays_pet_role(pet_id) = ''member'' and public.pawdays_pet_can(pet_id, %L) and recorded_by = (select auth.uid()) and owner_id = public.pawdays_pet_owner(pet_id))', t||'_member_insert', t, area);
      execute format('create policy %I on public.%I for update to authenticated using (public.pawdays_pet_role(pet_id) = ''member'' and public.pawdays_pet_can(pet_id, %L) and recorded_by = (select auth.uid())) with check (public.pawdays_pet_can(pet_id, %L) and recorded_by = (select auth.uid()) and owner_id = public.pawdays_pet_owner(pet_id))', t||'_member_update', t, area, area);
      execute format('create policy %I on public.%I for delete to authenticated using (public.pawdays_pet_role(pet_id) = ''member'' and public.pawdays_pet_can(pet_id, %L) and recorded_by = (select auth.uid()))', t||'_member_delete', t, area);
    end if;
  end loop;
end $$;

-- Photos: path is uploader/pet/file. Anyone who can see the pet may create a signed link; a member with the diary
-- area on may upload under their own folder; the owner may delete any photo of the pet, a member only their own.
do $$ begin
  if not exists (select 1 from pg_policies where schemaname='storage' and tablename='objects' and policyname='pawdays_member_file_read') then
    create policy pawdays_member_file_read on storage.objects for select to authenticated using (
      bucket_id = 'pawdays-private'
      and (case when (storage.foldername(name))[2] ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
                then public.pawdays_pet_role(((storage.foldername(name))[2])::uuid) end) is not null);
  end if;
  if not exists (select 1 from pg_policies where schemaname='storage' and tablename='objects' and policyname='pawdays_member_file_create') then
    create policy pawdays_member_file_create on storage.objects for insert to authenticated with check (
      bucket_id = 'pawdays-private' and (storage.foldername(name))[1] = (select auth.uid())::text
      and (case when (storage.foldername(name))[2] ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
                then public.pawdays_pet_role(((storage.foldername(name))[2])::uuid) = 'member'
                     and public.pawdays_pet_can(((storage.foldername(name))[2])::uuid, 'diary') else false end));
  end if;
  if not exists (select 1 from pg_policies where schemaname='storage' and tablename='objects' and policyname='pawdays_member_file_delete') then
    create policy pawdays_member_file_delete on storage.objects for delete to authenticated using (
      bucket_id = 'pawdays-private'
      and (case when (storage.foldername(name))[2] ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
                then public.pawdays_pet_role(((storage.foldername(name))[2])::uuid) = 'owner'
                     or ((storage.foldername(name))[1] = (select auth.uid())::text
                         and public.pawdays_pet_can(((storage.foldername(name))[2])::uuid, 'diary')) else false end));
  end if;
end $$;

notify pgrst, 'reload schema';
commit;

-- 回滾（會刪除所有成員、邀請與「由誰記錄」欄位；先匯出再執行。若已有家人寫入的資料或已移交過毛孩，恢復舊檢查會失敗，這是刻意的保護。政策引用函式，所以先刪政策再刪函式）：
-- begin;
-- drop policy if exists pawdays_member_file_delete on storage.objects;
-- drop policy if exists pawdays_member_file_create on storage.objects;
-- drop policy if exists pawdays_member_file_read on storage.objects;
-- do $$ declare t text; begin foreach t in array array['diary_entries','media_assets','health_observations','medication_logs','health_records','walk_sessions'] loop execute format('drop policy if exists %I on public.%I', t||'_member_insert', t); execute format('drop policy if exists %I on public.%I', t||'_member_update', t); execute format('drop policy if exists %I on public.%I', t||'_member_delete', t); end loop; foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines'] loop if to_regclass('public.'||t) is not null then execute format('drop policy if exists %I on public.%I', t||'_member_read', t); end if; end loop; end $$;
-- drop policy if exists pets_member_read on public.pets;
-- create or replace function public.pawdays_observation_revision() returns trigger language plpgsql security invoker set search_path='' as $f$
-- begin
--   if new.id is distinct from old.id or new.pet_id is distinct from old.pet_id
--      or new.owner_id is distinct from old.owner_id or new.recorded_by is distinct from old.recorded_by
--      or new.created_at is distinct from old.created_at then
--     raise exception 'observation identity is immutable' using errcode='23514';
--   end if;
--   new.revision := old.revision + 1;
--   new.updated_at := clock_timestamp();
--   return new;
-- end $f$;
-- create or replace function public.pawdays_care_routine_touch() returns trigger language plpgsql security invoker set search_path = '' as $f$
-- begin
--   if new.id is distinct from old.id or new.pet_id is distinct from old.pet_id
--      or new.owner_id is distinct from old.owner_id or new.created_at is distinct from old.created_at then
--     raise exception 'care routine identity is immutable' using errcode = '23514';
--   end if;
--   new.updated_at := clock_timestamp();
--   return new;
-- end $f$;
-- alter table public.health_observations add constraint observations_recorder_owner check (recorded_by = owner_id);
-- alter table public.media_assets drop constraint if exists media_path_owner_check;
-- alter table public.media_assets add constraint media_path_owner_check check (object_path like owner_id::text || '/' || pet_id::text || '/%');
-- do $$ declare c record; begin for c in select conrelid::regclass rel, conname, pg_get_constraintdef(oid) def from pg_constraint where contype = 'f' and connamespace = 'public'::regnamespace and confupdtype = 'c' and confrelid in ('public.pets'::regclass, 'public.medications'::regclass, 'public.diary_entries'::regclass) and conrelid not in ('public.pet_members'::regclass, 'public.pet_invites'::regclass) loop execute format('alter table %s drop constraint %I', c.rel, c.conname); execute format('alter table %s add constraint %I %s', c.rel, c.conname, replace(c.def, ' ON UPDATE CASCADE', '')); end loop; end $$;
-- drop function if exists public.pawdays_transfer_pet(uuid, uuid);
-- drop function if exists public.pawdays_accept_invite(text, text);
-- drop table if exists public.pet_invites;
-- drop table if exists public.pet_members;
-- alter table public.media_assets drop column if exists recorded_by;
-- alter table public.walk_sessions drop column if exists recorded_by;
-- alter table public.medication_logs drop column if exists recorded_by;
-- alter table public.health_records drop column if exists recorded_by;
-- alter table public.diary_entries drop column if exists recorded_by;
-- drop function if exists public.pawdays_pet_owner(uuid);
-- drop function if exists public.pawdays_pet_can(uuid, text);
-- drop function if exists public.pawdays_pet_role(uuid);
-- commit;
