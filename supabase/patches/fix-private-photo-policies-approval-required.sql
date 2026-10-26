-- PawDays security patch: fix owner-bound private photo access.
-- PREPARED ONLY. DO NOT APPLY WITHOUT PROJECT OWNER APPROVAL.
-- Existing storage policy resolves unqualified "name" to public.pets.name
-- inside its EXISTS subquery. A normal pet name has no path segment [2],
-- therefore valid authenticated photo operations are denied.
-- This patch explicitly qualifies storage.objects.name.
-- Narrow scope: the pawdays-private bucket only; no existing images or rows touched.
begin;

drop policy if exists pawdays_file_read on storage.objects;
drop policy if exists pawdays_file_create on storage.objects;
drop policy if exists pawdays_file_delete on storage.objects;

create policy pawdays_file_read on storage.objects
  for select to authenticated
  using (
    bucket_id = 'pawdays-private'
    and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
    and exists (
      select 1 from public.pets p
      where p.owner_id = (select auth.uid())
        and p.id::text = (storage.foldername(storage.objects.name))[2]
    )
  );

create policy pawdays_file_create on storage.objects
  for insert to authenticated
  with check (
    bucket_id = 'pawdays-private'
    and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
    and exists (
      select 1 from public.pets p
      where p.owner_id = (select auth.uid())
        and p.id::text = (storage.foldername(storage.objects.name))[2]
    )
  );

create policy pawdays_file_delete on storage.objects
  for delete to authenticated
  using (
    bucket_id = 'pawdays-private'
    and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
    and exists (
      select 1 from public.pets p
      where p.owner_id = (select auth.uid())
        and p.id::text = (storage.foldername(storage.objects.name))[2]
    )
  );

commit;

-- Post-approval verification (read-only):
-- select policyname, cmd, qual, with_check
-- from pg_policies
-- where schemaname='storage' and tablename='objects'
--   and policyname like 'pawdays_file_%'
-- order by policyname;
