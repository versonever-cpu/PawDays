-- 草稿，未套用，套用前需站長核准
-- PawDays v53｜免費版 1 位家人長期共享（站長 2026-12-29 定案，取代 v45 的「試用 14 天」）
-- 前置：v45 已套用。v46（家庭方案草稿）有沒有套用都可以；之後若套用或回滾 v46，要再執行一次本檔。
-- 規則：
--   1. 免費版主照顧者同一時間可以和 1 位家人共享（整個帳號算 1 位，可一起照顧他名下多隻毛孩），沒有期限。
--      要換人：先移除原本的家人再邀請。
--   2. 訂閱到期降回免費版：預設保留最早加入的那位；主照顧者可改選（第一次不限，之後 30 天一次）。
--      其他家人只能看凍結前的資料，不能新增、修改、刪除或上傳。不刪除任何紀錄或成員。
--   3. 續訂後全部恢復，之前的選擇清空；下次降級重新選。
--   4. 有效家庭方案裡的成員不佔這 1 位；家庭方案失效後，和一般共享一樣只保留 1 位。
-- 總開關 pawdays_billing_enforced() 關閉時，本檔不改變任何人的使用。本檔不會打開總開關。
-- 可重複執行。回滾：v53-free-one-family-rollback-DRAFT.sql
begin;
set local lock_timeout = '5s';

-- ===== 1. 狀態表：放在 pawdays_private，App 不能直接讀寫 =====
create table if not exists pawdays_private.free_family_choice (
  owner_id uuid primary key references auth.users(id) on delete cascade,
  member_id uuid not null references auth.users(id) on delete cascade,
  picked_at timestamptz not null default now()
);
create index if not exists free_family_choice_member_idx on pawdays_private.free_family_choice(member_id);
-- 換人時，被換下的家人凍結在換人當下（不是降級當下），這樣他在中間記的資料自己仍看得到
create table if not exists pawdays_private.free_family_freezes (
  owner_id uuid not null references auth.users(id) on delete cascade,
  member_id uuid not null references auth.users(id) on delete cascade,
  frozen_at timestamptz not null default now(),
  primary key (owner_id, member_id)
);
create index if not exists free_family_freezes_member_idx on pawdays_private.free_family_freezes(member_id);
alter table pawdays_private.free_family_choice enable row level security;
alter table pawdays_private.free_family_freezes enable row level security;
revoke all on pawdays_private.free_family_choice, pawdays_private.free_family_freezes from public, anon, authenticated;

-- ===== 2. 14 天試用停用；免費版固定 1 位 =====
-- 回傳 null＝沒有試用期。v45／v46 的 apply_entitlements 看到 null 會在降級當下寫入 pets.share_frozen_at，不必重寫。
create or replace function public.pawdays_family_trial_end(owner uuid)
returns timestamptz language sql stable security definer set search_path = ''
as $$ select null::timestamptz $$;
create or replace function public.pawdays_family_quota_for(owner uuid)
returns integer language sql stable security definer set search_path = ''
as $$
  select case when not public.pawdays_billing_enforced() then 5
              when public.pawdays_effective_plan(owner) = 'subscriber' then 5
              else 1 end
$$;
revoke all on function public.pawdays_family_trial_end(uuid), public.pawdays_family_quota_for(uuid) from public, anon, authenticated;

-- ===== 3. 會因 v46 而不同的部分：可計入的家人、家庭方案是否有效 =====
do $do$
begin
  if to_regclass('public.family_pets') is not null then
    execute $f$
      create or replace function pawdays_private.free_family_candidates(owner uuid)
      returns table(member_id uuid, joined_at timestamptz) language sql stable security definer set search_path = ''
      as $$
        select m.member_id, min(m.created_at) from public.pet_members m
        where m.owner_id = owner
          and (m.via_family_id is null or not public.pawdays_family_active(m.via_family_id))
        group by m.member_id
      $$ $f$;
    execute $f$
      create or replace function pawdays_private.pet_in_active_family(target_pet uuid)
      returns boolean language sql stable security definer set search_path = ''
      as $$ select exists (select 1 from public.family_pets fp
                           where fp.pet_id = target_pet and public.pawdays_family_active(fp.family_id)) $$ $f$;
  else
    execute $f$
      create or replace function pawdays_private.free_family_candidates(owner uuid)
      returns table(member_id uuid, joined_at timestamptz) language sql stable security definer set search_path = ''
      as $$
        select m.member_id, min(m.created_at) from public.pet_members m
        where m.owner_id = owner group by m.member_id
      $$ $f$;
    execute $f$
      create or replace function pawdays_private.pet_in_active_family(target_pet uuid)
      returns boolean language sql stable security definer set search_path = ''
      as $$ select false $$ $f$;
  end if;
end $do$;

-- 免費版目前可以一起記錄的那位家人：選過且還在 → 選的那位；否則最早加入的；沒有家人回 null
create or replace function pawdays_private.free_family_member(owner uuid)
returns uuid language sql stable security definer set search_path = ''
as $$
  select c.member_id from pawdays_private.free_family_candidates(owner) c
  left join pawdays_private.free_family_choice k on k.owner_id = owner and k.member_id = c.member_id
  order by (k.member_id is null), c.joined_at, c.member_id limit 1
$$;
revoke all on function pawdays_private.free_family_candidates(uuid), pawdays_private.pet_in_active_family(uuid),
  pawdays_private.free_family_member(uuid) from public, anon, authenticated;

