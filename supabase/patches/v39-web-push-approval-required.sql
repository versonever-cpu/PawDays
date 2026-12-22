-- PawDays v39｜背景推播通知（雲端草稿，APPROVAL REQUIRED，尚未套用到正式資料庫）
-- 目的：App 關閉時也能收到用藥、例行照護、每日觀察提醒（Web Push；iPhone 需 iOS 16.4+ 並「加入主畫面」）。
-- 組成：
--   * push_subscriptions：每台裝置一列（endpoint + 加密金鑰），只有本人看得到、刪得掉。
--   * push_reminders：App 依自己的提醒設定排出未來 7 天要送的時間點；只存「何時、哪一類、顯示文字」，
--     不存劑量；顯示文字只在使用者開啟「通知顯示毛孩名稱」時才送出。
--   * pawdays_private.push_config：VAPID 金鑰與排程密碼，只有 service_role（Edge Function）讀得到。
--   * pg_cron 每 10 分鐘呼叫 push-dispatch Edge Function；排程密碼於執行時從表內讀取，不寫在排程文字裡。
-- 安全設計：
--   * 所有表啟用 RLS；app 角色只能動自己的列；提醒列只能指向自己看得到的毛孩（家人共享的也可以）。
--   * 同一個 endpoint 換帳號登入時改歸新帳號（舊帳號不會再收到這台裝置的通知）。
--   * 不改任何既有表、政策或資料。可重複執行。
-- 套用後須在 Supabase 部署 push-dispatch（verify_jwt=false，函式內自行驗證排程密碼或使用者 JWT）。

begin;

create schema if not exists pawdays_private;
revoke all on schema pawdays_private from public, anon, authenticated;

create table if not exists pawdays_private.push_config (
  id boolean primary key default true check (id),
  vapid_public text,
  vapid_private_jwk jsonb,
  cron_secret text not null default encode(sha256(convert_to(gen_random_uuid()::text || gen_random_uuid()::text || clock_timestamp()::text, 'UTF8')), 'hex'),
  dispatch_url text not null default 'https://hxcupkvuadxtdhmfrhbh.supabase.co/functions/v1/push-dispatch',
  updated_at timestamptz not null default now()
);
insert into pawdays_private.push_config(id) values (true) on conflict (id) do nothing;
revoke all on pawdays_private.push_config from public, anon, authenticated;

