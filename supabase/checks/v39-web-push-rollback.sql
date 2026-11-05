-- PawDays v39 背景推播｜回滾草稿（APPROVAL REQUIRED，只在持有人明確同意後於正式庫執行）
-- 用途：v39 套用後若要完全撤掉背景推播。會刪除：
--   - 排程 pawdays-push-dispatch（若有 pg_cron）
--   - public.push_subscriptions（各裝置的推播訂閱；使用者需在 App 重新開啟通知）
--   - public.push_reminders（待發送的提醒排程；App 下次同步會重建，若 v39 已撤則不再建立）
--   - pawdays_private.push_config（VAPID 金鑰與排程密鑰；重新套用 v39 會產生新的密鑰與金鑰，舊訂閱全部失效）
--   - 5 個 RPC：pawdays_push_register／replace／public_key／config／set_vapid
-- 不會動：pets、任何紀錄表、record_archive、v28 共享、v40 快照函式、pg_cron／pg_net 擴充本身。
-- 測試：tests/check_web_push_pglite.mjs（套用→回滾→確認只剩 v39 以外物件→再套用）。
-- 步驟一（唯讀，先看會刪多少）：
--   select (select count(*) from public.push_subscriptions) devices, (select count(*) from public.push_reminders) pending;
-- 步驟二：執行本檔。整段在單一交易內，任何一步失敗就全部不生效。

begin;

do $pre$
declare devices bigint := 0; pending bigint := 0;
begin
  if to_regclass('public.push_subscriptions') is not null then execute 'select count(*) from public.push_subscriptions' into devices; end if;
  if to_regclass('public.push_reminders') is not null then execute 'select count(*) from public.push_reminders' into pending; end if;
  raise notice 'PAWDAYS_V39_ROLLBACK devices=% pending=%', devices, pending;
end $pre$;

do $c$ begin
  if exists (select 1 from pg_namespace where nspname = 'cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-push-dispatch';
  end if;
end $c$;

drop function if exists public.pawdays_push_register(text, text, text, text, text);
drop function if exists public.pawdays_push_replace(jsonb);
drop function if exists public.pawdays_push_public_key();
drop function if exists public.pawdays_push_config();
drop function if exists public.pawdays_push_set_vapid(text, jsonb);
drop table if exists public.push_reminders;
drop table if exists public.push_subscriptions;
drop table if exists pawdays_private.push_config;

-- 只在 pawdays_private 已經沒有任何其他物件時才移除這個 schema（避免誤刪日後其他功能的私有表）。
do $r$ begin
  if to_regnamespace('pawdays_private') is not null
     and not exists (select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'pawdays_private')
     and not exists (select 1 from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'pawdays_private')
     and not exists (select 1 from pg_type t join pg_namespace n on n.oid = t.typnamespace where n.nspname = 'pawdays_private' and t.typtype <> 'b')
  then drop schema pawdays_private; end if;
end $r$;

commit;

-- 回滾後：App 的「背景通知」會顯示伺服器尚未開通；push-dispatch Edge Function 呼叫會回 500（找不到設定），
-- 可在 Supabase 後台停用或刪除該 Function。
