-- 草稿，未套用，套用前需站長核准
-- PawDays v45｜訂閱權益（免費版／訂閱版）與降級防白嫖規則（草稿 2026-11-28；規格見 docs/SPEC_SUBSCRIPTION_ENTITLEMENTS.md）
-- 建立在 v28（家人共享）、v39（推播）、v43（毛孩上限含共享）之上。內容：
--   1. subscriptions：每個帳號一列。使用者只能讀自己的；只有付款後端（service_role／webhook）能寫。
--   2. pawdays_billing_enforced()：總開關，預設 false。關閉時所有人維持目前行為（毛孩 2 隻、家人 5 位、
--      推播可用、照片不設總量），套用本檔不會改變任何人的使用。開始收費時才改成 true（另一個小變更，需站長核准）。
--   3. 有效方案 pawdays_effective_plan(u)：trialing／active 且未到期，或 past_due 仍在寬限期內 → 'subscriber'，否則 'free'。
--   4. 上限依方案：毛孩數（自己的＋共享的，封存的也算）、每隻毛孩家人數、照片總量（media_assets＋pet_documents）。
--   5. 降級：超過免費名額的自己的毛孩改成「封存」（pets.archived_at）：能看、能匯出、能刪除，不能新增或修改紀錄、不能上傳照片。
--      主照顧者降回免費版時，他的毛孩共享「凍結」在降級當下（pets.share_frozen_at）：家人只能看到降級當天以前的資料，
--      不能新增、修改、刪除任何紀錄或上傳照片，也不能再接受新邀請；主照顧者續訂後自動恢復同步（站長 11/28 決定）。
--      免費版家人共享試用（站長 11/28）：免費版主照顧者可邀 1 位家人，從第一位家人加入起共享 14 天；每個帳號一次，
--      移除再邀、換人都不會重來（只限同一位家人）。14 天後家人那邊凍結在第 14 天：只能看之前的資料、不能寫；續訂恢復。
--      推播：免費版不能新增推播裝置／提醒；既有未送出的提醒在降級時刪除（App 內待辦照常）。
--   6. 使用者自選保留哪幾隻（pawdays_set_active_pets）：降級後第一次免費，之後 30 天只能換一次。
--   7. 每個帳號只能試用一次（trial_used 只能從 false 變 true）；試用 14 天由付款後端設定 current_period_end。
--   8. 扣款失敗寬限 24 小時（站長 11/28 決定）。
--  10. 好友邀請試用（站長 11/28）：免費版可產生 1 個邀請碼／連結；好友用全新帳號註冊、驗證信箱、第一次登入後兌換，
--      雙方各得 14 天訂閱版（source='referral'，不自動續費、不需付款資料）。到期照降級規則封存。獎勵只由伺服器函式發放。
--   9. 上限（站長 11/28）：訂閱版毛孩 10 隻、照片 5 GB；免費版毛孩 2 隻、雲端照片＋文件 100 個檔案。
-- 不改既有資料列；可重複執行。回滾：supabase/drafts/v45-subscription-entitlements-rollback-DRAFT.sql
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create schema if not exists pawdays_private;
revoke all on schema pawdays_private from public, anon;

-- ===== 1. 訂閱狀態 =====
create table if not exists public.subscriptions (
  user_id uuid primary key references auth.users(id) on delete cascade,
  plan text not null default 'free' check (plan in ('free', 'subscriber')),
  period text check (period in ('monthly', 'yearly')),
  status text not null default 'none' check (status in ('none', 'trialing', 'active', 'past_due', 'canceled', 'expired')),
  trial_used boolean not null default false,
  current_period_end timestamptz,
  source text check (source in ('web', 'app_store', 'google_play', 'manual', 'referral')),
  referral_trial_used boolean not null default false,               -- 好友邀請試用（與一般試用分開，各一次）
  external_ref text check (char_length(external_ref) <= 200),      -- 付款平台的訂閱編號（不放卡號等敏感資料）
  active_pets_changed_at timestamptz,                               -- 上次自選保留毛孩的時間（冷卻 30 天）
  free_pick_pending boolean not null default false,                 -- 降級後第一次自選不算冷卻
  family_trial_started_at timestamptz,                              -- 免費版家人共享試用開始（第一位家人加入時），永不重設
  family_trial_member_id uuid,                                      -- 試用期間唯一能加入的家人
  updated_at timestamptz not null default now(),
  constraint subscriptions_paid_has_period check (status not in ('trialing', 'active', 'past_due') or (current_period_end is not null and (period is not null or source = 'referral'))),
  constraint subscriptions_trial_flag check (status <> 'trialing' or trial_used or (source = 'referral' and referral_trial_used))
);
alter table public.subscriptions enable row level security;
drop policy if exists subscriptions_read_own on public.subscriptions;
create policy subscriptions_read_own on public.subscriptions for select to authenticated
  using (user_id = (select auth.uid()));
