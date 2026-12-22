-- PawDays v35｜毛孩文件（PD-17，APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_pet_documents_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 前置：001_init（pets.unique(id, owner_id)、storage.foldername）。可選：v33（刪除時排入 Storage 清理佇列；需 v33 2026-10-30 版的 bucket_id 欄位）。
-- 設計：docs/PET_DOCUMENTS.md
--
-- 重點：
--  * 文件放在**獨立的私有 bucket** `pawdays-documents`（PDF＋照片、單檔 10 MB）。現有照片 bucket
--    （5 MB、只收圖片）完全不動。
--  * 路徑固定為 <擁有者 uuid>/<自己的毛孩 uuid>/<文件 uuid>.<副檔名>；Storage 政策與資料表檢查都要求
--    第一層是自己、第二層是自己的毛孩。沒有公開網址，App 只能拿短效簽名網址。
--  * pet_documents 一列對應一個檔案；擁有者、毛孩、路徑、格式、大小建立後不可改（只能改名稱、分類、日期、備註）。
--  * 刪除文件或毛孩時，若 v33 已安裝，路徑會自動排入 storage_cleanup_queue；排入佇列不等於檔案已刪。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

-- 1. 私有 bucket ----------------------------------------------------------------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('pawdays-documents', 'pawdays-documents', false, 10485760, array['application/pdf','image/jpeg','image/png','image/webp'])
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists pawdays_doc_file_read on storage.objects;
drop policy if exists pawdays_doc_file_create on storage.objects;
drop policy if exists pawdays_doc_file_delete on storage.objects;
create policy pawdays_doc_file_read on storage.objects for select to authenticated using (
  bucket_id = 'pawdays-documents'
  and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
  and exists (select 1 from public.pets p where p.owner_id = (select auth.uid()) and p.id::text = (storage.foldername(storage.objects.name))[2]));
create policy pawdays_doc_file_create on storage.objects for insert to authenticated with check (
  bucket_id = 'pawdays-documents'
  and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
  and exists (select 1 from public.pets p where p.owner_id = (select auth.uid()) and p.id::text = (storage.foldername(storage.objects.name))[2]));
create policy pawdays_doc_file_delete on storage.objects for delete to authenticated using (
  bucket_id = 'pawdays-documents'
  and (storage.foldername(storage.objects.name))[1] = (select auth.uid())::text
  and exists (select 1 from public.pets p where p.owner_id = (select auth.uid()) and p.id::text = (storage.foldername(storage.objects.name))[2]));
-- 沒有 UPDATE 政策：檔案不可覆寫，換檔＝新文件。

-- 2. 文件資料表 --------------------------------------------------------------------
create table if not exists public.pet_documents (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid(),
  pet_id uuid not null,
  category text not null check (category in ('vaccine','microchip','insurance','checkup','other')),
  title text not null check (title = btrim(title) and char_length(title) between 1 and 60),
  doc_date date,
  note text not null default '' check (char_length(note) <= 500),
  mime_type text not null check (mime_type in ('application/pdf','image/jpeg','image/png','image/webp')),
  size_bytes integer not null check (size_bytes between 1 and 10485760),
  pages integer check (pages between 1 and 2000),
  file_name text not null default '' check (char_length(file_name) <= 120),
  object_path text not null unique,
  revision integer not null default 1,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  foreign key (pet_id, owner_id) references public.pets(id, owner_id) on delete cascade,
  constraint pet_documents_path check (
    object_path = owner_id::text || '/' || pet_id::text || '/' || id::text || '.' ||
      case mime_type when 'application/pdf' then 'pdf' when 'image/jpeg' then 'jpg' when 'image/png' then 'png' else 'webp' end),
  constraint pet_documents_date check (doc_date is null or doc_date <= (now() at time zone 'utc')::date + 1)
);
create index if not exists pet_documents_pet_idx on public.pet_documents(pet_id, owner_id, category);
create index if not exists pet_documents_owner_idx on public.pet_documents(owner_id);

