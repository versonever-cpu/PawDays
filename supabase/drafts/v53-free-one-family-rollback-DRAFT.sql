-- 草稿，未套用，套用前需站長核准（回滾檔）
-- 還原 v53：免費版家人共享回到 v45 的「1 位、試用 14 天」。不刪除任何紀錄、成員或邀請。
-- 若 v46（家庭方案）已套用，本檔會停下來：請先回滾 v46，再執行本檔。
begin;
set local lock_timeout = '5s';
do $$ begin
  if to_regclass('public.family_pets') is not null then
    raise exception 'roll back v46 before v53' using errcode = '55000';
  end if;
end $$;
drop trigger if exists subscriptions_free_family_reset on public.subscriptions;
drop function if exists pawdays_private.free_family_reset();
drop function if exists public.pawdays_my_free_member();
drop function if exists public.pawdays_set_free_member(uuid);
-- 以下四個函式還原成 v45 原文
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
revoke all on function public.pawdays_family_trial_end(uuid), public.pawdays_family_quota_for(uuid) from public, anon, authenticated;
revoke all on function public.pawdays_member_frozen_at(uuid) from public, anon;
grant execute on function public.pawdays_member_frozen_at(uuid) to authenticated;
revoke all on function public.pawdays_accept_invite(text, text) from public, anon;
grant execute on function public.pawdays_accept_invite(text, text) to authenticated;
drop function if exists pawdays_private.free_family_member(uuid);
drop function if exists pawdays_private.pet_in_active_family(uuid);
drop function if exists pawdays_private.free_family_candidates(uuid);
drop table if exists pawdays_private.free_family_freezes;
drop table if exists pawdays_private.free_family_choice;
commit;
