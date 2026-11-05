-- PawDays v39／v40 套用後檢查（唯讀；可在 Supabase SQL Editor 直接執行，不改任何資料）
-- 每列一項檢查：ok = true 才算通過；detail 不會輸出任何密鑰或使用者資料。
-- 尚未套用的版本，該版本的列會是 ok = false（detail 標「未安裝」），屬正常。
-- 測試：tests/check_web_push_pglite.mjs、tests/check_archive_snapshot_pglite.mjs。
with
fn(sig) as (values ('public.pawdays_push_register(text,text,text,text,text)'),('public.pawdays_push_replace(jsonb)'),
  ('public.pawdays_push_public_key()'),('public.pawdays_push_config()'),('public.pawdays_push_set_vapid(text,jsonb)'),
  ('public.pawdays_backup_snapshot(uuid)')),
f as (select sig, to_regprocedure(sig) oid from fn),
installed as (select bool_and(oid is not null) filter (where sig like '%push%') v39, bool_and(oid is not null) filter (where sig like '%snapshot%') v40 from f),
checks(item, ok, detail) as (
  select 'v39 tables present with RLS',
         coalesce((select bool_and(c.relrowsecurity) and count(*) = 2 from pg_class c join pg_namespace n on n.oid = c.relnamespace
                   where n.nspname = 'public' and c.relname in ('push_subscriptions','push_reminders')), false),
         case when (select v39 from installed) then '2 tables' else '未安裝' end
  union all
  select 'v39 functions present', (select v39 from installed), (select string_agg(sig, ', ') from f where sig like '%push%' and oid is null)
  union all
  select 'v39 anon cannot call any push function',
         coalesce((select bool_and(not has_function_privilege('anon', oid, 'execute')) from f where sig like '%push%' and oid is not null) and (select v39 from installed), false), null
  union all
  select 'v39 signed-in users: register/replace/public_key only',
         coalesce((select v39 from installed)
           and has_function_privilege('authenticated', to_regprocedure('public.pawdays_push_register(text,text,text,text,text)'), 'execute')
           and has_function_privilege('authenticated', to_regprocedure('public.pawdays_push_replace(jsonb)'), 'execute')
           and has_function_privilege('authenticated', to_regprocedure('public.pawdays_push_public_key()'), 'execute')
           and not has_function_privilege('authenticated', to_regprocedure('public.pawdays_push_config()'), 'execute')
           and not has_function_privilege('authenticated', to_regprocedure('public.pawdays_push_set_vapid(text,jsonb)'), 'execute'), false), null
  union all
  select 'v39 private config present, schema closed to app roles',
         case when to_regnamespace('pawdays_private') is null or to_regclass('pawdays_private.push_config') is null then false
              else not has_schema_privilege('authenticated', 'pawdays_private', 'usage')
                   and not has_schema_privilege('anon', 'pawdays_private', 'usage') end, null
  union all
  select 'v39 reminder kinds include visit and anniversary',
         coalesce((select pg_get_constraintdef(oid) like '%visit%' and pg_get_constraintdef(oid) like '%anniversary%'
                   from pg_constraint where conrelid = to_regclass('public.push_reminders') and contype = 'c' and pg_get_constraintdef(oid) like '%kind%' limit 1), false), null
  union all
  select 'v39 dispatch schedule (pg_cron)',
         coalesce(to_regnamespace('cron') is not null and to_regclass('cron.job') is not null, false),
         case when to_regnamespace('cron') is null then '此環境沒有 pg_cron（正式 Supabase 應為 true）' end
  union all
  select 'v40 snapshot function present', coalesce((select v40 from installed), false), case when not coalesce((select v40 from installed), false) then '未安裝' end
  union all
  select 'v40 runs as caller (security invoker, stable)',
         coalesce((select not p.prosecdef and p.provolatile = 's' from pg_proc p where p.oid = to_regprocedure('public.pawdays_backup_snapshot(uuid)')), false), null
  union all
  select 'v40 anon cannot call, signed-in users can',
         coalesce((select v40 from installed)
           and not has_function_privilege('anon', to_regprocedure('public.pawdays_backup_snapshot(uuid)'), 'execute')
           and has_function_privilege('authenticated', to_regprocedure('public.pawdays_backup_snapshot(uuid)'), 'execute'), false), null
)
select item, ok, detail from checks;
