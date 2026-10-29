-- PawDays additive: actual administration clock and delayed dose status.
-- Draft only. Do NOT run against production without a separate owner approval.
-- Does not add policies, does not rewrite family sharing, and does not touch v28.
-- recorded_by stays with the family-sharing patch if that patch is applied elsewhere.
-- Existing taken/skipped rows remain valid. Re-runnable.

alter table public.medication_logs add column if not exists actual_time time;
alter table public.medication_logs add column if not exists actual_note text;

alter table public.medication_logs drop constraint if exists medication_logs_status_check;
alter table public.medication_logs add constraint medication_logs_status_check
  check (status in ('taken', 'skipped', 'delayed'));

alter table public.medication_logs drop constraint if exists medication_logs_actual_note_check;
alter table public.medication_logs add constraint medication_logs_actual_note_check
  check (actual_note is null or char_length(actual_note) <= 200);

alter table public.medication_logs drop constraint if exists medication_logs_skipped_actual_check;
alter table public.medication_logs add constraint medication_logs_skipped_actual_check
  check (status <> 'skipped' or actual_time is null);
