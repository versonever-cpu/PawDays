-- 已於 2026-11-28 經站長核准套用；總開關預設關。本檔為 v45 回滾（只在站長要求時執行；會刪除訂閱／邀請／身分登記資料，執行前先匯出）
-- v45 回滾：恢復 v43 的上限觸發器與接受邀請；移除訂閱表與所有限制政策。
-- 注意：會先把封存的毛孩和凍結的共享全部恢復，再移除欄位；subscriptions 表（含付款平台編號）、好友邀請碼、兌換與獎勵紀錄、身分（信箱／Google／Apple）雜湊登記、試用領取紀錄、拋棄式網域清單會一起刪除，回滾前請先匯出。
begin;
do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-entitlement-sweep';
    perform cron.unschedule(jobid) from cron.job where jobname = 'pawdays-referral-sweep';
  end if;
end $$;
do $$
declare t text;
begin
  foreach t in array array['diary_entries','health_records','medications','medication_logs','fund_transactions',
                           'walk_sessions','media_assets','health_observations','care_routines','pet_documents',
                           'push_reminders','pet_invites'] loop
    if to_regclass('public.' || t) is not null then
      execute format('drop policy if exists %I on public.%I', t || '_not_archived_insert', t);
      execute format('drop policy if exists %I on public.%I', t || '_not_archived_update', t);
      execute format('drop policy if exists %I on public.%I', t || '_frozen_insert', t);
      execute format('drop policy if exists %I on public.%I', t || '_frozen_update', t);
      execute format('drop policy if exists %I on public.%I', t || '_frozen_delete', t);
      execute format('drop policy if exists %I on public.%I', t || '_frozen_read', t);
    end if;
  end loop;
  foreach t in array array['push_subscriptions', 'push_reminders'] loop
    if to_regclass('public.' || t) is not null then
      execute format('drop policy if exists %I on public.%I', t || '_subscriber_insert', t);
    end if;
  end loop;
  if to_regclass('public.pet_documents') is not null then
    execute 'drop trigger if exists pet_documents_storage_quota on public.pet_documents';
  end if;
end $$;
drop policy if exists pets_not_archived_update on public.pets;
drop policy if exists pawdays_file_not_archived on storage.objects;
drop policy if exists pawdays_file_frozen_update on storage.objects;
drop policy if exists pawdays_file_frozen_delete on storage.objects;
drop policy if exists pawdays_file_frozen_read on storage.objects;
drop trigger if exists media_assets_storage_quota on public.media_assets;
drop trigger if exists subscriptions_apply on public.subscriptions;
drop trigger if exists subscriptions_guard on public.subscriptions;

-- v43 毛孩上限觸發器
create or replace function public.pawdays_pets_quota_guard()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || new.owner_id::text, 0));
  if public.pawdays_pet_count(new.owner_id) >= public.pawdays_pet_quota() then
    raise exception 'pet quota reached' using errcode = '22023';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_pets_quota_guard() from public, anon, authenticated;

-- v43 接受邀請（5 位、固定上限）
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
  if (select count(*) from public.pet_members where pet_id = inv.pet_id) >= 5 then
    raise exception 'member limit reached' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_pet_quota:' || me::text, 0));
  if not exists (select 1 from public.pet_members where pet_id = inv.pet_id and member_id = me)
     and public.pawdays_pet_count(me) >= public.pawdays_pet_quota() then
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

drop trigger if exists pawdays_email_registry on auth.users;
drop function if exists public.pawdays_referral_check();
drop function if exists pawdays_private.referral_sweep();
drop function if exists pawdays_private.check_referral(uuid);
drop function if exists pawdays_private.invitee_active(uuid, timestamptz);
drop function if exists public.pawdays_redeem_referral(text, text);
drop function if exists pawdays_private.grant_inviter_rewards(uuid, integer);
drop function if exists pawdays_private.grant_referral_trial(uuid);
drop function if exists public.pawdays_create_referral_code();
drop function if exists public.pawdays_referral_trial_days();
drop function if exists public.pawdays_grant_first_paid_bonus(uuid);
drop function if exists public.pawdays_bonus_photo_slots(uuid);
drop table if exists public.referral_rewards;
drop table if exists public.referral_reward_tiers;
drop table if exists public.referral_redemptions;
drop table if exists public.referral_codes;
drop table if exists pawdays_private.trial_claims;
drop function if exists pawdays_private.claim_email_trial(uuid);
drop function if exists pawdays_private.trial_block_reason(uuid);
drop function if exists pawdays_private.record_email();
drop trigger if exists pawdays_identity_registry on auth.identities;
drop function if exists pawdays_private.record_identity();
drop function if exists pawdays_private.account_keys(uuid);
drop function if exists pawdays_private.provider_key(text, text);
drop table if exists pawdays_private.identity_registry;
drop table if exists public.disposable_email_domains;
drop function if exists pawdays_private.email_hash(text);
drop function if exists pawdays_private.email_norm(text);
drop function if exists pawdays_private.salted_hash(text);
drop function if exists pawdays_private.identity_secret();
drop function if exists pawdays_private.hmac_sha256(bytea, bytea);
drop table if exists pawdays_private.config;
drop function if exists public.pawdays_set_active_pets(uuid[]);
drop function if exists pawdays_private.entitlement_sweep();
drop function if exists public.pawdays_subscription_apply();
drop function if exists pawdays_private.apply_entitlements(uuid);
drop function if exists public.pawdays_storage_quota_guard();
drop function if exists public.pawdays_my_entitlements();
drop function if exists public.pawdays_pet_archived(uuid);
drop function if exists public.pawdays_storage_used_bytes(uuid);
drop function if exists public.pawdays_storage_quota_bytes(uuid);
drop function if exists public.pawdays_storage_quota_files(uuid);
drop function if exists public.pawdays_storage_used_files(uuid);
drop function if exists public.pawdays_document_quota_files(uuid);
drop function if exists public.pawdays_document_used_files(uuid);
drop function if exists public.pawdays_family_quota_for(uuid);
drop function if exists public.pawdays_family_trial_end(uuid);
drop function if exists public.pawdays_family_trial_days();
drop function if exists public.pawdays_pet_quota_for(uuid);
drop function if exists public.pawdays_effective_plan(uuid);
drop function if exists public.pawdays_grace_interval();
drop function if exists public.pawdays_trial_days();
drop function if exists public.pawdays_member_frozen_at(uuid);
drop function if exists public.pawdays_billing_enforced();
drop function if exists public.pawdays_subscription_guard();
drop table if exists public.subscriptions;

update public.pets set archived_at = null where archived_at is not null;
drop index if exists public.pets_owner_archived_idx;
alter table public.pets drop column if exists archived_reason;
alter table public.pets drop column if exists archived_at;
alter table public.pets drop column if exists share_frozen_at;
commit;
