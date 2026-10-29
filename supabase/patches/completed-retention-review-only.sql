-- REVIEW ONLY: local isolated validation. Do not apply to production in this coordination round.
-- Completed-record retention; no shared families, restore, queues, Auth or Storage changes.
begin;
set local lock_timeout='5s';
set local statement_timeout='60s';
alter table public.health_records add column if not exists archived_at timestamptz;
alter table public.medication_logs add column if not exists archived_at timestamptz;
create table if not exists public.completed_record_retention (
 pet_id uuid primary key,
 owner_id uuid not null default auth.uid(),
 enabled boolean not null default false,
 strategy text not null default 'archive' check(strategy in ('archive','delete')),
 keep_days integer not null default 90 check(keep_days between 30 and 3650),
 kinds text[] not null default array['medication','care'] check(cardinality(kinds) between 1 and 2 and kinds <@ array['medication','care']),
 revision integer not null default 1 check(revision>0),
 confirmation_id uuid,
 confirmed_at timestamptz,
 last_run_on date,
 last_count integer not null default 0 check(last_count between 0 and 250),
 foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade,
 check(not enabled or confirmed_at is not null)
);
alter table public.completed_record_retention enable row level security;
do $$begin
 if not exists(select 1 from pg_policies where schemaname='public' and tablename='completed_record_retention' and policyname='Retention owner access') then
  create policy "Retention owner access" on public.completed_record_retention for all to authenticated using((select auth.uid())=owner_id) with check((select auth.uid())=owner_id);
 end if;
end$$;
revoke all on public.completed_record_retention from public,anon;
grant select,insert,update on public.completed_record_retention to authenticated;
create or replace function public.pawdays_retention_preview(p_pet_id uuid,p_days integer,p_kinds text[],p_zone text)
returns jsonb language plpgsql stable security invoker set search_path='' as $$
declare cutoff date;items jsonb;protected integer;
begin
 if auth.uid() is null or not exists(select 1 from public.pets where id=p_pet_id and owner_id=auth.uid()) then raise exception 'Pet access denied' using errcode='42501';end if;
 if p_days is null or p_days not between 30 and 3650 or p_kinds is null or cardinality(p_kinds) not between 1 and 2 or not p_kinds <@ array['medication','care'] or cardinality(p_kinds)<>(select count(distinct k) from unnest(p_kinds) k) then raise exception 'Invalid retention options' using errcode='23514';end if;
 if not exists(select 1 from pg_timezone_names where name=p_zone) then raise exception 'Invalid timezone' using errcode='23514';end if;
 cutoff=(current_timestamp at time zone p_zone)::date-p_days;
 select coalesce(jsonb_agg(item order by item->>'table',item->'row'->>'id'),'[]'::jsonb) into items from (
  select jsonb_build_object('table','medication_logs','row',to_jsonb(l)) item from public.medication_logs l
   where l.pet_id=p_pet_id and l.owner_id=auth.uid() and 'medication'=any(p_kinds) and l.status='taken' and l.archived_at is null and l.dose_on<cutoff
  union all
  select jsonb_build_object('table','health_records','row',to_jsonb(h)) from public.health_records h
   where h.pet_id=p_pet_id and h.owner_id=auth.uid() and 'care'=any(p_kinds) and h.kind in ('other','vaccine') and h.note like '例行照護｜%' and h.weight_kg is null and h.next_visit_at is null and h.clinic_name is null and h.clinic_phone is null and h.archived_at is null and h.occurred_on<cutoff
    and not exists(select 1 from public.care_routines r cross join lateral jsonb_array_elements(coalesce(r.completion_log->'entries','[]'::jsonb)) e where r.pet_id=p_pet_id and r.owner_id=auth.uid() and e->'record'->>'id'=h.id::text)
 ) candidates;
 if jsonb_array_length(items)>10000 then raise exception 'Retention preview exceeds safe limit' using errcode='54000';end if;
 select count(*) into protected from public.health_records h where h.pet_id=p_pet_id and h.owner_id=auth.uid() and h.occurred_on<cutoff and exists(select 1 from public.care_routines r cross join lateral jsonb_array_elements(coalesce(r.completion_log->'entries','[]'::jsonb)) e where r.pet_id=p_pet_id and r.owner_id=auth.uid() and e->'record'->>'id'=h.id::text);
 return jsonb_build_object('cutoff',cutoff,'items',items,'fingerprint',md5(items::text),'count',jsonb_array_length(items),'protected',protected,'zone',p_zone);
