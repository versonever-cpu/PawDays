-- 草稿，未套用，套用前需站長核准（回滾檔）
-- 還原 v46：拿掉家庭資料表與函式，並把被 v46 取代的函式還原成 v43／v45 的版本。
-- 注意：家庭共享產生的 pet_members 列（via_family_id 不為空）會被刪除＝家庭成員失去因家庭取得的存取；另有明確授權的共享不受影響。
-- 步驟：1) 執行本檔；2) 再執行一次 supabase/patches/v45-subscription-entitlements-approved-20261128.sql（可重複執行，會把
-- apply_entitlements／set_active_pets／member_frozen_at／storage 相關函式還原成 v45 的版本）。
begin;
set local lock_timeout = '5s';
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-family-sweep';
  end if;
end $$;
drop trigger if exists subscriptions_apply_family on public.subscriptions;
drop function if exists public.pawdays_family_subscription_apply();
drop function if exists public.pawdays_my_family();
drop function if exists public.pawdays_family_share_pet(uuid, boolean);
drop function if exists public.pawdays_family_remove(uuid);
drop function if exists public.pawdays_family_leave();
drop function if exists public.pawdays_family_join(text);
drop function if exists public.pawdays_family_invite_revoke();
drop function if exists public.pawdays_family_invite_create();
drop function if exists public.pawdays_family_create(text);
drop function if exists pawdays_private.family_sweep();
drop function if exists pawdays_private.apply_family(uuid);
drop function if exists pawdays_private.family_revoke_member(uuid, uuid);
drop function if exists pawdays_private.family_sync_member(uuid, uuid);
delete from public.pet_members where via_family_id is not null;
-- 在拿掉資料表前，先把會引用 family_pets 的函式換回不含家庭的 v43／v45 版本
create or replace function public.pawdays_pet_count(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select (select count(*) from public.pets where owner_id = u)::int
       + (select count(*) from public.pet_members where member_id = u)::int
$$;
revoke all on function public.pawdays_pet_count(uuid) from public, anon, authenticated;
create or replace function public.pawdays_storage_used_files(u uuid)
returns integer language sql stable security definer set search_path = ''
as $$ select count(*)::int from public.media_assets where owner_id = u $$;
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
drop function if exists public.pawdays_family_pool_used_bytes(uuid);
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
-- 容量上限觸發函式：還原成 v45（不看家庭池）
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
drop function if exists public.pawdays_family_active(uuid);
drop function if exists public.pawdays_family_paid(uuid);
drop function if exists public.pawdays_family_invite_interval();
drop function if exists public.pawdays_family_pool_bytes();
drop function if exists public.pawdays_family_seat_limit();
alter table public.pet_members drop column if exists via_family_id;   -- 先拿掉對 families 的外鍵
drop table if exists public.family_events;
drop table if exists public.family_pets;
drop table if exists public.family_invites;
drop table if exists public.family_members;
drop table if exists public.families;
drop function if exists public.pawdays_in_family(uuid);
drop function if exists public.pawdays_manages_family(uuid);
alter table public.subscriptions drop constraint if exists subscriptions_tier_check;
alter table public.subscriptions drop column if exists tier;
commit;
-- 接著再執行一次 v45 套用檔，還原 apply_entitlements／set_active_pets（不含家庭的版本）。
