-- PawDays v29 完成紀錄保留｜正式庫與 repo 一致性檢查（唯讀；不改資料、不讀任何使用者資料）
-- 比對 6 個 v29 函式的程式本體（去掉註解與空白後的 md5）、security invoker、anon 不可呼叫，以及兩張表的 RLS。
-- 預期值來自 supabase/patches/v29-record-archive-approval-required.sql，由 tests/check_record_archive_pglite.mjs
-- 在 PGlite 重新計算並比對；2026-11-06 讀正式庫結果完全相同。任何一列 ok = false 代表正式庫與 repo 不一致。
with expected(proname, body_md5) as (values
  ('pawdays_restore_archived','69a309513eeced106abd47f69b18fa1a'),
  ('pawdays_retention_assert_pet','076f1991fd327ebc82a6448a05de58e6'),
  ('pawdays_retention_candidates','cfa810e6fdb67f0d84a22e9bf5d0f57b'),
  ('pawdays_retention_preview','adaf07ef4c0ae913c3848f2a1e01d12e'),
  ('pawdays_run_retention','e077b7cdb0251b1035d1cb6f8a3c1c5a'),
  ('pawdays_save_retention','0ad14e9f2b9904f2163cdf47a6f42f37')),
actual as (
  select p.proname, p.prosecdef, has_function_privilege('anon', p.oid, 'execute') anon_exec,
         md5(regexp_replace(regexp_replace(p.prosrc, '--[^\n]*', '', 'g'), '\s+', '', 'g')) body_md5
    from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public')
select 'function ' || e.proname item,
       coalesce(a.body_md5 = e.body_md5 and not a.prosecdef and not a.anon_exec, false) ok,
       case when a.proname is null then '未安裝' when a.body_md5 <> e.body_md5 then '程式本體與 repo 不同'
            when a.prosecdef then '應為 security invoker' when a.anon_exec then 'anon 不應可呼叫' end detail
  from expected e left join actual a on a.proname = e.proname
union all
select 'table ' || t, coalesce((select c.relrowsecurity from pg_class c join pg_namespace n on n.oid = c.relnamespace
                                 where n.nspname = 'public' and c.relname = t), false), null
  from unnest(array['record_archive','completed_record_retention']) t
order by 1;
