-- 已於 2026-11-28 經站長核准套用；總開關預設關（pawdays_billing_enforced() = false，使用者看不到任何改變）
-- PawDays v45｜訂閱權益（免費版／訂閱版）與降級防白嫖規則（2026-11-28；規格見 docs/SPEC_SUBSCRIPTION_ENTITLEMENTS.md）
-- 建立在 v28（家人共享）、v39（推播）、v43（毛孩上限含共享）之上。內容：
--   1. subscriptions：每個帳號一列。使用者只能讀自己的；只有付款後端（service_role／webhook）能寫。
--   2. pawdays_billing_enforced()：總開關，預設 false。關閉時所有人維持目前行為（毛孩 2 隻、家人 5 位、
--      推播可用、照片不設總量），套用本檔不會改變任何人的使用。開始收費時才改成 true（另一個小變更，需站長核准）。
--   3. 有效方案 pawdays_effective_plan(u)：trialing／active／canceled（已取消但本期未到期）且未到期，或 past_due 仍在寬限期內 → 'subscriber'，否則 'free'。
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
--  10. 好友邀請（站長 11/28）：邀請碼單次使用、30 天過期，每人最多 10 個待完成邀請。好友用全新帳號、驗證信箱後兌換，
--      馬上得 14 天訂閱版試用；邀請人的獎勵要等好友「活躍」（1 隻毛孩＋14 天內 3 天有紀錄）才發，第 1 次是 14 天試用，
--      第 2 次起是照片名額、折價券、付費加送一個月、徽章（級距可調）。試用不自動續費、不需付款資料，到期照降級規則封存。
--  11. 試用資格綁身分（先不用簡訊）：正規化信箱＋Google sub＋Apple sub 的加鹽雜湊；整個帳號所有身分合併一生一次 14 天試用（一般或好友擇一）；
--      擋拋棄式信箱網域；同一裝置 30 天最多 2 次試用、同一網路超過 2 次標記待審。付費訂閱不需額外驗證。
--   9. 上限（站長 11/28 核准）：訂閱版毛孩 10 隻、照片＋文件 5 GB；免費版毛孩 2 隻、照片 100 張（＋邀請獎勵）、文件 30 份，分開計算。
--  12. 價格（站長 11/28 核准，資料庫不存價格，由付款平台設定）：月費 NT$120、年費 NT$1,290；首次訂閱多送 1 個月
--      （每個身分一生一次，與好友邀請第 5 位「付費加送 1 個月」不疊加，兩者都有時只送 1 個月），見 pawdays_grant_first_paid_bonus。
--  13. 備份 ZIP 還原只還原紀錄與照片，不含也不能改訂閱權益、試用、邀請與獎勵（沒有任何 RPC 能從 App 寫這些表）。
--  14. 身分雜湊用伺服器端祕密金鑰的 HMAC-SHA256。金鑰在套用時由資料庫產生（pgcrypto gen_random_bytes 32 bytes；沒有 pgcrypto 時用
--      gen_random_uuid），只存在 pawdays_private.config，App／anon／authenticated 都讀不到；不進 repo、不印出。
--      套用版不再優先讀 Vault：之後若在 Vault 另建金鑰，所有既有雜湊會對不上，所以金鑰固定在 config（換金鑰需另寫遷移）。
--  15. auth.users／auth.identities 上的登記觸發器出錯時只略過登記、不擋註冊或登入（沒登記的帳號拿不到試用＝安全側失敗）。
-- 不改既有資料列；可重複執行。回滾：supabase/checks/v45-subscription-rollback.sql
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
  external_ref text check (char_length(external_ref) <= 200),      -- 付款平台的訂閱編號（不放卡號等敏感資料）
  active_pets_changed_at timestamptz,                               -- 上次自選保留毛孩的時間（冷卻 30 天）
  free_pick_pending boolean not null default false,                 -- 降級後第一次自選不算冷卻
  family_trial_started_at timestamptz,                              -- 免費版家人共享試用開始（第一位家人加入時），永不重設
  family_trial_member_id uuid,                                      -- 試用期間唯一能加入的家人
  first_paid_bonus_at timestamptz,                                  -- 首次訂閱多送 1 個月的發放時間（一生一次）
  updated_at timestamptz not null default now(),
  constraint subscriptions_paid_has_period check (status not in ('trialing', 'active', 'past_due') or (current_period_end is not null and (period is not null or source = 'referral'))),
  constraint subscriptions_trial_flag check (status <> 'trialing' or trial_used)
);
alter table public.subscriptions add column if not exists first_paid_bonus_at timestamptz;
alter table public.subscriptions enable row level security;
drop policy if exists subscriptions_read_own on public.subscriptions;
create policy subscriptions_read_own on public.subscriptions for select to authenticated
  using (user_id = (select auth.uid()));
revoke all on public.subscriptions from public, anon, authenticated;
grant select on public.subscriptions to authenticated;
grant select, insert, update, delete on public.subscriptions to service_role;