revoke all on public.subscriptions from public, anon, authenticated;
grant select on public.subscriptions to authenticated;
grant select, insert, update, delete on public.subscriptions to service_role;

-- 試用只能一次：trial_used 不能從 true 改回 false（連 service_role 也不行）
create or replace function public.pawdays_subscription_guard()
returns trigger language plpgsql set search_path = ''
as $$
begin
  if tg_op = 'UPDATE' and ((old.trial_used and not new.trial_used) or (old.referral_trial_used and not new.referral_trial_used)) then
    raise exception 'trial already used' using errcode = '22023';
  end if;
  if tg_op = 'UPDATE' and old.family_trial_started_at is not null
     and (new.family_trial_started_at is distinct from old.family_trial_started_at
          or new.family_trial_member_id is distinct from old.family_trial_member_id) then
    raise exception 'family trial already used' using errcode = '22023';
  end if;
  new.updated_at := now();
  return new;
end $$;
revoke all on function public.pawdays_subscription_guard() from public, anon, authenticated;
drop trigger if exists subscriptions_guard on public.subscriptions;
create trigger subscriptions_guard before insert or update on public.subscriptions
  for each row execute function public.pawdays_subscription_guard();

-- ===== 2. 總開關與方案 =====
create or replace function public.pawdays_billing_enforced()
returns boolean language sql stable set search_path = ''
as $$ select false $$;                       -- 開始收費時改成 true（需站長核准）

create or replace function public.pawdays_grace_interval()
returns interval language sql stable set search_path = ''
as $$ select interval '24 hours' $$;          -- 扣款失敗寬限 24 小時（站長 11/28）
create or replace function public.pawdays_trial_days()
returns integer language sql stable set search_path = ''
as $$ select 14 $$;                           -- 免費試用 14 天、每個帳號一次（站長 11/28；付款後端依此設定到期日）

create or replace function public.pawdays_effective_plan(u uuid)
returns text language sql stable security definer set search_path = ''
as $$
  select case
    when not public.pawdays_billing_enforced() then 'subscriber'
    when exists (select 1 from public.subscriptions s where s.user_id = u and (
           (s.status in ('trialing', 'active') and s.current_period_end > now())
        or (s.status = 'past_due' and s.current_period_end + public.pawdays_grace_interval() > now())))
      then 'subscriber'
    else 'free' end
$$;

