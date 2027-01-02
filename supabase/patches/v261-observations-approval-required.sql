-- PD-05-01..08. REVIEW ONLY: separate owner approval is required before production.
-- Additive owner-only observations. No existing table/row/policy is modified.
-- Does not enable sharing, create accounts, or alter Auth/Storage/billing.
begin;

create table if not exists public.health_observations (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  recorded_by uuid not null default auth.uid(),
  kind text not null check (kind in ('appetite','water','stool','urine','vomit','energy')),
  status text not null,
  occurred_at timestamptz not null,
  occurred_on date not null,
  utc_offset_minutes smallint not null check (utc_offset_minutes between -840 and 840),
  amount numeric,
  unit text,
  event_count smallint,
  food_type text not null default '' check (char_length(food_type) <= 80),
  note text not null default '' check (char_length(note) <= 2000),
  revision integer not null default 1 check (revision >= 1),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  foreign key (pet_id,owner_id) references public.pets(id,owner_id) on delete cascade,
  constraint observations_recorder_owner check (recorded_by = owner_id),
  constraint observations_status check (
    (kind='appetite' and status in ('finished','left','refused','unobserved','unknown')) or
    (kind in ('water','urine') and status in ('usual','less','more','none','unobserved','unknown')) or
    (kind='stool' and status in ('formed','soft','liquid','hard','none','unobserved','unknown')) or
    (kind='vomit' and status in ('happened','none','unobserved','unknown')) or
    (kind='energy' and status in ('usual','lively','tired','unobserved','unknown'))
  ),
  constraint observations_origin_date check (
    (occurred_at at time zone 'UTC' + utc_offset_minutes * interval '1 minute')::date = occurred_on
  ),
  constraint observations_not_future check (occurred_at <= current_timestamp + interval '1 minute'),
  constraint observations_quantity check (
    (amount is null and unit is null) or
    (amount is not null and unit is not null and amount > 0 and amount <= 999999.99
     and amount = round(amount,2) and status not in ('none','refused','unobserved','unknown')
     and ((kind='appetite' and unit='g') or (kind='water' and unit='mL')))
  ),
  constraint observations_count check (
    (kind not in ('stool','urine','vomit') and event_count is null) or
    (kind in ('stool','urine','vomit') and (
      (status='none' and event_count is not null and event_count=0) or
      (status in ('unobserved','unknown') and event_count is null) or
      (status not in ('none','unobserved','unknown') and (event_count is null or event_count between 1 and 100))
    ))
  ),
  constraint observations_food_kind check (kind='appetite' or food_type='')
);

-- Composite FK and tenant-scoped date reads are supported by the leading keys.
create index if not exists observations_owner_pet_date_idx
  on public.health_observations(owner_id,pet_id,occurred_on desc,occurred_at desc);

alter table public.health_observations enable row level security;
revoke all on public.health_observations from public, anon;
grant select,insert,update,delete on public.health_observations to authenticated;

do $$
begin
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='health_observations' and policyname='observations_owner_select') then
    create policy observations_owner_select on public.health_observations for select to authenticated using ((select auth.uid())=owner_id);
  end if;
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='health_observations' and policyname='observations_owner_insert') then
    create policy observations_owner_insert on public.health_observations for insert to authenticated with check ((select auth.uid())=owner_id and recorded_by=(select auth.uid()));
  end if;
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='health_observations' and policyname='observations_owner_update') then
    create policy observations_owner_update on public.health_observations for update to authenticated using ((select auth.uid())=owner_id) with check ((select auth.uid())=owner_id and recorded_by=(select auth.uid()));
  end if;
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='health_observations' and policyname='observations_owner_delete') then
    create policy observations_owner_delete on public.health_observations for delete to authenticated using ((select auth.uid())=owner_id);
  end if;
end $$;

-- Invoker trigger: never bypasses RLS. Each update gets a server-side revision.
-- Immutable identity fields prevent moving records to a different pet/account.
create or replace function public.pawdays_observation_revision()
returns trigger language plpgsql security invoker set search_path=''
as $$
begin
  if new.id is distinct from old.id or new.pet_id is distinct from old.pet_id
     or new.owner_id is distinct from old.owner_id or new.recorded_by is distinct from old.recorded_by
     or new.created_at is distinct from old.created_at then
    raise exception 'observation identity is immutable' using errcode='23514';
  end if;
  new.revision := old.revision + 1;
  new.updated_at := clock_timestamp();
  return new;
end $$;
revoke all on function public.pawdays_observation_revision() from public,anon,authenticated;
drop trigger if exists pawdays_observation_revision on public.health_observations;
create trigger pawdays_observation_revision before update on public.health_observations
  for each row execute function public.pawdays_observation_revision();

comment on table public.health_observations is 'PawDays owner-entered daily observations; no diagnostic inference. PD-05, V2.6.1.';
notify pgrst, 'reload schema';
commit;
