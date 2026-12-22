-- Scoped additive follow-up: explicit medication cycles and reversible care quotas.
-- No backfill of records, ownership, RLS, Auth or Storage changes.
begin;
set local lock_timeout='5s';
set local statement_timeout='60s';
alter table public.care_routines add column if not exists repeat_times integer not null default 1;
alter table public.care_routines add column if not exists completion_log jsonb;
alter table public.medications add column if not exists dose_pattern jsonb;
create or replace function public.pawdays_valid_dose_pattern(p jsonb)
returns boolean language plpgsql immutable security invoker set search_path='' as $$
declare s jsonb; days integer; seen text[]='{}'; k text;
begin
 if p is null then return true; end if;
 if jsonb_typeof(p)<>'object' or not (p ?& array['version','days','slots']) or p->'version' is distinct from '1'::jsonb or (p-array['version','days','slots'])<>'{}'::jsonb
    or jsonb_typeof(p->'days') is distinct from 'number' or jsonb_typeof(p->'slots')<>'array' or (p->>'days')!~'^[0-9]{1,2}$' then return false; end if;
 days=(p->>'days')::integer;
 if days not between 1 and 30 or jsonb_array_length(p->'slots') not between 1 and 12 then return false; end if;
 for s in select value from jsonb_array_elements(p->'slots') loop
  if jsonb_typeof(s)<>'object' or not (s ?& array['day','time']) or (s-array['day','time'])<>'{}'::jsonb or jsonb_typeof(s->'day') is distinct from 'number' or jsonb_typeof(s->'time') is distinct from 'string' or (s->>'day')!~'^[0-9]{1,2}$'
     or s->>'time' !~'^([01][0-9]|2[0-3]):[0-5][0-9]$' then return false; end if;
  if (s->>'day')::integer not between 0 and days-1 then return false; end if;
  k=(s->>'day')||'|'||(s->>'time');if k=any(seen) then return false; end if;seen=array_append(seen,k);
 end loop;
 return true;
exception when others then return false;
end;
$$;
revoke all on function public.pawdays_valid_dose_pattern(jsonb) from public,anon;
grant execute on function public.pawdays_valid_dose_pattern(jsonb) to authenticated;
do $$ begin
 if not exists(select 1 from pg_constraint where conrelid='public.care_routines'::regclass and conname='care_routines_repeat_times_check') then
  alter table public.care_routines add constraint care_routines_repeat_times_check check(repeat_times between 1 and 12 and (repeat_unit<>'once' or repeat_times=1));
 end if;
 if not exists(select 1 from pg_constraint where conrelid='public.care_routines'::regclass and conname='care_routines_completion_log_check') then
  alter table public.care_routines add constraint care_routines_completion_log_check check(completion_log is null or (jsonb_typeof(completion_log)='object' and (completion_log ?& array['version','period_on','previous','entries']) and completion_log->'version'='1'::jsonb and jsonb_typeof(completion_log->'previous')='object' and jsonb_typeof(completion_log->'entries')='array' and jsonb_array_length(completion_log->'entries')<=12 and octet_length(completion_log::text)<=32000));
 end if;
 if not exists(select 1 from pg_constraint where conrelid='public.medications'::regclass and conname='medications_dose_pattern_check') then
  alter table public.medications add constraint medications_dose_pattern_check check(dose_pattern is null or (public.pawdays_valid_dose_pattern(dose_pattern) and start_on is not null));
 end if;
end $$;
create or replace function public.pawdays_routine_transaction(
 p_expected jsonb, p_changes jsonb, p_record jsonb, p_operation text
) returns jsonb language plpgsql security invoker set search_path = '' as $$
declare
 r public.care_routines;
 expected public.care_routines;
 target public.care_routines;
 h public.health_records;
 desired public.health_records;
 history_found boolean;
