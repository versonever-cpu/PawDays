-- PawDays v30｜登入帳號離線佇列：伺服器端操作帳本與冪等套用 RPC（APPROVAL REQUIRED）
-- 狀態：草案。只可在本機 PGlite 驗證（tests/check_offline_ops_pglite.mjs）。
--       未經持有人在對話中明確同意，不得套用到正式 Supabase。
-- 對應：PD-20-02（離線佇列）、部分 PD-20-03（衝突偵測）。設計：docs/OFFLINE_QUEUE_V30.md
-- 前置：001_init、v25-features、v261-observations。
--
-- 重點：
--  * 每個前端操作帶一個 client 產生的 op_id（UUID）。同帳號同 op_id 只會套用一次；
--    回應遺失後重送，會拿到與第一次完全相同的結果（applied 或 conflict），不會重複新增。
--  * 同一 op_id 換了內容重送 → 拒絕（40001），避免佇列錯亂時覆寫。
--  * 更新與刪除必須附上「最後看到的整列」(base)。雲端目前那列與 base 不同 → 記為 conflict，
--    不覆寫（不做 Last-Write-Wins），也不會掩蓋給藥衝突（同時段用藥唯一索引衝突也記為 conflict）。
--  * 只開放 6 張簡單表；照片、毛孩、藥物、例行照護另有專用流程，不經此 RPC。
--  * security invoker、search_path=''、anon 不可呼叫；所有寫入仍受各表 RLS 約束。
--  * 2026-10-30 安全修補：帳本只能經由本 RPC 寫入。登入者對 client_operations 只剩 SELECT（自己的列）；
--    新增與 30 天清理改由 pawdays_private.ledger_record（security definer、不在 API 公開的 schema，
--    且必須持有本 RPC 在同一交易內產生的一次性憑證）執行。直接 INSERT 偽造「已套用」、
--    或 DELETE 帳本讓舊操作重放，都會被拒絕。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.client_operations (
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  op_id uuid not null,
  target_table text not null check (target_table in
    ('diary_entries','health_records','fund_transactions','walk_sessions','health_observations','medication_logs')),
  target_id uuid not null,
  op text not null check (op in ('insert','update','delete')),
  payload_md5 text not null check (payload_md5 ~ '^[0-9a-f]{32}$'),
  status text not null check (status in ('applied','conflict')),
  result jsonb not null check (jsonb_typeof(result) = 'object' and octet_length(result::text) <= 40000),
  created_at timestamptz not null default now(),
  primary key (owner_id, op_id)
);
create index if not exists client_operations_owner_created_idx on public.client_operations(owner_id, created_at);
alter table public.client_operations enable row level security;
do $$
begin
  if not exists (select 1 from pg_policies where schemaname='public' and tablename='client_operations' and policyname='client_operations_select_own') then
    create policy client_operations_select_own on public.client_operations for select to authenticated using (owner_id = (select auth.uid()));
  end if;
end$$;
-- 舊版草案曾開放登入者直接新增／刪除帳本；重跑時一併移除（不影響其他表的政策）。
drop policy if exists client_operations_insert_own on public.client_operations;
drop policy if exists client_operations_delete_own on public.client_operations;
-- Supabase 的預設權限會把新表 ALL（含 TRUNCATE、UPDATE）給 anon/authenticated；先全部收回再明確授權。
revoke all on public.client_operations from public, anon, authenticated;
-- 帳本對登入者唯讀（只看得到自己的列）；寫入與清理只走下方的私有函式。
grant select on public.client_operations to authenticated;

create schema if not exists pawdays_private;
revoke all on schema pawdays_private from public, anon;
grant usage on schema pawdays_private to authenticated;

