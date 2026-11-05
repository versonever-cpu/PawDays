-- PawDays v40｜完整備份一致快照 RPC（APPROVAL REQUIRED，尚未套用到正式資料庫）
-- 狀態：草案（原 supabase/drafts/v29-backup-snapshot-review-only.sql，2026-11-05 升為 v40）。
--       本機 PGlite 測試：tests/check_archive_snapshot_pglite.mjs。正式套用需持有人在對話中明確同意。
-- 為什麼需要：雲端「完成紀錄保留」一旦啟用並產生封存資料，完整 ZIP 備份必須讀到主表與封存區的
--       同一時間點；沒有本函式時 App 會停止備份（避免漏資料），所以 App 只在本函式存在時才允許啟用保留。
-- 對齊：supabase/patches/v29-record-archive-approval-required.sql（record_archive 欄位與 tombstone 語意）。
--       不修改、不取代 v29／v30 的任何函式、資料表、政策或權限；不排程、不加 service_role。
-- 設計說明：docs/CLAUDE_ARCHIVE_SNAPSHOT_PLAN_20261030.md
--
-- 問題：前端目前用「畫面上早先讀好的主表（meta.state）」加上「備份當下另外分頁讀的封存區」組成 ZIP。
--       兩者不在同一個時間點，封存／還原／其他裝置修改落在中間時，可能漏掉或重複紀錄。
-- 方案：一個 STABLE、security invoker 的函式，在**同一個 SQL 陳述式**裡讀出呼叫者擁有的
--       所有主表與封存區，回傳單一 JSON。PostgreSQL 的 STABLE 函式內所有查詢（含 EXECUTE）
--       都使用呼叫它那個陳述式的同一份 MVCC 快照，所以主表與封存區是同一時間點。
--       「一次 HTTP 請求」本身不是一致性的保證；保證來自「一個陳述式＋STABLE」。
-- 為什麼不分頁：ZIP 的 records.json 本來就限制 2 MB（app.js 匯出與還原兩端都檢查），
--       超過也無法產生可還原的 ZIP。所以一次回傳、設 1,900,000 位元組上限即可；
--       分頁會變成多個陳述式，反而失去一致性。超限時直接拒絕，不回傳部分資料。

begin;

create or replace function public.pawdays_backup_snapshot(p_pet_id uuid default null)
returns jsonb
language plpgsql
stable
security invoker
set search_path = ''
as $$
declare
  me uuid := auth.uid();
  max_rows constant integer := 10000;      -- 與 app.js readCloudTable 單表上限一致
  max_bytes constant integer := 1900000;   -- 留給 manifest 外框，確保 records.json < 2 MB
  tabs constant text[] := array['pets','diary_entries','health_records','medications','medication_logs',
                                'fund_transactions','walk_sessions','media_assets','health_observations','care_routines'];
  t text;
  rows jsonb;
  n bigint;
  out_tables jsonb := '{}'::jsonb;
  counts jsonb := '{}'::jsonb;
  missing text[] := '{}';
  arch jsonb := '[]'::jsonb;
  arch_status text := 'not_installed';
  overlap bigint;
  result jsonb;
  bytes integer;
begin
  -- 1) 身分：一定要登入；指定毛孩時必須是自己的毛孩。
  if me is null then
    raise exception using errcode = '42501', message = 'SNAPSHOT_LOGIN_REQUIRED', hint = '請先登入再備份';
  end if;
  if p_pet_id is not null and not exists (select 1 from public.pets where id = p_pet_id and owner_id = me) then
    raise exception using errcode = '42501', message = 'SNAPSHOT_PET_DENIED', hint = '找不到這隻毛孩，或你沒有權限';
  end if;

  -- 2) 主表：只讀自己的列（RLS 之外再加 owner_id 條件，作為第二道防線）。
  foreach t in array tabs loop
    if to_regclass('public.' || t) is null then
      missing := missing || t;
      continue;
    end if;
    execute format(
      'select coalesce(jsonb_agg(to_jsonb(x) order by x.id), ''[]''::jsonb), count(*)
         from (select * from public.%I r where r.owner_id = $1 and ($2::uuid is null or r.%I = $2) order by r.id limit %s) x',
      t, case when t = 'pets' then 'id' else 'pet_id' end, max_rows + 1)
      into rows, n using me, p_pet_id;
    if n > max_rows then
      raise exception using errcode = '54000', message = 'SNAPSHOT_TABLE_TOO_LARGE', detail = t,
        hint = '這一類紀錄超過單次備份上限，請先匯出純文字 JSON';
    end if;
    out_tables := out_tables || jsonb_build_object(t, rows);
    counts := counts || jsonb_build_object(t, n);
  end loop;

  -- 3) 封存區（v29）：同一份快照內讀取，含已還原的 tombstone 與待清除列。
  if to_regclass('public.record_archive') is not null then
    arch_status := 'included';
    execute
      'select coalesce(jsonb_agg(to_jsonb(a) order by a.source_table, a.id), ''[]''::jsonb), count(*)
         from (select * from public.record_archive r where r.owner_id = $1 and ($2::uuid is null or r.pet_id = $2)
                order by r.source_table, r.id limit ' || (max_rows + 1) || ') a'
      into arch, n using me, p_pet_id;
    if n > max_rows then
      raise exception using errcode = '54000', message = 'SNAPSHOT_ARCHIVE_TOO_LARGE',
        hint = '封存紀錄超過單次備份上限';
    end if;
    counts := counts || jsonb_build_object('record_archive', n);

    -- 防線：同一快照內，未還原的封存列不應同時出現在主表（v29 是搬移，不是複製）。
    select count(*) into overlap
      from jsonb_array_elements(arch) a
     where a->>'restored_at' is null
       and coalesce(out_tables->(a->>'source_table'), '[]'::jsonb) @> jsonb_build_array(jsonb_build_object('id', a->>'id'));
    if overlap > 0 then
      raise exception using errcode = '40001', message = 'SNAPSHOT_INCONSISTENT',
        hint = '主表與封存區同時有同一筆紀錄，已停止備份';
    end if;
  end if;

  result := jsonb_build_object(
    'format', 'pawdays-backup-snapshot',
    'version', 1,
    'owner_id', me,
    'pet_id', p_pet_id,
    'taken_at', statement_timestamp(),
    'tables', out_tables,
    'missing_tables', to_jsonb(missing),
    'archive', jsonb_build_object('status', arch_status, 'rows', arch),
    'counts', counts);
  bytes := octet_length(result::text);
  if bytes > max_bytes then
    raise exception using errcode = '54000', message = 'SNAPSHOT_TOO_LARGE', detail = bytes::text,
      hint = '文字紀錄超過單次 ZIP 的 2 MB 上限，請先匯出純文字 JSON';
  end if;
  return result || jsonb_build_object('bytes', bytes);
end
$$;

revoke all on function public.pawdays_backup_snapshot(uuid) from public, anon;
grant execute on function public.pawdays_backup_snapshot(uuid) to authenticated;

commit;

-- 回滾（rollback）：摘要如下；完整、已測試版本見 supabase/checks/v40-backup-snapshot-rollback.sql，套用後唯讀檢查見 supabase/checks/v39-v40-verify.sql
-- begin;
-- drop function if exists public.pawdays_backup_snapshot(uuid);
-- commit;
