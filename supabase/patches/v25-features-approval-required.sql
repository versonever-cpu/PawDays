-- PawDays V2.5 — additive, backward-compatible schema patch.  ⚠️ OWNER APPROVAL REQUIRED BEFORE APPLYING.
-- * Every new column is nullable or has a default: the current V2.4 app and existing rows keep working.
-- * Re-runnable (IF NOT EXISTS / existence checks). Wrapped in one transaction.
-- * No data is deleted or rewritten; existing walk rows become activity_type='walk' through the column default.
-- * Until applied, the V2.5 app detects the missing columns and hides cloud-only V2.5 inputs
--   (guest/local mode has every V2.5 feature).
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create or replace function pg_temp.add_check(tbl regclass, name text, expr text) returns void language plpgsql as $$
begin
  if not exists (select 1 from pg_constraint where conrelid = tbl and conname = name) then
    execute format('alter table %s add constraint %I check (%s)', tbl, name, expr);
  end if;
end $$;

-- 1. Activity (walk / play / other) — reuse walk_sessions so old rows remain walks
alter table public.walk_sessions
  add column if not exists activity_type text not null default 'walk',
  add column if not exists entry_mode text not null default 'timer',
  add column if not exists note text not null default '';
select pg_temp.add_check('public.walk_sessions', 'walk_sessions_activity_type_check', $$activity_type in ('walk','play','other')$$);
select pg_temp.add_check('public.walk_sessions', 'walk_sessions_entry_mode_check', $$entry_mode in ('timer','manual')$$);
select pg_temp.add_check('public.walk_sessions', 'walk_sessions_note_check', $$char_length(note) <= 500$$);

-- 2. Vet visit: next appointment + clinic contact
alter table public.health_records
  add column if not exists next_visit_at timestamptz,
  add column if not exists clinic_name text,
  add column if not exists clinic_phone text;
select pg_temp.add_check('public.health_records', 'health_records_clinic_name_check', $$clinic_name is null or char_length(clinic_name) <= 100$$);
select pg_temp.add_check('public.health_records', 'health_records_clinic_phone_check', $$clinic_phone is null or clinic_phone ~ '^[0-9+()#* -]{3,30}$'$$);

-- 3. Medication schedule (reminder_time stays = first daily time, for V2.4 compatibility)
alter table public.medications
  add column if not exists dose text not null default '',
  add column if not exists start_on date,
  add column if not exists end_on date,
  add column if not exists repeat_kind text not null default 'daily',
  add column if not exists repeat_interval smallint not null default 1,
  add column if not exists weekdays smallint[],
  add column if not exists dose_times time[],
  add column if not exists alarm_offsets smallint[] not null default '{0}';
select pg_temp.add_check('public.medications', 'medications_dose_check', $$char_length(dose) <= 100$$);
select pg_temp.add_check('public.medications', 'medications_repeat_kind_check', $$repeat_kind in ('daily','every_n_days','weekly','once')$$);
select pg_temp.add_check('public.medications', 'medications_repeat_interval_check', $$repeat_interval between 1 and 30$$);
select pg_temp.add_check('public.medications', 'medications_dates_check', $$end_on is null or start_on is null or end_on >= start_on$$);
select pg_temp.add_check('public.medications', 'medications_weekdays_check', $$weekdays is null or (weekdays <@ '{1,2,3,4,5,6,7}'::smallint[] and cardinality(weekdays) between 1 and 7)$$);
select pg_temp.add_check('public.medications', 'medications_dose_times_check', $$dose_times is null or cardinality(dose_times) between 1 and 6$$);
select pg_temp.add_check('public.medications', 'medications_alarm_offsets_check', $$cardinality(alarm_offsets) <= 2 and 0 <= all (alarm_offsets) and 10080 >= all (alarm_offsets)$$);
select pg_temp.add_check('public.medications', 'medications_schedule_shape_check', $$(repeat_kind = 'daily' or start_on is not null) and (repeat_kind <> 'every_n_days' or repeat_interval >= 2) and (repeat_kind <> 'weekly' or (weekdays is not null and cardinality(weekdays) > 0))$$);
select pg_temp.add_check('public.medications', 'medications_time_values_check', $$dose_times is null or (cardinality(dose_times) <= 3 and array_position(dose_times, null) is null)$$);
select pg_temp.add_check('public.medications', 'medications_alarm_values_check', $$cardinality(alarm_offsets) between 1 and 2 and array_position(alarm_offsets, null) is null$$);

-- Keep old daily logs (NULL time) as historical records, without attributing them to every dose.
-- New clients log each scheduled time. NULLS NOT DISTINCT retains the old one-daily-log guarantee.
alter table public.medication_logs add column if not exists dose_time time;
alter table public.medication_logs drop constraint if exists medication_logs_medication_id_dose_on_key;
create unique index if not exists medication_logs_dose_slot_uq
  on public.medication_logs (medication_id, dose_on, dose_time) nulls not distinct;

-- 4. Pet profile: photo avatar (= one of the pet's own album photos) + vet-prep / handoff fields
alter table public.pets
  add column if not exists breed text not null default '',
  add column if not exists sex text,
  add column if not exists neutered boolean,
  add column if not exists microchip_no text,
  add column if not exists allergies text not null default '',
  add column if not exists care_notes text not null default '',
  add column if not exists avatar_media_id uuid;
select pg_temp.add_check('public.pets', 'pets_sex_check', $$sex is null or sex in ('male','female')$$);
select pg_temp.add_check('public.pets', 'pets_breed_check', $$char_length(breed) <= 80$$);
select pg_temp.add_check('public.pets', 'pets_microchip_check', $$microchip_no is null or microchip_no ~ '^[0-9]{10,15}$'$$);
select pg_temp.add_check('public.pets', 'pets_allergies_check', $$char_length(allergies) <= 500$$);
select pg_temp.add_check('public.pets', 'pets_care_notes_check', $$char_length(care_notes) <= 2000$$);
-- The avatar must be a photo of THIS pet owned by THIS user; deleting the photo clears only the avatar.
do $$ begin
  if not exists (select 1 from pg_constraint where conrelid = 'public.media_assets'::regclass and conname = 'media_identity_uq') then
    alter table public.media_assets add constraint media_identity_uq unique (id, pet_id, owner_id);
  end if;
  if not exists (select 1 from pg_constraint where conrelid = 'public.pets'::regclass and conname = 'pets_avatar_media_fk') then
    alter table public.pets add constraint pets_avatar_media_fk
      foreign key (avatar_media_id, id, owner_id) references public.media_assets (id, pet_id, owner_id)
      on delete set null (avatar_media_id);
  end if;
end $$;

create index if not exists pets_avatar_media_idx on public.pets (avatar_media_id, id, owner_id);

commit;

