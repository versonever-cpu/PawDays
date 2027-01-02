-- R45 memorial records (decision: every record dated after a pet's passing date is a memorial record; local + cloud).
-- PREPARED ONLY. NOT APPLIED to any Supabase project.
-- Apply only after a non-author re-verification and Verso's approval; Sonder applies it. Never run against production
-- without that approval. Safe to run twice (idempotent). Rollback: supabase/checks/r45-memorial-records-rollback.sql.
-- Verification (read-only): supabase/checks/r45-memorial-records-verify.sql.
-- Owner-bound RLS identical in shape to 001_init.sql. Family members (shared pets) get no access: memorial records
-- stay private to the pet's owner. Known limit: v45 archived/frozen-share rules are not enforced on this table.
create table if not exists public.memorial_records (
  id uuid primary key default gen_random_uuid(),
  pet_id uuid not null,
  owner_id uuid not null default auth.uid(),
  source_table text not null check (source_table in ('diary_entries','health_records','medications','medication_logs','fund_transactions','walk_sessions','health_observations')),
  occurred_on date not null,
  payload jsonb not null default '{}'::jsonb check (jsonb_typeof(payload) = 'object' and pg_column_size(payload) < 65536),
  created_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade
);
create index if not exists memorial_records_owner_pet_day_idx on public.memorial_records (owner_id, pet_id, occurred_on desc);
alter table public.memorial_records enable row level security;
drop policy if exists memorial_records_select_own on public.memorial_records;
drop policy if exists memorial_records_insert_own on public.memorial_records;
drop policy if exists memorial_records_update_own on public.memorial_records;
drop policy if exists memorial_records_delete_own on public.memorial_records;
create policy memorial_records_select_own on public.memorial_records for select to authenticated using (owner_id = (select auth.uid()));
create policy memorial_records_insert_own on public.memorial_records for insert to authenticated with check (owner_id = (select auth.uid()));
create policy memorial_records_update_own on public.memorial_records for update to authenticated using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
create policy memorial_records_delete_own on public.memorial_records for delete to authenticated using (owner_id = (select auth.uid()));
revoke all on public.memorial_records from anon;
grant select, insert, update, delete on public.memorial_records to authenticated;