-- 身分與檔案欄位不可改；可改的欄位每次修改都把 revision +1（給前端做「內容已被別處修改」的檢查）。
create or replace function public.pawdays_pet_documents_guard()
returns trigger language plpgsql security invoker set search_path = '' as $$
begin
  if new.id <> old.id or new.owner_id <> old.owner_id or new.pet_id <> old.pet_id or new.object_path <> old.object_path
     or new.mime_type <> old.mime_type or new.size_bytes <> old.size_bytes or new.pages is distinct from old.pages
     or new.file_name <> old.file_name or new.created_at <> old.created_at then
    raise exception 'Document file and owner cannot change; add a new document instead' using errcode = '42501';
  end if;
  new.revision := old.revision + 1;
  new.updated_at := now();
  return new;
end$$;
revoke all on function public.pawdays_pet_documents_guard() from public, anon, authenticated;
drop trigger if exists pawdays_pet_documents_guard on public.pet_documents;
create trigger pawdays_pet_documents_guard before update on public.pet_documents
  for each row execute function public.pawdays_pet_documents_guard();

-- 刪除時排入 v33 清理佇列（沒有安裝 v33 就不做事）。definer：連帶刪除（刪毛孩）時也要能寫佇列。
create or replace function public.pawdays_queue_document_cleanup()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if to_regclass('public.storage_cleanup_queue') is not null then
    execute 'insert into public.storage_cleanup_queue(object_path, owner_id, reason, bucket_id) values ($1, $2, $3, $4) on conflict (object_path) do nothing'
      using old.object_path, old.owner_id, 'document_deleted', 'pawdays-documents';
  end if;
  return old;
end$$;
revoke all on function public.pawdays_queue_document_cleanup() from public, anon, authenticated;
drop trigger if exists pawdays_pet_documents_cleanup on public.pet_documents;
create trigger pawdays_pet_documents_cleanup after delete on public.pet_documents
  for each row execute function public.pawdays_queue_document_cleanup();

alter table public.pet_documents enable row level security;
do $$
declare c text;
begin
  foreach c in array array['select','insert','update','delete'] loop
    if not exists (select 1 from pg_policies where schemaname='public' and tablename='pet_documents' and policyname='pet_documents_'||c||'_own') then
      if c = 'insert' then
        execute 'create policy pet_documents_insert_own on public.pet_documents for insert to authenticated with check (owner_id = (select auth.uid()))';
      elsif c = 'update' then
        execute 'create policy pet_documents_update_own on public.pet_documents for update to authenticated using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()))';
      else
        execute format('create policy %I on public.pet_documents for %s to authenticated using (owner_id = (select auth.uid()))', 'pet_documents_'||c||'_own', c);
      end if;
    end if;
  end loop;
end$$;
-- Supabase 預設會把新表 ALL（含 TRUNCATE）給 anon/authenticated；先全部收回再明確授權。
revoke all on public.pet_documents from public, anon, authenticated;
grant select, insert, update, delete on public.pet_documents to authenticated;
commit;

-- 回滾（檔案仍在 bucket 時，先處理清理佇列或匯出，否則檔案會變孤兒）：
-- begin;
-- drop trigger if exists pawdays_pet_documents_cleanup on public.pet_documents;
-- drop trigger if exists pawdays_pet_documents_guard on public.pet_documents;
-- drop function if exists public.pawdays_queue_document_cleanup();
-- drop function if exists public.pawdays_pet_documents_guard();
-- drop table if exists public.pet_documents;
-- drop policy if exists pawdays_doc_file_read on storage.objects;
-- drop policy if exists pawdays_doc_file_create on storage.objects;
-- drop policy if exists pawdays_doc_file_delete on storage.objects;
-- commit;  -- bucket 需在清空後由管理端刪除
