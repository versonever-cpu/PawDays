-- R45 read-only verification. Changes nothing. Expect: rls_enabled = true and exactly the four *_own policies,
-- each for role authenticated and each comparing owner_id with auth.uid().
select c.relrowsecurity as rls_enabled from pg_class c join pg_namespace n on n.oid = c.relnamespace
 where n.nspname = 'public' and c.relname = 'memorial_records';
select policyname, cmd, roles, qual, with_check from pg_policies
 where schemaname = 'public' and tablename = 'memorial_records' order by policyname;
