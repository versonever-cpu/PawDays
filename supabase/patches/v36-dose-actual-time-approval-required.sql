-- PawDays v36｜用藥實際給藥時間與備註（PD-08-05，APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_dose_actual_time_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 前置：001_init、v25（medication_logs.dose_time）。
-- 內容：只新增兩個可留白欄位與檢查；不改 RLS、不改既有資料、不回填。
--  * given_at：實際給藥時間（使用者填寫）。只有 status='taken' 能有值；必須在預定日的前一天到後兩天之間（UTC 日期）。
--  * note：略過原因等備註，最多 200 字。
--  * 既有紀錄兩欄皆為 null，App 顯示「記錄於（按下打卡的時間）」，不假裝是實際給藥時間。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

alter table public.medication_logs add column if not exists given_at timestamptz;
alter table public.medication_logs add column if not exists note text;

do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'medication_logs_given_status') then
    alter table public.medication_logs add constraint medication_logs_given_status
      check (given_at is null or status = 'taken');
  end if;
  if not exists (select 1 from pg_constraint where conname = 'medication_logs_given_window') then
    alter table public.medication_logs add constraint medication_logs_given_window
      check (given_at is null or ((given_at at time zone 'UTC')::date between dose_on - 1 and dose_on + 2));
  end if;
  if not exists (select 1 from pg_constraint where conname = 'medication_logs_note_len') then
    alter table public.medication_logs add constraint medication_logs_note_len
      check (note is null or char_length(note) <= 200);
  end if;
end$$;
commit;

-- 回滾（會丟失已填的實際時間與備註；先匯出再執行）：
-- begin;
-- alter table public.medication_logs drop constraint if exists medication_logs_note_len;
-- alter table public.medication_logs drop constraint if exists medication_logs_given_window;
-- alter table public.medication_logs drop constraint if exists medication_logs_given_status;
-- alter table public.medication_logs drop column if exists note;
-- alter table public.medication_logs drop column if exists given_at;
-- commit;