-- 上限（數字待站長確認；未收費前維持現況：毛孩 2、家人 5、照片不限）
create or replace function public.pawdays_pet_quota_for(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select case when not public.pawdays_billing_enforced() then public.pawdays_pet_quota()
              when public.pawdays_effective_plan(u) = 'subscriber' then 10 else 2 end
$$;
create or replace function public.pawdays_family_trial_days()
returns integer language sql stable set search_path = ''
as $$ select 14 $$;                           -- 免費版家人共享試用 14 天（站長 11/28）
-- 免費版家人共享試用結束時間：還沒開始回 null
create or replace function public.pawdays_family_trial_end(owner uuid)
returns timestamptz language sql stable security definer set search_path = ''
as $$
  select s.family_trial_started_at + make_interval(days => public.pawdays_family_trial_days())
  from public.subscriptions s where s.user_id = owner
$$;
create or replace function public.pawdays_family_quota_for(owner uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select case when not public.pawdays_billing_enforced() then 5
              when public.pawdays_effective_plan(owner) = 'subscriber' then 5
              when coalesce(public.pawdays_family_trial_end(owner) > now(), true) then 1   -- 試用未開始或進行中
              else 0 end
$$;
-- 免費版：雲端照片＋文件最多 100 個檔案（站長 11/28）；訂閱版看總容量
create or replace function public.pawdays_storage_quota_files(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select case when not public.pawdays_billing_enforced() then null::integer
              when public.pawdays_effective_plan(u) = 'subscriber' then null::integer
              else 100 end
$$;
create or replace function public.pawdays_storage_used_files(u uuid)
returns integer language plpgsql stable security definer set search_path = ''
as $$
declare n integer; d integer := 0;
begin
  select count(*) into n from public.media_assets where owner_id = u;
  if to_regclass('public.pet_documents') is not null then
    execute 'select count(*)::int from public.pet_documents where owner_id = $1' into d using u;
  end if;
  return n + d;
end $$;
create or replace function public.pawdays_storage_quota_bytes(u uuid)
returns bigint language sql stable security definer set search_path = ''
as $$
  select case when not public.pawdays_billing_enforced() then null::bigint            -- null = 不限
              when public.pawdays_effective_plan(u) = 'subscriber' then 5368709120     -- 5 GB
              else null::bigint end                                                    -- 免費版改看檔案數
$$;
create or replace function public.pawdays_storage_used_bytes(u uuid)
returns bigint language plpgsql stable security definer set search_path = ''
as $$
declare n bigint; d bigint := 0;
begin
  select coalesce(sum(size_bytes), 0) into n from public.media_assets where owner_id = u;
  if to_regclass('public.pet_documents') is not null then
    execute 'select coalesce(sum(size_bytes), 0) from public.pet_documents where owner_id = $1' into d using u;
  end if;
  return n + d;
end $$;
revoke all on function public.pawdays_billing_enforced(), public.pawdays_grace_interval(), public.pawdays_trial_days(),
  public.pawdays_effective_plan(uuid), public.pawdays_pet_quota_for(uuid), public.pawdays_family_quota_for(uuid),
  public.pawdays_storage_quota_bytes(uuid), public.pawdays_storage_used_bytes(uuid), public.pawdays_storage_quota_files(uuid),
  public.pawdays_storage_used_files(uuid), public.pawdays_family_trial_days(), public.pawdays_family_trial_end(uuid) from public, anon, authenticated;
-- App 需要顯示「我的方案／上限」：只開放查自己的摘要
create or replace function public.pawdays_my_entitlements()
returns jsonb language sql stable security definer set search_path = ''
as $$
  select case when (select auth.uid()) is null then null else jsonb_build_object(
    'plan', public.pawdays_effective_plan((select auth.uid())),
    'enforced', public.pawdays_billing_enforced(),
    'pet_quota', public.pawdays_pet_quota_for((select auth.uid())),
    'pet_count', public.pawdays_pet_count((select auth.uid())),
    'family_quota', public.pawdays_family_quota_for((select auth.uid())),
    'storage_quota_bytes', public.pawdays_storage_quota_bytes((select auth.uid())),
    'storage_used_bytes', public.pawdays_storage_used_bytes((select auth.uid())),
    'storage_quota_files', public.pawdays_storage_quota_files((select auth.uid())),
    'storage_used_files', public.pawdays_storage_used_files((select auth.uid())),
    'family_trial_ends_at', public.pawdays_family_trial_end((select auth.uid())),
    'can_change_active_pets_at', (select case when s.free_pick_pending or s.active_pets_changed_at is null then now()
                                         else s.active_pets_changed_at + interval '30 days' end
                                  from public.subscriptions s where s.user_id = (select auth.uid()))) end
$$;
revoke all on function public.pawdays_my_entitlements() from public, anon;
grant execute on function public.pawdays_my_entitlements() to authenticated;

-- ===== 3. 封存與共享凍結欄位 =====
alter table public.pets add column if not exists archived_at timestamptz;
alter table public.pets add column if not exists archived_reason text check (archived_reason in ('downgrade'));
alter table public.pets add column if not exists share_frozen_at timestamptz;   -- 主照顧者降回免費版的時間；家人只看得到這之前的資料
create index if not exists pets_owner_archived_idx on public.pets(owner_id) where archived_at is not null;

create or replace function public.pawdays_pet_archived(target_pet uuid)
returns boolean language sql stable security definer set search_path = ''
as $$ select coalesce((select p.archived_at is not null from public.pets p where p.id = target_pet), false) $$;
revoke all on function public.pawdays_pet_archived(uuid) from public, anon;
grant execute on function public.pawdays_pet_archived(uuid) to authenticated;

-- 目前使用者若是這隻毛孩的「家人」且共享已凍結，回傳凍結時間；主照顧者或未凍結回傳 null。
-- 凍結時間＝降級當下（pets.share_frozen_at）與免費試用結束（已過才算）兩者較早的；主照顧者是訂閱版時一律不凍結。
create or replace function public.pawdays_member_frozen_at(target_pet uuid)
returns timestamptz language sql stable security definer set search_path = ''
as $$
  select case when public.pawdays_effective_plan(p.owner_id) = 'subscriber' then null
              else nullif(least(coalesce(p.share_frozen_at, 'infinity'::timestamptz),
                                coalesce(case when t.e <= now() then t.e end, 'infinity'::timestamptz)),
                          'infinity'::timestamptz) end
  from public.pets p
  cross join lateral (select public.pawdays_family_trial_end(p.owner_id) e) t
  where p.id = target_pet and p.owner_id <> (select auth.uid())
    and exists (select 1 from public.pet_members m where m.pet_id = p.id and m.member_id = (select auth.uid()))
$$;
revoke all on function public.pawdays_member_frozen_at(uuid) from public, anon;
grant execute on function public.pawdays_member_frozen_at(uuid) to authenticated;

-- ===== 4. 封存的毛孩：不能新增／修改紀錄（可讀、可刪）。RESTRICTIVE 政策只影響 App 角色 =====
do $$
declare t text;
begin
  foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions',
                           'walk_sessions','media_assets','health_observations','care_routines','pet_documents',
                           'push_reminders','pet_invites'] loop
    if to_regclass('public.' || t) is not null and exists (
         select 1 from information_schema.columns where table_schema = 'public' and table_name = t and column_name = 'pet_id') then
      execute format('drop policy if exists %I on public.%I', t || '_not_archived_insert', t);
      execute format('drop policy if exists %I on public.%I', t || '_not_archived_update', t);
      execute format('create policy %I on public.%I as restrictive for insert to authenticated with check (pet_id is null or not public.pawdays_pet_archived(pet_id))', t || '_not_archived_insert', t);
      execute format('create policy %I on public.%I as restrictive for update to authenticated using (pet_id is null or not public.pawdays_pet_archived(pet_id)) with check (pet_id is null or not public.pawdays_pet_archived(pet_id))', t || '_not_archived_update', t);
      -- 共享凍結：家人不能新增／修改／刪除；只看得到凍結當下以前建立的資料
      execute format('drop policy if exists %I on public.%I', t || '_frozen_insert', t);
      execute format('drop policy if exists %I on public.%I', t || '_frozen_update', t);
      execute format('drop policy if exists %I on public.%I', t || '_frozen_delete', t);
      execute format('drop policy if exists %I on public.%I', t || '_frozen_read', t);
      execute format('create policy %I on public.%I as restrictive for insert to authenticated with check (pet_id is null or public.pawdays_member_frozen_at(pet_id) is null)', t || '_frozen_insert', t);
      execute format('create policy %I on public.%I as restrictive for update to authenticated using (pet_id is null or public.pawdays_member_frozen_at(pet_id) is null)', t || '_frozen_update', t);
      execute format('create policy %I on public.%I as restrictive for delete to authenticated using (pet_id is null or public.pawdays_member_frozen_at(pet_id) is null)', t || '_frozen_delete', t);
      if exists (select 1 from information_schema.columns where table_schema = 'public' and table_name = t and column_name = 'created_at') then
        execute format('create policy %I on public.%I as restrictive for select to authenticated using (pet_id is null or created_at <= coalesce(public.pawdays_member_frozen_at(pet_id), ''infinity''::timestamptz))', t || '_frozen_read', t);
      end if;
    end if;
  end loop;
end $$;
drop policy if exists pets_not_archived_update on public.pets;
create policy pets_not_archived_update on public.pets as restrictive for update to authenticated
  using (archived_at is null);
-- 照片檔：封存毛孩的資料夾不能再上傳；共享凍結時家人不能上傳
drop policy if exists pawdays_file_not_archived on storage.objects;
create policy pawdays_file_not_archived on storage.objects as restrictive for insert to authenticated with check (
  bucket_id <> 'pawdays-private'
  or (storage.foldername(name))[2] !~ '^[0-9a-f-]{36}$'
  or (not public.pawdays_pet_archived(((storage.foldername(name))[2])::uuid)
      and public.pawdays_member_frozen_at(((storage.foldername(name))[2])::uuid) is null));

-- ===== 5. 上限觸發器 =====
-- 毛孩數（取代 v43 的 pets_quota_guard：改用依方案的上限；計算方式不變＝自己的全部＋共享的）
create or replace function public.pawdays_pets_quota_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || new.owner_id::text, 0));
  if public.pawdays_pet_count(new.owner_id) >= public.pawdays_pet_quota_for(new.owner_id) then
    raise exception 'pet quota reached' using errcode = '22023';
  end if;
  new.archived_at := null; new.archived_reason := null;    -- 新毛孩不能一建立就封存
  return new;
