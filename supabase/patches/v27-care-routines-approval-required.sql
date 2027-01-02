-- PD-07-01..05 Routine care schedules. REVIEW ONLY: owner approval is required before production.
-- Additive owner-only table. No existing table, row, policy, Auth, Storage or billing setting is changed.
-- Completion history is written as a normal health_records row by the app, so no history table is needed.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.care_routines (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  kind text not null check (kind in ('deworm','heartworm','flea','vaccine','rabies','bath','nail','checkup','dental','custom')),
  title text not null check (char_length(btrim(title)) between 1 and 40),
  repeat_unit text not null check (repeat_unit in ('once','day','week','month','year')),
  repeat_every smallint not null default 1,
  anchor text not null default 'after_done' check (anchor in ('after_done','fixed')),
  next_due_on date not null,
  end_on date,
  last_done_on date,
  reminder_time time not null default '09:00',
  paused boolean not null default false,
  note text not null default '' check (char_length(note) <= 500),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade,
  constraint care_routines_every check (
    (repeat_unit = 'once' and repeat_every = 1) or
    (repeat_unit = 'day' and repeat_every between 1 and 90) or
    (repeat_unit = 'week' and repeat_every between 1 and 26) or
    (repeat_unit = 'month' and repeat_every between 1 and 24) or
    (repeat_unit = 'year' and repeat_every between 1 and 5)
  ),
  constraint care_routines_end check (end_on is null or end_on >= next_due_on or paused)
);

create index if not exists care_routines_owner_pet_due_idx on public.care_routines(owner_id, pet_id, next_due_on);

alter table public.care_routines enable row level security;
revoke all on public.care_routines from public, anon;
grant select, insert, update, delete on public.care_routines to authenticated;

do $$
begin
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='care_routines' and policyname='care_routines_owner_select') then
    create policy care_routines_owner_select on public.care_routines for select to authenticated using ((select auth.uid()) = owner_id);
  end if;
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='care_routines' and policyname='care_routines_owner_insert') then
    create policy care_routines_owner_insert on public.care_routines for insert to authenticated with check ((select auth.uid()) = owner_id);
  end if;
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='care_routines' and policyname='care_routines_owner_update') then
    create policy care_routines_owner_update on public.care_routines for update to authenticated using ((select auth.uid()) = owner_id) with check ((select auth.uid()) = owner_id);
  end if;
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='care_routines' and policyname='care_routines_owner_delete') then
    create policy care_routines_owner_delete on public.care_routines for delete to authenticated using ((select auth.uid()) = owner_id);
  end if;
end $$;

-- Invoker trigger: identity is immutable and updated_at is server-side.
create or replace function public.pawdays_care_routine_touch()
returns trigger language plpgsql security invoker set search_path = ''
as $$
begin
  if new.id is distinct from old.id or new.pet_id is distinct from old.pet_id
     or new.owner_id is distinct from old.owner_id or new.created_at is distinct from old.created_at then
    raise exception 'care routine identity is immutable' using errcode = '23514';
  end if;
  new.updated_at := clock_timestamp();
  return new;
end $$;
do $$ begin
  if not exists (select 1 from pg_trigger where tgrelid = 'public.care_routines'::regclass and tgname = 'care_routines_touch') then
    create trigger care_routines_touch before update on public.care_routines
      for each row execute function public.pawdays_care_routine_touch();
  end if;
end $$;

commit;
