-- H25: keep the observation and its photo links when withdrawing it.
-- Approval required before applying to a live database.
-- The existing observation revision trigger and RLS govern both updates.
begin;
set local lock_timeout = '5s';

alter table public.health_observations
  add column if not exists withdrawn_at timestamptz;

comment on column public.health_observations.withdrawn_at is
  'Null for active observations. Set on withdrawal and clear to restore the same row.';

notify pgrst, 'reload schema';
commit;