end $$;
revoke all on function public.pawdays_pets_quota_guard() from public, anon, authenticated;

-- 照片總量（照片和文件的中繼資料列；寫入者都記在主照顧者 owner_id 底下）
create or replace function public.pawdays_storage_quota_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare q bigint := public.pawdays_storage_quota_bytes(new.owner_id);
        f integer := public.pawdays_storage_quota_files(new.owner_id);
begin
  if q is null and f is null then return new; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_storage_quota:' || new.owner_id::text, 0));
  if (q is not null and public.pawdays_storage_used_bytes(new.owner_id) + new.size_bytes > q)
     or (f is not null and public.pawdays_storage_used_files(new.owner_id) + 1 > f) then
    raise exception 'storage quota reached' using errcode = '22023';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_storage_quota_guard() from public, anon, authenticated;
drop trigger if exists media_assets_storage_quota on public.media_assets;
create trigger media_assets_storage_quota before insert on public.media_assets
  for each row execute function public.pawdays_storage_quota_guard();
do $$ begin
  if to_regclass('public.pet_documents') is not null then
    execute 'drop trigger if exists pet_documents_storage_quota on public.pet_documents';
    execute 'create trigger pet_documents_storage_quota before insert on public.pet_documents for each row execute function public.pawdays_storage_quota_guard()';
  end if;
