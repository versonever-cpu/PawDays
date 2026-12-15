-- R45 rollback. PREPARED ONLY; needs the same approval as the patch. DELETES every memorial record in the table:
-- export a backup first. The app falls back to refusing post-passing saves in cloud mode (fail closed).
drop table if exists public.memorial_records;
