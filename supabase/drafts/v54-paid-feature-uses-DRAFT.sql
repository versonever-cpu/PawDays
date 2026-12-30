-- v54 付費功能免費次數＋臨時照顧者依方案限制。DRAFT／REVIEW ONLY：沒有套用到任何正式庫，套用前需站長核准。
-- 前置：v45（訂閱權益）、PD-103（臨時照顧者）。和 v46、v53 互不改寫。可重複執行。
-- 回滾：supabase/drafts/v54-paid-feature-uses-rollback-DRAFT.sql
-- 規則（docs/SPEC_PAID_REPORT_AND_SITTER_DRAFT.md，站長 2026-12-29 定案）：
--   * 每個帳號、每項付費功能，一生免費 1 次，不重置。訂閱版不限次數，也不會用掉這 1 次。
--   * 收費總開關關閉時，pawdays_effective_plan 對所有人回 subscriber，所以不計次、不擋人。這個檔案不會打開開關。
--   * 臨時照顧者：對方接受邀請才計次；過期或接受前取消都不計次。免費版同時有效 1 位。
--   * 降回免費版時，進行中的授權用到原本的到期日；撤銷不受方案影響。
--   * 完整看診報告：同一隻毛孩、同一段期間，7 天內重做不再計次。只記次數，不記報告內容。
-- 限制用觸發器加在 pet_sitter_grants 上，不改 PD-103 的任何函式。
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

create table if not exists public.paid_feature_uses (
  user_id uuid not null references auth.users(id) on delete cascade,
  feature text not null check (feature in ('vet_report', 'temporary_sitter')),
  pet_id uuid not null,          -- 不設外鍵：刪掉毛孩不會把次數還回來
  period_from date,
  period_to date,
  used_at timestamptz not null,
  primary key (user_id, feature),  -- 一生 1 次由主鍵保證，兩支手機同時送出也只會成功 1 次
  constraint paid_feature_uses_period check (
    (feature = 'vet_report') = (period_from is not null and period_to is not null)
    and (feature = 'vet_report' or (period_from is null and period_to is null)))
);
alter table public.paid_feature_uses enable row level security;
revoke all on public.paid_feature_uses from public, anon, authenticated;
grant select on public.paid_feature_uses to authenticated;
drop policy if exists paid_feature_uses_read_own on public.paid_feature_uses;
create policy paid_feature_uses_read_own on public.paid_feature_uses for select to authenticated
  using (user_id = (select auth.uid()));

-- 建立邀請時就先說明，不讓對方白點連結。
create or replace function public.pawdays_sitter_plan_insert()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if public.pawdays_effective_plan(new.owner_id) = 'subscriber' then return new; end if;
  if exists (select 1 from public.pet_sitter_grants g where g.owner_id = new.owner_id and g.accepted_at is not null
               and g.revoked_at is null and g.ends_at > pawdays_private.sitter_now()) then
    raise exception 'free sitter active' using errcode = '22023';
  end if;
  if exists (select 1 from public.paid_feature_uses u where u.user_id = new.owner_id and u.feature = 'temporary_sitter') then
    raise exception 'free use finished' using errcode = '22023';
  end if;
  return new;
end $$;

-- 接受邀請：計次和授權在同一筆交易，任何一邊失敗都一起取消。
-- 錯誤訊息給照顧者看，所以不透露主照顧者的方案。
create or replace function public.pawdays_sitter_plan_accept()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if public.pawdays_effective_plan(new.owner_id) = 'subscriber' then return new; end if;
  insert into public.paid_feature_uses(user_id, feature, pet_id, used_at)
    values (new.owner_id, 'temporary_sitter', new.pet_id, new.accepted_at) on conflict do nothing;
  if not found or exists (select 1 from public.pet_sitter_grants g where g.owner_id = new.owner_id and g.id <> new.id
               and g.accepted_at is not null and g.revoked_at is null and g.ends_at > new.accepted_at) then
    raise exception 'owner cannot add sitter' using errcode = '22023';
  end if;
  return new;
end $$;
revoke all on function public.pawdays_sitter_plan_insert(), public.pawdays_sitter_plan_accept() from public, anon, authenticated;

drop trigger if exists pet_sitter_grants_plan_insert on public.pet_sitter_grants;
create trigger pet_sitter_grants_plan_insert before insert on public.pet_sitter_grants
  for each row execute function public.pawdays_sitter_plan_insert();
drop trigger if exists pet_sitter_grants_plan_accept on public.pet_sitter_grants;
create trigger pet_sitter_grants_plan_accept before update of accepted_at on public.pet_sitter_grants
  for each row when (old.accepted_at is null and new.accepted_at is not null)
  execute function public.pawdays_sitter_plan_accept();

-- 完整看診報告：按「列印或存成 PDF」時呼叫。看的是主照顧者的方案。
-- 主照顧者是免費版時，家人不能用掉主照顧者的 1 次。
create or replace function public.pawdays_use_vet_report(target_pet uuid, period_from date, period_to date)
returns jsonb language plpgsql volatile security definer set search_path = ''
as $$
declare
  me uuid := (select auth.uid());
  owner uuid;
  t timestamptz := pg_catalog.clock_timestamp();
begin
  if me is null or public.pawdays_pet_role(target_pet) is null then raise exception 'not allowed' using errcode = '42501'; end if;
  if period_from is null or period_to is null or not isfinite(period_from) or not isfinite(period_to)
     or period_to < period_from or period_to - period_from > 89 then
    raise exception 'period must be 1 to 90 days' using errcode = '22023';
  end if;
  select p.owner_id into owner from public.pets p where p.id = target_pet;
  if public.pawdays_effective_plan(owner) = 'subscriber' then return jsonb_build_object('counted', false); end if;
  if owner <> me then raise exception 'owner only' using errcode = '42501'; end if;
  insert into public.paid_feature_uses(user_id, feature, pet_id, period_from, period_to, used_at)
    values (me, 'vet_report', target_pet, pawdays_use_vet_report.period_from, pawdays_use_vet_report.period_to, t) on conflict do nothing;
  if found then return jsonb_build_object('counted', true); end if;
  if exists (select 1 from public.paid_feature_uses u where u.user_id = me and u.feature = 'vet_report' and u.pet_id = target_pet
               and u.period_from = pawdays_use_vet_report.period_from and u.period_to = pawdays_use_vet_report.period_to
               and u.used_at > t - interval '7 days') then
    return jsonb_build_object('counted', false);
  end if;
  raise exception 'free use finished' using errcode = '22023';
end $$;

-- App 顯示用：自己的方案與剩餘免費次數；null 代表不限次數。
create or replace function public.pawdays_my_paid_features()
returns jsonb language sql stable security definer set search_path = ''
as $$
  select case when (select auth.uid()) is null then null else jsonb_build_object(
    'enforced', public.pawdays_billing_enforced(),
    'vet_report_left', case when s.sub then null else 1 - (select count(*) from public.paid_feature_uses u where u.user_id = (select auth.uid()) and u.feature = 'vet_report') end,
    'temporary_sitter_left', case when s.sub then null else 1 - (select count(*) from public.paid_feature_uses u where u.user_id = (select auth.uid()) and u.feature = 'temporary_sitter') end) end
  from (select public.pawdays_effective_plan((select auth.uid())) = 'subscriber' as sub) s
$$;
revoke all on function public.pawdays_use_vet_report(uuid, date, date), public.pawdays_my_paid_features() from public, anon;
grant execute on function public.pawdays_use_vet_report(uuid, date, date), public.pawdays_my_paid_features() to authenticated;
notify pgrst, 'reload schema';
commit;