end $$;

-- 推播：免費版不能新增裝置與提醒（RESTRICTIVE；未收費前因總開關關閉而不影響任何人）
do $$
declare t text;
begin
  foreach t in array array['push_subscriptions', 'push_reminders'] loop
    if to_regclass('public.' || t) is not null then
      execute format('drop policy if exists %I on public.%I', t || '_subscriber_insert', t);
      execute format('create policy %I on public.%I as restrictive for insert to authenticated with check (public.pawdays_effective_plan((select auth.uid())) = ''subscriber'')', t || '_subscriber_insert', t);
    end if;
  end loop;
end $$;

-- 接受邀請：家人上限改依主照顧者方案（訂閱版 5；免費版試用 1 位、到期後 0）；封存的毛孩不能加入；其餘與 v43 相同
create or replace function public.pawdays_accept_invite(invite_code text, member_name text default '')
returns uuid language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  inv public.pet_invites%rowtype;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if invite_code is null or char_length(invite_code) < 22 or char_length(invite_code) > 128 then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  select * into inv from public.pet_invites
    where code_hash = encode(pg_catalog.sha256(convert_to(invite_code, 'UTF8')), 'hex')
    for update;
  if not found or inv.used_at is not null or inv.expires_at < now() then
    raise exception 'invalid invite' using errcode = '22023';
  end if;
  if inv.owner_id = me then raise exception 'owner cannot join own pet' using errcode = '22023'; end if;
  if public.pawdays_pet_archived(inv.pet_id) then raise exception 'pet archived' using errcode = '22023'; end if;
  if (select count(*) from public.pet_members where pet_id = inv.pet_id)
       >= public.pawdays_family_quota_for(inv.owner_id) then
    raise exception 'member limit reached' using errcode = '22023';
  end if;
  -- 免費版家人共享試用：整個帳號只限 1 位家人，第一位加入時開始計 14 天，之後不能換人、不能重來
  if public.pawdays_billing_enforced() and public.pawdays_effective_plan(inv.owner_id) = 'free' then
    perform pg_advisory_xact_lock(hashtextextended('pawdays_family_trial:' || inv.owner_id::text, 0));
    insert into public.subscriptions(user_id) values (inv.owner_id) on conflict (user_id) do nothing;
    if exists (select 1 from public.subscriptions s where s.user_id = inv.owner_id
               and s.family_trial_member_id is not null and s.family_trial_member_id <> me) then
      raise exception 'member limit reached' using errcode = '22023';
    end if;
    update public.subscriptions set family_trial_started_at = now(), family_trial_member_id = me
      where user_id = inv.owner_id and family_trial_started_at is null;
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || me::text, 0));
  if not exists (select 1 from public.pet_members where pet_id = inv.pet_id and member_id = me)
     and public.pawdays_pet_count(me) >= public.pawdays_pet_quota_for(me) then
    raise exception 'pet quota reached' using errcode = '22023';
  end if;
  insert into public.pet_members(pet_id, owner_id, member_id, display_name)
    values (inv.pet_id, inv.owner_id, me, left(coalesce(btrim(member_name), ''), 40))
    on conflict (pet_id, member_id) do nothing;
  update public.pet_invites set used_at = now(), used_by = me where id = inv.id;
  return inv.pet_id;
end $$;
revoke all on function public.pawdays_accept_invite(text, text) from public, anon;
grant execute on function public.pawdays_accept_invite(text, text) to authenticated;

-- ===== 6. 套用權益（降級封存／共享凍結、續訂恢復）。付款後端改 subscriptions 時由觸發器呼叫；每日排程補跑到期的帳號 =====
create or replace function pawdays_private.apply_entitlements(u uuid)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  plan text := public.pawdays_effective_plan(u);
  slots integer; archived integer := 0; restored integer := 0; frozen integer := 0; resumed integer := 0; pushes integer := 0;