end$$;
create or replace function public.pawdays_save_retention(p_pet_id uuid,p_expected_revision integer,p_enabled boolean,p_strategy text,p_days integer,p_kinds text[],p_zone text,p_fingerprint text,p_confirmation_id uuid,p_ack boolean)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare old public.completed_record_retention;preview jsonb;saved public.completed_record_retention;
begin
 if auth.uid() is null or not exists(select 1 from public.pets where id=p_pet_id and owner_id=auth.uid()) then raise exception 'Pet access denied' using errcode='42501';end if;
 -- Serialize first saves as well as updates without elevated privileges.
 perform 1 from public.pets where id=p_pet_id and owner_id=auth.uid() for update;
 select * into old from public.completed_record_retention where pet_id=p_pet_id and owner_id=auth.uid() for update;
 if old.confirmation_id=p_confirmation_id and p_confirmation_id is not null then
  if old.enabled is distinct from p_enabled or old.strategy is distinct from p_strategy or old.keep_days is distinct from p_days or old.kinds is distinct from p_kinds then raise exception 'Confirmation payload changed' using errcode='40001';end if;
  return to_jsonb(old);
 end if;
 if coalesce(old.revision,0) is distinct from p_expected_revision then raise exception 'Retention settings changed' using errcode='40001';end if;
 if p_enabled is null or p_strategy is null or p_strategy not in ('archive','delete') or p_confirmation_id is null then raise exception 'Invalid retention settings' using errcode='23514';end if;
 preview=public.pawdays_retention_preview(p_pet_id,p_days,p_kinds,p_zone);
 if p_enabled and (p_ack is not true or p_fingerprint is distinct from preview->>'fingerprint') then raise exception 'Preview or confirmation changed' using errcode='40001';end if;
 insert into public.completed_record_retention(pet_id,owner_id,enabled,strategy,keep_days,kinds,revision,confirmation_id,confirmed_at,last_run_on,last_count)
 values(p_pet_id,auth.uid(),p_enabled,p_strategy,p_days,p_kinds,coalesce(old.revision,0)+1,p_confirmation_id,case when p_enabled then current_timestamp else null end,null,0)
 on conflict(pet_id) do update set enabled=excluded.enabled,strategy=excluded.strategy,keep_days=excluded.keep_days,kinds=excluded.kinds,revision=excluded.revision,confirmation_id=excluded.confirmation_id,confirmed_at=excluded.confirmed_at,last_run_on=null,last_count=0
 returning * into saved;
 return to_jsonb(saved);
end$$;
create or replace function public.pawdays_run_retention(p_pet_id uuid,p_expected_revision integer,p_zone text)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare policy public.completed_record_retention;preview jsonb;item jsonb;r jsonb;affected jsonb='[]'::jsonb;n integer=0;run_day date;
begin
 select * into policy from public.completed_record_retention where pet_id=p_pet_id and owner_id=auth.uid() for update;
 if not found or not policy.enabled or policy.confirmed_at is null or policy.revision is distinct from p_expected_revision then raise exception 'Retention disabled or changed' using errcode='40001';end if;
 preview=public.pawdays_retention_preview(p_pet_id,policy.keep_days,policy.kinds,p_zone);run_day=(current_timestamp at time zone p_zone)::date;
 if policy.last_run_on=run_day then return jsonb_build_object('policy',to_jsonb(policy),'affected','[]'::jsonb);end if;
 for item in select value from jsonb_array_elements(preview->'items') limit 250 loop
  if item->>'table'='medication_logs' then
   select to_jsonb(l) into r from public.medication_logs l where id=(item->'row'->>'id')::uuid and owner_id=auth.uid() and pet_id=p_pet_id for update;
  else
   select to_jsonb(h) into r from public.health_records h where id=(item->'row'->>'id')::uuid and owner_id=auth.uid() and pet_id=p_pet_id for update;
  end if;
  if r is distinct from item->'row' then raise exception 'Completed record changed' using errcode='40001';end if;
  if item->>'table'='health_records' and exists(select 1 from public.care_routines c cross join lateral jsonb_array_elements(coalesce(c.completion_log->'entries','[]'::jsonb)) e where c.pet_id=p_pet_id and c.owner_id=auth.uid() and e->'record'->>'id'=r->>'id') then continue;end if;
  if policy.strategy='archive' then
   if item->>'table'='medication_logs' then update public.medication_logs set archived_at=current_timestamp where id=(r->>'id')::uuid and owner_id=auth.uid() and pet_id=p_pet_id;
   else update public.health_records set archived_at=current_timestamp where id=(r->>'id')::uuid and owner_id=auth.uid() and pet_id=p_pet_id;end if;
  else
   if item->>'table'='medication_logs' then delete from public.medication_logs where id=(r->>'id')::uuid and owner_id=auth.uid() and pet_id=p_pet_id;
   else delete from public.health_records where id=(r->>'id')::uuid and owner_id=auth.uid() and pet_id=p_pet_id;end if;
  end if;
  n=n+1;affected=affected||jsonb_build_array(jsonb_build_object('table',item->>'table','id',r->>'id'));
 end loop;
 update public.completed_record_retention set last_run_on=run_day,last_count=n where pet_id=p_pet_id and owner_id=auth.uid() returning * into policy;
 return jsonb_build_object('policy',to_jsonb(policy),'affected',affected,'archived_at',current_timestamp);
end$$;
revoke all on function public.pawdays_retention_preview(uuid,integer,text[],text) from public,anon;
revoke all on function public.pawdays_save_retention(uuid,integer,boolean,text,integer,text[],text,text,uuid,boolean) from public,anon;
revoke all on function public.pawdays_run_retention(uuid,integer,text) from public,anon;
grant execute on function public.pawdays_retention_preview(uuid,integer,text[],text) to authenticated;
grant execute on function public.pawdays_save_retention(uuid,integer,boolean,text,integer,text[],text,text,uuid,boolean) to authenticated;
grant execute on function public.pawdays_run_retention(uuid,integer,text) to authenticated;
commit;
