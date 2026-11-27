-- 草稿，未套用，套用前需站長核准
-- PawDays v44｜推播補強（建立在已套用的 v39 之上；規格見 docs/SPEC_FAMILY_SHARING_PUSH.md）
-- 內容：
--   1. 家人被移除或自己退出時，立刻刪掉他對這隻毛孩「還沒送出」的提醒（目前 push-dispatch 只是略過，列會一直留著）。
--   2. pawdays_private.push_housekeeping()：
--        * 刪除已送出超過 30 天的提醒；
--        * 刪除錯過發送時段（fire_at 超過 1 天仍未送）的提醒；
--        * 刪除連續失敗 ≥ 20 次、且 30 天內沒有成功送達的裝置。
--   3. pg_cron 每天 03:17（UTC）執行一次清理。
-- 不改既有表、欄位、政策或資料；可重複執行；底部附回滾。
-- 前置：v28（pet_members）、v39（push_reminders、push_subscriptions、pawdays_private）。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 清理用的部分索引（只涵蓋已送出的列）
create index if not exists push_reminders_sent_idx on public.push_reminders(sent_at) where sent_at is not null;

create or replace function public.pawdays_member_push_cleanup()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  delete from public.push_reminders
   where owner_id = old.member_id and pet_id = old.pet_id and sent_at is null;
  return old;
end $$;
revoke all on function public.pawdays_member_push_cleanup() from public, anon, authenticated;

drop trigger if exists pet_members_push_cleanup on public.pet_members;
create trigger pet_members_push_cleanup after delete on public.pet_members
  for each row execute function public.pawdays_member_push_cleanup();

create or replace function pawdays_private.push_housekeeping()
returns jsonb language plpgsql security definer set search_path = ''
as $$
declare r_sent int; r_missed int; s_dead int;
begin
  delete from public.push_reminders where sent_at is not null and sent_at < now() - interval '30 days';
  get diagnostics r_sent = row_count;
  delete from public.push_reminders where sent_at is null and fire_at < now() - interval '1 day';
  get diagnostics r_missed = row_count;
  delete from public.push_subscriptions
   where fail_count >= 20 and coalesce(last_sent_at, created_at) < now() - interval '30 days';
  get diagnostics s_dead = row_count;
  return jsonb_build_object('sent', r_sent, 'missed', r_missed, 'devices', s_dead);
end $$;
revoke all on function pawdays_private.push_housekeeping() from public, anon, authenticated;

commit;

-- 排程（只在 Supabase 執行；沒有 pg_cron 的測試環境自動略過）
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-push-housekeeping';
    perform cron.schedule('pawdays-push-housekeeping', '17 3 * * *', 'select pawdays_private.push_housekeeping()');
  end if;
end $$;

-- 回滾：
-- do $$ begin if exists (select 1 from pg_extension where extname = 'pg_cron') then
--   perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-push-housekeeping'; end if; end $$;
-- begin;
-- drop trigger if exists pet_members_push_cleanup on public.pet_members;
-- drop function if exists public.pawdays_member_push_cleanup();
-- drop function if exists pawdays_private.push_housekeeping();
-- drop index if exists public.push_reminders_sent_idx;
-- commit;