-- 試用只能一次：trial_used 不能從 true 改回 false（連 service_role 也不行）；第一次開試用時檢查並登記手機
create or replace function public.pawdays_subscription_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if tg_op = 'UPDATE' and old.trial_used and not new.trial_used then
    raise exception 'trial already used' using errcode = '22023';
  end if;
  if new.trial_used and (tg_op = 'INSERT' or not old.trial_used) then
    perform pawdays_private.claim_email_trial(new.user_id);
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
           (s.status in ('trialing', 'active', 'canceled') and s.current_period_end > now())   -- 已取消：用到本期結束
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
-- 免費版：照片 100 張（邀請獎勵可加名額，見第 8 節）、文件 30 份，分開計算（站長 11/28 核准）；訂閱版看總容量 5 GB
create or replace function public.pawdays_storage_quota_files(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$ select null::integer $$;   -- 照片名額，先佔位，第 8 節定義實際內容
create or replace function public.pawdays_document_quota_files(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select case when not public.pawdays_billing_enforced() then null::integer
              when public.pawdays_effective_plan(u) = 'subscriber' then null::integer
              else 30 end
$$;
create or replace function public.pawdays_storage_used_files(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$ select count(*)::int from public.media_assets where owner_id = u $$;   -- 照片張數
create or replace function public.pawdays_document_used_files(u uuid)
returns integer language plpgsql stable security definer set search_path = ''
as $$
declare d integer := 0;
begin
  if to_regclass('public.pet_documents') is not null then
    execute 'select count(*)::int from public.pet_documents where owner_id = $1' into d using u;
  end if;
  return d;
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
  public.pawdays_storage_used_files(uuid), public.pawdays_document_quota_files(uuid), public.pawdays_document_used_files(uuid),
  public.pawdays_family_trial_days(), public.pawdays_family_trial_end(uuid) from public, anon, authenticated;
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
    'document_quota_files', public.pawdays_document_quota_files((select auth.uid())),
    'document_used_files', public.pawdays_document_used_files((select auth.uid())),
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
as $$
  -- 只回答自己（主照顧者或家人）看得到的毛孩，避免用任意 UUID 探測別人的毛孩是否存在／封存
  select coalesce((select p.archived_at is not null from public.pets p where p.id = target_pet
                   and (p.owner_id = (select auth.uid())
                        or exists (select 1 from public.pet_members m where m.pet_id = p.id and m.member_id = (select auth.uid())))), false)
$$;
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
-- 共享凍結：家人也不能改名／覆蓋／刪除這隻毛孩的檔案；只看得到凍結前上傳的檔案（站長 11/28 核准：家人寫入全面停止）
drop policy if exists pawdays_file_frozen_update on storage.objects;
create policy pawdays_file_frozen_update on storage.objects as restrictive for update to authenticated using (
  bucket_id <> 'pawdays-private' or (storage.foldername(name))[2] !~ '^[0-9a-f-]{36}$'
  or public.pawdays_member_frozen_at(((storage.foldername(name))[2])::uuid) is null);
drop policy if exists pawdays_file_frozen_delete on storage.objects;
create policy pawdays_file_frozen_delete on storage.objects as restrictive for delete to authenticated using (
  bucket_id <> 'pawdays-private' or (storage.foldername(name))[2] !~ '^[0-9a-f-]{36}$'
  or public.pawdays_member_frozen_at(((storage.foldername(name))[2])::uuid) is null);
drop policy if exists pawdays_file_frozen_read on storage.objects;
create policy pawdays_file_frozen_read on storage.objects as restrictive for select to authenticated using (
  bucket_id <> 'pawdays-private' or (storage.foldername(name))[2] !~ '^[0-9a-f-]{36}$'
  or created_at <= coalesce(public.pawdays_member_frozen_at(((storage.foldername(name))[2])::uuid), 'infinity'::timestamptz));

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
        is_doc boolean := tg_table_name = 'pet_documents';
        f integer := case when is_doc then public.pawdays_document_quota_files(new.owner_id)
                          else public.pawdays_storage_quota_files(new.owner_id) end;
begin
  if q is null and f is null then return new; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_storage_quota:' || new.owner_id::text, 0));
  if (q is not null and public.pawdays_storage_used_bytes(new.owner_id) + new.size_bytes > q)
     or (f is not null and (case when is_doc then public.pawdays_document_used_files(new.owner_id)
                                 else public.pawdays_storage_used_files(new.owner_id) end) + 1 > f) then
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


-- ===== 8. 身分（信箱／Google／Apple）綁定試用資格＋好友邀請＋防濫用（站長 11/28：先不用簡訊；獎勵與防濫用預設值可調整） =====
-- 一個「正規化信箱」一生只有一次 14 天試用（一般或好友試用擇一）。只存加鹽雜湊；刪帳號重辦同信箱不會重來。
-- 付費訂閱不需要任何額外驗證；這些檢查只用在試用與邀請獎勵。
create table if not exists pawdays_private.config (
  key text primary key,
  value text not null
);
alter table pawdays_private.config enable row level security;   -- 沒有任何政策：只有擁有者（SECURITY DEFINER 函式）讀得到
revoke all on pawdays_private.config from public, anon, authenticated;
do $$
declare v text;
begin
  if not exists (select 1 from pawdays_private.config where key = 'hash_salt') then
    if to_regproc('extensions.gen_random_bytes') is not null then
      execute 'select encode(extensions.gen_random_bytes(32), ''hex'')' into v;
    else
      v := replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', '');
    end if;
    insert into pawdays_private.config(key, value) values ('hash_salt', v) on conflict (key) do nothing;
  end if;
end $$;

-- HMAC-SHA256（RFC 2104），只用內建 sha256，不依賴 pgcrypto。
create or replace function pawdays_private.hmac_sha256(k bytea, m bytea)
returns bytea language plpgsql immutable set search_path = ''
as $$
declare kb bytea := k; ipad bytea; opad bytea; i int;
begin
  if length(kb) > 64 then kb := pg_catalog.sha256(kb); end if;
  kb := kb || decode(repeat('00', 64 - length(kb)), 'hex');
  ipad := kb; opad := kb;
  for i in 0..63 loop
    ipad := set_byte(ipad, i, get_byte(kb, i) # 54);
    opad := set_byte(opad, i, get_byte(kb, i) # 92);
  end loop;
  return pg_catalog.sha256(opad || pg_catalog.sha256(ipad || m));
end $$;
revoke all on function pawdays_private.hmac_sha256(bytea, bytea) from public, anon, authenticated;

-- 祕密金鑰：套用時隨機產生、只存在資料庫裡的 pawdays_private.config.hash_salt（固定來源，避免雜湊對不上）。
create or replace function pawdays_private.identity_secret()
returns text language sql stable security definer set search_path = ''
as $$ select value from pawdays_private.config where key = 'hash_salt' $$;
revoke all on function pawdays_private.identity_secret() from public, anon, authenticated;

create or replace function pawdays_private.salted_hash(v text)
returns text language sql stable security definer set search_path = ''
as $$
  select case when nullif(btrim(coalesce(v, '')), '') is null then null
    else encode(pawdays_private.hmac_sha256(convert_to(pawdays_private.identity_secret(), 'UTF8'), convert_to(v, 'UTF8')), 'hex') end
$$;
revoke all on function pawdays_private.salted_hash(text) from public, anon, authenticated;

-- 信箱正規化：小寫；gmail／googlemail 去掉點和 +標籤；只對確定支援 +標籤 的 outlook／hotmail／live／icloud／me／proton／fastmail 去掉 +標籤，
-- 其他網域一律不動（避免把不同人誤判成同一人）
create or replace function pawdays_private.email_norm(e text)
returns text language plpgsql immutable set search_path = ''
as $$
declare v text := lower(btrim(coalesce(e, ''))); loc text; dom text;
begin
  if position('@' in v) = 0 then return null; end if;
  loc := split_part(v, '@', 1); dom := split_part(v, '@', 2);
  if loc = '' or dom = '' then return null; end if;
  if dom = 'googlemail.com' then dom := 'gmail.com'; end if;
  if dom in ('gmail.com', 'outlook.com', 'hotmail.com', 'live.com', 'icloud.com', 'me.com',
             'proton.me', 'protonmail.com', 'fastmail.com') then
    loc := split_part(loc, '+', 1);
  end if;
  if dom = 'gmail.com' then loc := replace(loc, '.', ''); end if;
  return loc || '@' || dom;
end $$;
revoke all on function pawdays_private.email_norm(text) from public, anon, authenticated;
create or replace function pawdays_private.email_hash(e text)
returns text language sql stable security definer set search_path = ''
as $$ select pawdays_private.salted_hash(pawdays_private.email_norm(e)) $$;
revoke all on function pawdays_private.email_hash(text) from public, anon, authenticated;

-- 拋棄式信箱網域清單（後台可維護；App 讀不到）
create table if not exists public.disposable_email_domains (
  domain text primary key check (domain = lower(domain) and position('@' in domain) = 0),
  added_at timestamptz not null default now()
);
alter table public.disposable_email_domains enable row level security;
revoke all on public.disposable_email_domains from public, anon, authenticated;
grant select, insert, delete on public.disposable_email_domains to service_role;
insert into public.disposable_email_domains(domain) values
  ('mailinator.com'), ('guerrillamail.com'), ('sharklasers.com'), ('10minutemail.com'), ('temp-mail.org'),
  ('yopmail.com'), ('trashmail.com'), ('getnada.com'), ('dispostable.com'), ('maildrop.cc'),
  ('tempmail.com'), ('throwawaymail.com'), ('fakeinbox.com'), ('mailnesia.com'), ('moakt.com')
  on conflict (domain) do nothing;

-- 身分登記（墓碑）：正規化信箱、Google sub、Apple sub 都各記一列，帳號刪除後仍保留。
-- Apple 可能給「隱藏我的信箱」轉寄地址，所以 Apple／Google 以 provider sub 為準。
create table if not exists pawdays_private.identity_registry (
  key_hash text primary key check (key_hash ~ '^[0-9a-f]{64}$'),
  kind text not null check (kind in ('email', 'google', 'apple')),
  first_user_id uuid not null,
  first_seen_at timestamptz not null default now(),
  trial_used_at timestamptz,
  trial_user_id uuid,
  first_paid_bonus_at timestamptz                -- 這個身分已拿過「首次訂閱多送 1 個月」
);
alter table pawdays_private.identity_registry add column if not exists first_paid_bonus_at timestamptz;
alter table pawdays_private.identity_registry enable row level security;
revoke all on pawdays_private.identity_registry from public, anon, authenticated;

create or replace function pawdays_private.provider_key(provider text, sub text)
returns text language sql stable security definer set search_path = ''
as $$ select case when provider in ('google', 'apple') and nullif(btrim(coalesce(sub, '')), '') is not null
                  then pawdays_private.salted_hash(provider || ':' || btrim(sub)) end $$;
revoke all on function pawdays_private.provider_key(text, text) from public, anon, authenticated;

-- 一個帳號目前所有可用來判斷試用資格的鍵（已驗證信箱＋已綁定的 Google／Apple）
create or replace function pawdays_private.account_keys(u uuid)
returns table(key_hash text, kind text) language sql stable security definer set search_path = ''
as $$
  select pawdays_private.email_hash(au.email), 'email' from auth.users au
    where au.id = u and au.email_confirmed_at is not null and pawdays_private.email_hash(au.email) is not null
  union
  select pawdays_private.provider_key(i.provider, i.provider_id), i.provider from auth.identities i
    where i.user_id = u and pawdays_private.provider_key(i.provider, i.provider_id) is not null
$$;
revoke all on function pawdays_private.account_keys(uuid) from public, anon, authenticated;

create or replace function pawdays_private.record_email()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare h text;
begin
  begin
    h := pawdays_private.email_hash(new.email);
    if h is not null and new.email_confirmed_at is not null then
      insert into pawdays_private.identity_registry(key_hash, kind, first_user_id) values (h, 'email', new.id)
        on conflict (key_hash) do nothing;
    end if;
  exception when others then
    raise warning 'pawdays identity registry skipped';   -- 不擋註冊／驗證信箱；沒登記＝拿不到試用
  end;
  return new;
end $$;
revoke all on function pawdays_private.record_email() from public, anon, authenticated;
drop trigger if exists pawdays_email_registry on auth.users;
create trigger pawdays_email_registry after insert or update of email, email_confirmed_at on auth.users
  for each row execute function pawdays_private.record_email();

-- 綁定 Google／Apple 時登記；同一個 Google／Apple 身分只能綁一個帳號（Supabase 本身的唯一限制）。
-- 若這個身分以前在別的帳號（已刪除）用過，這個帳號就不算新帳號、拿不到試用（由 trial_block_reason 判斷）。
create or replace function pawdays_private.record_identity()
returns trigger language plpgsql security definer set search_path = ''
as $$
declare h text;
begin
  begin
    h := pawdays_private.provider_key(new.provider, new.provider_id);
    if h is not null then
      insert into pawdays_private.identity_registry(key_hash, kind, first_user_id) values (h, new.provider, new.user_id)
        on conflict (key_hash) do nothing;
      -- 帳號已用過試用：新綁的身分也一併標記
      if exists (select 1 from public.subscriptions s where s.user_id = new.user_id and s.trial_used) then
        update pawdays_private.identity_registry set trial_used_at = coalesce(trial_used_at, now()),
               trial_user_id = coalesce(trial_user_id, new.user_id) where key_hash = h;
      end if;
    end if;
  exception when others then
    raise warning 'pawdays identity registry skipped';   -- 不擋登入／綁定；沒登記＝拿不到試用
  end;
  return new;
end $$;
revoke all on function pawdays_private.record_identity() from public, anon, authenticated;
drop trigger if exists pawdays_identity_registry on auth.identities;
create trigger pawdays_identity_registry after insert or update of provider_id on auth.identities
  for each row execute function pawdays_private.record_identity();

insert into pawdays_private.identity_registry(key_hash, kind, first_user_id, first_seen_at)
  select pawdays_private.email_hash(u.email), 'email', u.id, coalesce(u.email_confirmed_at, now()) from auth.users u
  where u.email_confirmed_at is not null and pawdays_private.email_hash(u.email) is not null
  on conflict (key_hash) do nothing;
insert into pawdays_private.identity_registry(key_hash, kind, first_user_id, first_seen_at)
  select pawdays_private.provider_key(i.provider, i.provider_id), i.provider, i.user_id, coalesce(i.created_at, now())
  from auth.identities i where pawdays_private.provider_key(i.provider, i.provider_id) is not null
  on conflict (key_hash) do nothing;

-- 這個帳號能不能拿試用（整個帳號所有身分合併算一次）：
--   有已驗證信箱或已綁 Google／Apple；不是拋棄式信箱；每個鍵第一次出現都是這個帳號；任何一個鍵都沒用過試用
create or replace function pawdays_private.trial_block_reason(u uuid)
returns text language sql stable security definer set search_path = ''
as $$
  with k as (select * from pawdays_private.account_keys(u)),
       au as (select email, email_confirmed_at from auth.users where id = u)
  select case
    when not exists (select 1 from k) then 'email not verified'
    when exists (select 1 from au where email_confirmed_at is not null and exists (
           select 1 from public.disposable_email_domains d where d.domain = split_part(lower(btrim(coalesce(au.email, ''))), '@', 2)))
      then 'disposable email'
    when exists (select 1 from k left join pawdays_private.identity_registry r on r.key_hash = k.key_hash
                 where r.key_hash is null or r.first_user_id <> u) then 'not a new account'
    when exists (select 1 from k join pawdays_private.identity_registry r on r.key_hash = k.key_hash
                 where r.trial_used_at is not null) then 'trial already used'
  end
$$;
revoke all on function pawdays_private.trial_block_reason(uuid) from public, anon, authenticated;

create or replace function pawdays_private.claim_email_trial(u uuid)
returns void language plpgsql volatile security definer set search_path = ''
as $$
declare why text := coalesce(pawdays_private.trial_block_reason(u), '');
begin
  if why <> '' then raise exception '%', why using errcode = '22023'; end if;
  update pawdays_private.identity_registry set trial_used_at = now(), trial_user_id = u
    where key_hash in (select key_hash from pawdays_private.account_keys(u));
end $$;
revoke all on function pawdays_private.claim_email_trial(uuid) from public, anon, authenticated;

-- 試用領取紀錄（裝置與網路訊號，只存加鹽雜湊）：同一裝置 30 天內最多 2 次（超過直接擋），
-- 同一網路位址 30 天內超過 2 次只標記待審（共用網路很常見，不硬擋）
create table if not exists pawdays_private.trial_claims (
  id bigint generated always as identity primary key,
  user_id uuid not null,
  device_hash text,
  ip_hash text,
  claimed_at timestamptz not null default now()
);
create index if not exists trial_claims_device_idx on pawdays_private.trial_claims(device_hash, claimed_at);
create index if not exists trial_claims_ip_idx on pawdays_private.trial_claims(ip_hash, claimed_at);
alter table pawdays_private.trial_claims enable row level security;
revoke all on pawdays_private.trial_claims from public, anon, authenticated;

-- 邀請碼：信箱已驗證的帳號都能產生；單次使用、30 天過期；資料庫只存雜湊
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

-- 兌換紀錄：被邀請人只能出現一次。邀請人的獎勵要等被邀請人「活躍」才發：
-- 已驗證信箱＋建立至少 1 隻毛孩＋兌換後 14 天內有 3 個不同日子的紀錄。invite_no＝第幾個活躍的被邀請人。
create table if not exists public.referral_redemptions (
  id uuid primary key default gen_random_uuid(),
  code_id uuid not null references public.referral_codes(id) on delete restrict,
  inviter_id uuid not null,
  invitee_id uuid not null unique,
  status text not null default 'pending' check (status in ('pending', 'activated', 'expired', 'flagged')),
  invite_no integer check (invite_no >= 1),
  redeemed_at timestamptz not null default now(),
  activated_at timestamptz,
  flag_reason text,
  constraint referral_not_self check (inviter_id <> invitee_id),
  constraint referral_activated_no check ((status = 'activated') = (invite_no is not null)),
  unique (inviter_id, invite_no)
);
create index if not exists referral_redemptions_inviter_idx on public.referral_redemptions(inviter_id, status);
alter table public.referral_redemptions enable row level security;
drop policy if exists referral_redemptions_read_own on public.referral_redemptions;
create policy referral_redemptions_read_own on public.referral_redemptions for select to authenticated
  using (inviter_id = (select auth.uid()) or invitee_id = (select auth.uid()));
revoke all on public.referral_redemptions from public, anon, authenticated;
grant select (id, inviter_id, invitee_id, status, invite_no, redeemed_at, activated_at) on public.referral_redemptions to authenticated;
grant select, update (status, flag_reason) on public.referral_redemptions to service_role;

-- 獎勵級距（可調整；預設值待站長確認）。kind：
--   trial_days               訂閱版試用 N 天（只有第一次成功邀請；信箱／帳號沒用過試用才發）
--   photo_slots              免費版永久多 N 個照片名額
--   coupon_first_payment     訂閱版首次付款 N% 折扣（月費或年費），單次使用
--   paid_bonus_month         開始付費訂閱時多送 N 個月（不付費就不會變成訂閱版）
--   badge                    「推廣大使」徽章
--   coupon_yearly_first_year 年費第一年 N% 折扣，單次使用
create table if not exists public.referral_reward_tiers (
  invite_no integer not null check (invite_no >= 1),
  kind text not null check (kind in ('trial_days', 'photo_slots', 'coupon_first_payment', 'paid_bonus_month', 'badge', 'coupon_yearly_first_year')),
  amount integer not null default 0 check (amount >= 0),
  expires_days integer check (expires_days > 0),
  enabled boolean not null default true,
  primary key (invite_no, kind)
);
alter table public.referral_reward_tiers enable row level security;
drop policy if exists referral_reward_tiers_read on public.referral_reward_tiers;
create policy referral_reward_tiers_read on public.referral_reward_tiers for select to authenticated using (enabled);
revoke all on public.referral_reward_tiers from public, anon, authenticated;
grant select on public.referral_reward_tiers to authenticated;
insert into public.referral_reward_tiers(invite_no, kind, amount, expires_days) values
  (1, 'trial_days', 14, null),
  (2, 'photo_slots', 20, null),
  (3, 'coupon_first_payment', 20, 90),
  (5, 'paid_bonus_month', 1, null),
  (10, 'badge', 0, null),
  (10, 'coupon_yearly_first_year', 30, 90)
  on conflict (invite_no, kind) do nothing;

-- 發出去的獎勵（每個帳號每種獎勵最多一次＝總量上限）。折價券只能用一次、90 天過期；由付款後端標記已使用。
create table if not exists public.referral_rewards (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  invite_no integer not null,
  kind text not null,
  amount integer not null default 0,
  granted_at timestamptz not null default now(),
  expires_at timestamptz,
  used_at timestamptz,
  unique (user_id, kind)
);
alter table public.referral_rewards enable row level security;
drop policy if exists referral_rewards_read_own on public.referral_rewards;
create policy referral_rewards_read_own on public.referral_rewards for select to authenticated
  using (user_id = (select auth.uid()));
revoke all on public.referral_rewards from public, anon, authenticated;
grant select on public.referral_rewards to authenticated;
grant select, update (used_at) on public.referral_rewards to service_role;

-- 免費版照片名額＝100＋邀請獎勵（photo_slots）
create or replace function public.pawdays_bonus_photo_slots(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$ select coalesce((select sum(amount) from public.referral_rewards where user_id = u and kind = 'photo_slots'), 0)::int $$;
revoke all on function public.pawdays_bonus_photo_slots(uuid) from public, anon, authenticated;
create or replace function public.pawdays_storage_quota_files(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select case when not public.pawdays_billing_enforced() then null::integer
              when public.pawdays_effective_plan(u) = 'subscriber' then null::integer
              else 100 + public.pawdays_bonus_photo_slots(u) end
$$;

create or replace function public.pawdays_referral_trial_days()
returns integer language sql stable set search_path = ''
as $$ select coalesce((select amount from public.referral_reward_tiers where invite_no = 1 and kind = 'trial_days' and enabled), 14) $$;
revoke all on function public.pawdays_referral_trial_days() from public, anon;
grant execute on function public.pawdays_referral_trial_days() to authenticated;

-- 每個邀請人最多 10 個「待完成」邀請（未用的碼＋還沒活躍的被邀請人）
create or replace function public.pawdays_create_referral_code()
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  raw text := upper(left(replace(gen_random_uuid()::text, '-', ''), 10) || left(replace(gen_random_uuid()::text, '-', ''), 10));
  exp timestamptz := now() + interval '30 days';
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if not exists (select 1 from auth.users where id = me and email_confirmed_at is not null) then
    raise exception 'email not verified' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_referral:' || me::text, 0));
  if (select count(*) from public.referral_codes where inviter_id = me and used_at is null and revoked_at is null and expires_at > now())
   + (select count(*) from public.referral_redemptions where inviter_id = me and status = 'pending') >= 10 then
    raise exception 'too many pending invites' using errcode = '22023';
  end if;
  insert into public.referral_codes(inviter_id, code_hash, expires_at)
    values (me, encode(pg_catalog.sha256(convert_to(raw, 'UTF8')), 'hex'), exp);
  return jsonb_build_object('code', raw, 'expires_at', exp);
end $$;
revoke all on function public.pawdays_create_referral_code() from public, anon;
grant execute on function public.pawdays_create_referral_code() to authenticated;

-- 發 14 天試用（內部用）。一次試用／每個信箱＋每個帳號（一般試用或好友試用擇一）。不能發就回 false。
create or replace function pawdays_private.grant_referral_trial(u uuid)
returns boolean language plpgsql volatile security definer set search_path = ''
as $$
declare d interval := make_interval(days => public.pawdays_referral_trial_days());
begin
  insert into public.subscriptions(user_id) values (u) on conflict (user_id) do nothing;
  perform 1 from public.subscriptions where user_id = u for update;   -- 同一帳號的並行發放排隊，只會發一次
  if pawdays_private.trial_block_reason(u) is not null
     or exists (select 1 from public.subscriptions where user_id = u and trial_used) then
    return false;
  end if;
  -- 已在付費期內：試用加在到期日之後，不改來源；否則以好友試用開始
  update public.subscriptions s set
    trial_used = true,
    current_period_end = case when s.status in ('trialing', 'active') and s.current_period_end > now()
                              then s.current_period_end + d else now() + d end,
    plan = 'subscriber',
    source = case when s.status in ('trialing', 'active') and s.current_period_end > now() then s.source else 'referral' end,
    status = case when s.status in ('trialing', 'active') and s.current_period_end > now() then s.status else 'trialing' end
  where s.user_id = u;
  return true;
end $$;
revoke all on function pawdays_private.grant_referral_trial(uuid) from public, anon, authenticated;

-- 依第 N 次成功邀請發獎勵給邀請人（每種獎勵每帳號最多一次）
create or replace function pawdays_private.grant_inviter_rewards(inviter uuid, n integer)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare t record; out jsonb := '[]'::jsonb;
begin
  for t in select * from public.referral_reward_tiers where invite_no = n and enabled loop
    if t.kind = 'trial_days' then
      if pawdays_private.grant_referral_trial(inviter) then
        insert into public.referral_rewards(user_id, invite_no, kind, amount) values (inviter, n, t.kind, t.amount)
          on conflict (user_id, kind) do nothing;
        out := out || to_jsonb(t.kind);
      end if;
    else
      insert into public.referral_rewards(user_id, invite_no, kind, amount, expires_at)
        values (inviter, n, t.kind, t.amount, case when t.expires_days is not null then now() + make_interval(days => t.expires_days) end)
        on conflict (user_id, kind) do nothing;
      if found then out := out || to_jsonb(t.kind); end if;
    end if;
  end loop;
  return out;
end $$;
revoke all on function pawdays_private.grant_inviter_rewards(uuid, integer) from public, anon, authenticated;

-- 被邀請人兌換（新帳號驗證信箱後由 App 呼叫；device_id 是 App 本機產生的隨機碼）。
-- 被邀請人的 14 天試用在這時開始；邀請人的獎勵等被邀請人活躍後才發。
create or replace function public.pawdays_redeem_referral(invite_code text, device_id text default null)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  c public.referral_codes%rowtype;
  why text;
  dh text := pawdays_private.salted_hash('device:' || nullif(left(btrim(coalesce(device_id, '')), 128), ''));
  ih text := pawdays_private.salted_hash('ip:' || nullif(btrim(split_part(coalesce(
               (nullif(current_setting('request.headers', true), '')::jsonb ->> 'x-forwarded-for'), ''), ',', 1)), ''));
  flag text;
  got_trial boolean;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if invite_code is null or char_length(invite_code) <> 20 then raise exception 'invalid code' using errcode = '22023'; end if;
  select * into c from public.referral_codes
    where code_hash = encode(pg_catalog.sha256(convert_to(upper(invite_code), 'UTF8')), 'hex') for update;
  if not found or c.used_at is not null or c.revoked_at is not null or c.expires_at < now() then
    raise exception 'invalid code' using errcode = '22023';
  end if;
  if c.inviter_id = me then raise exception 'cannot invite yourself' using errcode = '22023'; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_redeem:' || me::text, 0));   -- 同一人同時兌換多張碼只會成功一次
  why := pawdays_private.trial_block_reason(me);
  if why is not null then raise exception '%', why using errcode = '22023'; end if;
  if (select created_at from auth.users where id = me) < now() - interval '7 days' then
    raise exception 'not a new account' using errcode = '22023';
  end if;
  if exists (select 1 from public.referral_redemptions where invitee_id = me) then
    raise exception 'referral already used' using errcode = '22023';
  end if;
  if dh is not null and (select count(*) from pawdays_private.trial_claims
                         where device_hash = dh and claimed_at > now() - interval '30 days') >= 2 then
    raise exception 'too many trials on this device' using errcode = '22023';
  end if;
  if ih is not null and (select count(*) from pawdays_private.trial_claims
                         where ip_hash = ih and claimed_at > now() - interval '30 days') >= 2 then
    flag := 'many trials from same network';
  end if;
  insert into public.referral_redemptions(code_id, inviter_id, invitee_id, status, flag_reason)
    values (c.id, c.inviter_id, me, case when flag is null then 'pending' else 'flagged' end, flag)
    on conflict (invitee_id) do nothing;
  if not found then raise exception 'referral already used' using errcode = '22023'; end if;
  update public.referral_codes set used_at = now(), used_by = me where id = c.id;
  got_trial := pawdays_private.grant_referral_trial(me);
  insert into pawdays_private.trial_claims(user_id, device_hash, ip_hash) values (me, dh, ih);
  return jsonb_build_object('ok', true, 'trial', got_trial, 'trial_days', public.pawdays_referral_trial_days());
end $$;
revoke all on function public.pawdays_redeem_referral(text, text) from public, anon;
grant execute on function public.pawdays_redeem_referral(text, text) to authenticated;

-- 被邀請人是否「活躍」：至少 1 隻毛孩、兌換後 14 天內 3 個不同日子有紀錄（自己建立或自己記的）
create or replace function pawdays_private.invitee_active(u uuid, since timestamptz)
returns boolean language plpgsql stable security definer set search_path = ''
as $$
declare t text; days date[] := '{}'; d date[];
begin
  if not exists (select 1 from public.pets where owner_id = u) then return false; end if;
  foreach t in array array['diary_entries', 'health_records', 'health_observations', 'medication_logs', 'walk_sessions'] loop
    if to_regclass('public.' || t) is not null then
      execute format('select coalesce(array_agg(distinct (created_at at time zone ''Asia/Taipei'')::date), ''{}'') from public.%I
                      where owner_id = $1 and created_at >= $2 and created_at < $2 + interval ''14 days''', t)
        into d using u, since;
      days := days || d;
    end if;
  end loop;
  return (select count(distinct x) from unnest(days) x) >= 3;
end $$;
revoke all on function pawdays_private.invitee_active(uuid, timestamptz) from public, anon, authenticated;

-- 檢查一筆待完成邀請：活躍就發邀請人獎勵；超過 14 天沒活躍就過期。待審（flagged）的不自動發。
create or replace function pawdays_private.check_referral(r_id uuid)
returns text language plpgsql volatile security definer set search_path = ''
as $$
declare r public.referral_redemptions%rowtype; n integer;
begin
  select * into r from public.referral_redemptions where id = r_id for update;
  if not found or r.status <> 'pending' then return coalesce(r.status, 'missing'); end if;
  if pawdays_private.invitee_active(r.invitee_id, r.redeemed_at) then
    perform pg_advisory_xact_lock(hashtextextended('pawdays_referral:' || r.inviter_id::text, 0));
    n := coalesce((select max(invite_no) from public.referral_redemptions where inviter_id = r.inviter_id), 0) + 1;
    update public.referral_redemptions set status = 'activated', invite_no = n, activated_at = now() where id = r.id;
    perform pawdays_private.grant_inviter_rewards(r.inviter_id, n);
    return 'activated';
  elsif r.redeemed_at < now() - interval '14 days' then
    update public.referral_redemptions set status = 'expired' where id = r.id;
    return 'expired';
  end if;
  return 'pending';
end $$;
revoke all on function pawdays_private.check_referral(uuid) from public, anon, authenticated;

-- App 在被邀請人存檔後呼叫（只檢查自己那筆）
create or replace function public.pawdays_referral_check()
returns text language sql volatile security definer set search_path = ''
as $$
  select pawdays_private.check_referral(r.id) from public.referral_redemptions r where r.invitee_id = (select auth.uid())
$$;
revoke all on function public.pawdays_referral_check() from public, anon;
grant execute on function public.pawdays_referral_check() to authenticated;

-- 每日補檢查
create or replace function pawdays_private.referral_sweep()
returns integer language plpgsql volatile security definer set search_path = ''
as $$
declare r record; n integer := 0;
begin
  for r in select id from public.referral_redemptions where status = 'pending' loop
    perform pawdays_private.check_referral(r.id); n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function pawdays_private.referral_sweep() from public, anon, authenticated;

-- ===== 9. 首次訂閱多送 1 個月（站長 11/28 核准） =====
-- 付款後端在「第一次付費成功」後呼叫一次（service_role），並在付款平台同步套用（例如延後下次扣款日）。
-- 每個身分（正規化信箱、Google、Apple）一生一次；與好友邀請第 5 位「付費加送 1 個月」不疊加：
-- 兩者都有時只送 1 個月，並把邀請獎勵標記為已使用。可重複呼叫（冪等），第二次起回 0。
create or replace function public.pawdays_grant_first_paid_bonus(u uuid)
returns integer language plpgsql volatile security definer set search_path = ''
as $$
declare s public.subscriptions%rowtype;
begin
  select * into s from public.subscriptions where user_id = u for update;
  if not found or s.status <> 'active' or s.source not in ('web', 'app_store', 'google_play') or s.first_paid_bonus_at is not null then
    return 0;
  end if;
  if exists (select 1 from pawdays_private.account_keys(u) k join pawdays_private.identity_registry r on r.key_hash = k.key_hash
             where r.first_paid_bonus_at is not null) then
    update public.subscriptions set first_paid_bonus_at = now() where user_id = u;   -- 標記已處理，但不再送
    return 0;
  end if;
  update public.subscriptions set first_paid_bonus_at = now(), current_period_end = current_period_end + interval '1 month'
    where user_id = u;
  update pawdays_private.identity_registry set first_paid_bonus_at = now()
    where key_hash in (select key_hash from pawdays_private.account_keys(u));
  update public.referral_rewards set used_at = now()
    where user_id = u and kind = 'paid_bonus_month' and used_at is null;          -- 不疊加
  return 1;
end $$;
revoke all on function public.pawdays_grant_first_paid_bonus(uuid) from public, anon, authenticated;
grant execute on function public.pawdays_grant_first_paid_bonus(uuid) to service_role;

-- 排程（只在 Supabase 執行；沒有 pg_cron 的測試環境自動略過）
do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-entitlement-sweep';
    perform cron.schedule('pawdays-entitlement-sweep', '41 3 * * *', 'select pawdays_private.entitlement_sweep()');
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-referral-sweep';
    perform cron.schedule('pawdays-referral-sweep', '53 3 * * *', 'select pawdays_private.referral_sweep()');
  end if;
end $$;

commit;

-- 安全檢查（11/28，依 GPT 審查意見）：47 個函式全部 set search_path = ''；內部函式一律 revoke public／anon／authenticated；
-- App 可呼叫的只有 my_entitlements、set_active_pets、accept_invite、create_referral_code、redeem_referral、referral_check、
-- pet_archived（只回答自己看得到的毛孩）、member_frozen_at（只回答自己是家人的毛孩）、referral_trial_days；
-- pawdays_grant_first_paid_bonus 只給 service_role。並行：配額／兌換／試用發放都用 advisory lock 或 FOR UPDATE＋唯一限制。
-- 已知限制（寫在規格）：
-- * 照片總量依照 media_assets／pet_documents 中繼資料計算；只上傳 Storage 檔案而不建中繼資料列的情況，靠既有清理工作處理。
-- * 共享毛孩不論是否凍結都算進家人自己的毛孩數（沿用 v43）。
-- * 凍結期間家人的讀取多一層 RESTRICTIVE 檢查（每列呼叫 pawdays_member_frozen_at）；資料量大時再評估效能。
-- * pawdays_set_active_pets 由 SECURITY DEFINER 執行，所以 pets_not_archived_update 不會擋到它。