begin
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || u::text, 0));
  if plan = 'subscriber' then
    update public.pets set archived_at = null, archived_reason = null
      where owner_id = u and archived_reason = 'downgrade';
    get diagnostics restored = row_count;
    update public.pets set share_frozen_at = null where owner_id = u and share_frozen_at is not null;
    get diagnostics resumed = row_count;
    update public.subscriptions set free_pick_pending = false where user_id = u and free_pick_pending;
  else
    -- 自己的毛孩可保留的名額＝免費上限－已加入的共享毛孩（最少 0）；預設保留最早加入的
    slots := greatest(0, public.pawdays_pet_quota_for(u) - (select count(*) from public.pet_members where member_id = u)::int);
    with keep as (
      select id from public.pets where owner_id = u and archived_at is null order by created_at, id limit slots),
    arch as (
      update public.pets p set archived_at = now(), archived_reason = 'downgrade'
      where p.owner_id = u and p.archived_at is null and p.id not in (select id from keep)
      returning 1)
    select count(*) into archived from arch;
    -- 共享凍結在降級當下（已凍結的保留原本時間）
    -- （免費家人共享試用進行中則不凍結；試用到期由 pawdays_member_frozen_at 依時間判斷）
    update public.pets p set share_frozen_at = now()
      where p.owner_id = u and p.share_frozen_at is null
        and coalesce(public.pawdays_family_trial_end(u) <= now(), true)
        and exists (select 1 from public.pet_members m where m.pet_id = p.id);
    get diagnostics frozen = row_count;
    -- 推播：刪掉還沒送出的提醒（App 內待辦不受影響）
    if to_regclass('public.push_reminders') is not null then
      execute 'delete from public.push_reminders where owner_id = $1 and sent_at is null' using u;
      get diagnostics pushes = row_count;
    end if;
    if archived > 0 then
      update public.subscriptions set free_pick_pending = true where user_id = u;
    end if;
  end if;
  return jsonb_build_object('plan', plan, 'archived', archived, 'restored', restored,
                            'frozen', frozen, 'resumed', resumed, 'push_removed', pushes);
end $$;
revoke all on function pawdays_private.apply_entitlements(uuid) from public, anon, authenticated;

create or replace function public.pawdays_subscription_apply()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  perform pawdays_private.apply_entitlements(new.user_id);
  return new;
end $$;
revoke all on function public.pawdays_subscription_apply() from public, anon, authenticated;
drop trigger if exists subscriptions_apply on public.subscriptions;
create trigger subscriptions_apply after insert or update of plan, status, current_period_end on public.subscriptions
  for each row execute function public.pawdays_subscription_apply();

-- 每日補跑：到期但沒收到 webhook 的帳號
create or replace function pawdays_private.entitlement_sweep()
returns integer language plpgsql volatile security definer set search_path = ''
as $$
declare r record; n integer := 0;
begin
  for r in select user_id from public.subscriptions
           where status in ('trialing', 'active', 'past_due', 'canceled')
             and current_period_end < now() and current_period_end > now() - interval '60 days' loop
    perform pawdays_private.apply_entitlements(r.user_id); n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function pawdays_private.entitlement_sweep() from public, anon, authenticated;

-- ===== 7. 使用者自選保留的毛孩（降級後第一次免費，之後 30 天一次） =====
create or replace function public.pawdays_set_active_pets(keep_ids uuid[])
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  s public.subscriptions%rowtype;
  slots integer;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if public.pawdays_effective_plan(me) = 'subscriber' then
    return jsonb_build_object('changed', false, 'reason', 'subscriber');
  end if;
  keep_ids := coalesce(array(select distinct x from unnest(keep_ids) x where x is not null), '{}');
  if exists (select 1 from unnest(keep_ids) k where not exists (select 1 from public.pets p where p.id = k and p.owner_id = me)) then
    raise exception 'not your pet' using errcode = '42501';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || me::text, 0));
  slots := greatest(0, public.pawdays_pet_quota_for(me) - (select count(*) from public.pet_members where member_id = me)::int);
  if cardinality(keep_ids) > slots then raise exception 'too many active pets' using errcode = '22023'; end if;
  select * into s from public.subscriptions where user_id = me for update;
  if found and not s.free_pick_pending and s.active_pets_changed_at is not null
     and s.active_pets_changed_at > now() - interval '30 days' then
    raise exception 'active pets change cooldown' using errcode = '22023';
  end if;
  update public.pets set archived_at = case when id = any(keep_ids) then null else coalesce(archived_at, now()) end,
                         archived_reason = case when id = any(keep_ids) then null else 'downgrade' end
    where owner_id = me;
  insert into public.subscriptions(user_id, active_pets_changed_at, free_pick_pending)
    values (me, now(), false)
    on conflict (user_id) do update set active_pets_changed_at = now(), free_pick_pending = false;
  return jsonb_build_object('changed', true, 'active', cardinality(keep_ids));
