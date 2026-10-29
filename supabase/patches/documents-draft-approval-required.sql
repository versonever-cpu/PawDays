-- PawDays PD-17 documents. DRAFT ONLY.
-- 未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 本檔不建立公開 bucket、不發可猜連結、不授予 anon／public，也不修改既有照片政策。
-- 本機 App 目前只把檔案留在裝置；即使日後套用此草案，也還沒有客戶端上傳程式。
-- 家庭共享閱讀條款先留在註解，等 PD-13 的 pet_members／pawdays_pet_role 接通後再改政策。
-- 既有 pawdays-private bucket 仍只允許圖片且單檔 5 MB。PDF／純文字要實際上傳前，須另一次獲准放寬 bucket，本檔不改 bucket。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.pet_documents (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid(),
  pet_id uuid not null,
  category text not null check (category in ('vaccine','chip','insurance','checkup','other')),
  title text not null check (char_length(btrim(title)) between 1 and 80),
  note text not null default '' check (char_length(note) <= 500),
  document_on date,
  original_name text not null default '' check (char_length(original_name) <= 120),
  mime_type text not null check (mime_type in ('application/pdf','image/jpeg','image/png','image/webp','text/plain')),
  byte_size integer not null check (byte_size > 0 and byte_size <= 8388608),
  page_count integer not null default 1 check (page_count between 1 and 200),
  storage_path text not null check (
    storage_path !~* 'https?://'
    and storage_path !~ '\.\.'
    and storage_path ~ '^[0-9a-f-]{36}/documents/[0-9a-f-]{36}/[0-9a-f-]{36}\.(pdf|jpg|png|webp|txt)$'
  ),
  visibility text not null default 'owner' check (visibility in ('owner','household')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade
);
create index if not exists pet_documents_owner_pet_idx on public.pet_documents(owner_id, pet_id);

alter table public.pet_documents enable row level security;
revoke all on public.pet_documents from public, anon;
grant select, insert, update, delete on public.pet_documents to authenticated;

create policy pawdays_document_owner_select on public.pet_documents
  for select to authenticated
  using (owner_id = (select auth.uid()));
create policy pawdays_document_owner_insert on public.pet_documents
  for insert to authenticated
  with check (owner_id = (select auth.uid()));
create policy pawdays_document_owner_update on public.pet_documents
  for update to authenticated
  using (owner_id = (select auth.uid()))
  with check (owner_id = (select auth.uid()));
create policy pawdays_document_owner_delete on public.pet_documents
  for delete to authenticated
  using (owner_id = (select auth.uid()));

-- Storage object path (future, not used by the current local client):
--   {owner_uuid}/documents/{pet_uuid}/{document_uuid}.{ext}
-- folder [2] is the literal "documents", so existing photo policies (folder [2] = pet id) do not match.
create policy pawdays_document_file_read on storage.objects
  for select to authenticated
  using (
    bucket_id = 'pawdays-private'
    and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
    and (storage.foldername(storage.objects.name))[2] = 'documents'
    and exists (
      select 1 from public.pet_documents d
      where d.owner_id = (select auth.uid())
        and d.storage_path = storage.objects.name
        and d.visibility = 'owner'
    )
  );
create policy pawdays_document_file_create on storage.objects
  for insert to authenticated
  with check (
    bucket_id = 'pawdays-private'
    and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
    and (storage.foldername(storage.objects.name))[2] = 'documents'
    and exists (
      select 1 from public.pet_documents d
      where d.owner_id = (select auth.uid())
        and d.storage_path = storage.objects.name
        and d.visibility = 'owner'
    )
  );
create policy pawdays_document_file_delete on storage.objects
  for delete to authenticated
  using (
    bucket_id = 'pawdays-private'
    and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
    and (storage.foldername(storage.objects.name))[2] = 'documents'
    and exists (
      select 1 from public.pet_documents d
      where d.owner_id = (select auth.uid())
        and d.storage_path = storage.objects.name
    )
  );

commit;

-- PD-13 follow-up (NOT created above). After pet_members exists, owner-only SELECT can be
-- replaced so visibility = 'household' is readable by that pet's viewer/caregiver, and
-- visibility = 'owner' stays owner-only. Do not grant anon. Do not add a public bucket policy.
-- Sketch:
--   owner_id = auth.uid()
--   OR (
--     visibility = 'household'
--     AND EXISTS (
--       SELECT 1 FROM public.pet_members m
--       WHERE m.pet_id = pet_documents.pet_id AND m.member_id = auth.uid()
--     )
--   )
-- The local app refuses visibility other than 'owner' until that change is applied and tested.
