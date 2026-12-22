-- v44 回滾（只在站長要求時執行）
do $$ begin if exists (select 1 from pg_extension where extname = 'pg_cron') then
  perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-push-housekeeping'; end if; end $$;
begin;
drop trigger if exists pet_members_push_cleanup on public.pet_members;
drop function if exists public.pawdays_member_push_cleanup();
drop function if exists pawdays_private.push_housekeeping();
drop index if exists public.push_reminders_sent_idx;
commit;