end $$;
revoke all on function public.pawdays_set_active_pets(uuid[]) from public, anon;
grant execute on function public.pawdays_set_active_pets(uuid[]) to authenticated;


-- ===== 8. 好友邀請試用（站長 11/28；防濫用預設值待站長確認） =====
-- 信箱紀錄：只存小寫信箱的 SHA-256，帳號刪除後仍保留，用來判斷「全新帳號」（刪掉重辦不算新）。
create table if not exists pawdays_private.email_history (
  email_hash text primary key check (email_hash ~ '^[0-9a-f]{64}$'),
  first_user_id uuid not null,
  first_seen_at timestamptz not null default now()
);
revoke all on pawdays_private.email_history from public, anon, authenticated;
create or replace function pawdays_private.email_hash(e text)
returns text language sql immutable set search_path = ''
as $$ select encode(pg_catalog.sha256(convert_to(lower(btrim(e)), 'UTF8')), 'hex') $$;
revoke all on function pawdays_private.email_hash(text) from public, anon, authenticated;
create or replace function pawdays_private.record_email_history()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if new.email is not null and btrim(new.email) <> '' then
    insert into pawdays_private.email_history(email_hash, first_user_id)
      values (pawdays_private.email_hash(new.email), new.id) on conflict (email_hash) do nothing;
  end if;
  return new;
end $$;
revoke all on function pawdays_private.record_email_history() from public, anon, authenticated;
drop trigger if exists pawdays_email_history on auth.users;
create trigger pawdays_email_history after insert or update of email on auth.users
  for each row execute function pawdays_private.record_email_history();
-- 既有帳號補登（現有帳號都不是「新帳號」）
insert into pawdays_private.email_history(email_hash, first_user_id, first_seen_at)
  select pawdays_private.email_hash(u.email), u.id, coalesce(u.created_at, now()) from auth.users u
  where u.email is not null and btrim(u.email) <> ''
  on conflict (email_hash) do nothing;

create table if not exists public.referral_codes (
  id uuid primary key default gen_random_uuid(),
  inviter_id uuid not null references auth.users(id) on delete cascade,
  code_hash text not null unique check (code_hash ~ '^[0-9a-f]{64}$'),
  created_at timestamptz not null default now(),
  expires_at timestamptz not null,
  used_at timestamptz,
  used_by uuid,
  revoked_at timestamptz,
  constraint referral_codes_ttl check (expires_at <= created_at + interval '30 days')
);
create index if not exists referral_codes_inviter_idx on public.referral_codes(inviter_id);
alter table public.referral_codes enable row level security;
drop policy if exists referral_codes_read_own on public.referral_codes;
create policy referral_codes_read_own on public.referral_codes for select to authenticated
  using (inviter_id = (select auth.uid()));
revoke all on public.referral_codes from public, anon, authenticated;
grant select (id, inviter_id, created_at, expires_at, used_at, revoked_at) on public.referral_codes to authenticated;

-- 一個邀請人、一個被邀請人都只能各出現一次（每帳號一次獎勵）
create table if not exists public.referral_redemptions (
  id uuid primary key default gen_random_uuid(),
  code_id uuid not null references public.referral_codes(id) on delete restrict,
  inviter_id uuid not null unique,
  invitee_id uuid not null unique,
  redeemed_at timestamptz not null default now(),
  constraint referral_not_self check (inviter_id <> invitee_id)
);
alter table public.referral_redemptions enable row level security;
drop policy if exists referral_redemptions_read_own on public.referral_redemptions;
create policy referral_redemptions_read_own on public.referral_redemptions for select to authenticated
  using (inviter_id = (select auth.uid()) or invitee_id = (select auth.uid()));
revoke all on public.referral_redemptions from public, anon, authenticated;
grant select on public.referral_redemptions to authenticated;

create or replace function public.pawdays_referral_trial_days()
returns integer language sql stable set search_path = ''
as $$ select 14 $$;

-- 產生邀請碼（只回傳一次原始碼；資料庫只存雜湊）。免費版、還沒用過邀請獎勵的人才能產生；舊的未用碼自動作廢。
create or replace function public.pawdays_create_referral_code()
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  raw text := upper(left(replace(gen_random_uuid()::text, '-', ''), 10) || left(replace(gen_random_uuid()::text, '-', ''), 10));
  exp timestamptz := now() + interval '30 days';
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if public.pawdays_billing_enforced() and public.pawdays_effective_plan(me) = 'subscriber' then
    raise exception 'referral is for free plan' using errcode = '22023';
  end if;
  if exists (select 1 from public.referral_redemptions where inviter_id = me) then
    raise exception 'referral already used' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_referral:' || me::text, 0));
  update public.referral_codes set revoked_at = now() where inviter_id = me and used_at is null and revoked_at is null;
  insert into public.referral_codes(inviter_id, code_hash, expires_at)
    values (me, encode(pg_catalog.sha256(convert_to(raw, 'UTF8')), 'hex'), exp);
  return jsonb_build_object('code', raw, 'expires_at', exp);
