-- PawDays v41：毛孩文件到期日（Claude，2026-11-09）
-- 狀態：站長 2026-11-09 19:1x 授權「授權套用 v41，雲端保存」。需先套用 v35（pet_documents）。
-- 只新增一個可留空的欄位，不改任何舊資料、不改 RLS；舊文件 expires_on 為 null（不提醒）。
-- 測試：tests/check_document_expiry_pglite.mjs。
begin;
alter table public.pet_documents add column if not exists expires_on date;
do $$ begin
  if not exists (select 1 from pg_constraint where conrelid = 'public.pet_documents'::regclass and conname = 'pet_documents_expiry') then
    alter table public.pet_documents add constraint pet_documents_expiry check (
      expires_on is null or (expires_on between date '1990-01-01' and date '2200-12-31' and (doc_date is null or expires_on >= doc_date)));
  end if;
end $$;
create index if not exists pet_documents_expiry_idx on public.pet_documents(owner_id, expires_on) where expires_on is not null;
commit;

-- 回滾（會丟掉已填的到期日，其餘文件資料不受影響）：
-- begin;
-- drop index if exists public.pet_documents_expiry_idx;
-- alter table public.pet_documents drop constraint if exists pet_documents_expiry;
-- alter table public.pet_documents drop column if exists expires_on;
-- commit;