-- ===== 4. 凍結判斷（v45 的 RLS 與 Storage 政策都呼叫這一個函式，政策不必改） =====
-- 沒有任何凍結時間（例如每日排程還沒跑）時用 now()：看得到現有資料，但不能寫入。
create or replace function public.pawdays_member_frozen_at(target_pet uuid)
returns timestamptz language sql stable security definer set search_path = ''
as $$
  select case when public.pawdays_effective_plan(p.owner_id) = 'subscriber' then null
              when pawdays_private.pet_in_active_family(p.id) then null
              when pawdays_private.free_family_member(p.owner_id) = (select auth.uid()) then null
              else coalesce((select z.frozen_at from pawdays_private.free_family_freezes z
                             where z.owner_id = p.owner_id and z.member_id = (select auth.uid())),
                            p.share_frozen_at, now()) end
  from public.pets p
  where p.id = target_pet and p.owner_id <> (select auth.uid())
    and exists (select 1 from public.pet_members m where m.pet_id = p.id and m.member_id = (select auth.uid()))
$$;
revoke all on function public.pawdays_member_frozen_at(uuid) from public, anon;
grant execute on function public.pawdays_member_frozen_at(uuid) to authenticated;

-- ===== 5. 接受邀請：免費版只看「是不是那 1 位」；同一位主照顧者的加入與換人排隊處理 =====
create or replace function public.pawdays_accept_invite(invite_code text, member_name text default '')
returns uuid language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  inv public.pet_invites%rowtype;
  kept uuid;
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
  -- 直接查欄位：pawdays_pet_archived() 只回答已加入的人，受邀者加入前查不到
  if exists (select 1 from public.pets p where p.id = inv.pet_id and p.archived_at is not null) then
    raise exception 'pet archived' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_free_family:' || inv.owner_id::text, 0));
  if public.pawdays_effective_plan(inv.owner_id) = 'subscriber' then
    if (select count(*) from public.pet_members where pet_id = inv.pet_id)
         >= public.pawdays_family_quota_for(inv.owner_id) then
      raise exception 'member limit reached' using errcode = '22023';
    end if;
  else
    kept := pawdays_private.free_family_member(inv.owner_id);
    if kept is not null and kept <> me then
      raise exception 'member limit reached' using errcode = '22023';
    end if;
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

-- ===== 6. 主照顧者選要保留的家人 =====
create or replace function public.pawdays_set_free_member(target_member uuid)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  kept uuid;
  last_pick timestamptz;
begin
  if me is null then raise exception 'not signed in' using errcode = '42501'; end if;
  perform pg_advisory_xact_lock(hashtextextended('pawdays_free_family:' || me::text, 0));
  if public.pawdays_effective_plan(me) = 'subscriber' then
    return jsonb_build_object('changed', false, 'reason', 'subscriber');
  end if;
  if target_member is null or not exists (
       select 1 from pawdays_private.free_family_candidates(me) c where c.member_id = target_member) then
    raise exception 'not your member' using errcode = '42501';
  end if;
  kept := pawdays_private.free_family_member(me);
  if kept = target_member then return jsonb_build_object('changed', false, 'reason', 'same'); end if;
  -- 冷卻只在選過的那位還在時計算；他離開後可以馬上重選
  select picked_at into last_pick from pawdays_private.free_family_choice where owner_id = me and member_id = kept;
  if last_pick + interval '30 days' > now() then
    raise exception 'free member change cooldown' using errcode = '22023';
  end if;
  insert into pawdays_private.free_family_freezes(owner_id, member_id, frozen_at) values (me, kept, now())
    on conflict (owner_id, member_id) do update set frozen_at = excluded.frozen_at;
  delete from pawdays_private.free_family_freezes where owner_id = me and member_id = target_member;
  insert into pawdays_private.free_family_choice(owner_id, member_id, picked_at) values (me, target_member, now())
    on conflict (owner_id) do update set member_id = excluded.member_id, picked_at = excluded.picked_at;
  return jsonb_build_object('changed', true, 'active_member', target_member);
end $$;
revoke all on function public.pawdays_set_free_member(uuid) from public, anon;
grant execute on function public.pawdays_set_free_member(uuid) to authenticated;

-- App 顯示用：只回答自己（主照顧者）名下的狀態
create or replace function public.pawdays_my_free_member()
returns jsonb language sql stable security definer set search_path = ''
as $$
  select case when (select auth.uid()) is null then null else jsonb_build_object(
    'applies', public.pawdays_effective_plan((select auth.uid())) <> 'subscriber',
    'active_member', pawdays_private.free_family_member((select auth.uid())),
    'member_count', (select count(*) from pawdays_private.free_family_candidates((select auth.uid()))),
    'can_change_at', coalesce((select greatest(now(), k.picked_at + interval '30 days')
                               from pawdays_private.free_family_choice k where k.owner_id = (select auth.uid())
                                 and k.member_id = pawdays_private.free_family_member(k.owner_id)), now())) end
$$;
revoke all on function public.pawdays_my_free_member() from public, anon;
grant execute on function public.pawdays_my_free_member() to authenticated;

-- ===== 7. 續訂：清掉選擇與個別凍結 =====
create or replace function pawdays_private.free_family_reset()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if public.pawdays_billing_enforced() and public.pawdays_effective_plan(new.user_id) = 'subscriber' then
    delete from pawdays_private.free_family_choice where owner_id = new.user_id;
    delete from pawdays_private.free_family_freezes where owner_id = new.user_id;
  end if;
  return new;
end $$;
revoke all on function pawdays_private.free_family_reset() from public, anon, authenticated;
drop trigger if exists subscriptions_free_family_reset on public.subscriptions;
create trigger subscriptions_free_family_reset after insert or update of plan, status, current_period_end on public.subscriptions
  for each row execute function pawdays_private.free_family_reset();
commit;