end $$;
revoke all on function public.pawdays_create_referral_code() from public, anon;
grant execute on function public.pawdays_create_referral_code() to authenticated;

-- 發 14 天好友試用給一個帳號（內部用）。已在付費期內的人：延長 14 天，不改來源。
create or replace function pawdays_private.grant_referral_trial(u uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare d interval := make_interval(days => public.pawdays_referral_trial_days());
begin
  insert into public.subscriptions(user_id) values (u) on conflict (user_id) do nothing;
  update public.subscriptions s set
    referral_trial_used = true,
    current_period_end = case when s.status in ('trialing', 'active') and s.current_period_end > now()
                              then s.current_period_end + d else now() + d end,
    plan = 'subscriber',
    source = case when s.status in ('trialing', 'active') and s.current_period_end > now() then s.source else 'referral' end,
    status = case when s.status in ('trialing', 'active') and s.current_period_end > now() then s.status else 'trialing' end
  where s.user_id = u;
end $$;
revoke all on function pawdays_private.grant_referral_trial(uuid) from public, anon, authenticated;

-- 被邀請人兌換（App 在新帳號第一次登入時呼叫）。全部檢查都在伺服器：
--   碼有效、沒用過、沒過期、沒作廢；不能邀自己；被邀請人是 7 天內新建、已驗證信箱、這個信箱第一次出現的帳號；
--   邀請人、被邀請人各只能拿一次獎勵。
create or replace function public.pawdays_redeem_referral(invite_code text)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  c public.referral_codes%rowtype;
  usr record;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if invite_code is null or char_length(invite_code) <> 20 then raise exception 'invalid code' using errcode = '22023'; end if;
  select * into c from public.referral_codes
    where code_hash = encode(pg_catalog.sha256(convert_to(upper(invite_code), 'UTF8')), 'hex') for update;
  if not found or c.used_at is not null or c.revoked_at is not null or c.expires_at < now() then
    raise exception 'invalid code' using errcode = '22023';
  end if;
  if c.inviter_id = me then raise exception 'cannot invite yourself' using errcode = '22023'; end if;
  select u.created_at, u.email_confirmed_at, u.email into usr from auth.users u where u.id = me;
  if usr.email_confirmed_at is null then raise exception 'email not verified' using errcode = '22023'; end if;
  if usr.created_at < now() - interval '7 days'
     or not exists (select 1 from pawdays_private.email_history h
                    where h.email_hash = pawdays_private.email_hash(usr.email) and h.first_user_id = me) then
    raise exception 'not a new account' using errcode = '22023';
  end if;
  if exists (select 1 from public.referral_redemptions where invitee_id = me or inviter_id = c.inviter_id) then
    raise exception 'referral already used' using errcode = '22023';
  end if;
  insert into public.referral_redemptions(code_id, inviter_id, invitee_id) values (c.id, c.inviter_id, me);
  update public.referral_codes set used_at = now(), used_by = me where id = c.id;
  perform pawdays_private.grant_referral_trial(c.inviter_id);
  perform pawdays_private.grant_referral_trial(me);
  return jsonb_build_object('ok', true, 'trial_days', public.pawdays_referral_trial_days());
end $$;
revoke all on function public.pawdays_redeem_referral(text) from public, anon;
grant execute on function public.pawdays_redeem_referral(text) to authenticated;

-- 排程（只在 Supabase 執行；沒有 pg_cron 的測試環境自動略過）
do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-entitlement-sweep';
    perform cron.schedule('pawdays-entitlement-sweep', '41 3 * * *', 'select pawdays_private.entitlement_sweep()');
  end if;
end $$;

commit;

-- 已知限制（寫在規格）：
-- * 照片總量依照 media_assets／pet_documents 中繼資料計算；只上傳 Storage 檔案而不建中繼資料列的情況，靠既有清理工作處理。
-- * 共享毛孩不論是否凍結都算進家人自己的毛孩數（沿用 v43）。
-- * 凍結期間家人的讀取多一層 RESTRICTIVE 檢查（每列呼叫 pawdays_member_frozen_at）；資料量大時再評估效能。
-- * pawdays_set_active_pets 由 SECURITY DEFINER 執行，所以 pets_not_archived_update 不會擋到它。