create or replace function pawdays_private.ledger_record(
  p_token uuid, p_op_id uuid, p_table text, p_target uuid, p_op text, p_md5 text, p_status text, p_result jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  -- 一次性憑證：只有 pawdays_apply_op 在同一交易內設定過才吻合；直接呼叫或重複使用都會失敗。
  if p_token is null or coalesce(current_setting('pawdays.apply_op_token', true), '') <> p_token::text then
    raise exception 'Ledger writes only through pawdays_apply_op' using errcode = '42501';
  end if;
  perform set_config('pawdays.apply_op_token', '', true);
  insert into public.client_operations(owner_id, op_id, target_table, target_id, op, payload_md5, status, result)
  values (me, p_op_id, p_table, p_target, p_op, p_md5, p_status, p_result);
  -- 順手清理自己 30 天前的帳本（佇列重送不會超過這麼久；超過就以 conflict 流程處理）。
  delete from public.client_operations where owner_id = me and created_at < now() - interval '30 days';
end$$;
revoke all on function pawdays_private.ledger_record(uuid, uuid, text, uuid, text, text, text, jsonb) from public, anon;
grant execute on function pawdays_private.ledger_record(uuid, uuid, text, uuid, text, text, text, jsonb) to authenticated;

create or replace function public.pawdays_apply_op(
  p_op_id uuid, p_table text, p_op text, p_row jsonb, p_base jsonb default null)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare
  me uuid := auth.uid();
  prior public.client_operations;
  digest text;
  target uuid;
  cur jsonb;
  saved jsonb;
  cols text;
  immutable text[] := array['id','owner_id','pet_id','created_at','recorded_by','revision','updated_at'];
  st text;
  res jsonb;
  tok uuid;
begin
  if me is null then raise exception 'Login required' using errcode = '42501'; end if;
  if p_op_id is null or p_table is null or p_op is null or p_row is null or jsonb_typeof(p_row) <> 'object' then
    raise exception 'Invalid operation' using errcode = '23514';
  end if;
  if p_table not in ('diary_entries','health_records','fund_transactions','walk_sessions','health_observations','medication_logs')
     or p_op not in ('insert','update','delete') then
    raise exception 'Operation not allowed' using errcode = '42501';
  end if;
  if octet_length(p_row::text) > 20000 or (p_base is not null and octet_length(p_base::text) > 20000) then
    raise exception 'Operation too large' using errcode = '54000';
  end if;
  begin target := (p_row->>'id')::uuid; exception when others then target := null; end;
  if target is null then raise exception 'Operation needs a client-generated id' using errcode = '23514'; end if;
  if p_row ? 'owner_id' and p_row->>'owner_id' is distinct from me::text then
    raise exception 'Owner mismatch' using errcode = '42501';
  end if;
  if exists (select 1 from jsonb_object_keys(p_row) k
              where not exists (select 1 from pg_catalog.pg_attribute a
                                 where a.attrelid = ('public.' || p_table)::regclass and a.attname = k and a.attnum > 0 and not a.attisdropped)) then
    raise exception 'Unknown column in operation' using errcode = '23514';
  end if;
  digest := md5(jsonb_build_array(p_table, p_op, p_row, p_base)::text);

  -- 1) 冪等：同帳號同 op_id 已處理過 → 回傳第一次的結果。並發的同 op 由主鍵序列化。
  select * into prior from public.client_operations where owner_id = me and op_id = p_op_id;
  if found then
    if prior.payload_md5 <> digest then raise exception 'Operation id reused with different content' using errcode = '40001'; end if;
    return prior.result || jsonb_build_object('replayed', true);
  end if;

  execute format('select to_jsonb(t) from public.%I t where t.id = $1 and t.owner_id = $2 for update', p_table)
    into cur using target, me;

  if p_op = 'insert' then
    if cur is not null then
      -- 同 id 已存在：可能是帳本建立前的舊重送；內容一致視為已套用，否則是衝突。
      st := case when (cur - array['created_at','updated_at','revision','recorded_by']) @> (p_row - array['created_at','updated_at','revision','recorded_by']) then 'applied' else 'conflict' end;
      res := jsonb_build_object('status', st, 'row', cur, 'reason', case when st = 'conflict' then 'id_exists' end);
    else
      -- 只寫入 payload 帶來的欄位，其餘欄位（created_at、revision…）沿用資料表預設值。
      select string_agg(format('%I', k), ', ' order by k) into cols
        from jsonb_object_keys(p_row || jsonb_build_object('owner_id', me)) k
       where exists (select 1 from pg_catalog.pg_attribute a
                      where a.attrelid = ('public.' || p_table)::regclass and a.attname = k and a.attnum > 0 and not a.attisdropped);
      begin
        execute format('insert into public.%I (%s) select %s from jsonb_populate_record(null::public.%I, $1) returning to_jsonb(%I.*)',
                       p_table, cols, cols, p_table, p_table)
          into saved using (p_row || jsonb_build_object('owner_id', me));
        res := jsonb_build_object('status', 'applied', 'row', saved);
      exception when unique_violation then
        -- 例如同一用藥時段已有紀錄：不覆寫，交給使用者決定。
        res := jsonb_build_object('status', 'conflict', 'reason', 'unique_slot');
      end;
    end if;
  else
    if p_base is null or jsonb_typeof(p_base) <> 'object' or p_base->>'id' is distinct from target::text then
      raise exception 'Update and delete need the last seen row' using errcode = '23514';
    end if;
    if cur is null then
      res := case when p_op = 'delete'
        then jsonb_build_object('status', 'applied', 'row', null, 'reason', 'already_deleted')
        else jsonb_build_object('status', 'conflict', 'row', null, 'reason', 'deleted_elsewhere') end;
    elsif cur <> p_base then
      res := jsonb_build_object('status', 'conflict', 'row', cur, 'reason', 'changed_elsewhere');
    elsif p_op = 'delete' then
      execute format('delete from public.%I where id = $1 and owner_id = $2', p_table) using target, me;
      res := jsonb_build_object('status', 'applied', 'row', null);
    else
      select string_agg(format('%I = r.%I', k, k), ', ' order by k) into cols
        from jsonb_object_keys(p_row) k
       where k <> all(immutable)
         and exists (select 1 from pg_catalog.pg_attribute a
                      where a.attrelid = ('public.' || p_table)::regclass and a.attname = k and a.attnum > 0 and not a.attisdropped);
      if cols is null then raise exception 'Nothing to update' using errcode = '23514'; end if;
      begin
        execute format('update public.%I t set %s from jsonb_populate_record(null::public.%I, $1) r where t.id = $2 and t.owner_id = $3 returning to_jsonb(t.*)',
                       p_table, cols, p_table)
          into saved using p_row, target, me;
        res := jsonb_build_object('status', 'applied', 'row', saved);
      exception when unique_violation then
        res := jsonb_build_object('status', 'conflict', 'row', cur, 'reason', 'unique_slot');
      end;
    end if;
  end if;

  -- 帳本寫入失敗（含同 op_id 並發的主鍵衝突）會讓整個交易回滾，資料寫入也一起取消。
  tok := gen_random_uuid();
  perform set_config('pawdays.apply_op_token', tok::text, true);
  perform pawdays_private.ledger_record(tok, p_op_id, p_table, target, p_op, digest, res->>'status', res);
  return res || jsonb_build_object('replayed', false);
end$$;

revoke all on function public.pawdays_apply_op(uuid, text, text, jsonb, jsonb) from public, anon;
grant execute on function public.pawdays_apply_op(uuid, text, text, jsonb, jsonb) to authenticated;
commit;

-- 回滾（帳本只是冪等紀錄，刪除不影響業務資料；但刪除後 30 天內的重送會失去保護）：
-- begin;
-- drop function if exists public.pawdays_apply_op(uuid, text, text, jsonb, jsonb);
-- drop function if exists pawdays_private.ledger_record(uuid, uuid, text, uuid, text, text, text, jsonb);
-- drop schema if exists pawdays_private;  -- 只在裡面沒有其他物件時才會成功
-- drop table if exists public.client_operations;
-- commit;