begin
 if auth.uid() is null or p_operation not in ('complete','undo','reopen') or p_operation is null then
  raise exception 'Invalid care operation' using errcode='42501';
 end if;
 expected := jsonb_populate_record(null::public.care_routines,p_expected);
 target := jsonb_populate_record(expected,p_changes);
 desired := jsonb_populate_record(null::public.health_records,p_record);
 if expected.owner_id is distinct from auth.uid() or desired.owner_id is distinct from auth.uid()
    or desired.pet_id is distinct from expected.pet_id or desired.id is null
    or (p_changes - array['last_done_on','next_due_on','paused','schedule_anchor_on','completion_log']) <> '{}'::jsonb
    or target.next_due_on is null or target.paused is null then
  raise exception 'Invalid care owner or changes' using errcode='42501';
 end if;
 select * into r from public.care_routines where id=expected.id and owner_id=auth.uid() and pet_id=expected.pet_id for update;
 if not found then raise exception 'Care schedule unavailable' using errcode='40001'; end if;
 select * into h from public.health_records where id=desired.id and owner_id=auth.uid() and pet_id=r.pet_id for update;
 history_found := found;
 -- Same request after a lost network response: acknowledge without writing again.
 if (to_jsonb(r)-'updated_at')=(to_jsonb(target)-'updated_at') then
  if p_operation='complete' and history_found and (to_jsonb(h)-'created_at')=(to_jsonb(desired)-'created_at') then
   return jsonb_build_object('routine',to_jsonb(r),'record',to_jsonb(h));
  elsif p_operation in ('undo','reopen') and not history_found then
   return jsonb_build_object('routine',to_jsonb(r),'record',null);
  end if;
 end if;
 if to_jsonb(r) <> to_jsonb(expected) then
  raise exception 'Care schedule changed; reload before retrying' using errcode='40001';
 end if;
 if p_operation='reopen' then
  if r.last_done_on is distinct from desired.occurred_on or target.last_done_on is not null
    or target.next_due_on is distinct from desired.occurred_on or target.paused
    or desired.occurred_on > (current_timestamp at time zone 'Pacific/Kiritimati')::date then
   raise exception 'Invalid legacy reopening' using errcode='23514';
  end if;
 elsif p_operation='complete' then
  if r.paused or history_found or desired.kind not in ('vaccine','other')
    or desired.note is null or char_length(desired.note)>5000
    or desired.note not like '例行照護｜%'
    or desired.occurred_on is null or desired.occurred_on < date '1900-01-01'
    or desired.occurred_on > (current_timestamp at time zone 'Pacific/Kiritimati')::date
    or target.last_done_on is distinct from desired.occurred_on then
   raise exception 'Invalid care completion' using errcode='23514';
  end if;
  insert into public.health_records(id,owner_id,pet_id,kind,occurred_on,note,created_at)
   values(desired.id,auth.uid(),r.pet_id,desired.kind,desired.occurred_on,desired.note,coalesce(desired.created_at,current_timestamp)) returning * into h;
 else
  -- Edited history is never removed by an old undo button.
  if not history_found or to_jsonb(h) <> to_jsonb(desired) then
   raise exception 'Completion history changed; undo cancelled' using errcode='40001';
  end if;
  delete from public.health_records where id=h.id and owner_id=auth.uid() and pet_id=r.pet_id;
 end if;
 update public.care_routines set last_done_on=target.last_done_on,next_due_on=target.next_due_on,paused=target.paused,schedule_anchor_on=target.schedule_anchor_on,completion_log=target.completion_log
  where id=r.id and owner_id=auth.uid() returning * into r;
 if not found then raise exception 'Care update denied' using errcode='42501'; end if;
 return jsonb_build_object('routine',to_jsonb(r),'record',case when p_operation='complete' then to_jsonb(h) else null end);
end;
$$;
revoke all on function public.pawdays_routine_transaction(jsonb,jsonb,jsonb,text) from public,anon;
grant execute on function public.pawdays_routine_transaction(jsonb,jsonb,jsonb,text) to authenticated;
notify pgrst,'reload schema';
commit;
