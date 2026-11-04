-- PD-13 Family sharing, phase 1. REVIEW ONLY: owner approval is required before production.
-- Additive: two new tables, three functions and extra (permissive) policies. Existing owner-only
-- policies, rows, Auth and billing are unchanged. Removing a member immediately removes access.
--
-- Roles
--   viewer    : can read the shared pet's records and photos.
--   caregiver : viewer + can record doses (medication_logs) so the family does not double-dose.
-- Only the pet owner can invite, change roles, or remove members. A member can leave.
-- Invite codes are random (>=128-bit) and stored only as SHA-256 hashes; single use; expire.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.pet_members (
  pet_id uuid not null,
  owner_id uuid not null,
  member_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('viewer','caregiver')),
  display_name text not null default '' check (char_length(display_name) <= 40),
  created_at timestamptz not null default now(),
  primary key (pet_id, member_id),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade,
  constraint pet_members_not_owner check (member_id <> owner_id)
);
create index if not exists pet_members_member_idx on public.pet_members(member_id);
create index if not exists pet_members_owner_pet_idx on public.pet_members(owner_id, pet_id);

create table if not exists public.pet_invites (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  code_hash text not null unique check (code_hash ~ '^[0-9a-f]{64}$'),
  role text not null check (role in ('viewer','caregiver')),
  expires_at timestamptz not null,
  used_at timestamptz,
  used_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade,
  constraint pet_invites_ttl check (expires_at <= created_at + interval '7 days')
);
create index if not exists pet_invites_owner_pet_idx on public.pet_invites(owner_id, pet_id);

-- Role of the CURRENT user for a pet: 'owner', 'caregiver', 'viewer' or null.
-- SECURITY DEFINER only so policies on other tables can consult memberships without recursion;
-- it reads nothing but the caller's own rows and returns a single word.
create or replace function public.pawdays_pet_role(target_pet uuid)
returns text language sql stable security definer set search_path = ''
as $$
  select case
    when exists (select 1 from public.pets p where p.id = target_pet and p.owner_id = (select auth.uid())) then 'owner'
    else (select m.role from public.pet_members m where m.pet_id = target_pet and m.member_id = (select auth.uid()))
  end
$$;
revoke all on function public.pawdays_pet_role(uuid) from public, anon;
grant execute on function public.pawdays_pet_role(uuid) to authenticated;

-- Accept an invite by its raw code. Returns the pet id. Fails closed on any mismatch.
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
  insert into public.pet_members(pet_id, owner_id, member_id, role, display_name)
    values (inv.pet_id, inv.owner_id, me, inv.role, left(coalesce(btrim(member_name), ''), 40))
    on conflict (pet_id, member_id) do update set role = excluded.role;
  update public.pet_invites set used_at = now(), used_by = me where id = inv.id;
  return inv.pet_id;
end $$;
revoke all on function public.pawdays_accept_invite(text, text) from public, anon;
grant execute on function public.pawdays_accept_invite(text, text) to authenticated;

alter table public.pet_members enable row level security;
alter table public.pet_invites enable row level security;
revoke all on public.pet_members, public.pet_invites from public, anon;
grant select, insert, update, delete on public.pet_members to authenticated;
grant select, insert, delete on public.pet_invites to authenticated;

do $$
declare t text;
begin
  -- Members: owner manages; a member sees co-members of the same pet and can leave.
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
  -- No direct insert policy: members are created only through pawdays_accept_invite().

  -- Invites: owner only. Hash only; the raw code never reaches the database.
  if not exists (select 1 from pg_policies where tablename='pet_invites' and policyname='pet_invites_owner') then
    create policy pet_invites_owner on public.pet_invites for all to authenticated
      using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()) and used_at is null and used_by is null);
  end if;

  -- Shared READ on every pet-scoped table (additive to the existing owner policies).
  if not exists (select 1 from pg_policies where tablename='pets' and policyname='pets_member_read') then
    create policy pets_member_read on public.pets for select to authenticated using (public.pawdays_pet_role(id) in ('viewer','caregiver'));
  end if;
  foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines'] loop
    if to_regclass('public.'||t) is not null and not exists (select 1 from pg_policies where tablename=t and policyname=t||'_member_read') then
      execute format('create policy %I on public.%I for select to authenticated using (public.pawdays_pet_role(pet_id) in (''viewer'',''caregiver''))', t||'_member_read', t);
    end if;
  end loop;
end $$;

-- Caregivers record doses on the owner's medication. The row still belongs to the owner
-- (owner_id = pet owner) so the owner's existing policies, backups and deletion keep working.
alter table public.medication_logs add column if not exists recorded_by uuid default auth.uid() references auth.users(id) on delete set null;
do $$ begin
  if not exists (select 1 from pg_policies where tablename='medication_logs' and policyname='medication_logs_caregiver_insert') then
    create policy medication_logs_caregiver_insert on public.medication_logs for insert to authenticated
      with check (public.pawdays_pet_role(pet_id) = 'caregiver' and recorded_by = (select auth.uid())
        and owner_id = (select p.owner_id from public.pets p where p.id = pet_id));
  end if;
  if not exists (select 1 from pg_policies where tablename='medication_logs' and policyname='medication_logs_caregiver_delete') then
    -- A caregiver may undo only a dose they recorded themselves.
    create policy medication_logs_caregiver_delete on public.medication_logs for delete to authenticated
      using (public.pawdays_pet_role(pet_id) = 'caregiver' and recorded_by = (select auth.uid()));
  end if;
end $$;

-- Shared photo READ: object path is owner/pet/file; members of that pet may create signed URLs.
do $$ begin
  if not exists (select 1 from pg_policies where schemaname='storage' and tablename='objects' and policyname='pawdays_member_file_read') then
    create policy pawdays_member_file_read on storage.objects for select to authenticated using (
      bucket_id = 'pawdays-private'
      and (case when (storage.foldername(name))[2] ~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
                then public.pawdays_pet_role(((storage.foldername(name))[2])::uuid) end) in ('viewer','caregiver')
    );
  end if;
end $$;

commit;

-- 回滾（會刪除所有成員、邀請與「由誰記錄」欄位；先匯出再執行。政策引用 pawdays_pet_role，所以先刪政策再刪函式）：
-- begin;
-- drop policy if exists pawdays_member_file_read on storage.objects;
-- drop policy if exists medication_logs_caregiver_delete on public.medication_logs;
-- drop policy if exists medication_logs_caregiver_insert on public.medication_logs;
-- alter table public.medication_logs drop column if exists recorded_by;
-- do $$ declare t text; begin foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets','health_observations','care_routines'] loop if to_regclass('public.'||t) is not null then execute format('drop policy if exists %I on public.%I', t||'_member_read', t); end if; end loop; end $$;
-- drop policy if exists pets_member_read on public.pets;
-- drop function if exists public.pawdays_accept_invite(text, text);
-- drop table if exists public.pet_invites;
-- drop table if exists public.pet_members;
-- drop function if exists public.pawdays_pet_role(uuid);
-- commit;
