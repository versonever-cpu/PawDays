-- PawDays V2 — Supabase PostgreSQL baseline schema (2026-10-26).
-- Run once in a NEW Supabase project's SQL Editor. NOT designed as an idempotent migration.
-- All personal records are strictly scoped to the authenticated account; family sharing comes later.
-- Never embed a service_role/secret key in client-side code.

create extension if not exists pgcrypto;

create table public.pets (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  name text not null check (char_length(trim(name)) between 1 and 60),
  species text not null check (species in ('cat','dog')),
  joined_on date not null,
  birthday date,
  fund_target_minor bigint not null default 1000000 check (fund_target_minor >= 0),
  created_at timestamptz not null default now(),
  unique(id, owner_id)
);
create index pets_owner_id_idx on public.pets(owner_id);

create table public.diary_entries (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  occurred_on date not null,
  mood text not null default 'happy' check (mood in ('happy','calm','playful','tired','other')),
  note text not null check (char_length(trim(note)) > 0 and char_length(note) <= 5000),
  created_at timestamptz not null default now(),
  foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade
);
create index diary_pet_date_idx on public.diary_entries(owner_id,pet_id,occurred_on desc);

create table public.health_records (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  kind text not null check (kind in ('visit','weight','vaccine','test','other')),
  occurred_on date not null,
  note text not null check (char_length(trim(note)) > 0 and char_length(note) <= 5000),
  weight_kg numeric(6,2) check (weight_kg > 0 and weight_kg < 500),
  created_at timestamptz not null default now(),
  foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade
);
create index health_pet_date_idx on public.health_records(owner_id,pet_id,occurred_on desc);

create table public.medications (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  name text not null check (char_length(trim(name)) between 1 and 200),
  instructions text not null default '' check (char_length(instructions) <= 2000),
  reminder_time time without time zone,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade
);
create index medications_owner_pet_idx on public.medications(owner_id,pet_id);

create table public.medication_logs (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  medication_id uuid not null references public.medications(id) on delete cascade,
  dose_on date not null,
  status text not null check (status in ('taken','skipped')),
  created_at timestamptz not null default now(),
  unique(medication_id,dose_on),
  foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade
);
-- Ensures that a medication log cannot point to another owner's medication.
alter table public.medications add constraint meds_identity_uq unique (id,pet_id,owner_id);
alter table public.medication_logs add constraint logs_meds_owner_fk foreign key(medication_id,pet_id,owner_id) references public.medications(id,pet_id,owner_id) on delete cascade;
create index med_logs_owner_pet_idx on public.medication_logs(owner_id,pet_id,dose_on desc);

create table public.fund_transactions (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  kind text not null check (kind in ('deposit','expense')),
  amount_minor bigint not null check (amount_minor > 0 and amount_minor <= 99999999999),
  note text not null check (char_length(trim(note)) between 1 and 300),
  occurred_on date not null,
  created_at timestamptz not null default now(),
  foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade
);
create index fund_pet_date_idx on public.fund_transactions(owner_id,pet_id,occurred_on desc);

create table public.walk_sessions (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  started_at timestamptz not null,
  ended_at timestamptz not null check (ended_at >= started_at),
  duration_seconds integer not null check (duration_seconds between 1 and 86400),
  created_at timestamptz not null default now(),
  foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade
);
create index walks_pet_date_idx on public.walk_sessions(owner_id,pet_id,started_at desc);

create table public.media_assets (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  diary_id uuid,
  object_path text not null unique,
  constraint media_path_owner_check check (object_path like owner_id::text || '/' || pet_id::text || '/%'),
  mime_type text not null check (mime_type in ('image/jpeg','image/png','image/webp')),
  size_bytes integer not null check (size_bytes between 1 and 5242880),
  created_at timestamptz not null default now(),
  foreign key(pet_id,owner_id) references public.pets(id,owner_id) on delete cascade
);
alter table public.diary_entries add constraint diary_identity_uq unique (id,pet_id,owner_id);
alter table public.media_assets add constraint media_diary_fk foreign key(diary_id,pet_id,owner_id) references public.diary_entries(id,pet_id,owner_id) on delete cascade;
create index media_owner_pet_idx on public.media_assets(owner_id,pet_id,created_at desc);

-- Strict one-user ownership for V2; never use permissive 'true' policies.
do $$
declare t text;
begin
  foreach t in array array['pets','diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','media_assets'] loop
    execute format('alter table public.%I enable row level security',t);
    execute format('create policy %I on public.%I for select to authenticated using (owner_id = (select auth.uid()))',t||'_select_own',t);
    execute format('create policy %I on public.%I for insert to authenticated with check (owner_id = (select auth.uid()))',t||'_insert_own',t);
    execute format('create policy %I on public.%I for update to authenticated using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()))',t||'_update_own',t);
    execute format('create policy %I on public.%I for delete to authenticated using (owner_id = (select auth.uid()))',t||'_delete_own',t);
    execute format('revoke all on public.%I from anon',t);
    execute format('grant select,insert,update,delete on public.%I to authenticated',t);
  end loop;
end $$;

-- Storage rules: object path = <authenticated-user-uuid>/<owned-pet-uuid>/<random-uuid>.<ext>
-- Bucket is private; authenticated clients receive only temporary signed URLs.
insert into storage.buckets (id,name,public,file_size_limit,allowed_mime_types)
values ('pawdays-private','pawdays-private',false,5242880,array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set public=false,file_size_limit=excluded.file_size_limit,allowed_mime_types=excluded.allowed_mime_types;

create policy pawdays_file_read on storage.objects for select to authenticated using (
  bucket_id='pawdays-private'
  and (storage.foldername(name))[1]=(select auth.uid())::text
  and exists (select 1 from public.pets p where p.owner_id=(select auth.uid()) and p.id::text=(storage.foldername(name))[2])
);
create policy pawdays_file_create on storage.objects for insert to authenticated with check (
  bucket_id='pawdays-private'
  and (storage.foldername(name))[1]=(select auth.uid())::text
  and exists (select 1 from public.pets p where p.owner_id=(select auth.uid()) and p.id::text=(storage.foldername(name))[2])
);
create policy pawdays_file_delete on storage.objects for delete to authenticated using (
  bucket_id='pawdays-private'
  and (storage.foldername(name))[1]=(select auth.uid())::text
  and exists (select 1 from public.pets p where p.owner_id=(select auth.uid()) and p.id::text=(storage.foldername(name))[2])
);
-- No storage UPDATE policy: uploads must use unique keys, not overwrite objects.

-- IMPORTANT: user deletion / pet deletion does NOT automatically remove Storage bytes.
-- Production needs a privileged, audited cleanup job / Edge Function before releasing broadly.
