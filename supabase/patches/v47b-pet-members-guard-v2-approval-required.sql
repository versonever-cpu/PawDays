-- R26 G1 fix v2 (CC-20261216-11, decision id128). NOT APPLIED. Needs Verso's approval before any production run.
-- Tested only on an isolated local PostgreSQL 16 with fake accounts.
-- Supersedes v47 (a3665f3e...). The G1 logic is the same as v47; v2 adds explicit revokes for every other write
-- path on pet_members and a post-condition check that aborts the transaction if the end state is not exactly:
--   * anon: no privilege on pet_members; authenticated: SELECT, DELETE, and UPDATE only on display_name + 5 can_*;
--     no INSERT/TRUNCATE/REFERENCES/TRIGGER for either role (members join only via pawdays_accept_invite);
--   * BEFORE UPDATE trigger pet_members_guard present and enabled: pet_id and member_id never change, owner_id may
--     change only to the pet's current owner (the ON UPDATE CASCADE done by pawdays_transfer_pet).
-- Safe to run on a database that already has v47 (idempotent). Rollback block at the end.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

revoke all on public.pet_members from anon, public;
revoke insert, update, truncate, references, trigger on public.pet_members from authenticated;
grant select, delete on public.pet_members to authenticated;
grant update (display_name, can_diary, can_observe, can_dose, can_health, can_activity)
  on public.pet_members to authenticated;

create or replace function public.pawdays_pet_members_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if new.pet_id is distinct from old.pet_id or new.member_id is distinct from old.member_id then
    raise exception 'pet_members: pet_id and member_id cannot be changed' using errcode = '42501';
  end if;
  if new.owner_id is distinct from old.owner_id
     and not exists (select 1 from public.pets p where p.id = new.pet_id and p.owner_id = new.owner_id) then
    raise exception 'pet_members: owner_id can only follow the pet owner' using errcode = '42501';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_pet_members_guard() from public, anon, authenticated;

drop trigger if exists pet_members_guard on public.pet_members;
create trigger pet_members_guard before update on public.pet_members
  for each row execute function public.pawdays_pet_members_guard();

-- post-conditions: abort (and roll back everything above) if any write path is still open
do $chk$
declare bad text;
begin
  select string_agg(grantee||':'||privilege_type, ', ') into bad
    from information_schema.table_privileges
   where table_schema = 'public' and table_name = 'pet_members'
     and (grantee in ('anon','PUBLIC') or (grantee = 'authenticated' and privilege_type not in ('SELECT','DELETE')));
  if bad is not null then raise exception 'v47b post-check: unexpected table privilege %', bad; end if;
  select string_agg(column_name, ',') into bad
    from information_schema.column_privileges
   where table_schema = 'public' and table_name = 'pet_members' and grantee = 'authenticated' and privilege_type = 'UPDATE'
     and column_name not in ('display_name','can_diary','can_observe','can_dose','can_health','can_activity');
  if bad is not null then raise exception 'v47b post-check: authenticated may update %', bad; end if;
  if (select count(*) from information_schema.column_privileges where table_schema='public' and table_name='pet_members'
        and grantee in ('authenticated','anon') and privilege_type in ('INSERT','REFERENCES')) > 0 then
    raise exception 'v47b post-check: column INSERT/REFERENCES still granted';
  end if;
  if not exists (select 1 from pg_trigger where tgrelid = 'public.pet_members'::regclass
                 and tgname = 'pet_members_guard' and tgenabled = 'O') then
    raise exception 'v47b post-check: guard trigger missing or disabled';
  end if;
end $chk$;

commit;

-- Rollback (restores the v28 whole-row UPDATE; run only with approval; re-opens G1):
-- begin;
-- drop trigger if exists pet_members_guard on public.pet_members;
-- drop function if exists public.pawdays_pet_members_guard();
-- revoke update on public.pet_members from authenticated;
-- grant update on public.pet_members to authenticated;
-- commit;