create table if not exists public.push_subscriptions (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  endpoint text not null unique check (endpoint ~ '^https://' and length(endpoint) <= 1000),
  p256dh text not null check (length(p256dh) between 80 and 100),
  auth_key text not null check (length(auth_key) between 16 and 32),
  detail boolean not null default false,
  quiet_start time,
  quiet_end time,
  time_zone text not null default 'Asia/Taipei' check (length(time_zone) between 1 and 64),
  device_label text check (device_label is null or length(device_label) <= 60),
  fail_count integer not null default 0,
  last_sent_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists push_subscriptions_owner_idx on public.push_subscriptions(owner_id);
alter table public.push_subscriptions enable row level security;
drop policy if exists push_subscriptions_select on public.push_subscriptions;
create policy push_subscriptions_select on public.push_subscriptions for select to authenticated using (owner_id = (select auth.uid()));
drop policy if exists push_subscriptions_update on public.push_subscriptions;
create policy push_subscriptions_update on public.push_subscriptions for update to authenticated
  using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
drop policy if exists push_subscriptions_delete on public.push_subscriptions;
create policy push_subscriptions_delete on public.push_subscriptions for delete to authenticated using (owner_id = (select auth.uid()));
revoke all on public.push_subscriptions from anon;
grant select, delete on public.push_subscriptions to authenticated;
grant update (detail, quiet_start, quiet_end, time_zone, device_label) on public.push_subscriptions to authenticated;

create table if not exists public.push_reminders (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  pet_id uuid references public.pets(id) on delete cascade,
  kind text not null check (kind in ('med', 'routine', 'daily', 'visit', 'anniversary', 'test')),
  ref_id uuid,
  slot_on date not null,
  slot_time time,
  fire_at timestamptz not null,
  label text check (label is null or length(label) <= 80),
  sent_at timestamptz,
  created_at timestamptz not null default now()
);
create unique index if not exists push_reminders_slot_uq on public.push_reminders
  (owner_id, kind, coalesce(ref_id, '00000000-0000-0000-0000-000000000000'::uuid), coalesce(pet_id, '00000000-0000-0000-0000-000000000000'::uuid), slot_on, coalesce(slot_time, '00:00'::time));
create index if not exists push_reminders_due_idx on public.push_reminders(fire_at) where sent_at is null;
alter table public.push_reminders enable row level security;
drop policy if exists push_reminders_select on public.push_reminders;
create policy push_reminders_select on public.push_reminders for select to authenticated using (owner_id = (select auth.uid()));
drop policy if exists push_reminders_insert on public.push_reminders;
create policy push_reminders_insert on public.push_reminders for insert to authenticated
  with check (owner_id = (select auth.uid()) and sent_at is null and kind <> 'test'
              and (pet_id is null or public.pawdays_pet_role(pet_id) is not null));
drop policy if exists push_reminders_delete on public.push_reminders;
create policy push_reminders_delete on public.push_reminders for delete to authenticated using (owner_id = (select auth.uid()));
revoke all on public.push_reminders from anon;
grant select, insert, delete on public.push_reminders to authenticated;

-- Register this device for the caller. Definer only so an endpoint previously registered by another account on the
-- same browser moves to the caller (that account signed out of this device); it never returns other users' rows.
create or replace function public.pawdays_push_register(p_endpoint text, p_p256dh text, p_auth text, p_time_zone text default 'Asia/Taipei', p_label text default null)
returns uuid language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid(); rid uuid;
begin
  if uid is null then raise exception 'not signed in' using errcode = '28000'; end if;
  insert into public.push_subscriptions(owner_id, endpoint, p256dh, auth_key, time_zone, device_label)
  values (uid, p_endpoint, p_p256dh, p_auth, coalesce(nullif(p_time_zone, ''), 'Asia/Taipei'), nullif(left(coalesce(p_label, ''), 60), ''))
  on conflict (endpoint) do update set owner_id = excluded.owner_id, p256dh = excluded.p256dh, auth_key = excluded.auth_key,
    time_zone = excluded.time_zone, device_label = coalesce(excluded.device_label, public.push_subscriptions.device_label),
    detail = case when public.push_subscriptions.owner_id = excluded.owner_id then public.push_subscriptions.detail else false end,
    quiet_start = case when public.push_subscriptions.owner_id = excluded.owner_id then public.push_subscriptions.quiet_start end,
    quiet_end = case when public.push_subscriptions.owner_id = excluded.owner_id then public.push_subscriptions.quiet_end end,
    fail_count = 0, updated_at = now()
  returning id into rid;
  return rid;
end $$;

-- Replace the caller's future unsent reminders with a new plan (at most 500 rows). Invoker: RLS applies to every row.
create or replace function public.pawdays_push_replace(p_rows jsonb)
returns integer language plpgsql security invoker set search_path = '' as $$
declare uid uuid := auth.uid(); n integer;
begin
  if uid is null then raise exception 'not signed in' using errcode = '28000'; end if;
  if jsonb_typeof(p_rows) <> 'array' or jsonb_array_length(p_rows) > 500 then raise exception 'bad reminder plan' using errcode = '22023'; end if;
  delete from public.push_reminders where owner_id = uid and sent_at is null and kind <> 'test';
  insert into public.push_reminders(owner_id, pet_id, kind, ref_id, slot_on, slot_time, fire_at, label)
  select uid, nullif(r->>'pet_id', '')::uuid, r->>'kind', nullif(r->>'ref_id', '')::uuid, (r->>'slot_on')::date,
         nullif(r->>'slot_time', '')::time, (r->>'fire_at')::timestamptz, nullif(left(coalesce(r->>'label', ''), 80), '')
  from jsonb_array_elements(p_rows) r
  where (r->>'fire_at')::timestamptz > now() - interval '5 minutes' and (r->>'fire_at')::timestamptz < now() + interval '8 days'
  on conflict do nothing;
  get diagnostics n = row_count;
  return n;
end $$;

create or replace function public.pawdays_push_public_key()
returns text language sql stable security definer set search_path = '' as $$
  select vapid_public from pawdays_private.push_config where id
$$;

-- Service role only (push-dispatch): read and first-time set the VAPID keys.
create or replace function public.pawdays_push_config()
returns table(vapid_public text, vapid_private_jwk jsonb, cron_secret text) language sql stable security definer set search_path = '' as $$
  select c.vapid_public, c.vapid_private_jwk, c.cron_secret from pawdays_private.push_config c where c.id
$$;
create or replace function public.pawdays_push_set_vapid(p_public text, p_private jsonb)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  update pawdays_private.push_config set vapid_public = p_public, vapid_private_jwk = p_private, updated_at = now()
    where id and vapid_public is null;
  return found;
end $$;

revoke all on function public.pawdays_push_register(text, text, text, text, text) from public, anon;
revoke all on function public.pawdays_push_replace(jsonb) from public, anon;
revoke all on function public.pawdays_push_public_key() from public, anon;
revoke all on function public.pawdays_push_config() from public, anon, authenticated;
revoke all on function public.pawdays_push_set_vapid(text, jsonb) from public, anon, authenticated;
grant execute on function public.pawdays_push_register(text, text, text, text, text) to authenticated;
grant execute on function public.pawdays_push_replace(jsonb) to authenticated;
grant execute on function public.pawdays_push_public_key() to authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    execute 'grant execute on function public.pawdays_push_config() to service_role';
    execute 'grant execute on function public.pawdays_push_set_vapid(text, jsonb) to service_role';
    execute 'grant select, update, delete on public.push_subscriptions to service_role';
    execute 'grant select, update, delete on public.push_reminders to service_role';
  end if;
end $$;

commit;

-- 排程（只在 Supabase 上執行；需 pg_cron 與 pg_net，兩者 Supabase 免費方案皆提供）。
-- 本段獨立於上面的交易，失敗不影響資料表；PGlite 測試環境沒有這兩個擴充，會自動略過。
do $$ begin
  if exists (select 1 from pg_available_extensions where name = 'pg_cron')
     and exists (select 1 from pg_available_extensions where name = 'pg_net') then
    execute 'create extension if not exists pg_cron';
    execute 'create extension if not exists pg_net';
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-push-dispatch';
    perform cron.schedule('pawdays-push-dispatch', '*/10 * * * *', $job$
      select net.http_post(
        url := c.dispatch_url,
        headers := jsonb_build_object('Content-Type', 'application/json', 'x-pawdays-cron', c.cron_secret),
        body := '{"action":"dispatch"}'::jsonb,
        timeout_milliseconds := 20000)
      from pawdays_private.push_config c where c.id
    $job$);
  end if;
end $$;

-- 回滾（rollback）：摘要如下；完整、已測試版本見 supabase/checks/v39-web-push-rollback.sql，套用後唯讀檢查見 supabase/checks/v39-v40-verify.sql
-- begin;
-- do $c$ begin if exists (select 1 from pg_namespace where nspname = 'cron') then
--   perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-push-dispatch'; end if; end $c$;
-- drop function if exists public.pawdays_push_register(text, text, text, text, text);
-- drop function if exists public.pawdays_push_replace(jsonb);
-- drop function if exists public.pawdays_push_public_key();
-- drop function if exists public.pawdays_push_config();
-- drop function if exists public.pawdays_push_set_vapid(text, jsonb);
-- drop table if exists public.push_reminders;
-- drop table if exists public.push_subscriptions;
-- drop table if exists pawdays_private.push_config;
-- do $r$ begin if not exists (select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'pawdays_private')
--   and not exists (select 1 from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'pawdays_private')
--   then drop schema if exists pawdays_private; end if; end $r$;
-- commit;
