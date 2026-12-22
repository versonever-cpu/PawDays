-- Owner-authorized follow-up: add brushing and preserve fixed month/year origins.
-- No record backfill, RLS, Auth, Storage or billing changes.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';
alter table public.care_routines drop constraint if exists care_routines_kind_check;
alter table public.care_routines add constraint care_routines_kind_check check (kind in ('deworm','heartworm','flea','vaccine','rabies','bath','brush','nail','checkup','dental','custom'));
alter table public.care_routines add column if not exists schedule_anchor_on date;
do $$ begin
 if not exists(select 1 from pg_constraint where conrelid='public.care_routines'::regclass and conname='care_routines_schedule_anchor_check') then
  alter table public.care_routines add constraint care_routines_schedule_anchor_check check (schedule_anchor_on is null or schedule_anchor_on<=next_due_on);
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
 if auth.uid() is null or p_operation not in ('complete','undo') or p_operation is null then
  raise exception 'Invalid care operation' using errcode='42501';
 end if;
 expected := jsonb_populate_record(null::public.care_routines,p_expected);
 target := jsonb_populate_record(expected,p_changes);
 desired := jsonb_populate_record(null::public.health_records,p_record);
 if expected.owner_id is distinct from auth.uid() or desired.owner_id is distinct from auth.uid()
    or desired.pet_id is distinct from expected.pet_id or desired.id is null
    or (p_changes - array['last_done_on','next_due_on','paused','schedule_anchor_on']) <> '{}'::jsonb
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
  elsif p_operation='undo' and not history_found then
   return jsonb_build_object('routine',to_jsonb(r),'record',null);
  end if;
 end if;
 if to_jsonb(r) <> to_jsonb(expected) then
  raise exception 'Care schedule changed; reload before retrying' using errcode='40001';
 end if;
 if p_operation='complete' then
  if r.paused or history_found or desired.kind not in ('vaccine','other')
    or desired.note is null or char_length(desired.note)>5000
    or desired.note not like '例行照護｜%'
    or desired.occurred_on is null or desired.occurred_on < date '1900-01-01'
    or desired.occurred_on > (current_timestamp at time zone 'Pacific/Kiritimati')::date
    or target.last_done_on is distinct from desired.occurred_on then
   raise exception 'Invalid care completion' using errcode='23514';
  end if;
  insert into public.health_records(id,owner_id,pet_id,kind,occurred_on,note)
   values(desired.id,auth.uid(),r.pet_id,desired.kind,desired.occurred_on,desired.note) returning * into h;
 else
  -- Edited history is never removed by an old undo button.
  if not history_found or to_jsonb(h) <> to_jsonb(desired) then
   raise exception 'Completion history changed; undo cancelled' using errcode='40001';
  end if;
  delete from public.health_records where id=h.id and owner_id=auth.uid() and pet_id=r.pet_id;
 end if;
 update public.care_routines set last_done_on=target.last_done_on,next_due_on=target.next_due_on,paused=target.paused,schedule_anchor_on=target.schedule_anchor_on
  where id=r.id and owner_id=auth.uid() returning * into r;
 if not found then raise exception 'Care update denied' using errcode='42501'; end if;
 return jsonb_build_object('routine',to_jsonb(r),'record',case when p_operation='complete' then to_jsonb(h) else null end);
end;
$$;
revoke all on function public.pawdays_routine_transaction(jsonb,jsonb,jsonb,text) from public,anon;
grant execute on function public.pawdays_routine_transaction(jsonb,jsonb,jsonb,text) to authenticated;
notify pgrst,'reload schema';
commit;
